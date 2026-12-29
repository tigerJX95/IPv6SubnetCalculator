# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
#
# This file is part of IPv6SubnetCalculator.
# IPv6SubnetCalculator is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# IPv6SubnetCalculator is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with IPv6SubnetCalculator. If not, see <https://www.gnu.org/licenses/>.

"""详情、范围复制、导出范围及导出进度窗口。"""
from ui.localized_widgets import QFormLayout, QDialog, QLabel, QLineEdit, QRadioButton
from core.localized_text import text as tx, join_text as jt
from ipaddress import summarize_address_range
from ui.standard_dialogs import QMessageBox
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (QVBoxLayout, QHBoxLayout, QProgressBar, QTableWidget,
                             QTableWidgetItem, QAbstractItemView, QHeaderView, QApplication)
from PyQt6.QtGui import QKeySequence, QShortcut
from ui.fonts import data_font
from services.language_service import display
from core.ipv6_core import (InputError, calculate, validate_ipv6_address,
                            validate_subnet_index, subnet_at_index)
from core.address_range import range_to_cidrs
from core.export_estimate import (CONFIRM_ROWS, WARN_ROWS, TYPE_CONFIRM_ROWS,
                                  estimate_export_sizes, exceeds_file_limit, format_size_range)
from core.subnet_export import XLSX_MAX_RECORDS
from core.subnet_tools import (MAX_COPY_RECORDS, validate_copy_range, subnet_range_text,
                                adjacent_subnet_index)
from ui.widgets import IconButton, value_label, FeedbackLabel
from ui.input_feedback import bind_input, mark_invalid, clear_invalid
from ui.list_output_controller import save_output


class AppDialog(QDialog):
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(470)

    def showEvent(self, event):
        super().showEvent(event)
        if self.parentWidget():
            area = self.screen().availableGeometry()
            center = self.parentWidget().window().frameGeometry().center()
            x = max(area.left(), min(center.x()-self.width()//2, area.right()-self.width()+1))
            y = max(area.top(), min(center.y()-self.height()//2, area.bottom()-self.height()+1))
            self.move(x, y)


class RelationCidrDialog(AppDialog):
    def __init__(self, category, cidrs, clipboard, parent=None):
        super().__init__(tx('双网段 CIDR 清单详情'), parent)
        self.cidrs = cidrs
        self.clipboard = clipboard
        self.resize(980, 540)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tx('{0}：{1:,} 条 CIDR', category, len(cidrs))))
        filters = QHBoxLayout()
        self.filter_input = QLineEdit()
        self.filter_input.setFont(data_font())
        self.filter_input.setPlaceholderText(tx('按 IPv6 地址、CIDR 或起止范围筛选'))
        self.filter_input.setAccessibleName(tx('筛选 CIDR 清单'))
        self.filter_input.setToolTip(tx('输入单个地址、CIDR，或用连字符连接起止地址（如 ::3 - ::8）。'))
        filters.addWidget(self.filter_input, 1)
        self.clear_filter = IconButton('clear_highlight_small', tx('清空 CIDR 筛选'))
        self.clear_filter.clicked.connect(self.filter_input.clear)
        filters.addWidget(self.clear_filter)
        layout.addLayout(filters)
        self.filter_status = FeedbackLabel()
        layout.addWidget(self.filter_status)
        self.table = QTableWidget(len(cidrs), 4, self)
        self.table.setFont(data_font(dense=True))
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        for row, net in enumerate(cidrs):
            for col, value in enumerate((str(net), str(net.network_address), str(net.broadcast_address),
                                         f'{net.num_addresses:,}')):
                self.table.setItem(row, col, QTableWidgetItem(value))
        layout.addWidget(self.table)
        self.copy_button = IconButton('copy', tx('复制选中的 CIDR 行'))
        self.copy_button.setEnabled(False)
        self.copy_button.clicked.connect(self.copy_selected)
        self.table.itemSelectionChanged.connect(self._update_copy)
        shortcut = QShortcut(QKeySequence.StandardKey.Copy, self.table)
        shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        shortcut.activated.connect(self.copy_selected)
        self.copy_matches_button = IconButton('copy_page', tx('复制筛选结果中的全部 CIDR'))
        self.copy_matches_button.clicked.connect(self.copy_matches)
        self.copy_overlap_button = IconButton('copy_range', tx('复制筛选范围内实际命中的 CIDR'))
        self.copy_overlap_button.clicked.connect(self.copy_overlap)
        self.save_matches_button = IconButton('save_plan', tx('保存筛选结果中的全部 CIDR 为 TXT'))
        self.save_matches_button.clicked.connect(self.save_matches)
        self.save_overlap_button = IconButton('export', tx('保存筛选范围内实际命中的 CIDR 为 TXT'))
        self.save_overlap_button.clicked.connect(self.save_overlap)
        close = IconButton('close_small', tx('关闭详情（Esc）'))
        close.clicked.connect(self.accept)
        actions = QHBoxLayout()
        actions.addStretch()
        actions.addWidget(self.copy_button)
        actions.addWidget(self.copy_matches_button)
        actions.addWidget(self.copy_overlap_button)
        actions.addWidget(self.save_matches_button)
        actions.addWidget(self.save_overlap_button)
        actions.addWidget(close)
        layout.addLayout(actions)
        self.save_feedback = FeedbackLabel()
        self.save_feedback.hide()
        layout.addWidget(self.save_feedback)
        manager = getattr(QApplication.instance(), 'language_manager', None)
        if manager is not None:
            manager.changed.connect(self._update_headers)
        self._update_headers()
        bind_input(self.filter_input)
        self.filter_input.textChanged.connect(self._apply_filter)
        self.finished.connect(self._invalidate_filter_revision)
        self._apply_filter()

    def _update_headers(self, *_):
        self.table.setHorizontalHeaderLabels([
            'CIDR', display(tx('起始地址')), display(tx('结束地址')), display(tx('地址数量'))])

    def _update_copy(self):
        self.copy_button.setEnabled(self.table.selectionModel().hasSelection())

    def _invalidate_filter_revision(self, *_):
        self._filter_revision = object()

    def _apply_filter(self, *_):
        self._invalidate_filter_revision()
        self.save_feedback.hide()
        raw = self.filter_input.text()
        self.clear_filter.setEnabled(bool(raw))
        error = None
        self._overlap_cidrs = ()
        try:
            if len(raw) > 200:
                raise InputError(tx('CIDR 筛选输入不能超过 200 个字符。'))
            query = raw.strip()
            if '-' in query:
                interval = range_to_cidrs(*query.split('-', 1))
                self._match_interval(interval.start, interval.end)
            elif '/' in query:
                network = calculate(query, '128', preview_limit=0).network
                self._match_interval(network.network_address, network.broadcast_address)
            elif query:
                address = validate_ipv6_address(query)
                self._match_interval(address, address)
            else:
                self.matching_rows = tuple(range(len(self.cidrs)))
        except InputError as exc:
            error = exc.args[0]
            self.matching_rows = ()

        self.table.clearSelection()
        visible = set(self.matching_rows)
        for row in range(len(self.cidrs)):
            self.table.setRowHidden(row, row not in visible)
        self.copy_matches_button.setEnabled(bool(visible))
        self.save_matches_button.setEnabled(bool(visible))
        self.save_overlap_button.setEnabled(bool(self._overlap_cidrs))
        self.copy_overlap_button.setEnabled(bool(self._overlap_cidrs))
        if error is not None:
            mark_invalid(self.filter_input, error)
            self.filter_status.set_message(error, 'error')
        else:
            # The relation output is disjoint. Count the visible CIDR blocks,
            # including addresses in those blocks outside the query.
            total = sum(self.cidrs[row].num_addresses for row in self.matching_rows)
            status = tx('显示 {0:,} / {1:,} 条 CIDR；可见条目覆盖 {2:,} 个地址',
                        len(visible), len(self.cidrs), total)
            if query:
                matched = sum(cidr.num_addresses for cidr in self._overlap_cidrs)
                status = jt('\n', (status, tx('筛选范围内实际命中 {0:,} 个地址', matched)))
            self.filter_status.set_message(status)

    def _match_interval(self, start, end):
        rows, overlap = [], []
        for row, cidr in enumerate(self.cidrs):
            first = max(start, cidr.network_address)
            last = min(end, cidr.broadcast_address)
            if first <= last:
                rows.append(row)
                overlap.extend(summarize_address_range(first, last))
        self.matching_rows = tuple(rows)
        self._overlap_cidrs = tuple(overlap)

    def copy_selected(self):
        rows = sorted(index.row() for index in self.table.selectionModel().selectedRows()
                      if not self.table.isRowHidden(index.row()))
        self._copy_rows(rows)

    def copy_matches(self):
        self._copy_rows(self.matching_rows)

    def copy_overlap(self):
        if self._overlap_cidrs:
            self.clipboard.copy_text('\n'.join(map(str, self._overlap_cidrs)),
                                     tx('已复制筛选范围内实际命中的 CIDR。'), self)

    def save_matches(self):
        self._save_cidrs((self.cidrs[row] for row in self.matching_rows),
                         'IPv6_Relation_Filtered.txt', tx('保存筛选结果中的全部 CIDR 为 TXT'))

    def save_overlap(self):
        self._save_cidrs(self._overlap_cidrs, 'IPv6_Relation_Filter_Overlap.txt',
                         tx('保存筛选范围内实际命中的 CIDR 为 TXT'))

    def _save_cidrs(self, cidrs, filename, title):
        if not self.isVisible():
            return
        revision = self._filter_revision
        content = '\n'.join(map(str, cidrs))
        if content:
            save_output(self, self._show_save_feedback, filename, content + '\n',
                        lambda: self.isVisible() and self._filter_revision is revision, title=title)

    def _show_save_feedback(self, message, severity):
        if self.isVisible():
            self.save_feedback.set_message(message, severity)
            self.save_feedback.show()

    def _copy_rows(self, rows):
        if rows:
            self.clipboard.copy_text('\n'.join(str(self.cidrs[row]) for row in rows),
                                     tx('双网段 CIDR 清单已复制。'), self)


class RangeCopyDialog(AppDialog):
    def __init__(self, result, clipboard, suggested=None, parent=None):
        super().__init__(tx('按序号范围复制子网'), parent)
        self.subnet_result, self.clipboard = result, clipboard
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 16)
        layout.setSpacing(14)
        title = QLabel(tx('选择需要复制的子网序号（最多 {0:,} 条）', MAX_COPY_RECORDS))
        title.setWordWrap(True)
        layout.addWidget(title)
        first, last = suggested or (1, min(100, result.subnet_count))
        self.start_input = QLineEdit(str(first))
        self.end_input = QLineEdit(str(last))
        for field in (self.start_input, self.end_input):
            bind_input(field)
            field.returnPressed.connect(self.perform)
        form = QFormLayout()
        form.setSpacing(12)
        form.addRow(tx('起始序号：'), self.start_input)
        form.addRow(tx('结束序号（包含）：'), self.end_input)
        layout.addLayout(form)
        self.input_feedback=FeedbackLabel()
        self.input_feedback.clear()
        self.input_feedback.hide()
        layout.addWidget(self.input_feedback)
        actions = QHBoxLayout()
        actions.addStretch()
        self.copy_button = IconButton('copy', tx('复制指定范围（Enter）'))
        self.copy_button.clicked.connect(self.perform)
        close = IconButton('close_small', tx('取消并关闭（Esc）'))
        close.clicked.connect(self.reject)
        actions.addWidget(self.copy_button)
        actions.addWidget(close)
        layout.addLayout(actions)

    def perform(self):
        for field in (self.start_input,self.end_input):clear_invalid(field)
        try:
            first, last = validate_copy_range(self.start_input.text(), self.end_input.text(), self.subnet_result.subnet_count)
            text = subnet_range_text(self.subnet_result.network, self.subnet_result.target_prefix, first, last)
        except InputError as exc:
            for field in (self.start_input,self.end_input):mark_invalid(field,str(exc))
            self.input_feedback.set_message(str(exc),'error')
            self.input_feedback.show()
            QMessageBox.warning(self, tx('无法复制'), str(exc))
            return
        if self.clipboard.copy_text(text,
                tx('已复制第 {0:,}～{1:,} 项，共 {2:,} 个子网。', first, last, last - first + 1), self):
            self.accept()


class SubnetDetailDialog(AppDialog):
    index_changed = pyqtSignal(object)

    def __init__(self, result, index, clipboard, parent=None):
        super().__init__(tx('IPv6 子网详情'), parent)
        self.subnet_result, self.current_index, self.clipboard = result, index, clipboard
        self.resize(760, 350)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 16)
        form = QFormLayout()
        form.setSpacing(13)
        self.values = {}
        for name in (tx('子网序号'), tx('IPv6 子网'), tx('起始地址'), tx('结束地址'), tx('地址数量')):
            self.values[name] = value_label()
            form.addRow(tx('{0}：',name), self.values[name])
        layout.addLayout(form)
        actions = QHBoxLayout()
        self.previous_button = IconButton('previous_small', tx('上一个子网'))
        self.next_button = IconButton('next_small', tx('下一个子网'))
        self.previous_button.clicked.connect(lambda: self.step(-1))
        self.next_button.clicked.connect(lambda: self.step(1))
        actions.addWidget(self.previous_button)
        actions.addWidget(self.next_button)
        actions.addStretch()
        self.copy_button = IconButton('copy', tx('复制完整子网详情'))
        self.copy_button.clicked.connect(self.copy_details)
        close = IconButton('close_small', tx('关闭详情（Esc）'))
        close.clicked.connect(self.accept)
        actions.addWidget(self.copy_button)
        actions.addWidget(close)
        layout.addLayout(actions)
        self._update_values()

    def _update_values(self):
        subnet = subnet_at_index(self.subnet_result.network, self.subnet_result.target_prefix, self.current_index)
        data = (tx('{0:,}', self.current_index), str(subnet), str(subnet.network_address),
                str(subnet.broadcast_address), tx('{0:,}', subnet.num_addresses))
        for label, text in zip(self.values.values(), data):
            label.setText(text)
        self.previous_button.setEnabled(self.current_index > 1)
        self.next_button.setEnabled(self.current_index < self.subnet_result.subnet_count)

    def step(self, direction):
        self.current_index = adjacent_subnet_index(self.current_index, self.subnet_result.subnet_count, direction)
        self._update_values()
        self.index_changed.emit(self.current_index)

    def copy_details(self):
        self.clipboard.copy_text(jt('\n', (tx('{0}：{1}', name, label.text()) for name, label in self.values.items())),
                                 tx('子网详细信息已复制到剪贴板。'), self)


class ExportRangeDialog(AppDialog):
    def __init__(self, total, parent=None, *, result=None):
        super().__init__(tx('选择子网导出范围'), parent)
        self.total, self.span = total, None
        self.subnets = result
        self.resize(680, 412)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 16)
        layout.setSpacing(12)
        summary = QLabel(tx('本次计算共有 {0:,} 个子网。', total))
        summary.setWordWrap(True)
        layout.addWidget(summary)
        self.all_radio = QRadioButton(tx('导出全部子网'))
        self.range_radio = QRadioButton(tx('按序号范围导出（包含起止项）'))
        layout.addWidget(self.all_radio)
        layout.addWidget(self.range_radio)
        form = QFormLayout()
        self.start_input = QLineEdit('1')
        self.end_input = QLineEdit(str(min(total, 1000)))
        for field in (self.start_input, self.end_input):
            field.setEnabled(False)
            bind_input(field)
            field.returnPressed.connect(self.confirm)
        self.start_input.setToolTip(tx('输入子网序号，最小为 1。'))
        self.end_input.setToolTip(tx('最大为 {0:,}，包含此项。', total))
        form.addRow(tx('起始序号：'), self.start_input)
        form.addRow(tx('结束序号：'), self.end_input)
        layout.addLayout(form)
        self.input_feedback=FeedbackLabel()
        self.input_feedback.clear()
        self.input_feedback.hide()
        layout.addWidget(self.input_feedback)
        self.range_radio.toggled.connect(self.start_input.setEnabled)
        self.range_radio.toggled.connect(self.end_input.setEnabled)
        self.estimate_label = QLabel()
        self.estimate_label.setWordWrap(True)
        layout.addWidget(self.estimate_label)
        actions = QHBoxLayout()
        actions.addStretch()
        self.confirm_button = IconButton('confirm_small', tx('确认导出范围（Enter）'))
        self.confirm_button.clicked.connect(self.confirm)
        cancel = IconButton('close_small', tx('取消（Esc）'))
        cancel.clicked.connect(self.reject)
        actions.addWidget(self.confirm_button)
        actions.addWidget(cancel)
        layout.addLayout(actions)
        self.range_radio.toggled.connect(self.refresh_estimate)
        self.start_input.textChanged.connect(self.refresh_estimate)
        self.end_input.textChanged.connect(self.refresh_estimate)
        if total > CONFIRM_ROWS:
            self.range_radio.setChecked(True)
        else:
            self.all_radio.setChecked(True)
            self.refresh_estimate()

    def selected_span(self):
        if self.all_radio.isChecked():
            return 1, self.total
        try:
            first = validate_subnet_index(self.start_input.text(), self.total)
        except InputError as exc:
            raise InputError(exc.args[0], field='start') from exc
        last = validate_subnet_index(self.end_input.text(), self.total)
        if last < first:
            raise InputError(tx('结束序号不能小于起始序号。'))
        return first, last

    def refresh_estimate(self, *_):
        for field in (self.start_input, self.end_input):
            if field.property('invalid'):
                clear_invalid(field)
        self.estimate_label.clear()
        self.input_feedback.hide()
        self.confirm_button.setEnabled(True)
        try:
            start, end = self.selected_span()
        except InputError as exc:
            self.input_feedback.set_message(exc.args[0], 'error')
            self.input_feedback.show()
            return
        count = end - start + 1
        if exceeds_file_limit(count, self.subnets.target_prefix if self.subnets else 0):
            self.confirm_button.setEnabled(False)
            self.input_feedback.set_message(tx('所选范围超出单个文件可支持的大小，请缩小范围。'), 'error')
            self.input_feedback.show()
            return

        if self.subnets is None:
            self.estimate_label.setText(tx('本次选中 {0:,} 个子网。', count))
            return

        estimates = estimate_export_sizes(self.subnets.network, self.subnets.target_prefix, count, start - 1)

        def size(fmt):
            return format_size_range(*estimates[fmt])

        if count > XLSX_MAX_RECORDS:
            preview = tx('已选 {0:,} 条。预计 TXT 大小 {1}，超出 Excel 单表上限。', count, size('txt'))
        else:
            preview = tx('已选 {0:,} 条。预计文件大小为 TXT {1}，Excel {2}。', count, size('txt'), size('xlsx'))
        self.estimate_label.setText(preview)
        if count > WARN_ROWS:
            warning = tx('超大范围导出会长时间占用处理器和磁盘。建议缩小范围或分批导出。')
            if count > TYPE_CONFIRM_ROWS:
                warning += '\n' + tx('开始前还需输入确认文字。')
            self.input_feedback.set_message(warning, 'error')
            self.input_feedback.show()

    def confirm(self):
        if not self.confirm_button.isEnabled():
            return
        for field in (self.start_input, self.end_input):
            clear_invalid(field)
        try:
            span = self.selected_span()
        except InputError as exc:
            field = self.start_input if exc.field == 'start' else self.end_input
            mark_invalid(field, exc.args[0])
            self.input_feedback.set_message(exc.args[0], 'error')
            self.input_feedback.show()
            QMessageBox.warning(self, tx('导出范围错误'), exc.args[0])
            return
        self.span = span
        self.accept()


class LargeExportDialog(AppDialog):
    """Require an explicit, language-independent acknowledgement for this export."""
    TOKEN = 'EXPORT'

    def __init__(self, start, end, size, parent=None):
        super().__init__(tx('确认超大范围导出'), parent)
        self.resize(620, 255)
        layout = QVBoxLayout(self)
        warning = FeedbackLabel()
        warning.set_message(tx('将导出序号 {0:,}～{1:,}，共 {2:,} 条，预计占用 {3}。此操作可能长时间占用处理器和磁盘。',
                               start, end, end - start + 1, size), 'error')
        layout.addWidget(warning)
        prompt = tx('如要继续，请输入大写的 {0}。', self.TOKEN)
        layout.addWidget(QLabel(prompt))
        self.entry = QLineEdit()
        self.entry.setAccessibleName(prompt)
        layout.addWidget(self.entry)
        buttons = QHBoxLayout()
        buttons.addStretch()
        self.confirm_button = IconButton('confirm_small', tx('确认导出'))
        self.confirm_button.setEnabled(False)
        self.entry.textChanged.connect(lambda value: self.confirm_button.setEnabled(value == self.TOKEN))
        self.entry.returnPressed.connect(self.confirm_button.click)
        self.confirm_button.clicked.connect(self.accept)
        cancel = IconButton('close_small', tx('取消（Esc）'))
        cancel.clicked.connect(self.reject)
        buttons.addWidget(self.confirm_button)
        buttons.addWidget(cancel)
        layout.addLayout(buttons)
        self.entry.setFocus()

    def accept(self):
        if self.entry.text() == self.TOKEN:
            super().accept()


class ExportProgressDialog(AppDialog):
    cancel_requested = pyqtSignal()

    def __init__(self, filename, total, parent=None):
        super().__init__(tx('正在导出子网'), parent)
        self._active, self._cancelling = True, False
        self.resize(620, 250)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 16)
        layout.setSpacing(14)
        destination = QLabel(tx('正在导出至：')+filename)
        destination.setTextFormat(Qt.TextFormat.PlainText)
        destination.setWordWrap(True)
        layout.addWidget(destination)
        self.count_label = QLabel(tx('0 / {0:,} 项（0.00%）', total))
        self.count_label.setWordWrap(True)
        layout.addWidget(self.count_label)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 10000)
        self.progress_bar.setTextVisible(False)
        layout.addWidget(self.progress_bar)
        actions = QHBoxLayout()
        actions.addStretch()
        self.cancel_button = IconButton('stop_small', tx('取消导出并清理未完成文件（Esc）'))
        self.cancel_button.clicked.connect(self.request_cancel)
        actions.addWidget(self.cancel_button)
        layout.addLayout(actions)

    def set_progress(self, done, total):
        self.progress_bar.setValue(done * 10000 // total)
        if not self._cancelling:
            self.count_label.setText(tx('{0:,} / {1:,} 项（{2:.2f}%）', done, total, done * 100 / total))

    def request_cancel(self):
        if self._active and not self._cancelling:
            self._cancelling = True
            self.cancel_button.setEnabled(False)
            self.count_label.setText(tx('正在取消并清理临时文件，请稍候…'))
            self.cancel_requested.emit()

    def finish(self):
        self._active = False
        self.accept()

    def reject(self):
        if self._active:
            self.request_cancel()
        else:
            super().reject()

    def closeEvent(self, event):
        if self._active:
            self.request_cancel()
            event.ignore()
        else:
            super().closeEvent(event)
