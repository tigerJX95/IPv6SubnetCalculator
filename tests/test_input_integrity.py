# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2027 IPv6SubnetCalculator contributors
"""Regression coverage for lossless editing, equivalent IP literals and bounded imports."""
from ipaddress import IPv6Network
import json
from pathlib import Path
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from core.address_conversion import convert_address
from core.address_utilities import offset_address, reverse_dns
from core.calculation_plan import CalculationPlan
from core.ipv6_core import InputError, calculate
from core.nat64 import convert_nat64, PREFIX_LENGTHS
from core.nat64_batch import convert_nat64_batch
from core.planning_project import PlanningProject
from core.pref64_discovery import discover_pref64
from core.prefix_demand import prefix_for_demand
from core.reverse_zones import reverse_zones
from core.site_prefixes import compare_site_prefixes
from core.subnet_list import analyze_subnet_list
from core.subnet_tools import resolve_locator_range
from core.ula import locate_ula_subnet
from services.language_service import display
from services.plan_storage import load_plan, save_plan
from services.project_storage import load_project, save_project
from services.tool_workspace_storage import load_workspace
from tests import test_address_range as fixtures
from ui.file_dialog_model import _link_label


class InputIntegrityTests(unittest.TestCase):
    def test_limits_apply_before_trimming_in_each_parser(self):
        def extra(value, limit=100):
            return value.rjust(limit+1)

        cases = [(calculate, (extra('::/64', 200), '64')),
                 (calculate, ('::/0', extra('64'))),
                 (convert_address, (extra('::1', 200),)),
                 (reverse_dns, (extra('::1', 200),)),
                 (offset_address, ('::1', extra('1', 200))),
                 (offset_address, ('::1', '1', extra('::/64', 200))),
                 (convert_nat64, (extra('192.0.2.1'),)),
                 (convert_nat64_batch, ('192.0.2.1', extra('64:ff9b::/96'))),
                 (prefix_for_demand, (extra('5'),)),
                 (reverse_zones, (extra('::/64'),)),
                 (compare_site_prefixes, (extra('::/32'),)),
                 (locate_ula_subnet, ('fd00::/48', extra('ff'))),
                 (resolve_locator_range, ('按子网序号', extra('1', 250), IPv6Network('::/0'), 64))]
        for function, args in cases:
            with self.subTest(function=function.__name__), self.assertRaises(InputError):
                function(*args)
        self.assertEqual(calculate('::/64'.rjust(200), '64').subnet_count, 1)
        self.assertEqual(str(convert_nat64('192.0.2.1'.rjust(100)).ipv4), '192.0.2.1')

    def test_equivalent_literals_compare_as_addresses_and_preserve_bits(self):
        for items in [('2001:db8::1', '2001:0DB8:0:0:0:0:0:1', '2001:db8::0.0.0.1'),
                      ('::ffff:192.0.2.1', '::FFFF:C000:0201', '0:0:0:0:0:ffff:192.0.2.1'),
                      ('::ffff:0.0.0.0', '::ffff:0:0', '0000:0000:0000:0000:0000:ffff:0000:0000')]:
            with self.subTest(items=items):
                results = [convert_address(item) for item in items]
                self.assertEqual({r.compressed for r in results}, {items[0]})
                self.assertEqual(len({r.binary for r in results}), 1)
                self.assertEqual(len({reverse_dns(item).name for item in items}), 1)
                analysis = analyze_subnet_list('\n'.join(item+'/128' for item in items))
                self.assertEqual(len(analysis.unique_networks), 1)
                self.assertEqual(analysis.duplicate_pairs, 3)

    def test_nat64_layouts_in_batch_and_pref64_preserve_evidence(self):
        for length in PREFIX_LENGTHS:
            with self.subTest(length=length):
                prefix = '2001:db8::/'+str(length)
                values = ['192.0.0.171', '192.0.0.170', '192.0.0.171']
                batch = convert_nat64_batch('\n'.join(values), prefix)
                literals = batch.address_text()
                self.assertEqual(convert_nat64_batch(literals, prefix, extract=True).address_text(), '\n'.join(values))
                report = discover_pref64('# samples\n'+literals.upper()+'\n2001:db8::1')
                self.assertEqual((report.unmatched, report.ambiguous), (1, 0))
                self.assertEqual(len(report.candidates), 1)
                self.assertEqual(report.candidates[0].prefix, IPv6Network(prefix))
                self.assertEqual(report.candidates[0].lines, (2, 3, 4))
                self.assertEqual(report.candidates[0].evidence, ('192.0.0.170', '192.0.0.171'))

    def test_large_structures_rejected_before_object_materialization(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'test.json'
            for loader in (load_plan, load_workspace, load_project):
                for data in ('[[[[]]]]', json.dumps([0]*600), json.dumps([{}]*400)):
                    path.write_text(data, encoding='utf-8')
                    with self.subTest(loader=loader.__name__, prefix=data[:5]), patch(
                            'services.plan_storage.json.loads') as loads, self.assertRaises(InputError):
                        loader(path)
                    loads.assert_not_called()

    def test_maximum_selection_and_quoted_punctuation_still_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'test.json'
            note = ('[]{}:,\\"' * 250)
            plan = CalculationPlan('::/0', 128, '🌐'*80, note, 200, 1, (1, 2**128), tuple(range(1, 201)))
            save_plan(path, plan)
            self.assertEqual(load_plan(path), plan)
            project = PlanningProject('# '+note*100, '::/0', '64', '12')
            save_project(path, project)
            self.assertEqual(load_project(path), project)

    def test_duplicate_key_message_is_short_and_contains_no_raw_controls(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'test.json'
            key = json.dumps('\n\u202e\ud800' + 'x'*5000)
            path.write_text('{'+key+':1,'+key+':2}', encoding='utf-8')
            with self.assertRaises(InputError) as error:
                load_plan(path)
            message = str(error.exception)
            self.assertLess(len(message), 160)
            self.assertNotIn('\n', message)
            self.assertNotIn('\u202e', message)
            message.encode('utf-8')

    def test_link_type_uses_entry_metadata_and_handles_missing_files(self):
        for mode, tag, expected in ((stat.S_IFLNK, 0, True), (stat.S_IFDIR, 0xA0000003, True),
                                    (stat.S_IFREG, 0, False), (stat.S_IFDIR, 0, False)):
            entry = SimpleNamespace(st_mode=mode, st_reparse_tag=tag)
            with patch('ui.file_dialog_model.os.lstat', return_value=entry):
                self.assertEqual(_link_label('sample'), expected)
        with patch('ui.file_dialog_model.os.lstat', side_effect=PermissionError):
            self.assertFalse(_link_label('unavailable'))


class PasteIntegrityTests(unittest.TestCase):
    setUpClass = classmethod(fixtures.AddressRangeUiTests.setUpClass.__func__)
    tearDownClass = classmethod(fixtures.AddressRangeUiTests.tearDownClass.__func__)
    setUp = fixtures.AddressRangeUiTests.setUp
    tearDown = fixtures.AddressRangeUiTests.tearDown

    def paste(self, field, value):
        self.app.clipboard().setText(value)
        field.selectAll()
        field.paste()
        self.assertEqual(field.text(), value)

    def test_paste_keeps_suffix_rejects_truncated_result_and_recovers(self):
        page = self.w.calculation_page
        self.paste(page.network_input, '2001:db8::/64'.rjust(200)+'0')
        self.w.calculate()
        self.assertIsNone(self.w.result)
        self.assertTrue(page.network_input.property('invalid'))
        self.paste(page.network_input, '2001:db8::/48')
        self.w.calculate()
        self.assertIsNotNone(self.w.result)
        panel = self.w.address_tools_page.nat64_panel
        self.assertTrue(panel.run())
        self.paste(panel.inputs['address'], '192.0.2.1'.rjust(100)+'0')
        self.assertFalse(panel.run())
        self.assertIsNone(panel.result)
        self.assertFalse(panel.copy_result_action.isEnabled())
        self.paste(panel.inputs['address'], '192.0.2.10')
        self.assertTrue(panel.run())
        self.assertEqual(str(panel.result.ipv4), '192.0.2.10')

    def test_plan_name_is_not_truncated_at_utf16_boundary(self):
        controller = self.w.plan_controller
        name = self.w.calculation_page.plan_name_input
        try:
            plan = CalculationPlan('2001:db8::/48', 64, '网'*79+'🌐')
            controller.apply(plan)
            self.assertEqual(controller.snapshot().name, plan.name)
            self.paste(name, '网'*81)
            with self.assertRaises(InputError):
                controller.snapshot()
        finally:
            name.clear()

    def test_limit_errors_in_three_languages(self):
        with self.assertRaises(InputError) as error:
            convert_nat64('1'*101)
        for locale, fragment in [('zh_CN', '含空格'), ('zh_TW', '字元'), ('en_US', 'including spaces')]:
            self.app.language_manager.apply(locale, persist=False)
            self.assertIn(fragment, display(error.exception.args[0]))
