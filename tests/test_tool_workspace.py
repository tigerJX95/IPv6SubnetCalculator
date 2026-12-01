# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from PyQt6.QtCore import QCoreApplication, QEvent
from PyQt6.QtWidgets import QApplication
from core.ipv6_core import InputError
from core.file_commit import capture_file, SaveConflict
from core.tool_workspace import FORMAT, TOOL_FIELDS, workspace_from_payload, workspace_to_payload
from services.tool_workspace_storage import load_workspace, save_workspace, MAX_WORKSPACE_BYTES
from ui.standard_dialogs import QMessageBox
from tests import test_address_range as fixtures


def payload():
    return dict(format=FORMAT,version=1,name='实验室工具',selected_tool='ula',
                tools={key:{field:False if limit is bool else '' for field,limit in fields.items()}
                       for key,fields in TOOL_FIELDS.items()})


class ToolWorkspaceStorageTests(unittest.TestCase):
    def test_ui_revision_reader_rejects_devices_before_path_resolution(self):
        from ui.tool_workspace_controller import ToolWorkspaceController
        for path in ('\\\\.\\pipe\\workspace.json','\\\\server\\pipe\\workspace.json',
                     '\\\\?\\GLOBALROOT\\Device\\workspace.json'):
            with self.subTest(path=path),patch('pathlib.Path.resolve',side_effect=AssertionError('Must reject before resolving')):
                with self.assertRaises(InputError):ToolWorkspaceController.read_revision(path)

    def test_all_tools_raw_drafts_and_directions_roundtrip_without_results(self):
        data = payload()
        data['tools']['nat64']['extract'] = True
        data['tools']['ula'].update(prefix='fd12:3456:789a::/48',subnet_id='00ab')
        data['tools']['nat64_batch']['addresses'] = '# comment\n192.0.2.1\n192.0.2.1\n'
        data['tools']['offset']['offset'] = 'draft-invalid'
        workspace = workspace_from_payload(data)
        self.assertEqual(workspace_to_payload(workspace),data)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'工具.json'
            save_workspace(path,workspace)
            self.assertEqual(load_workspace(path),workspace)
            self.assertNotIn('result',path.read_text())

    def test_schema_unknown_versions_missing_tools_and_bad_types_are_rejected(self):
        changes = [lambda p:p.update(format='IPv6CalculationPlan'), lambda p:p.update(version=True),
                   lambda p:p.update(version=2),lambda p:p.update(results={}),
                   lambda p:p.update(selected_tool='unknown'),lambda p:p.update(selected_tool=[]),
                   lambda p:p['tools'].pop('ula'),lambda p:p['tools'].update(unknown={}),
                   lambda p:p['tools']['nat64'].update(extract=1),
                   lambda p:p['tools']['format'].update(address=123),
                   lambda p:p['tools']['format'].update(extra='x')]
        for change in changes:
            data=payload();change(data)
            with self.subTest(data=data),self.assertRaises(InputError):workspace_from_payload(data)

    def test_byte_utf16_line_and_unicode_limits_prevent_editor_truncation(self):
        for tool,field,value in [('format','address','😀'*101),('format','address','a\nb'),
                                  ('format','address','\0'),('format','address','\ud800'),
                                  ('pref64_discovery','samples','\n'*257),
                                  ('nat64_batch','addresses','中'*5462)]:
            data=payload();data['tools'][tool][field]=value
            with self.subTest(tool=tool,field=field),self.assertRaises(InputError):workspace_from_payload(data)
        data=payload();data['tools']['format']['address']='😀'*100
        self.assertEqual(workspace_from_payload(data).parameters('format')['address'],'😀'*100)
        data['name']='😀'*41
        with self.assertRaises(InputError):workspace_from_payload(data)

    def test_malformed_duplicate_large_and_foreign_json_fail(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'tools.json'
            for content in (b'{"format":"x","format":"y"}',b'NaN',b'\xff',b'['*1200,
                            b' '* (MAX_WORKSPACE_BYTES+1),b'{"format":"IPv6PlanningProject"}'):
                path.write_bytes(content)
                with self.subTest(content=content[:30]),self.assertRaises(InputError):load_workspace(path)

    def test_conflict_keeps_other_writer_and_complete_recovery(self):
        workspace=workspace_from_payload(payload())
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'tools.json';path.write_text('original')
            expected=capture_file(path);path.write_text('external')
            with self.assertRaises(SaveConflict) as error:save_workspace(path,workspace,expected=expected)
            self.assertEqual(path.read_text(),'external')
            self.assertEqual(load_workspace(error.exception.recovery),workspace)

    def test_equal_metadata_and_size_still_preserve_external_workspace(self):
        from core.file_commit import _version
        workspace=workspace_from_payload(payload())
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'tools.json';path.write_bytes(b'original')
            fixed=_version(path.stat())
            # Model Windows/coarse timestamp collisions, without sleeps or
            # changing the original conflict test's expectations.
            with patch('core.file_commit._version',return_value=fixed):
                expected=capture_file(path);path.write_bytes(b'external')
                with self.assertRaises(SaveConflict) as error:save_workspace(path,workspace,expected=expected)
            self.assertEqual(path.read_bytes(),b'external')
            self.assertEqual(load_workspace(error.exception.recovery),workspace)


class ToolWorkspaceUiTests(unittest.TestCase):
    setUpClass = classmethod(fixtures.AddressRangeUiTests.setUpClass.__func__)
    tearDownClass = classmethod(fixtures.AddressRangeUiTests.tearDownClass.__func__)

    def setUp(self):
        fixtures.AddressRangeUiTests.setUp(self)
        self.c=self.w.tool_workspace_controller

    def tearDown(self):
        self.c.saved_document=self.c.document()
        fixtures.AddressRangeUiTests.tearDown(self)

    def test_save_restore_all_tools_leaves_calculation_and_list_untouched(self):
        p=self.w.address_tools_page
        p.nat64_panel.mode.setCurrentIndex(1)
        p.nat64_panel.inputs['address'].setText('64:ff9b::c000:221')
        p.nat64_panel.run()
        p.ula_panel.inputs['subnet_id'].setText('00ab');p.ula_panel.run()
        self.c.name.setText('实验室ULA')
        self.w.navigate(2,'ula')
        before=self.c.snapshot()
        calculation=self.w.plan_controller.snapshot()
        project=self.w.subnet_list_page.project_controller.snapshot()
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'工具.json'
            with patch('ui.tool_workspace_controller.QFileDialog.getSaveFileName',return_value=(str(path),'')):
                self.assertTrue(self.c.save())
            p.ula_panel.inputs['prefix'].setText('fdaa:bbcc:ddee::/48')
            with patch('ui.tool_workspace_controller.QMessageBox.question',side_effect=[QMessageBox.StandardButton.Discard,QMessageBox.StandardButton.Yes]),patch('core.ula.generate_ula_prefix',side_effect=AssertionError('Restore must not generate')):
                self.assertTrue(self.c.open_path(path))
            self.assertEqual(self.c.snapshot(),before)
            self.assertIsNone(p.ula_panel.result)
            self.assertIsNone(p.nat64_panel.result)
            self.assertFalse(p.ula_panel.save_button.isEnabled())
            self.assertEqual(self.w.plan_controller.snapshot(),calculation)
            self.assertEqual(self.w.subnet_list_page.project_controller.snapshot(),project)
            self.assertEqual(p.current_tool,'ula')
            self.assertEqual(p.nat64_panel.mode.currentData(),True)
            self.assertFalse(self.c.dirty())

    def test_apply_clears_even_unchanged_inputs_results_for_all_tools(self):
        p=self.w.address_tools_page
        p.convert();p.analyze();p.range_panel.convert()
        for key,panel in p.tool_sections.items():
            if key not in ('format','relations','range'):self.assertTrue(panel.run())
        workspace=self.c.snapshot();self.c.apply(workspace)
        self.assertIsNone(p.formats);self.assertIsNone(p.relation)
        for key,panel in p.tool_sections.items():
            if key not in ('format','relations'):self.assertIsNone(panel.result,key)
        self.assertFalse(p.copy_formats_action.isEnabled())
        self.assertFalse(p.relation_save.isEnabled())
        self.assertFalse(p.range_panel.copy_button.isEnabled())

    def test_dialog_changed_back_or_navigation_change_cannot_save_stale_snapshot(self):
        field=self.w.address_tools_page.address_input
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'tools.json'
            def edit(*args,**kwargs):
                old=field.text();field.setText('bad');field.setText(old);return str(path),''
            with patch('ui.tool_workspace_controller.QFileDialog.getSaveFileName',side_effect=edit):self.assertFalse(self.c.save())
            self.assertFalse(path.exists())
            def navigate(*args,**kwargs):
                self.w.address_tools_page.select_tool('ula');return str(path),''
            with patch('ui.tool_workspace_controller.QFileDialog.getSaveFileName',side_effect=navigate):self.assertFalse(self.c.save())
            self.assertFalse(path.exists())

    def test_disk_change_and_save_as_protect_existing_workspace(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'one.json';other=Path(d)/'two.json'
            with patch('ui.tool_workspace_controller.QFileDialog.getSaveFileName',return_value=(str(path),'')):self.assertTrue(self.c.save())
            path.write_text('external')
            with patch('ui.tool_workspace_controller.QMessageBox.warning'):self.assertFalse(self.c.save())
            self.assertEqual(path.read_text(),'external')
            with patch('ui.tool_workspace_controller.QFileDialog.getSaveFileName',return_value=(str(other),'')):self.assertTrue(self.c.save(save_as=True))
            self.assertEqual(self.c.path,other)

    def test_open_cancel_invalid_and_changed_file_preserve_current_work(self):
        self.c.name.setText('draft');before=self.c.snapshot()
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'tools.json';save_workspace(path,before)
            with patch('ui.tool_workspace_controller.QMessageBox.question',return_value=QMessageBox.StandardButton.Cancel):self.assertFalse(self.c.open_path(path))
            self.assertEqual(self.c.snapshot(),before)
            self.c.saved_document=self.c.document()
            def replace(*args,**kwargs):
                data=workspace_to_payload(before);data['name']='other';path.write_text(json.dumps(data));return QMessageBox.StandardButton.Yes
            with patch('ui.tool_workspace_controller.QMessageBox.question',side_effect=replace):self.assertFalse(self.c.open_path(path))
            self.assertEqual(self.c.snapshot(),before)
            path.write_text('{}')
            with patch('ui.tool_workspace_controller.QMessageBox.warning'):self.assertFalse(self.c.open_path(path))
            self.assertEqual(self.c.snapshot(),before)

    def test_named_workspace_close_cancel_and_navigation_are_not_discard(self):
        self.c.name.setText('draft');before=self.c.document()
        self.w.closing_after_export=True;self.w.closing_after_list_check=True
        with patch('ui.tool_workspace_controller.QMessageBox.question',return_value=QMessageBox.StandardButton.Cancel):
            self.assertFalse(self.w.close())
        self.assertTrue(self.w.isVisible());self.assertTrue(self.c.dirty())
        self.assertFalse(self.w.closing_after_export);self.assertFalse(self.w.closing_after_list_check)
        self.w.navigate(2,'ula');self.w.navigate(0)
        self.assertEqual(self.c.document(),before)
        self.c.saved_document=before
        self.w.navigate(2,'nat64')
        self.assertFalse(self.c.dirty())

    def test_bilingual_workspace_controls_and_saved_user_text(self):
        self.c.name.setText('中文方案')
        self.app.language_manager.apply('en_US',persist=False)
        self.assertEqual(self.c.name.text(),'中文方案')
        for value in (self.c.label.text(),self.c.name.toolTip(),self.c.name.placeholderText(),
                      self.c.open_button.toolTip(),self.c.save_button.toolTip(),self.c.save_as_button.toolTip()):
            self.assertNotRegex(value,r'[\u4e00-\u9fff]')
        self.assertEqual(self.c.snapshot().name,'中文方案')

    def test_shortcuts_dispatch_to_current_workspace_without_duplicate_bindings(self):
        plan=self.w.plan_controller
        self.w.navigate(2,'ula')
        for action,method,kwargs in [('save','save',{'save_as':False}),
                                     ('save_as','save',{'save_as':True}),('open','open',{})]:
            with patch.object(self.c,method,return_value=True) as callback:
                plan.shortcuts[{'save':0,'save_as':1,'open':2}[action]].activated.emit()
                callback.assert_called_once_with(**kwargs)
        self.assertEqual(len(plan.shortcuts),3)
        self.w.navigate(0)
        with patch.object(plan,'save',return_value=True) as callback:
            self.assertTrue(plan.route_shortcut('save'))
            callback.assert_called_once_with(save_as=False)
