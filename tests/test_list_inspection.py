# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
import random
import tempfile
import unittest
from pathlib import Path
from ipaddress import IPv6Address, summarize_address_range
from unittest.mock import patch
from PyQt6.QtCore import QSettings, QCoreApplication, QEvent
from PyQt6.QtWidgets import QApplication, QTabWidget
from app import create_application
from core.ipv6_core import InputError
from core.list_inspection import lookup_address, compare_coverage, size
from core.planning_project import PlanningProject
from core.project_review import review_projects
from core.localized_text import text as tx
from services.project_storage import save_project
from ui.main_window import MainWindow
from ui.list_inspection_dialog import ListInspectionDialog
from ui.standard_dialogs import QMessageBox


class InspectionCoreTests(unittest.TestCase):
    def test_project_review_distinguishes_split_entries_from_coverage(self):
        first = PlanningProject('2001:db8::/56', '2001:db8::1/48', '056', '001')
        second = PlanningProject('2001:DB8:0:80::/57\n2001:db8::/57', '2001:0db8::/48', '/57', '2')
        result = review_projects(first, second)
        self.assertEqual(tuple(map(str, result.added)), ('2001:db8::/57', '2001:db8:0:80::/57'))
        self.assertEqual(tuple(map(str, result.removed)), ('2001:db8::/56',))
        self.assertEqual((result.coverage.added, result.coverage.removed), ((), ()))
        self.assertEqual(result.changes, ('目标前缀：/56 → /57', '请求数量：1 → 2'))
        report = result.as_text('before.json', 'after.json')
        self.assertIn('地址覆盖汇总', report)
        self.assertIn('覆盖相同：是', report)

    def test_project_review_normalizes_reordered_entries_and_handles_drafts(self):
        first = PlanningProject('::3/127\n::5/128', '', '/064', '0002', 2)
        second = PlanningProject('# moved\n::5/128\n::2/127\n::5/128', 'draft', '64', '2', 4)
        result = review_projects(first, second)
        self.assertEqual((result.added, result.removed, result.unchanged), ((), (), 2))
        self.assertEqual(result.changes, ('父网段：未填写 → draft',))
        self.assertEqual(size(result.coverage.common), 3)
        third = PlanningProject('::5/128\n::6/128', 'draft', '64', '2')
        result = review_projects(second, third)
        self.assertEqual((size(result.coverage.added), size(result.coverage.removed)), (1, 2))
        invalid = PlanningProject('# draft\ninvalid', '', '', '')
        with self.assertRaisesRegex(InputError, '对比项目.*第 2 行'):
            review_projects(first, invalid)
        with self.assertRaisesRegex(InputError, '基准项目.*第 2 行'):
            review_projects(invalid, first)

    def test_lookup_longest_prefix_and_original_line_numbers(self):
        result = lookup_address('# comment\n\n::/0\n::/64\n::1/128\n::1/128', '::1')
        self.assertEqual([r.line for r in result.matches], [5, 6, 4, 3])

    def test_lookup_inclusive_endpoints(self):
        for query in ['2001:db8::', '2001:db8::ffff:ffff:ffff:ffff']:
            self.assertEqual(len(lookup_address('2001:db8::/64', query).matches), 1)
        self.assertFalse(lookup_address('2001:db8::/64', '2001:db8:0:1::').matches)

    def test_lookup_full_ipv6_endpoints(self):
        for query in ['::', 'ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff']:
            self.assertEqual(len(lookup_address('::/0', query).matches), 1)

    def test_lookup_rejects_invalid_addresses(self):
        for query in ['1.2.3.4', '::/64', 'bad', 'fe80::1%eth0', '']:
            with self.subTest(query=query), self.assertRaises(InputError):
                lookup_address('::/0', query)

    def test_invalid_list_never_silently_returns_partial_result(self):
        with self.assertRaises(InputError): lookup_address('::/0\nbad', '::1')
        with self.assertRaises(InputError): compare_coverage('::/0', 'bad')
        with self.assertRaises(InputError): compare_coverage('bad', '::/0')

    def test_empty_lists(self):
        result = compare_coverage('', '# empty')
        self.assertEqual((result.added, result.removed, result.common), ((), (), ()))
        self.assertFalse(lookup_address('', '::1').matches)

    def test_equivalent_split_duplicates_and_host_bits(self):
        result = compare_coverage('::1/126\n::/127', '::/127\n::2/127\n::2/128')
        self.assertFalse(result.added or result.removed)
        self.assertEqual(size(result.common), 4)

    def test_added_removed_direction(self):
        result = compare_coverage('::/127', '::1/128\n::2/128')
        self.assertEqual(result.added, ((2, 2),))
        self.assertEqual(result.removed, ((0, 0),))
        self.assertEqual(result.common, ((1, 1),))

    def test_full_space_exact_counts(self):
        result = compare_coverage('::/0', '::/128')
        self.assertEqual(size(result.removed), 2**128 - 1)
        self.assertEqual(size(result.common), 1)
        self.assertEqual(size(compare_coverage('', '::/0').added), 2**128)

    def test_randomized_against_independent_sets(self):
        rng = random.Random(812)
        for _ in range(300):
            sets = [{i for i in range(128) if rng.randrange(3) == 0} for _ in range(2)]
            inputs = ['\n'.join(str(IPv6Address(i))+'/128' for i in values) for values in sets]
            result = compare_coverage(*inputs)
            for actual, expected in [(result.added, sets[1]-sets[0]),
                                     (result.removed, sets[0]-sets[1]),
                                     (result.common, sets[0]&sets[1])]:
                self.assertEqual({i for start, end in actual for i in range(start, end+1)}, expected)

    def test_maximum_records(self):
        text = '\n'.join(f'{IPv6Address(i)}/128' for i in range(5000))
        self.assertEqual(size(compare_coverage('', text).added), 5000)
        self.assertEqual(len(lookup_address('::/0\n'*5000, '::').matches), 5000)
        with self.assertRaises(InputError): compare_coverage('', text+'\n::/128')


class InspectionUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.app = create_application([], QSettings(str(Path(cls.tmp.name)/'inspection.ini'), QSettings.Format.IniFormat))
        cls.app.setQuitOnLastWindowClosed(False)

    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()

    def setUp(self):
        self.w = MainWindow()
        self.page = self.w.subnet_list_page
        self.page.editor.setPlainText('# baseline\n::/127')
        self.d = ListInspectionDialog(self.page)
        self.p = self.d.comparison
        self.path = Path(self.tmp.name)/'comparison.txt'
        self.path.unlink(missing_ok=True)

    def tearDown(self):
        self.d.deleteLater()
        self.page.project_controller.saved = self.page.project_controller.snapshot()
        self.app.language_manager.apply('zh_CN', persist=False)
        self.w.close(); self.w.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        QApplication.processEvents()

    def test_project_review_open_compare_save_and_reject_stale_report(self):
        panel = self.d.project_review
        tabs = self.d.findChild(QTabWidget)
        self.assertEqual(tabs.tabText(tabs.indexOf(panel)), '规划项目变更复核')
        tabs.setCurrentWidget(panel)
        self.assertFalse(panel.run_button.isEnabled())
        before = self.page.project_controller.snapshot()
        first = Path(self.tmp.name)/'review-before.json'
        second = Path(self.tmp.name)/'review-after.json'
        error = Path(self.tmp.name)/'review-invalid.json'
        save_project(first, PlanningProject('::/127', '::/0', '127', '1'))
        save_project(second, PlanningProject('::/128\n::1/128', '::/0', '128', '2'))
        error.write_text('{', encoding='utf-8')
        for side, path in [('baseline', first), ('candidate', second)]:
            with patch('ui.project_review_panel.QFileDialog.getOpenFileName', return_value=(str(path), '')):
                self.assertTrue(panel.open_project(side, tx('选择基准项目')))
        self.assertTrue(panel.run())
        self.app.language_manager.apply('en_US', persist=False)
        self.assertIn('Identical coverage: Yes', panel.report.toPlainText())
        self.assertIn('Added: 2. Removed: 1. Unchanged: 0.', panel.report.toPlainText())
        self.assertTrue(panel.swap_button.isEnabled())
        self.assertEqual(panel.swap_button.toolTip(), 'Swap baseline and comparison projects')
        panel.swap_button.click()
        self.assertEqual(panel.labels['baseline'].text(), second.name)
        self.assertEqual(panel.labels['candidate'].text(), first.name)
        self.assertIn('Added: 1. Removed: 2. Unchanged: 0.', panel.report.toPlainText())
        self.assertIn('Target prefix: /128 → /127', panel.report.toPlainText())
        def swap_during_save(*_args, **_kwargs):
            panel.swap_button.click()
            return str(self.path), ''

        with patch('ui.list_output_controller.QFileDialog.getSaveFileName', side_effect=swap_during_save):
            panel.save()
        self.assertFalse(self.path.exists())
        self.assertIn('Added: 2. Removed: 1. Unchanged: 0.', panel.report.toPlainText())
        with patch.object(self.page.clipboard, 'copy_text', return_value=True) as copied:
            panel.copy()
        self.assertEqual(copied.call_args.args[0], panel.result)
        with patch('ui.list_output_controller.QFileDialog.getSaveFileName', return_value=(str(self.path), '')):
            panel.save()
        self.assertIn(second.name, self.path.read_text(encoding='utf-8'))
        self.path.unlink()

        def change_project(*_args, **_kwargs):
            with patch('ui.project_review_panel.QFileDialog.getOpenFileName', return_value=(str(error), '')):
                self.assertFalse(panel.open_project('candidate', tx('选择对比项目')))
            return str(self.path), ''
        with patch('ui.list_output_controller.QFileDialog.getSaveFileName', side_effect=change_project):
            panel.save()
        self.assertFalse(self.path.exists())
        self.assertFalse(panel.run_button.isEnabled())
        self.assertFalse(panel.copy_button.isEnabled())
        self.assertFalse(panel.swap_button.isEnabled())
        self.assertEqual(self.page.project_controller.snapshot(), before)

    def test_lookup_and_comparison_do_not_modify_project(self):
        before = self.page.project_controller.snapshot()
        self.d.lookup.input.setText('::1'); self.assertTrue(self.d.lookup.run())
        self.p.input.setPlainText('::2/128'); self.assertTrue(self.p.run())
        self.assertEqual(before, self.page.project_controller.snapshot())

    def test_edits_invalidate_results_and_output(self):
        self.p.run(); self.assertTrue(self.p.save_button.isEnabled())
        self.p.input.setPlainText('::2/128')
        self.assertIsNone(self.p.result)
        self.assertFalse(self.p.save_button.isEnabled())
        self.assertEqual(self.p.report.toPlainText(), '')
        self.app.language_manager.apply('en_US', persist=False)
        self.assertEqual(self.p.report.toPlainText(), '')

    def test_invalid_query_disables_copy_and_save(self):
        self.d.lookup.input.setText('bad')
        self.assertFalse(self.d.lookup.run())
        self.assertFalse(self.d.lookup.copy_button.isEnabled())

    def test_bilingual_result_and_input_preservation(self):
        self.p.input.setPlainText('# keep comment\n::2/128'); self.p.run()
        self.app.language_manager.apply('en_US', persist=False)
        self.assertIn('Added addresses: 1', self.p.report.toPlainText())
        self.assertIn('List Lookup', self.d.windowTitle())
        self.assertEqual(self.p.value(), '# keep comment\n::2/128')
        self.app.language_manager.apply('zh_CN', persist=False)
        self.assertIn('新增地址数：1', self.p.report.toPlainText())

    def test_import_project_only_uses_list_without_restoring_parameters(self):
        path = Path(self.tmp.name)/'candidate.json'
        save_project(path, PlanningProject('::2/128', 'draft', '64', '9'))
        before = self.page.project_controller.snapshot()
        with patch('ui.list_inspection_dialog.QFileDialog.getOpenFileName', return_value=(str(path), '')):
            self.assertTrue(self.p.import_file())
        self.assertEqual(self.p.value(), '::2/128')
        self.assertEqual(before, self.page.project_controller.snapshot())

    def test_damaged_import_clears_old_result_preserves_input(self):
        path = Path(self.tmp.name)/'broken.json'; path.write_text('{')
        self.p.input.setPlainText('::1/128'); self.p.run()
        with patch('ui.list_inspection_dialog.QFileDialog.getOpenFileName', return_value=(str(path), '')):
            self.assertFalse(self.p.import_file())
        self.assertEqual(self.p.value(), '::1/128')
        self.assertIsNone(self.p.result)
        self.assertFalse(self.p.save_button.isEnabled())

    def test_save_report_and_cancel_overwrite(self):
        self.p.run()
        with patch('ui.list_output_controller.QFileDialog.getSaveFileName', return_value=(str(self.path), '')):
            self.p.save()
        self.assertIn('移除地址数：2', self.path.read_text())
        self.path.write_text('external')
        with patch('ui.list_output_controller.QFileDialog.getSaveFileName', return_value=(str(self.path), '')), patch('ui.list_output_controller.QMessageBox.question', return_value=QMessageBox.StandardButton.No):
            self.p.save()
        self.assertEqual(self.path.read_text(), 'external')

    def test_save_dialog_edits_abort_stale_report(self):
        self.p.run()
        def changed(*args, **kwargs):
            self.p.input.setPlainText('::/0')
            return str(self.path), ''
        with patch('ui.list_output_controller.QFileDialog.getSaveFileName', side_effect=changed): self.p.save()
        self.assertFalse(self.path.exists())

    def test_save_conflict_preserves_external_output(self):
        self.path.write_text('original'); self.p.run()
        before = self.path.stat()
        def changed(*args, **kwargs):
            import os
            self.path.write_text('external')
            # Filesystem timestamp granularity must not make this race timing-dependent.
            os.utime(self.path, ns=(before.st_atime_ns, before.st_mtime_ns + 2_000_000_000))
            return QMessageBox.StandardButton.Yes
        with patch('ui.list_output_controller.QFileDialog.getSaveFileName', return_value=(str(self.path), '')), patch('ui.list_output_controller.QMessageBox.question', side_effect=changed): self.p.save()
        self.assertEqual(self.path.read_text(), 'external')

    def test_copy_uses_existing_clipboard_service(self):
        self.p.run()
        with patch.object(self.page.clipboard, 'copy_text', return_value=True) as copied:
            self.p.copy()
        self.assertIn('IPv6 清单覆盖差异报告', str(copied.call_args.args[0]))
