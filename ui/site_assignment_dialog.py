# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Preview named sites against the occupied ranges copied from the subnet list."""
from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QMenu, QToolButton
from core.ipv6_core import InputError
from core.localized_text import text as tx
from core.site_prefixes import parse_site_names, assign_site_prefixes
from services.language_service import display
from services.subnet_list_service import SubnetListService
from ui.localized_widgets import QComboBox, QDialog, QLabel, QPlainTextEdit, LanguageAction
from ui.list_output_controller import save_output
from ui.subnet_list_page import ListTableModel, _table
from ui.widgets import IconButton


class SiteAssignmentDialog(QDialog):
    def __init__(self, parent, comparison, occupied, clipboard):
        super().__init__(parent)
        self.setWindowTitle(tx('站点前缀分配表'))
        self.resize(680, 580)
        self.network = str(comparison.network)
        self.clipboard = clipboard
        self.result = None
        self.pending_names = ()
        self.closing = False
        self.service = SubnetListService(self)
        self.service.completed.connect(self._completed)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(tx('父网段：{0}', self.network)))
        row = QHBoxLayout()
        row.addWidget(QLabel(tx('目标前缀：')))
        self.prefix = QComboBox()
        self.prefix.setAccessibleName(tx('目标前缀'))
        for option in comparison.options:
            if option.capacity:
                self.prefix.addItem(f'/{option.prefix}', option.prefix)
        suggested = next((o.prefix for o in comparison.options if o.capacity >= comparison.count), None)
        if suggested is not None:
            self.prefix.setCurrentIndex(self.prefix.findData(suggested))
        row.addWidget(self.prefix)
        row.addStretch()
        layout.addLayout(row)
        self.names = self._editor(layout, tx('站点名称或编号（每行一个，按输入顺序分配）'))
        self.occupied = self._editor(layout, tx('已占用的 CIDR（来自子网清单，可在此调整）'))
        self.occupied.setPlainText(occupied)
        self.model = ListTableModel([tx('站点名称或编号'), 'CIDR'], self)
        self.table = _table(self.model)
        self.table.setAccessibleName(tx('站点前缀分配表'))
        self.table.setColumnWidth(0, 240)
        layout.addWidget(self.table, 2)
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        row = QHBoxLayout()
        self.generate = IconButton('calculate', tx('生成站点前缀分配表'))
        self.copy_table = IconButton('copy', tx('复制站点前缀分配表'))
        self.copy_cidrs = IconButton('copy_page', tx('复制纯 CIDR 清单'))
        self.save = IconButton('save_plan', tx('保存站点前缀分配表'))
        for button in (self.generate, self.copy_table, self.copy_cidrs, self.save):
            row.addWidget(button)
        row.addStretch()
        layout.addLayout(row)
        self.generate.clicked.connect(self.run)
        self.copy_table.clicked.connect(lambda: self.copy(False))
        self.copy_cidrs.clicked.connect(lambda: self.copy(True))
        menu = QMenu(self.save)
        self.save_table_action = LanguageAction(menu)
        self.save_table_action.setText(tx('保存站点前缀分配表为 TXT'))
        self.save_table_action.triggered.connect(lambda: self.save_output(False))
        self.save_cidrs_action = LanguageAction(menu)
        self.save_cidrs_action.setText(tx('保存完整 CIDR 清单为 TXT'))
        self.save_cidrs_action.triggered.connect(lambda: self.save_output(True))
        self.save_excel_action = LanguageAction(menu)
        self.save_excel_action.setText(tx('保存站点前缀分配表为 Excel'))
        self.save_excel_action.triggered.connect(self.save_excel)
        menu.addAction(self.save_excel_action)
        menu.addAction(self.save_table_action)
        menu.addAction(self.save_cidrs_action)
        self.save.setMenu(menu)
        self.save.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.prefix.currentIndexChanged.connect(self.invalidate)
        self.names.textChanged.connect(self.invalidate)
        self.occupied.textChanged.connect(self.invalidate)
        self.invalidate()
        self.names.setFocus()

    def _editor(self, layout, caption):
        label = QLabel(caption)
        label.setWordWrap(True)
        layout.addWidget(label)
        editor = QPlainTextEdit()
        editor.setAccessibleName(caption)
        label.setBuddy(editor)
        layout.addWidget(editor, 1)
        return editor

    def _set_result(self, result):
        self.result = result
        self.model.set_rows(result.rows if result else ())
        for button in (self.copy_table, self.copy_cidrs, self.save):
            button.setEnabled(result is not None)

    def invalidate(self):
        self.service.cancel()
        self._set_result(None)
        self.status.clear()

    def run(self):
        if self.service.busy:
            return
        self.invalidate()
        try:
            self.pending_names = parse_site_names(self.names.toPlainText())
            self.service.start(self.occupied.toPlainText(), 'free', self.network)
        except (InputError, RuntimeError) as exc:
            self.status.setText(exc.args[0])
            return
        self.generate.setEnabled(False)
        self.status.setText(tx('正在检查占用网段…'))

    def _completed(self, outcome):
        self.generate.setEnabled(True)
        if self.closing:
            super().reject()
            return
        state, value = outcome
        if state == 'error':
            self.status.setText(value)
        elif state == 'ok':
            try:
                result = assign_site_prefixes(value, self.prefix.currentData(), self.pending_names)
            except InputError as exc:
                self.status.setText(exc.args[0])
                return
            self._set_result(result)
            self.status.setText(tx('站点数：{0:,}，剩余可分配前缀：{1:,}', len(result.rows),
                                   result.allocation.capacity - len(result.rows)))

    def copy(self, cidrs_only):
        if self.result:
            value = self.result.allocation.cidr_text() if cidrs_only else self.result.table_text()
            self.clipboard.copy_text(value, tx('地址工具结果已复制。'), self)

    def save_output(self, cidrs_only):
        result = self.result
        if result:
            filename = 'IPv6_Site_CIDRs.txt' if cidrs_only else 'IPv6_Site_Assignments.txt'
            value = result.allocation.cidr_text() if cidrs_only else result.as_text()
            save_output(self, lambda message, level: self.status.setText(message), filename,
                        value + '\n', lambda: self.result is result)

    def save_excel(self):
        result = self.result
        if result:
            save_output(self, lambda message, level: self.status.setText(message), 'IPv6_Site_Assignments.xlsx',
                        lambda: result.as_xlsx(display), lambda: self.result is result,
                        extension='.xlsx', title=tx('保存站点前缀分配表为 Excel'))

    def reject(self):
        if self.service.busy:
            self.closing = True
            self.service.cancel()
        else:
            super().reject()
