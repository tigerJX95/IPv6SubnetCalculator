# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Exercise export decisions with real dialogs, without starting massive writes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from PyQt6.QtCore import QSettings, Qt, QCoreApplication, QEvent
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QLabel
from app import create_application
from core.export_estimate import estimate_export_range, format_size_range, exceeds_file_limit, MAX_FILE_BYTES
from core.ipv6_core import calculate
from core.subnet_export import export_all
from services.export_service import ExportService
from ui.dialogs import ExportRangeDialog, LargeExportDialog
from ui.export_controller import ExportController, QFileDialog, QMessageBox, QDialog


class ExportGuardTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.root = Path(cls.folder.name)
        cls.app = create_application([], QSettings(str(cls.root/'prefs.ini'), QSettings.Format.IniFormat))
        cls.app.setQuitOnLastWindowClosed(False)
        cls.result = calculate('2001:db8::/32', '64', preview_limit=0)

    def setUp(self):
        self.app.language_manager.apply('zh_CN', persist=False)
        self.controller = ExportController(None, ExportService())

    def tearDown(self):
        self.app.language_manager.apply('zh_CN', persist=False)
        self.controller.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def selector(self, result):
        dialog = ExportRangeDialog(result.subnet_count, result=result)
        self.addCleanup(dialog.deleteLater)
        return dialog

    def test_default_and_live_estimates(self):
        for total, all_rows in ((100000, True), (100001, False)):
            selector = ExportRangeDialog(total)
            selector.confirm()
            self.assertEqual(selector.span, (1, total if all_rows else 1000))
            selector.deleteLater()
        d = self.selector(self.result)
        self.assertTrue(d.range_radio.isChecked())
        self.assertTrue(d.end_input.isEnabled())
        self.assertEqual(d.selected_span(), (1, 1000))
        self.assertIn('1,000', d.estimate_label.text())
        self.assertIn('Excel', d.estimate_label.text())
        d.end_input.setText('1048575')
        self.assertNotIn('上限', d.estimate_label.text())
        d.end_input.setText('1048576')
        self.assertIn('上限', d.estimate_label.text())
        d.end_input.setText('10000000')
        self.assertTrue(d.input_feedback.isHidden())
        d.end_input.setText('10000001')
        self.assertIn('处理器', d.input_feedback.text())
        d.end_input.setText('100000000')
        self.assertNotIn('确认文字', d.input_feedback.text())
        d.end_input.setText('100000001')
        self.assertIn('确认文字', d.input_feedback.text())
        d.end_input.clear()
        self.assertFalse(d.estimate_label.text())
        d.all_radio.setChecked(True)
        self.assertIn('4,294,967,296', d.estimate_label.text())
        self.assertIn('GiB', d.estimate_label.text())
        d.range_radio.setChecked(True)
        d.start_input.setText('4294967295')
        d.end_input.setText('4294967296')
        self.assertIn('已选 2 条', d.estimate_label.text())
        self.assertTrue(d.input_feedback.isHidden())

    def test_impossible_file_is_blocked_but_final_two_indices_work(self):
        full = calculate('::/0', '128', preview_limit=0)
        d = self.selector(full)
        d.all_radio.setChecked(True)
        d.confirm()
        self.assertIsNone(d.span)
        self.assertIn('单个文件', d.input_feedback.text())
        self.assertFalse(d.confirm_button.isEnabled())
        d.range_radio.setChecked(True)
        d.start_input.setText(str(2**128 - 1))
        d.end_input.setText(str(2**128))
        d.confirm()
        self.assertEqual(d.span, (2**128 - 1, 2**128))
        self.assertFalse(exceeds_file_limit(MAX_FILE_BYTES//7, 128))
        self.assertTrue(exceeds_file_limit(MAX_FILE_BYTES//7 + 1, 128))
        with patch('ui.export_controller.ExportRangeDialog') as select, patch.object(
                QMessageBox, 'warning') as warning, patch.object(QFileDialog, 'getSaveFileName') as save:
            select.return_value.exec.return_value = QDialog.DialogCode.Accepted
            select.return_value.span = (1, 2**128)
            self.controller.request_export(full)
            warning.assert_called_once()
            save.assert_not_called()

    def test_type_confirmation_and_live_language_switch(self):
        d = self.selector(self.result)
        d.all_radio.setChecked(True)
        gate = LargeExportDialog(1, 2**32, format_size_range(2**34, 2**35))
        self.addCleanup(gate.deleteLater)
        gate.show()
        for lang, word in [('en_US', 'Estimated'), ('zh_TW', '預估'), ('zh_CN', '预计')]:
            self.app.language_manager.apply(lang, persist=False)
            self.assertIn(word, d.estimate_label.text())
            self.assertIn('EXPORT', gate.entry.accessibleName())
            if lang == 'en_US':
                for root in (gate, d):
                    for label in root.findChildren(QLabel):
                        self.assertNotRegex(label.text(), r'[\u4e00-\u9fff]')
        for text in ('', 'export', 'EXPORT!', 'EXPO', ' EXPORT'):
            gate.entry.setText(text)
            self.assertFalse(gate.confirm_button.isEnabled())
            QTest.keyClick(gate.entry, Qt.Key.Key_Return)
            gate.accept()
            self.assertNotEqual(gate.result(), QDialog.DialogCode.Accepted)
        gate.entry.setText('EXPORT')
        self.assertTrue(gate.confirm_button.isEnabled())
        QTest.keyClick(gate.entry, Qt.Key.Key_Return)
        self.assertEqual(gate.result(), QDialog.DialogCode.Accepted)

    def request(self, count, space, *, typed=False, proceed=False, filename='out.txt'):
        with patch('ui.export_controller.ExportRangeDialog') as selector, \
                patch.object(QFileDialog, 'getSaveFileName', return_value=(str(self.root/filename), '')), \
                patch('ui.export_controller.shutil.disk_usage', side_effect=space), \
                patch.object(QMessageBox, 'warning', return_value=QMessageBox.StandardButton.No) as warning, \
                patch.object(QMessageBox, 'question', return_value=QMessageBox.StandardButton.Yes if proceed
                             else QMessageBox.StandardButton.No) as question, \
                patch.object(LargeExportDialog, 'exec', return_value=QDialog.DialogCode.Accepted if typed
                             else QDialog.DialogCode.Rejected) as gate, \
                patch.object(self.controller, 'start_export') as start:
            selector.return_value.exec.return_value = QDialog.DialogCode.Accepted
            selector.return_value.span = (1, count)
            self.controller.request_export(self.result)
            return start, warning, question, gate

    def test_warning_thresholds_and_typed_cancel(self):
        disk = SimpleNamespace(total=2**42, free=2**41)
        start, _, question, _ = self.request(100000, [disk])
        start.assert_called_once()
        question.assert_not_called()
        start, _, question, _ = self.request(100001, [disk])
        start.assert_not_called()
        self.assertEqual(question.call_args.args[-1], QMessageBox.StandardButton.No)
        start, warning, _, gate = self.request(100000000, [disk], proceed=True)
        self.assertEqual(warning.call_args.args[-1], QMessageBox.StandardButton.No)
        start.assert_not_called()
        gate.assert_not_called()
        for typed in (False, True):
            start, _, _, gate = self.request(100000001, [disk, disk], typed=typed, proceed=True)
            gate.assert_called_once()
            self.assertEqual(start.called, typed)

    def test_disk_checks_before_and_after_confirmation(self):
        full = SimpleNamespace(total=2**40, free=10)
        enough = SimpleNamespace(total=2**40, free=2**39)
        for space in ([full], [enough, full], [OSError()], [enough, OSError()]):
            start, warning, _, _ = self.request(1000000, space, proceed=True, filename='out.xlsx')
            start.assert_not_called()
            warning.assert_called_once()
        start, warning, question, _ = self.request(50, [full], proceed=True)
        start.assert_not_called()
        warning.assert_called_once()
        question.assert_not_called()
        margin = SimpleNamespace(total=2**40, free=2**28)
        start, _, question, _ = self.request(1000000, [margin])
        self.assertIn('磁盘空间提醒', str(question.call_args.args[1]))
        start.assert_not_called()

    def test_disk_warning_if_margin_lost_while_confirming(self):
        enough = SimpleNamespace(total=2**40, free=2**39)
        margin = SimpleNamespace(total=2**40, free=2**28)
        start, _, question, _ = self.request(1000000, [enough, margin], proceed=True)
        self.assertEqual(question.call_count, 2)
        self.assertIn('磁盘空间提醒', str(question.call_args.args[1]))
        start.assert_called_once()
        start, _, question, _ = self.request(1000000, [margin, margin], proceed=True)
        self.assertEqual(question.call_count, 2)
        start.assert_called_once()

    def test_declining_new_disk_warning_aborts_before_write(self):
        enough = SimpleNamespace(total=2**40, free=2**39)
        margin = SimpleNamespace(total=2**40, free=2**28)
        with patch.object(self.controller, '_confirm', side_effect=[True, False]):
            start, _, _, _ = self.request(1000000, [enough, margin])
        start.assert_not_called()

    def test_valid_correction_clears_stale_range_error(self):
        d = self.selector(self.result)
        d.start_input.setText('bad')
        with patch('ui.dialogs.QMessageBox.warning'):
            d.confirm()
        self.assertTrue(d.start_input.property('invalid'))
        self.assertFalse(d.end_input.property('invalid'))
        d.start_input.setText('1')
        self.assertFalse(d.input_feedback.isVisible())
        self.assertFalse(d.end_input.property('invalid'))
        self.assertTrue(d.confirm_button.isEnabled())

    def test_size_estimates_include_generated_workbooks(self):
        for net, prefix in [('2001:db8::/32', 64), ('::/0', 128)]:
            result = calculate(net, str(prefix))
            for n in (1, 1000, 10000):
                end = result.subnet_count
                path = self.root/'sample.xlsx'
                export_all(path, result.network, prefix, 'xlsx', start=end-n+1, end=end)
                low, high = estimate_export_range(result.network, prefix, 'xlsx', n, end-n)
                self.assertLessEqual(low, path.stat().st_size)
                self.assertGreaterEqual(high, path.stat().st_size)
