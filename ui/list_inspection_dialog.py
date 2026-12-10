# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Read-only list snapshot inspection; shares existing conflict-safe text output."""
from pathlib import Path
from PyQt6.QtCore import Qt, QSignalBlocker, QTimer
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QSpinBox, QMenu, QLayout
from core.localized_text import text as tx
from core.ipv6_core import InputError
from core.list_inspection import lookup_address, compare_coverage
from services.language_service import display
from services.project_storage import load_project
from services.subnet_list_service import load_subnet_list
from services.error_messages import describe_error
from ui.standard_dialogs import QFileDialog, QMessageBox
from core.subnet_list import validate_list_text
from ui.localized_widgets import QDialog, QLabel, QLineEdit, QPlainTextEdit, QTextBrowser, QTabWidget, QComboBox, QToolButton, LanguageAction
from ui.widgets import IconButton
from ui.fonts import data_font
from ui.input_feedback import bind_input, mark_invalid, clear_invalid
from ui.project_review_panel import ProjectReviewPanel


class InspectionPanel(QWidget):
    def __init__(self, page, source, comparison=False):
        super().__init__()
        self.page, self.source, self.comparison = page, source, comparison
        self.result = None
        layout = QVBoxLayout(self)
        hint = self.hint = QLabel(tx('粘贴对比清单，或导入 TXT／规划项目 JSON。留空表示空清单。') if comparison
                      else tx('输入一个 IPv6 地址，查询基准清单中所有包含它的网段。'))
        hint.setWordWrap(True)
        layout.addWidget(hint)
        self.input = QPlainTextEdit() if comparison else QLineEdit()
        self.input.setFont(data_font())
        self.input.setAccessibleName(tx('对比清单') if comparison else tx('查询 IPv6 地址'))
        self.input.setPlaceholderText(tx('每行一个 IPv6 CIDR，允许空行和 # 注释') if comparison else '2001:db8::1')
        if comparison:
            self.input.setFixedHeight(100)
        layout.addWidget(self.input)
        row = QHBoxLayout()
        self.import_button = IconButton('open_plan', tx('导入对比 TXT 或规划项目 JSON'))
        self.import_button.setVisible(comparison)
        self.run_button = IconButton('check_list', tx('比较覆盖差异') if comparison else tx('查询地址归属'))
        self.copy_button = IconButton('copy', tx('复制查询或比较报告'))
        self.save_button = IconButton('save_plan', tx('保存查询或比较报告为 TXT'))
        for button in (self.import_button, self.run_button, self.copy_button, self.save_button):
            row.addWidget(button)
        row.addStretch()
        layout.addLayout(row)
        output_row = QHBoxLayout()
        self.category = QComboBox()
        self.category.setAccessibleName(tx('输出 CIDR 类别'))
        if comparison:
            for label, key in [(tx('新增覆盖 CIDR'), 'added'), (tx('移除覆盖 CIDR'), 'removed'),
                               (tx('共同覆盖 CIDR'), 'common')]:
                self.category.addItem(label, key)
        else:
            self.category.addItem(tx('匹配网段 CIDR（去重，保留包含项）'), 'matches')
        output_row.addWidget(self.category, 1)
        self.copy_cidrs_button = IconButton('copy', tx('复制完整 CIDR 清单'))
        self.save_cidrs_button = IconButton('save_plan', tx('保存完整 CIDR 清单为 TXT'))
        output_row.addWidget(self.copy_cidrs_button)
        output_row.addWidget(self.save_cidrs_button)
        layout.addLayout(output_row)
        self.cidr_status = QLabel('')
        self.cidr_status.setWordWrap(True)
        layout.addWidget(self.cidr_status)
        self.report = QTextBrowser()
        self.report.setFont(data_font())
        self.report.setOpenLinks(False)
        self.report.setAccessibleName(tx('查询或比较报告'))
        layout.addWidget(self.report, 1)
        self.input.textChanged.connect(self.invalidate)
        if not comparison:
            self.input.returnPressed.connect(self.run)
        self.import_button.clicked.connect(self.import_file)
        self.run_button.clicked.connect(self.run)
        self.copy_button.clicked.connect(self.copy)
        self.save_button.clicked.connect(self.save)
        self.category.currentIndexChanged.connect(self.refresh_cidrs)
        self.copy_cidrs_button.clicked.connect(self.copy_cidrs)
        self.save_cidrs_button.clicked.connect(self.save_cidrs)
        self.invalidate()

    def invalidate(self):
        self.result = None
        self.report.setPlainText('')
        self.copy_button.setEnabled(False)
        self.save_button.setEnabled(False)
        self.refresh_cidrs()

    def refresh_cidrs(self):
        self.cidr_output = None
        if self.result is not None:
            self.cidr_output = self.result_cidrs()
        output = self.cidr_output
        available = output is not None and output.complete and bool(output.count)
        self.copy_cidrs_button.setEnabled(available)
        self.save_cidrs_button.setEnabled(available)
        if output is None:
            self.cidr_status.setText('')
        elif not output.complete:
            self.cidr_status.setText(tx('共 {0:,} 条 CIDR，超过 5,000 条；请保存完整范围报告。', output.count))
        elif not output.count:
            self.cidr_status.setText(tx('所选结果为空，没有可输出的 CIDR。'))
        else:
            self.cidr_status.setText(tx('完整 CIDR：{0:,} 条，可复制或保存后重新导入清单。', output.count))

    def result_cidrs(self):
        return (self.result.cidr_output(self.category.currentData()) if self.comparison
                else self.result.cidr_output())

    def value(self):
        return self.input.toPlainText() if self.comparison else self.input.text()

    def run(self):
        self.invalidate()
        try:
            self.result = compare_coverage(self.source, self.value()) if self.comparison else lookup_address(self.source, self.value())
        except InputError as exc:
            self.report.setPlainText(tx('查询或比较失败：{0}', exc))
            return False
        self.report.setPlainText(self.result.as_text())
        self.copy_button.setEnabled(True)
        self.save_button.setEnabled(True)
        self.refresh_cidrs()
        return True

    def copy_cidrs(self):
        output = self.cidr_output
        if output is not None and output.complete and output.count:
            self.page.clipboard.copy_text(output.as_text(), tx('CIDR 清单已复制。'), self)

    def save_cidrs(self):
        result, output = self.result, self.cidr_output
        if output is None or not output.complete or not output.count:
            return
        category = self.category.currentData()
        self.page.output_controller._save('IPv6_'+category+'_CIDRs.txt', output.as_text()+'\n',
            lambda: self.result is result and self.cidr_output is output
            and self.category.currentData() == category)

    def import_file(self):
        before = self.value()
        path, _ = QFileDialog.getOpenFileName(self, tx('导入对比清单'), '',
                                             tx('清单或规划项目 (*.txt *.cidr *.json)'))
        if not path:
            return False
        try:
            text = load_project(path).text if Path(path).suffix.lower() == '.json' else load_subnet_list(path)
        except (OSError, InputError) as exc:
            self.invalidate()
            self.report.setPlainText(tx('导入对比清单失败：{0}', describe_error(exc)))
            return False
        if self.value() != before:
            return False
        self.input.setPlainText(text)
        return True

    def copy(self):
        if self.result is not None:
            self.page.clipboard.copy_text(self.result.as_text(), tx('报告已复制。'), self)

    def save(self):
        result = self.result
        if result is None:
            return
        self.page.output_controller._save('IPv6_CoverageComparison.txt' if self.comparison else 'IPv6_AddressMembership.txt',
            result.as_text(), lambda: self.result is result)


class AvailabilityPanel(InspectionPanel):
    def __init__(self, page, source):
        super().__init__(page, source)
        self.hint.setText(tx('输入准备分配的 IPv6 CIDR，检查与清单的冲突及候选内空闲部分。'))
        self.input.setAccessibleName(tx('候选 IPv6 网段'))
        self.input.setMaxLength(200)
        self.input.setPlaceholderText('2001:db8::/64')
        self.run_button.setToolTip(tx('检查候选网段可用性'))
        self.run_button.setAccessibleName(tx('检查候选网段可用性'))
        self.report.setAccessibleName(tx('候选网段可用性报告'))
        self.category.clear()
        for label, key in [(tx('候选内空闲 CIDR'), 'available'), (tx('候选内占用 CIDR'), 'occupied')]:
            self.category.addItem(label, key)

    def result_cidrs(self):
        return self.result.cidr_output(self.category.currentData())

    def run(self):
        from core.network_availability import check_network_availability
        self.invalidate()
        try:
            self.result = check_network_availability(self.source, self.value())
        except InputError as exc:
            self.report.setPlainText(tx('查询或比较失败：{0}', exc))
            return False
        self.report.setPlainText(self.result.as_text())
        self.copy_button.setEnabled(True)
        self.save_button.setEnabled(True)
        self.refresh_cidrs()
        return True

    def save(self):
        result = self.result
        if result is not None:
            self.page.output_controller._save('IPv6_NetworkAvailability.txt', result.as_text(),
                                             lambda: self.result is result)


class BatchAvailabilityPanel(InspectionPanel):
    def __init__(self, page, source):
        super().__init__(page, source, comparison=True)
        self.hint.setText(tx('每行一个候选 IPv6 CIDR，最多 5,000 条。各候选独立对照基准清单，候选之间不会互相预留。'))
        self.input.setAccessibleName(tx('批量候选 IPv6 网段'))
        self.import_button.setToolTip(tx('导入候选 TXT／CIDR 或规划项目 JSON（仅取清单文本）'))
        self.run_button.setToolTip(tx('检查批量候选网段'))
        self.run_button.setAccessibleName(tx('检查批量候选网段'))
        self.report.setAccessibleName(tx('批量网段可用性报告'))
        self.category.clear()
        self.category.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.category.setMinimumContentsLength(12)
        self.category.addItem(tx('全部空闲的候选 CIDR（去重，可能互相重叠）'), 'free_candidates')
        for label, key in [
            (tx('部分占用的候选 CIDR'), 'partial_candidates'),
            (tx('全部占用的候选 CIDR'), 'occupied_candidates'),
            (tx('存在占用冲突的候选 CIDR'), 'conflicting_candidates'),
            (tx('全部候选 CIDR'), 'all_candidates')]:
            self.category.addItem(label, key)
        self.category.setToolTip(tx('下方输出完整候选网段，不是其中的空闲或占用片段；上方报告始终包含全部候选。'))
        self.detail_dialog = None
        row = QHBoxLayout()
        row.addWidget(QLabel(tx('候选序号（按输入顺序）')))
        self.detail_index = QSpinBox()
        self.detail_index.setRange(1, 1)
        self.detail_index.setEnabled(False)
        self.detail_index.setAccessibleName(tx('查看详情的候选序号'))
        self.detail_index.setToolTip(tx('按有效候选的输入顺序选择，原始行号和重复项均保留。'))
        row.addWidget(self.detail_index)
        self.detail_button = IconButton('locate_small', tx('查看候选详情：冲突原始行、空闲与占用范围及 CIDR'))
        self.detail_button.setEnabled(False)
        row.addWidget(self.detail_button)
        row.addStretch()
        self.layout().insertLayout(self.layout().count()-1, row)
        self.detail_button.clicked.connect(self.open_detail)
        self.detail_index.valueChanged.connect(self.close_detail)

    def import_file(self):
        before, result = self.value(), self.result
        path, _ = QFileDialog.getOpenFileName(self, tx('导入批量候选清单'), '',
                                             tx('清单或规划项目 (*.txt *.cidr *.json)'))
        if not path:
            return False
        try:
            text = load_project(path).text if Path(path).suffix.lower() == '.json' else load_subnet_list(path)
            validate_list_text(text)
        except (OSError, InputError) as exc:
            self.page.feedback.emit(tx('导入候选清单失败：{0}', describe_error(exc)), 'error')
            return False
        def current():
            return self.value() == before and self.result is result and not self.page.service.busy
        if not current():
            return False
        if text == before:
            return True
        if before.strip() and QMessageBox.question(self, tx('替换候选清单'),
                tx('导入将替换当前候选输入并清除检查结果，是否继续？'),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            return False
        if not current():
            return False
        self.input.setPlainText(text)
        return True

    def close_detail(self, *_args):
        dialog = getattr(self, 'detail_dialog', None)
        if dialog is not None:
            dialog.panel.invalidate()
            dialog.close()
            dialog.deleteLater()
            self.detail_dialog = None

    def invalidate(self):
        self.close_detail()
        super().invalidate()
        if hasattr(self, 'detail_index'):
            self.detail_index.setRange(1, 1)
            self.detail_index.setEnabled(False)
            self.detail_button.setEnabled(False)

    def open_detail(self):
        result = self.result
        if result is None:
            return None
        index = self.detail_index.value()-1
        if not 0 <= index < len(result.entries):
            return None
        self.close_detail()
        self.detail_dialog = BatchCandidateDialog(self.page, self.source, result.entries[index].record,
                                                 index+1, self)
        self.detail_dialog.show()
        return self.detail_dialog

    def run(self):
        from core.batch_availability import check_batch_availability
        self.invalidate()
        try:
            self.result = check_batch_availability(self.source, self.value())
        except InputError as exc:
            self.report.setPlainText(tx('批量检查失败：{0}', exc))
            return False
        self.report.setPlainText(self.result.as_text())
        self.copy_button.setEnabled(True)
        self.save_button.setEnabled(True)
        self.refresh_cidrs()
        self.detail_index.setRange(1, len(self.result.entries))
        self.detail_index.setEnabled(True)
        self.detail_button.setEnabled(True)
        return True

    def save(self):
        result = self.result
        if result is not None:
            self.page.output_controller._save('IPv6_BatchAvailability.txt', result.as_text(),
                                             lambda: self.result is result)


class BatchCandidatePanel(AvailabilityPanel):
    """Combine baseline availability and independent candidate overlap evidence."""
    def __init__(self, page, source, batch_result):
        self.batch_result = batch_result
        self.ordinal = None
        self.overlap_result = None
        super().__init__(page, source)
        self.copy_button.setToolTip(tx('复制完整候选详情：基准可用性与候选间重叠来源'))
        self.save_button.setToolTip(tx('保存完整候选详情为 TXT：基准可用性与候选间重叠来源'))

    def invalidate(self):
        self.overlap_result = None
        super().invalidate()

    def run(self):
        if not super().run():
            return False
        self.overlap_result = self.batch_result.candidate_overlaps(self.ordinal)
        self.report.setPlainText(self.full_report())
        return True

    def full_report(self):
        if self.result is None or self.overlap_result is None:
            return None
        return self.result.as_text() + '\n\n' + self.overlap_result.as_text()

    def copy(self):
        report = self.full_report()
        if report is not None:
            self.page.clipboard.copy_text(report, tx('报告已复制。'), self)

    def save(self):
        report = self.full_report()
        if report is None:
            return
        result, overlaps = self.result, self.overlap_result
        self.page.output_controller._save('IPv6_NetworkAvailability.txt', report,
            lambda: self.result is result and self.overlap_result is overlaps)


class BatchCandidateDialog(QDialog):
    """One on-demand detail view; never precompute every candidate's conflicts."""
    def __init__(self, page, source, record, ordinal, parent):
        super().__init__(parent)
        self.setWindowTitle(tx('批量候选详情'))
        self.resize(820, 640)
        self.setMinimumSize(600, 460)
        layout = QVBoxLayout(self)
        # Native fonts/style margins can need more room than the nominal 460px.
        # Let Qt grow the minimum window with its contents instead of crushing the report.
        layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.owner = parent
        self.batch_result = parent.result
        self._closed = False
        self._range_revision = 0
        self.ordinals = self.batch_result.candidate_ordinals('all_candidates')
        self.ordinal = ordinal
        self.heading = QLabel('')
        self.heading.setWordWrap(True)
        layout.addWidget(self.heading)
        self.panel = BatchCandidatePanel(page, source, self.batch_result)
        self.panel.report.setMinimumHeight(max(120, 5*self.panel.report.fontMetrics().lineSpacing()))
        self.panel.hint.setText(tx('使用本次批量检查快照；分别展示基准占用和候选间重叠，不自动预留地址。'))
        self.panel.input.setReadOnly(True)
        self.panel.run_button.hide()
        layout.addWidget(self.panel, 1)
        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel(tx('浏览范围：')))
        self.browse_filter = QComboBox()
        self.browse_filter.setAccessibleName(tx('候选详情浏览范围'))
        self.browse_filter.setToolTip(tx('筛选详情浏览及范围报告，保留原始候选序号和重复项；不改变完整批量报告或 CIDR 输出类别。'))
        for label, key in [(tx('全部候选'), 'all_candidates'),
                           (tx('全部空闲'), 'free_candidates'),
                           (tx('部分占用'), 'partial_candidates'),
                           (tx('全部占用'), 'occupied_candidates'),
                           (tx('存在占用冲突'), 'conflicting_candidates')]:
            self.browse_filter.addItem(label, key)
        filter_row.addWidget(self.browse_filter, 1)
        self.range_report_button = QToolButton()
        self.range_report_button.setText(tx('范围报告 ▾'))
        self.range_report_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.range_report_button.setAccessibleName(tx('当前浏览范围报告'))
        self.range_report_button.setToolTip(tx('复制或保存当前浏览范围内全部匹配候选的报告，保留原始序号、行号和重复项。'))
        range_menu = QMenu(self.range_report_button)
        range_menu.setToolTipsVisible(True)
        self.copy_range_action = LanguageAction(range_menu)
        self.copy_range_action.setText(tx('复制当前范围报告'))
        self.copy_range_action.setToolTip(tx('复制当前范围内全部匹配候选的报告'))
        self.copy_range_action.triggered.connect(self.copy_range_report)
        self.save_range_action = LanguageAction(range_menu)
        self.save_range_action.setText(tx('保存当前范围报告为 TXT'))
        self.save_range_action.setToolTip(tx('保存当前范围内全部匹配候选的报告为 TXT'))
        self.save_range_action.triggered.connect(self.save_range_report)
        self.save_range_csv_action = LanguageAction(range_menu)
        self.save_range_csv_action.setText(tx('保存当前范围为 CSV'))
        self.save_range_csv_action.setToolTip(tx('导出全部匹配记录；Excel 导入时将地址数量列设为文本，以保留大整数精度。'))
        self.save_range_csv_action.triggered.connect(self.save_range_csv)
        self.save_range_xlsx_action = LanguageAction(range_menu)
        self.save_range_xlsx_action.setText(tx('保存当前范围为 Excel（XLSX）'))
        self.save_range_xlsx_action.setToolTip(tx('导出全部匹配记录；地址数量保存为文本，直接打开 Excel 也保留完整精度。'))
        self.save_range_xlsx_action.triggered.connect(self.save_range_xlsx)
        range_menu.addAction(self.save_range_xlsx_action)
        range_menu.addSeparator()
        range_menu.addAction(self.copy_range_action)
        range_menu.addAction(self.save_range_action)
        range_menu.addAction(self.save_range_csv_action)
        range_menu.addSeparator()
        self.copy_range_cidrs_action = LanguageAction(range_menu)
        self.copy_range_cidrs_action.setText(tx('复制当前范围 CIDR'))
        self.copy_range_cidrs_action.setToolTip(tx('复制匹配候选的规范化 CIDR，去重并保留首次顺序；不合并包含或相邻网段。'))
        self.copy_range_cidrs_action.triggered.connect(self.copy_range_cidrs)
        self.save_range_cidrs_action = LanguageAction(range_menu)
        self.save_range_cidrs_action.setText(tx('保存当前范围 CIDR 为 TXT'))
        self.save_range_cidrs_action.setToolTip(tx('保存匹配候选的规范化去重 CIDR，可重新导入清单检查。'))
        self.save_range_cidrs_action.triggered.connect(self.save_range_cidrs)
        range_menu.addAction(self.copy_range_cidrs_action)
        range_menu.addAction(self.save_range_cidrs_action)
        self.range_report_button.setMenu(range_menu)
        self.range_report_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        filter_row.addWidget(self.range_report_button)
        self.filter_status = QLabel('')
        filter_row.addWidget(self.filter_status)
        layout.addLayout(filter_row)
        extra_filters = QHBoxLayout()
        extra_filters.addWidget(QLabel(tx('候选间重叠：')))
        self.overlap_filter = QComboBox()
        self.overlap_filter.setAccessibleName(tx('候选间重叠筛选'))
        self.overlap_filter.setToolTip(tx('按本次全部候选中的重叠记录筛选，与基准占用状态组合使用。'))
        for label, key in [(tx('不限重叠'), 'all'), (tx('有候选重叠'), 'with_overlap'),
                           (tx('无候选重叠'), 'without_overlap')]:
            self.overlap_filter.addItem(label, key)
        extra_filters.addWidget(self.overlap_filter)
        self.search_mode = QComboBox()
        self.search_mode.setAccessibleName(tx('候选搜索方式'))
        self.search_mode.setToolTip(tx('文本包含按字符匹配；包含地址查找覆盖该地址的候选；网段重叠查找与该 CIDR 相交的候选。'))
        for label, key in [(tx('文本包含'), 'text'), (tx('包含地址'), 'address'), (tx('网段重叠'), 'network')]:
            self.search_mode.addItem(label, key)
        extra_filters.addWidget(self.search_mode)
        self.search_input = QLineEdit()
        self.search_input.setMaxLength(200)
        self.search_input.setAccessibleName(tx('候选查找条件'))
        bind_input(self.search_input)
        self.search_input.setPlaceholderText(tx('搜索原始输入或规范化 CIDR'))
        self.search_input.setToolTip(tx('不区分大小写的文本包含搜索；与两个筛选项取交集。停止输入后更新，Enter 立即应用。'))
        extra_filters.addWidget(self.search_input, 1)
        self.reset_filters_button = IconButton('clear_highlight_small', tx('重置详情筛选，恢复全部候选'))
        extra_filters.addWidget(self.reset_filters_button)
        layout.addLayout(extra_filters)
        self.search_timer = QTimer(self)
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(250)
        self.search_timer.timeout.connect(self.apply_browse_filter)
        navigation = QHBoxLayout()
        navigation.setSpacing(7)
        self.first_button = IconButton('first_small', tx('查看第一个候选详情'))
        self.previous_button = IconButton('previous_small', tx('查看上一个候选详情'))
        self.next_button = IconButton('next_small', tx('查看下一个候选详情'))
        self.last_button = IconButton('last_small', tx('查看最后一个候选详情'))
        for button in (self.first_button, self.previous_button, self.next_button, self.last_button):
            navigation.addWidget(button)
        navigation.addSpacing(9)
        navigation.addWidget(QLabel(tx('序号：')))
        self.index_input = QLineEdit(str(ordinal))
        bind_input(self.index_input)
        self.index_input.setMaxLength(42)
        self.index_input.setMinimumWidth(65)
        self.index_input.setMaximumWidth(120)
        self.index_input.setAccessibleName(tx('查看详情的候选序号'))
        self.index_input.setToolTip(tx('输入原始候选序号后按 Enter 或点击跳转；候选须在当前浏览范围内。'))
        navigation.addWidget(self.index_input, 1)
        self.jump_button = IconButton('jump_small', tx('跳转到指定候选（Enter）'))
        self.jump_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.jump_button.setText(tx('跳转'))
        self.jump_button.setFixedWidth(80)
        navigation.addWidget(self.jump_button)
        navigation.addStretch()
        self.count_label = QLabel(tx('共 {0:,} 项', len(self.batch_result.entries)))
        navigation.addWidget(self.count_label)
        layout.addLayout(navigation)
        self.first_button.clicked.connect(lambda: self.go_to(self.ordinals[0]) if self.ordinals else None)
        self.previous_button.clicked.connect(lambda: self.navigate(-1))
        self.next_button.clicked.connect(lambda: self.navigate(1))
        self.last_button.clicked.connect(lambda: self.go_to(self.ordinals[-1]) if self.ordinals else None)
        self.jump_button.clicked.connect(self.jump)
        self.index_input.returnPressed.connect(self.jump)
        self.browse_filter.currentIndexChanged.connect(self.apply_browse_filter)
        self.overlap_filter.currentIndexChanged.connect(self.apply_browse_filter)
        self.search_input.textChanged.connect(self.schedule_search)
        self.search_input.returnPressed.connect(self.apply_browse_filter)
        self.search_mode.currentIndexChanged.connect(self.apply_browse_filter)
        self.reset_filters_button.clicked.connect(self.reset_filters)
        self.show_candidate(record, ordinal)

    def selection_filters(self):
        return dict(overlap=self.overlap_filter.currentData(), query=self.search_input.text(),
                    query_mode=self.search_mode.currentData())

    def schedule_search(self, *_args):
        if self._closed or self.owner.result is not self.batch_result:
            return
        # Invalidate immediately, including edits that are undone before the timer fires.
        self._range_revision += 1
        self.panel.invalidate()
        self.search_timer.start()
        for control in (self.first_button, self.previous_button, self.next_button, self.last_button,
                        self.index_input, self.jump_button):
            control.setEnabled(False)
        self.refresh_counts()
        self.filter_status.setText(tx('等待搜索…'))

    def reset_filters(self):
        if self._closed or self.owner.result is not self.batch_result:
            return
        with QSignalBlocker(self.browse_filter), QSignalBlocker(self.overlap_filter), QSignalBlocker(self.search_input), QSignalBlocker(self.search_mode):
            self.browse_filter.setCurrentIndex(0)
            self.overlap_filter.setCurrentIndex(0)
            self.search_input.clear()
            self.search_mode.setCurrentIndex(0)
        self.apply_browse_filter()

    def apply_browse_filter(self, *_args):
        if self._closed or self.owner.result is not self.batch_result:
            return
        self.search_timer.stop()
        self._range_revision += 1
        # Changing mode also invalidates pending saves, even when the resulting set is unchanged.
        self.panel.invalidate()
        clear_invalid(self.search_input)
        mode = self.search_mode.currentData()
        placeholders = {'text': tx('搜索原始输入或规范化 CIDR'), 'address': tx('输入 IPv6 地址'),
                        'network': tx('输入 IPv6 CIDR')}
        self.search_input.setPlaceholderText(placeholders[mode])
        self.search_input.setToolTip(tx('文本包含不区分大小写；地址／网段模式按 IPv6 关系查找。空条件不限制结果，Enter 立即应用。'))
        try:
            self.ordinals = self.batch_result.candidate_ordinals(self.browse_filter.currentData(), **self.selection_filters())
        except InputError as exc:
            self.ordinals = ()
            self.clear_matches(tx('搜索条件无效：')+exc.args[0])
            mark_invalid(self.search_input, exc.args[0])
            return
        if self.ordinals:
            ordinal = self.ordinal if self.ordinal in self.ordinals else self.ordinals[0]
            with QSignalBlocker(self.owner.detail_index):
                self.owner.detail_index.setValue(ordinal)
            self.show_candidate(self.batch_result.entries[ordinal-1].record, ordinal)
        else:
            self.clear_matches(tx('当前浏览范围没有匹配的候选。'))

    def clear_matches(self, message):
        self.ordinal = None
        self.panel.input.clear()
        self.heading.setText(message)
        self.index_input.clear()
        for control in (self.first_button, self.previous_button, self.next_button, self.last_button,
                        self.index_input, self.jump_button):
            control.setEnabled(False)
        self.refresh_counts()

    def refresh_counts(self):
        self.filter_status.setText(tx('匹配 {0:,} / 总计 {1:,}', len(self.ordinals), len(self.batch_result.entries)))
        self.count_label.setText(tx('共 {0:,} 项', len(self.ordinals)))
        available = self.range_current()
        self.range_report_button.setEnabled(available)
        self.copy_range_action.setEnabled(available)
        self.save_range_action.setEnabled(available)
        self.save_range_csv_action.setEnabled(available)
        self.save_range_xlsx_action.setEnabled(available)
        self.copy_range_cidrs_action.setEnabled(available)
        self.save_range_cidrs_action.setEnabled(available)

    def range_current(self):
        return (not self._closed and self.owner.result is self.batch_result
                and bool(self.ordinals) and not self.search_timer.isActive() and not self.owner.page.service.busy)

    def copy_range_report(self):
        if self.range_current():
            self.owner.page.clipboard.copy_text(self.batch_result.range_as_text(self.browse_filter.currentData(), **self.selection_filters()),
                                                tx('当前范围报告已复制。'), self)

    def save_range_report(self):
        if not self.range_current():
            return
        category, revision = self.browse_filter.currentData(), self._range_revision
        filters = self.selection_filters()
        self.owner.page.output_controller._save('IPv6_BatchRange_'+category+'.txt',
            self.batch_result.range_as_text(category, **filters),
            lambda: self.range_current() and self._range_revision == revision
            and self.browse_filter.currentData() == category)

    def save_range_csv(self):
        if not self.range_current():
            return
        category, revision = self.browse_filter.currentData(), self._range_revision
        filters = self.selection_filters()
        self.owner.page.output_controller._save('IPv6_BatchRange_'+category+'.csv',
            lambda: self.batch_result.range_as_csv(category, display, **filters),
            lambda: self.range_current() and self._range_revision == revision
            and self.browse_filter.currentData() == category, extension='.csv')

    def save_range_xlsx(self):
        if not self.range_current():
            return
        category, revision = self.browse_filter.currentData(), self._range_revision
        filters = self.selection_filters()
        self.owner.page.output_controller._save('IPv6_BatchRange_'+category+'.xlsx',
            lambda: self.batch_result.range_as_xlsx(category, display, **filters),
            lambda: self.range_current() and self._range_revision == revision
            and self.browse_filter.currentData() == category, extension='.xlsx')

    def copy_range_cidrs(self):
        if self.range_current():
            output = self.batch_result.cidr_output(self.browse_filter.currentData(), **self.selection_filters())
            self.owner.page.clipboard.copy_text(output.as_text(), tx('当前范围 CIDR 已复制。'), self)

    def save_range_cidrs(self):
        if not self.range_current():
            return
        category, revision = self.browse_filter.currentData(), self._range_revision
        output = self.batch_result.cidr_output(category, **self.selection_filters())
        self.owner.page.output_controller._save('IPv6_BatchRange_'+category+'_CIDRs.txt',
            str(output.as_text())+'\n',
            lambda: self.range_current() and self._range_revision == revision
            and self.browse_filter.currentData() == category)

    def show_candidate(self, record, ordinal):
        # Invalidate even for duplicate input, so pending saves cannot use old details.
        category = self.panel.category.currentIndex()
        self.panel.invalidate()
        self.ordinal = ordinal
        self.heading.setText(tx('候选序号：{0:,}；原始第 {1:,} 行；所属网段：{2}', ordinal, record.line, record.network))
        self.panel.ordinal = ordinal
        self.panel.input.setText(record.original)
        self.panel.category.setCurrentIndex(category)
        self.panel.run()
        clear_invalid(self.index_input)
        self.index_input.setText(str(ordinal))
        position = self.ordinals.index(ordinal)
        self.first_button.setEnabled(position > 0)
        self.previous_button.setEnabled(position > 0)
        self.next_button.setEnabled(position < len(self.ordinals)-1)
        self.last_button.setEnabled(position < len(self.ordinals)-1)
        self.index_input.setEnabled(True)
        self.jump_button.setEnabled(True)
        self.refresh_counts()

    def navigate(self, offset):
        if self.ordinal not in self.ordinals:
            return
        position = self.ordinals.index(self.ordinal) + offset
        if 0 <= position < len(self.ordinals):
            self.go_to(self.ordinals[position])

    def jump(self):
        if not self.range_current():
            return
        total = len(self.batch_result.entries)
        try:
            ordinal = int(self.index_input.text().strip())
            if not 1 <= ordinal <= total:
                raise ValueError
        except ValueError:
            mark_invalid(self.index_input, tx('候选序号须为 1～{0:,} 的整数。', total))
            self.index_input.setFocus()
            self.index_input.selectAll()
            return
        if ordinal not in self.ordinals:
            mark_invalid(self.index_input, tx('候选序号 {0:,} 不在当前浏览范围内。', ordinal))
            self.index_input.setFocus()
            self.index_input.selectAll()
            return
        self.go_to(ordinal)

    def go_to(self, ordinal):
        if not self.range_current() or self.panel.result is None:
            return
        if ordinal not in self.ordinals:
            return
        if ordinal == self.ordinal:
            clear_invalid(self.index_input)
            self.index_input.setText(str(ordinal))
            return
        with QSignalBlocker(self.owner.detail_index):
            self.owner.detail_index.setValue(ordinal)
        self.show_candidate(self.batch_result.entries[ordinal-1].record, ordinal)

    def done(self, code):
        self._closed = True
        self.search_timer.stop()
        self.panel.invalidate()
        self.refresh_counts()
        super().done(code)

    def closeEvent(self, event):
        self._closed = True
        self.search_timer.stop()
        self.panel.invalidate()
        self.refresh_counts()
        super().closeEvent(event)


class CapacityPanel(InspectionPanel):
    """Read-only snapshot analysis, reusing report copy/save conflict protection."""
    def __init__(self, page, source):
        super().__init__(page, source)
        self.hint.setText(tx('输入父网段，按当前清单快照统计每个前缀的完整可分配容量。'))
        self.input.setAccessibleName(tx('容量总览父网段'))
        self.input.setPlaceholderText('2001:db8::/48')
        self.input.setMaxLength(200)
        self.input.setText(page.planning.parent_input.text())
        self.run_button.setToolTip(tx('计算空闲容量总览'))
        self.run_button.setAccessibleName(tx('计算空闲容量总览'))
        for widget in (self.category, self.copy_cidrs_button, self.save_cidrs_button, self.cidr_status):
            widget.hide()

    def refresh_cidrs(self):
        self.cidr_output = None
        self.copy_cidrs_button.setEnabled(False)
        self.save_cidrs_button.setEnabled(False)

    def run(self):
        from core.subnet_capacity import capacity_overview
        self.invalidate()
        try:
            self.result = capacity_overview(self.source, self.value())
        except InputError as exc:
            self.report.setPlainText(tx('无法规划：')+describe_error(exc))
            return False
        self.report.setPlainText(self.result.as_text())
        self.copy_button.setEnabled(True)
        self.save_button.setEnabled(True)
        return True

    def save(self):
        result = self.result
        if result is not None:
            self.page.output_controller._save('IPv6_CapacityOverview.txt', result.as_text(),
                                             lambda: self.result is result)


class ListInspectionDialog(QDialog):
    def __init__(self, page):
        super().__init__(page)
        self.setWindowTitle(tx('清单查询与覆盖比较'))
        self.resize(820, 640)
        self.setMinimumSize(600, 460)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        layout = QVBoxLayout(self)
        hint = QLabel(tx('基于打开窗口时的当前清单快照；关闭窗口后可修改原清单。'))
        hint.setWordWrap(True)
        layout.addWidget(hint)
        tabs = QTabWidget()
        source = page.editor.toPlainText()
        self.lookup = InspectionPanel(page, source)
        self.comparison = InspectionPanel(page, source, comparison=True)
        tabs.addTab(self.lookup, tx('地址归属查询'))
        tabs.addTab(self.comparison, tx('覆盖差异比较'))
        self.capacity = CapacityPanel(page, source)
        tabs.addTab(self.capacity, tx('空闲容量总览'))
        self.availability = AvailabilityPanel(page, source)
        tabs.addTab(self.availability, tx('网段可用性'))
        self.batch_availability = BatchAvailabilityPanel(page, source)
        tabs.addTab(self.batch_availability, tx('批量可用性'))
        self.project_review = ProjectReviewPanel(page)
        tabs.addTab(self.project_review, tx('规划项目变更复核'))
        # Keep translated tabs reachable at the minimum window width.
        tabs.setUsesScrollButtons(True)
        layout.addWidget(tabs)

    def done(self, code):
        self.batch_availability.close_detail()
        super().done(code)


def show_inspection(page):
    if page.service.busy:
        return
    dialog = ListInspectionDialog(page)
    dialog.exec()
