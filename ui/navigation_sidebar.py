# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""One responsive navigation surface; identifiers and page objects remain stable."""
from PyQt6.QtCore import Qt, pyqtSignal, QSignalBlocker, QRect, QSize
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTreeWidget, QTreeWidgetItem, QMenu, QApplication, QStyledItemDelegate
from ui.localized_widgets import QLabel, QLineEdit, QToolButton, LanguageAction
from ui.line_icons import LineIconButton
from ui.tool_catalog import TOOLS, GROUPS
from core.localized_text import text as tx, render
from services.language_service import display
from ui.text_safety import literal_tooltip


class NavigationDelegate(QStyledItemDelegate):
    def sizeHint(self, option, index):
        depth = 0
        parent = index.parent()
        while parent.isValid():
            depth += 1
            parent = parent.parent()
        view = self.parent()
        width = max(40, view.viewport().width()-(depth+1)*view.indentation()-8)
        bounds = option.fontMetrics.boundingRect(QRect(0,0,width,1000),
                    Qt.TextFlag.TextWordWrap,str(index.data(Qt.ItemDataRole.DisplayRole) or ''))
        return QSize(width,bounds.height()+16)


class NavigationSidebar(QWidget):
    navigate = pyqtSignal(int, str)
    feedback = pyqtSignal(object, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('NavigationSidebar')
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground,True)
        self.manager = QApplication.instance().language_manager
        self.settings = self.manager.settings
        self.user_collapsed = self.settings.value('navigation/collapsed', False, type=bool)
        self.compact = None
        self.current = (0, '')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 4, 5, 6)
        heading = QHBoxLayout()
        self.title = QLabel(tx('导航'))
        self.toggle = LineIconButton('sidebar_collapse',tx('折叠导航侧边栏'),compact=True)
        self.toggle.clicked.connect(self.toggle_collapsed)
        heading.addWidget(self.title,1)
        heading.addWidget(self.toggle)
        layout.addLayout(heading)
        self.expanded = QWidget()
        body = QVBoxLayout(self.expanded)
        body.setContentsMargins(0,0,0,0)
        self.search = QLineEdit()
        self.search.setMaxLength(80)
        self.search.setPlaceholderText(tx('搜索工具…'))
        self.search.setAccessibleName(tx('搜索导航与工具'))
        self.search.setToolTip(tx('按中文、英文名称或工具编号搜索；Enter 打开首个匹配项。'))
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.filter)
        self.search.returnPressed.connect(self.open_first_match)
        body.addWidget(self.search)
        self.tree = QTreeWidget()
        self.tree.setObjectName('NavigationTree')
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(12)
        self.tree.setWordWrap(True)
        self.tree.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.tree.setUniformRowHeights(False)
        self.tree.setItemDelegate(NavigationDelegate(self.tree))
        self.tree.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tree.setAccessibleName(tx('页面与工具导航'))
        self.tree.currentItemChanged.connect(self.activate)
        self.tree.itemExpanded.connect(self.expand_group)
        body.addWidget(self.tree,1)
        self.empty = QLabel(tx('没有匹配的页面或工具。'))
        self.empty.setWordWrap(True)
        body.addWidget(self.empty)
        layout.addWidget(self.expanded,1)
        self.rail = QWidget()
        rail = QVBoxLayout(self.rail)
        rail.setContentsMargins(0,0,0,0)
        self.rail_buttons = []
        for page, name, title in ((0,'nav_calculation',tx('子网计算')), (1,'nav_results',tx('子网结果')),
                                   (2,'nav_tools',tx('地址工具')), (3,'nav_planning',tx('子网清单与规划'))):
            button = LineIconButton(name,title)
            if page == 2:
                menu = QMenu(button)
                for key, label, group, icon in TOOLS:
                    action = LanguageAction(menu)
                    action.setText(label)
                    action.triggered.connect(lambda checked=False,key=key:self.navigate.emit(2,key))
                    menu.addAction(action)
                button.setMenu(menu)
                button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            else:
                button.clicked.connect(lambda checked=False,page=page:self.navigate.emit(page,''))
            rail.addWidget(button)
            self.rail_buttons.append(button)
        rail.addStretch()
        layout.addWidget(self.rail,1)
        self.manager.changed.connect(self.rebuild)
        self.rebuild()
        self.set_collapsed(self.user_collapsed)

    def searchable_text(self, text):
        variants = [str(text)]
        for translator in (self.manager.english, self.manager.traditional):
            variants.append(render(text, lambda source: translator.translate('App', source.encode('utf-8')) or source))
        return ' '.join(variants).casefold()

    def rebuild(self, *_):
        with QSignalBlocker(self.tree):
            self.tree.clear()
            self.rows = {}
            self.groups = []
            def row(parent, title, target=None):
                item = QTreeWidgetItem(parent, [display(title)])
                item.setToolTip(0,literal_tooltip(display(title)))
                item.setData(0,Qt.ItemDataRole.UserRole,target)
                item.setData(0,Qt.ItemDataRole.UserRole+1,self.searchable_text(title))
                if target is not None:self.rows[tuple(target)] = item
                return item
            row(self.tree,tx('子网计算'),(0,''))
            row(self.tree,tx('子网结果'),(1,''))
            tools = row(self.tree,tx('地址工具'),(2,''))
            for group,title in GROUPS.items():
                category = row(tools,title)
                self.groups.append(category)
                for key,label,parent,icon in TOOLS:
                    if parent == group:
                        item = row(category,label,(2,key))
                        item.setData(0,Qt.ItemDataRole.UserRole+1,
                                     self.searchable_text(label)+' '+self.searchable_text(title)+' '+key)
                category.setExpanded(any(key==self.current[1] and parent==group for key,label,parent,icon in TOOLS))
            tools.setExpanded(True)
            row(self.tree,tx('子网清单与规划'),(3,''))
        self.sync(*self.current)
        self.filter()

    def activate(self, item, previous=None):
        if item is None:return
        target = item.data(0,Qt.ItemDataRole.UserRole)
        if target is not None:self.navigate.emit(int(target[0]),str(target[1]))

    def expand_group(self, item):
        if self.search.text().strip() or item not in self.groups:return
        for group in self.groups:
            if group is not item:group.setExpanded(False)

    def sync(self, page, tool=''):
        self.current = (page,tool if page==2 else '')
        item = self.rows.get(self.current, self.rows.get((page,'')))
        with QSignalBlocker(self.tree):
            self.tree.setCurrentItem(item)
            if page==2 and tool and item is not None and not self.search.text().strip():
                parent = item.parent()
                for group in self.groups:group.setExpanded(group is parent)
                if parent is not None:parent.parent().setExpanded(True)
            if item is not None:self.tree.scrollToItem(item)
        for index,button in enumerate(self.rail_buttons):
            button.setProperty('navigationCurrent',index==page)
            button.style().unpolish(button)
            button.style().polish(button)

    def filter(self, *_):
        query = self.search.text().strip().casefold()
        self.matches = []
        def visit(item, inherited=False):
            direct = not query or query in (item.data(0,Qt.ItemDataRole.UserRole+1) or '')
            child_match = False
            for i in range(item.childCount()):child_match = visit(item.child(i), inherited or direct) or child_match
            visible = direct or inherited or child_match
            item.setHidden(not visible)
            if visible and query:item.setExpanded(True)
            target = item.data(0,Qt.ItemDataRole.UserRole)
            if target is not None and (direct or inherited) and (target[0]!=2 or target[1]):
                self.matches.append(item)
            return visible
        for index in range(self.tree.topLevelItemCount()):visit(self.tree.topLevelItem(index))
        self.empty.setVisible(bool(query) and not self.matches)
        if not query:self.sync(*self.current)

    def open_first_match(self):
        if self.matches:
            item = self.matches[0]
            self.tree.setCurrentItem(item)
            self.activate(item)

    def set_collapsed(self, collapsed):
        self.collapsed = collapsed
        self.expanded.setVisible(not collapsed)
        self.title.setVisible(not collapsed)
        self.rail.setVisible(collapsed)
        self.setFixedWidth(58 if collapsed else 234)
        self.toggle.set_icon_name('sidebar_expand' if collapsed else 'sidebar_collapse')
        self.toggle.setToolTip(tx('展开导航侧边栏') if collapsed else tx('折叠导航侧边栏'))
        self.toggle.setAccessibleName(tx('展开导航侧边栏') if collapsed else tx('折叠导航侧边栏'))

    def toggle_collapsed(self):
        self.user_collapsed = not self.collapsed
        self.set_collapsed(self.user_collapsed)
        self.settings.setValue('navigation/collapsed',self.user_collapsed)
        self.settings.sync()
        if self.settings.status()!=self.settings.Status.NoError:
            self.feedback.emit(tx('侧边栏已切换，但无法保存偏好。'),'error')

    def adapt_width(self, width):
        compact = width < 1180
        if compact != self.compact:
            self.compact = compact
            self.set_collapsed(compact or self.user_collapsed)
