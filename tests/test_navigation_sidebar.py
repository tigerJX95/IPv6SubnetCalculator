# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
import unittest
import os
import subprocess
import sys
from pathlib import Path
from PyQt6.QtCore import Qt, QSize, QPoint
from PyQt6.QtGui import QIcon
from PyQt6.QtTest import QTest, QSignalSpy
from PyQt6.QtWidgets import QAbstractButton, QLabel
from tests import test_address_range as fixtures
from ui.tool_catalog import TOOLS
from ui.line_icons import LineIconButton
from ui.theme import THEMES


class ApplicationLifecycleTests(unittest.TestCase):
    def test_real_application_event_loop_closes_cleanly(self):
        script = '''
import tempfile
from pathlib import Path
from PyQt6.QtCore import QSettings,QTimer
from app import create_application,run
from ui.main_window import MainWindow
folder=tempfile.TemporaryDirectory()
app=create_application([],QSettings(str(Path(folder.name)/'p.ini'),QSettings.Format.IniFormat))
def close():
    for widget in app.topLevelWidgets():
        if isinstance(widget,MainWindow):widget.close()
QTimer.singleShot(150,close)
raise SystemExit(run())
'''
        result = subprocess.run([sys.executable,'-c',script],cwd=Path(__file__).resolve().parents[1],
                                env=dict(os.environ,QT_QPA_PLATFORM='offscreen'),
                                capture_output=True,text=True,timeout=45)
        self.assertEqual(result.returncode,0,result.stderr)


class NavigationSidebarTests(unittest.TestCase):
    setUpClass = classmethod(fixtures.AddressRangeUiTests.setUpClass.__func__)
    tearDownClass = classmethod(fixtures.AddressRangeUiTests.tearDownClass.__func__)
    setUp = fixtures.AddressRangeUiTests.setUp
    tearDown = fixtures.AddressRangeUiTests.tearDown

    def test_fresh_sidebar_expands_by_default_and_remembers_manual_collapse(self):
        from ui.navigation_sidebar import NavigationSidebar
        settings = self.w.navigation.settings
        key = 'navigation/collapsed'
        had_key = settings.contains(key)
        saved = settings.value(key, False, type=bool)
        settings.remove(key)
        try:
            first = NavigationSidebar(self.w)
            first.adapt_width(1280)
            self.assertFalse(first.collapsed)
            first.adapt_width(1000)
            self.assertTrue(first.collapsed)
            first.adapt_width(1280)
            self.assertFalse(first.collapsed)
            first.toggle.click()
            restored = NavigationSidebar(self.w)
            restored.adapt_width(1280)
            self.assertTrue(restored.collapsed)
        finally:
            if had_key:
                settings.setValue(key, saved)
            else:
                settings.remove(key)

    def test_all_tools_have_one_visible_section_and_keep_results_on_navigation(self):
        p=self.w.address_tools_page
        p.ula_panel.run();retained=p.ula_panel.result
        self.assertFalse(self.w.tabs.tabBar().isVisible())
        for key,label,group,icon in TOOLS:
            item=self.w.navigation.rows[(2,key)]
            self.w.navigation.tree.setCurrentItem(item)
            self.app.processEvents()
            self.assertEqual(self.w.tabs.currentIndex(),2)
            self.assertEqual(p.current_tool,key)
            self.assertEqual([k for k,v in p.tool_sections.items() if v.isVisible()],[key])
        self.assertIs(p.ula_panel.result,retained)

    def test_bilingual_search_group_search_no_match_and_enter(self):
        n=self.w.navigation
        for language in ('zh_CN','en_US'):
            self.app.language_manager.apply(language,persist=False)
            for query,key in [('批量换算','nat64_batch'),('batch NAT64','nat64_batch'),('subnet lookup','ula'),('reverse_zones','reverse_zones')]:
                n.search.setText(query)
                self.assertIn(n.rows[(2,key)],n.matches)
                n.open_first_match()
                self.assertEqual(self.w.address_tools_page.current_tool,key)
            n.search.setText('NAT64')
            self.assertEqual({tuple(x.data(0,Qt.ItemDataRole.UserRole)) for x in n.matches},
                             {(2,'nat64'),(2,'nat64_batch'),(2,'pref64_discovery')})
            before=(self.w.tabs.currentIndex(),self.w.address_tools_page.current_tool)
            n.search.setText('unmatched-不存在')
            self.assertEqual(n.matches,[]);n.open_first_match()
            self.assertEqual((self.w.tabs.currentIndex(),self.w.address_tools_page.current_tool),before)

    def test_language_switch_preserves_selection_inputs_and_english_navigation(self):
        n=self.w.navigation
        self.w.navigate(2,'ula')
        self.w.address_tools_page.ula_panel.inputs['subnet_id'].setText('00ab')
        for lang in ('en_US','zh_CN','en_US'):
            self.app.language_manager.apply(lang,persist=False)
            self.assertEqual(n.current,(2,'ula'))
            self.assertEqual(self.w.address_tools_page.ula_panel.inputs['subnet_id'].text(),'00ab')
            if lang=='en_US':
                for item in n.rows.values():self.assertNotRegex(item.text(0)+item.toolTip(0),r'[\u4e00-\u9fff]')
                for button in n.findChildren(QAbstractButton):self.assertNotRegex(button.toolTip(),r'[\u4e00-\u9fff]')

    def test_responsive_sidebar_and_every_tool_fit_minimum_viewport(self):
        n=self.w.navigation;p=self.w.address_tools_page
        n.user_collapsed=False;n.compact=None
        self.w.resize(1280,820);self.app.processEvents()
        self.assertFalse(n.collapsed)
        self.w.resize(900,620);self.app.processEvents()
        self.assertTrue(n.collapsed)
        for lang in ('zh_CN','en_US'):
            self.app.language_manager.apply(lang,persist=False)
            for theme in ('light','dark'):
                self.app.theme_manager.apply(theme,persist=False)
                for key,label,group,icon in TOOLS:
                    self.w.navigate(2,key);self.app.processEvents()
                    self.assertEqual(p.tool_scroll.horizontalScrollBar().maximum(),0,(lang,theme,key))
                    self.assertGreater(p.tool_sections[key].width(),300)
                    for caption in p.tool_sections[key].findChildren(QLabel):
                        if caption.isVisible() and caption.text():
                            self.assertGreater(caption.width(),30,(lang,theme,key,caption.text()))

    def test_manual_toggle_and_wrapped_english_tool_names(self):
        n=self.w.navigation
        original=n.settings.value('navigation/collapsed',False,type=bool)
        try:
            self.w.resize(1280,820);n.user_collapsed=False;n.set_collapsed(False)
            n.toggle.click();self.assertTrue(n.collapsed)
            self.assertTrue(n.settings.value('navigation/collapsed',False,type=bool))
            n.toggle.click();self.assertFalse(n.collapsed)
            self.app.language_manager.apply('en_US',persist=False)
            self.w.navigate(2,'ula');self.app.processEvents()
            self.assertTrue(n.tree.wordWrap())
            item = n.rows[(2, 'ula')]
            item.setText(0, 'ULA')
            self.app.processEvents()
            single_line_height = n.tree.visualItemRect(item).height()
            self.assertGreater(single_line_height, 0)

            # Force a wrap independently of the installed font and translated tool names.
            metrics = n.tree.fontMetrics()
            repeats = n.tree.viewport().width() // metrics.horizontalAdvance('ULA') + 2
            long_name = ' '.join(['ULA'] * repeats)
            self.assertGreater(metrics.horizontalAdvance(long_name), n.tree.viewport().width())
            item.setText(0, long_name)
            self.app.processEvents()
            self.assertGreaterEqual(n.tree.visualItemRect(item).height(),
                                    single_line_height + metrics.lineSpacing())
        finally:
            n.settings.setValue('navigation/collapsed',original)

    def test_navigation_keeps_calculation_and_project_state(self):
        before=self.w.plan_controller.snapshot()
        project=self.w.subnet_list_page.project_controller.snapshot()
        for key,label,group,icon in TOOLS:
            self.w.navigate(2,key);self.w.navigate(3);self.w.navigate(1)
        after=self.w.plan_controller.snapshot()
        self.assertEqual(before.network,after.network)
        self.assertEqual(before.selected_indices,after.selected_indices)
        self.assertEqual(project,self.w.subnet_list_page.project_controller.snapshot())

    def test_panel_arrow_tracks_action_and_keyboard_activation(self):
        n=self.w.navigation
        n.set_collapsed(False)
        self.app.processEvents()
        self.assertGreater(n.toggle.x(),n.title.x()+n.title.width()-1)
        self.assertEqual(n.toggle.text(),'')
        expanded=n.toggle.icon().pixmap(QSize(24,24)).toImage()
        for language in ('zh_CN','en_US'):
            self.app.language_manager.apply(language,persist=False)
            QTest.keyClick(n.toggle,Qt.Key.Key_Return)
            self.assertTrue(n.collapsed)
            self.assertNotEqual(n.toggle.icon().pixmap(QSize(24,24)).toImage(),expanded)
            self.assertIn('Expand' if language=='en_US' else '展开',n.toggle.toolTip())
            QTest.keyClick(n.toggle,Qt.Key.Key_Space)
            self.assertFalse(n.collapsed)
            self.assertEqual(n.toggle.icon().pixmap(QSize(24,24)).toImage(),expanded)
            self.assertIn('Collapse' if language=='en_US' else '折叠',n.toggle.accessibleName())

    def test_line_icons_render_all_states_and_pixel_densities_in_both_themes(self):
        buttons=self.w.findChildren(LineIconButton)
        self.assertGreaterEqual(len(buttons),7)
        light={}
        for theme in ('light','dark'):
            self.app.theme_manager.apply(theme,persist=False)
            for button in buttons:
                normal=button.icon().pixmap(QSize(24,24),1.0,QIcon.Mode.Normal).toImage()
                disabled=button.icon().pixmap(QSize(24,24),1.0,QIcon.Mode.Disabled).toImage()
                self.assertNotEqual(normal,disabled)
                if theme=='light':light[button]=normal
                else:self.assertNotEqual(normal,light[button])
                for mode in (QIcon.Mode.Normal,QIcon.Mode.Active,QIcon.Mode.Disabled):
                    for density in (1.0,1.25,1.5,2.0):
                        rendered=button.icon().pixmap(QSize(24,24),density,mode).toImage()
                        self.assertEqual(rendered.width(),round(24*density))
                        ink=[(x,y) for x in range(rendered.width()) for y in range(rendered.height())
                             if rendered.pixelColor(x,y).alpha()>0]
                        self.assertGreater(len(ink),20)
                        self.assertTrue(all(0<x<rendered.width()-1 and 0<y<rendered.height()-1 for x,y in ink),button.icon_name)

    def test_collapsed_navigation_buttons_keep_accessible_actions(self):
        n=self.w.navigation;n.set_collapsed(True)
        spy=QSignalSpy(n.navigate)
        for page in (0,1,3):
            QTest.keyClick(n.rail_buttons[page],Qt.Key.Key_Return)
            self.assertEqual(list(spy[-1]),[page,''])
            self.assertTrue(n.rail_buttons[page].accessibleName())
        for language in ('zh_CN','en_US'):
            self.app.language_manager.apply(language,persist=False)
            self.assertEqual(len(n.rail_buttons[2].menu().actions()),len(TOOLS))
            n.rail_buttons[2].menu().actions()[-1].trigger()
            self.assertEqual(list(spy[-1]),[2,'ula'])
            if language=='en_US':
                for button in self.w.findChildren(LineIconButton):
                    self.assertNotRegex(button.toolTip()+button.accessibleName(),r'[\u4e00-\u9fff]')

    def test_selected_navigation_row_has_continuous_contrasting_background(self):
        n=self.w.navigation
        self.w.resize(1280,900);n.set_collapsed(False)
        for language in ('zh_CN','en_US'):
            self.app.language_manager.apply(language,persist=False)
            for theme in ('light','dark'):
                self.app.theme_manager.apply(theme,persist=False)
                for page,key in ((0,''),(2,'format'),(2,'ula'),(3,'')):
                    self.w.navigate(page,key)
                    for focused in (True,False):
                        n.tree.setFocus() if focused else n.tree.clearFocus()
                        self.app.processEvents()
                        item=n.tree.currentItem()
                        self.assertIsNone(item.data(0,Qt.ItemDataRole.CheckStateRole))
                        rect=n.tree.visualItemRect(item)
                        image=n.tree.viewport().grab().toImage();density=image.devicePixelRatio()
                        for y in (rect.top()+3,rect.bottom()-3):
                            for x in range(1,n.tree.viewport().width()-1):
                                self.assertEqual(image.pixelColor(round(x*density),round(y*density)).name(),
                                    THEMES[theme]['selected'],(language,theme,page,key,focused,x,y))
                def luminance(color):
                    rgb=[int(color[i:i+2],16)/255 for i in (1,3,5)]
                    return sum(weight*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)
                               for weight,v in zip((.2126,.7152,.0722),rgb))
                ink=luminance(THEMES[theme]['selected_text']);base=luminance(THEMES[theme]['selected'])
                self.assertGreaterEqual((max(ink,base)+.05)/(min(ink,base)+.05),4.5)

    def test_branch_arrows_stay_visible_and_clickable_after_selection_style_change(self):
        n=self.w.navigation
        self.w.resize(1280,900);n.set_collapsed(False)
        for theme in ('light','dark'):
            self.app.theme_manager.apply(theme,persist=False)
            self.w.navigate(2,'format');self.app.processEvents()
            group=n.rows[(2,'format')].parent()
            rect=n.tree.visualItemRect(group)
            point=QPoint(rect.left()-n.tree.indentation()//2,rect.center().y())
            image=n.tree.viewport().grab().toImage();density=image.devicePixelRatio()
            ink=sum(image.pixelColor(round(x*density),round(y*density)).name()!=THEMES[theme]['tab']
                    for x in range(point.x()-4,point.x()+5) for y in range(point.y()-4,point.y()+5))
            self.assertGreater(ink,3)
            QTest.mouseClick(n.tree.viewport(),Qt.MouseButton.LeftButton,pos=point)
            self.assertFalse(group.isExpanded())
            QTest.mouseClick(n.tree.viewport(),Qt.MouseButton.LeftButton,pos=point)
            self.assertTrue(group.isExpanded())
