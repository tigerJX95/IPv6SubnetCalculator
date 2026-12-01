# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Input-only workspace coordination; dialogs never authorize stale writes/restores."""
from pathlib import Path
from PyQt6.QtWidgets import QHBoxLayout, QVBoxLayout, QSizePolicy
from ui.localized_widgets import QLabel, QLineEdit
from ui.widgets import IconButton
from ui.line_icons import LineIconButton
from ui.standard_dialogs import QFileDialog, QMessageBox
from core.tool_workspace import FORMAT, TOOL_FIELDS, workspace_from_payload
from core.file_commit import capture_file
from core.ipv6_core import InputError
from core.localized_text import text as tx
from services.tool_workspace_storage import load_workspace, save_workspace
from services.error_messages import describe_error


class ToolWorkspaceController:
    def __init__(self, window):
        self.window, self.page = window, window.address_tools_page
        self.path = self.saved_revision = self.saved_document = None
        self.revision = 0
        self.applying = False
        p = self.page
        self.fields = {
            'format': {'address':p.address_input},
            'relations': {'network_a':p.network_a_input,'network_b':p.network_b_input},
            'range': {'start':p.range_panel.start_input,'end':p.range_panel.end_input},
        }
        for key in TOOL_FIELDS:
            if key not in self.fields:self.fields[key] = dict(p.tool_sections[key].inputs)
        self.modes = {'nat64':p.nat64_panel.mode,'nat64_batch':p.nat64_batch_panel.mode}
        row = QHBoxLayout()
        caption = QLabel(tx('工具方案'))
        self.name = QLineEdit()
        self.name.setMaxLength(80)
        self.name.setPlaceholderText(tx('方案名称（可选）'))
        self.name.setAccessibleName(tx('工具方案名称'))
        self.name.setToolTip(tx('最多 80 个字符；填写名称或保存后，退出时会提醒未保存的工具输入。'))
        self.name.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Fixed)
        row.addWidget(caption)
        row.addWidget(self.name,1)
        self.open_button = IconButton('open_plan',tx('打开工具方案 JSON，恢复全部工具输入与方向（Ctrl+O）'))
        self.save_button = IconButton('save_plan',tx('保存工具方案 JSON，不保存派生结果（Ctrl+S）'))
        self.save_as_button = LineIconButton('save_as',tx('将工具方案另存为新的 JSON 文件（Ctrl+Shift+S）'))
        for button in (self.open_button,self.save_button,self.save_as_button):row.addWidget(button)
        self.label = QLabel()
        self.label.setWordWrap(True)
        self.label.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Preferred)
        bar = QVBoxLayout()
        bar.setSpacing(4)
        bar.addLayout(row)
        bar.addWidget(self.label)
        p.layout().insertLayout(0,bar)
        self.open_button.clicked.connect(self.open)
        self.save_button.clicked.connect(self.save)
        self.save_as_button.clicked.connect(lambda:self.save(save_as=True))
        self.name.textChanged.connect(self.changed)
        for fields in self.fields.values():
            for field in fields.values():field.textChanged.connect(self.changed)
        for mode in self.modes.values():mode.currentIndexChanged.connect(self.changed)
        self.refresh()

    @staticmethod
    def value(field):
        return field.toPlainText() if hasattr(field,'toPlainText') else field.text()

    def payload(self):
        values = {key:{name:self.value(field) for name,field in fields.items()} for key,fields in self.fields.items()}
        for key,mode in self.modes.items():values[key]['extract'] = mode.currentData()
        return dict(format=FORMAT,version=1,name=self.name.text(),selected_tool=self.page.current_tool,tools=values)

    def document(self):
        payload = self.payload()
        return payload['name'],tuple((key,tuple(values.items())) for key,values in payload['tools'].items())

    def snapshot(self):
        return workspace_from_payload(self.payload())

    def changed(self, *_):
        if not self.applying:self.revision += 1
        self.refresh()

    def dirty(self):
        return bool(self.path is not None or self.name.text().strip()) and self.document()!=self.saved_document

    def refresh(self):
        self.label.setText(tx('工具方案文件：{0}{1}', self.path.name if self.path else tx('未保存'),
                              tx('（有未保存更改）') if self.dirty() else ''))
        self.label.setToolTip(str(self.path) if self.path else tx('独立于计算方案与规划项目；恢复后需重新执行工具。'))

    def error(self, exc):
        message = tx('工具方案操作失败：')+describe_error(exc)
        self.page.feedback.emit(message,'error')
        QMessageBox.warning(self.page,tx('工具方案操作失败'),message)

    @staticmethod
    def read_revision(path):
        # Reject devices/pipes and non-ordinary inputs before Windows resolves a handle.
        initial = load_workspace(path)
        resolved = Path(path).resolve(strict=True)
        revision = capture_file(resolved)
        workspace = load_workspace(resolved)
        if workspace!=initial or capture_file(Path(path).resolve(strict=True))!=revision:
            raise InputError(tx('读取期间文件已变化，请等待写入完成后重新导入。'))
        return workspace,revision

    def save(self, save_as=False):
        revision = self.revision
        try:
            workspace = self.snapshot()
            if self.path is not None and not save_as:
                path = self.path
                expected = capture_file(path)
                if expected!=self.saved_revision:
                    raise InputError(tx('磁盘上的工具方案已变化，请重新打开或另存。'))
            else:
                selected,_ = QFileDialog.getSaveFileName(self.page,tx('保存工具方案'),
                    str(self.path) if self.path else 'IPv6Tools.json',tx('IPv6 工具方案 (*.json)'),
                    options=QFileDialog.Option.DontConfirmOverwrite)
                if not selected:return False
                path = Path(selected)
                if not path.suffix:path = path.with_suffix('.json')
                if path.suffix.lower()!='.json':raise InputError(tx('方案文件扩展名须为 .json。'))
                expected = capture_file(path)
                if expected.exists and QMessageBox.question(self.page,tx('覆盖工具方案'),
                        tx('目标文件已存在，是否覆盖？'),QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:return False
            if revision!=self.revision or workspace!=self.snapshot():
                self.page.feedback.emit(tx('工具输入或当前工具已变化，请重新操作。'),'info')
                return False
            save_workspace(path,workspace,expected=expected)
            written, saved_revision = self.read_revision(path)
            if written!=workspace:raise InputError(tx('磁盘上的工具方案已变化，请重新打开或另存。'))
        except (OSError,InputError) as exc:
            self.error(exc)
            return False
        self.path, self.saved_revision, self.saved_document = path,saved_revision,self.document()
        self.refresh()
        self.page.feedback.emit(tx('工具方案已保存。'),'success')
        return True

    def confirm_discard(self):
        if not self.dirty():return True
        answer = QMessageBox.question(self.page,tx('未保存的工具方案'),tx('工具方案有未保存的更改，是否先保存？'),
            QMessageBox.StandardButton.Save|QMessageBox.StandardButton.Discard|QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel)
        if answer==QMessageBox.StandardButton.Save:return self.save()
        return answer==QMessageBox.StandardButton.Discard

    def open(self):
        selected,_ = QFileDialog.getOpenFileName(self.page,tx('打开工具方案'),'',tx('IPv6 工具方案 (*.json)'))
        return self.open_path(selected) if selected else False

    def open_path(self, path):
        revision = self.revision
        try:
            workspace,file_revision = self.read_revision(path)
            if not self.confirm_discard():return False
            if QMessageBox.question(self.page,tx('恢复工具方案'),
                    tx('将替换全部地址工具的输入，并清除工具结果；计算方案和子网清单保持原样。是否继续？'),
                    QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:return False
            latest,latest_revision = self.read_revision(path)
            if revision!=self.revision or latest!=workspace or latest_revision!=file_revision:
                self.page.feedback.emit(tx('工具输入或方案文件已变化，请重新打开。'),'info')
                return False
        except (OSError,InputError) as exc:
            self.error(exc)
            return False
        self.apply(workspace)
        self.path, self.saved_revision, self.saved_document = Path(path),latest_revision,self.document()
        self.refresh()
        self.window.tabs.setCurrentWidget(self.page)
        self.page.feedback.emit(tx('工具方案已恢复；请重新执行工具以生成结果。'),'success')
        return True

    def apply(self, workspace):
        # Validate the entire model before touching any widget. No tool is executed here.
        from core.tool_workspace import workspace_to_payload
        workspace_to_payload(workspace)
        self.applying = True
        try:
            self.name.setText(workspace.name)
            for key,fields in self.fields.items():
                values = workspace.parameters(key)
                for name,field in fields.items():
                    if hasattr(field,'setPlainText'):field.setPlainText(values[name])
                    else:field.setText(values[name])
                if key in self.modes:
                    mode = self.modes[key]
                    mode.setCurrentIndex(mode.findData(values['extract']))
            self.page._clear_formats()
            self.page._clear_relation()
            self.page.range_panel.clear_result()
            for key,panel in self.page.tool_sections.items():
                if key not in ('format','relations','range'):panel.invalidate()
            self.page.select_tool(workspace.selected_tool)
        finally:
            self.applying = False
        self.revision += 1
