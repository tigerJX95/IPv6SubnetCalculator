# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Read two saved planning projects and report changes without restoring either."""
from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QSizePolicy, QVBoxLayout, QWidget
from core.ipv6_core import InputError
from core.localized_text import text as tx
from core.project_review import review_projects
from services.error_messages import describe_error
from services.project_storage import load_project
from ui.fonts import data_font
from ui.localized_widgets import QLabel, QTextBrowser, QToolButton
from ui.standard_dialogs import QFileDialog
from ui.widgets import IconButton


class ProjectReviewPanel(QWidget):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.projects = {}
        self.result = None
        self.labels = {}
        layout = QVBoxLayout(self)
        hint = QLabel(tx('选择变更前后的两份规划项目 JSON，复核规划参数、CIDR 条目和地址覆盖。'))
        hint.setWordWrap(True)
        layout.addWidget(hint)
        for key, caption in (('baseline', tx('选择基准项目')), ('candidate', tx('选择对比项目'))):
            row = QHBoxLayout()
            button = QToolButton()
            button.setText(caption)
            button.clicked.connect(lambda _checked=False, side=key, title=caption: self.open_project(side, title))
            row.addWidget(button)
            label = QLabel(tx('尚未选择文件'))
            label.setWordWrap(True)
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.labels[key] = label
            row.addWidget(label, 1)
            layout.addLayout(row)
        actions = QHBoxLayout()
        self.run_button = IconButton('check_list', tx('比较规划项目'))
        self.swap_button = IconButton('swap_networks', tx('交换基准项目与对比项目'))
        self.copy_button = IconButton('copy', tx('复制查询或比较报告'))
        self.save_button = IconButton('save_plan', tx('保存查询或比较报告为 TXT'))
        for button in (self.run_button, self.swap_button, self.copy_button, self.save_button):
            actions.addWidget(button)
        actions.addStretch()
        layout.addLayout(actions)
        self.report = QTextBrowser()
        self.report.setFont(data_font())
        self.report.setAccessibleName(tx('规划项目变更复核报告'))
        layout.addWidget(self.report, 1)
        self.run_button.clicked.connect(self.run)
        self.swap_button.clicked.connect(self.swap_projects)
        self.copy_button.clicked.connect(self.copy)
        self.save_button.clicked.connect(self.save)
        self.invalidate()

    def invalidate(self):
        self.result = None
        self.report.setPlainText('')
        can_compare = len(self.projects) == 2
        self.run_button.setEnabled(can_compare)
        self.swap_button.setEnabled(can_compare)
        self.copy_button.setEnabled(False)
        self.save_button.setEnabled(False)

    def open_project(self, side, title):
        path, _ = QFileDialog.getOpenFileName(self, title, '', tx('IPv6 规划项目 (*.json)'))
        if not path:
            return False
        label = self.labels[side]
        try:
            project = load_project(path)
        except (OSError, InputError) as exc:
            self.projects.pop(side, None)
            label.setText(tx('尚未选择文件'))
            label.setToolTip('')
            self.invalidate()
            self.report.setPlainText(tx('无法打开所选规划项目：{0}', describe_error(exc)))
            return False
        self.projects[side] = (Path(path), project)
        self.show_project(side)
        self.invalidate()
        return True

    def show_project(self, side):
        path, _ = self.projects[side]
        self.labels[side].setText(path.name)
        self.labels[side].setToolTip(str(path))

    def swap_projects(self):
        if len(self.projects) != 2:
            return
        self.projects['baseline'], self.projects['candidate'] = self.projects['candidate'], self.projects['baseline']
        self.show_project('baseline')
        self.show_project('candidate')
        self.run()

    def run(self):
        self.invalidate()
        if not self.run_button.isEnabled():
            return False
        baseline_path, baseline = self.projects['baseline']
        candidate_path, candidate = self.projects['candidate']
        try:
            review = review_projects(baseline, candidate)
        except InputError as exc:
            self.report.setPlainText(exc.args[0])
            return False
        self.result = review.as_text(baseline_path.name, candidate_path.name)
        self.report.setPlainText(self.result)
        self.copy_button.setEnabled(True)
        self.save_button.setEnabled(True)
        return True

    def copy(self):
        if self.result is not None:
            self.page.clipboard.copy_text(self.result, tx('报告已复制。'), self)

    def save(self):
        result = self.result
        if result is not None:
            self.page.output_controller._save('IPv6_ProjectReview.txt', result, lambda: self.result is result)
