# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
import re
import unittest
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QTextDocument
from app_info import APP_VERSION, resource_path
from services.language_service import display
from core.batch_availability import check_batch_availability
from services.about_content import DOCUMENT_PATHS, read_document
from tests import test_list_inspection as fixtures
from ui.about_dialog import AboutDialog


class AboutPresentationTests(unittest.TestCase):
    setUpClass=classmethod(fixtures.InspectionUiTests.setUpClass.__func__)
    tearDownClass=classmethod(fixtures.InspectionUiTests.tearDownClass.__func__)

    @staticmethod
    def _release_changes(document):
        releases = []
        block = document.begin()
        while block.isValid():
            if block.blockFormat().headingLevel() == 2:
                releases.append((block.text(), []))
            elif releases and block.textList() is not None and block.text().strip():
                releases[-1][1].append(block.text())
            block = block.next()
        return releases

    def test_history_matches_published_release_dates(self):
        paths = [f'docs/{folder}HISTORY{suffix}.md' for folder in ('', 'about/')
                 for suffix in ('', '_EN', '_ZH_HANT')]
        paths.append('docs/DEVELOPMENT_HISTORY.md')
        for filename in paths:
            lines = resource_path(filename).read_text(encoding='utf-8').splitlines()
            for version, date in [('V1.34', '2026-11-15'), ('V1.42', '2026-12-07')]:
                headings = [line for line in lines if line.startswith('## '+version+' ')]
                self.assertTrue(headings, (filename, version))
                self.assertTrue(all(line.endswith(date) for line in headings), (filename, version))

    def test_all_documents_titles_and_language_theme_switches(self):
        d=AboutDialog()
        try:
            for language in ('zh_CN','en_US','zh_TW','zh_CN'):
                self.app.language_manager.apply(language,persist=False)
                for theme in ('light','dark'):
                    self.app.theme_manager.apply(theme,persist=False)
                    for path in sorted(DOCUMENT_PATHS):
                        d.licenses.display_document(path)
                        document=d.licenses.document();block=document.begin();found=False
                        while block.isValid():
                            if block.blockFormat().headingLevel()==1 or (not path.endswith('.md') and block.text().strip() and not found):
                                self.assertEqual(block.blockFormat().alignment(),Qt.AlignmentFlag.AlignHCenter,path)
                                self.assertGreaterEqual(block.blockFormat().bottomMargin(),24,path)
                                found=True
                            block=block.next()
                        self.assertTrue(found,path)
                    self.assertEqual(d.information.document().begin().blockFormat().alignment(),Qt.AlignmentFlag.AlignHCenter)
        finally:
            d.close();d.deleteLater()
            self.app.language_manager.apply('zh_CN',persist=False)

    def test_help_separate_from_recent_release_notes_in_all_languages(self):
        d=AboutDialog()
        try:
            for language, filename, menu_labels in (
                ('zh_CN', 'HISTORY.md', '简体中文 / 繁体中文 / 英语'),
                ('en_US', 'HISTORY_EN.md', 'Simplified Chinese, Traditional Chinese and English'),
                ('zh_TW', 'HISTORY_ZH_HANT.md', '簡體中文 / 繁體中文 / 英語'),
            ):
                with self.subTest(language=language):
                    self.app.language_manager.apply(language, persist=False)
                    history = QTextDocument()
                    history.setMarkdown(resource_path(f'docs/{filename}').read_text(encoding='utf-8'))
                    expected = self._release_changes(history)[:3]
                    self.assertEqual(len(expected), 3)
                    self.assertEqual(expected[0][0].split()[0], f'V{APP_VERSION}')

                    releases = self._release_changes(d.release_notes.document())
                    self.assertEqual(releases, expected)
                    for version, changes in releases:
                        self.assertTrue(changes, f'{version} has no visible changes')

                    usage = d.usage.toPlainText()
                    self.assertNotRegex(usage, r'V1\.11')
                    self.assertIn(menu_labels, usage)
                    if language == 'en_US':
                        self.assertNotRegex(d.release_notes.toPlainText(), r'[\u4e00-\u9fff]')
            for path in ('docs/about/USAGE.md', 'docs/about/USAGE_EN.md', 'docs/about/USAGE_ZH_HANT.md'):
                self.assertFalse(re.search(r'^## .*V\d',read_document(path),re.M))
        finally:
            d.close();d.deleteLater()
            self.app.language_manager.apply('zh_CN',persist=False)

    def test_report_explicit_normalization_labels_preserve_input_order(self):
        report=str(check_batch_availability('', '2026:1051:3000:313a::/61\n2026:1051:3000:311a::/61').as_text())
        self.assertIn('输入：2026:1051:3000:311a::/61；所属网段：2026:1051:3000:3118::/61',report)
        self.assertLess(report.index('313a'),report.index('311a'))
        self.assertNotIn('→',report)

    def test_address_result_context_menus_without_copy_icons(self):
        from PyQt6.QtWidgets import QToolButton
        from ui.main_window import MainWindow
        w=MainWindow();p=w.address_tools_page
        try:
            self.assertEqual(p.convert_button.parentWidget().findChildren(QToolButton),[p.convert_button])
            relation_buttons=p.analyze_button.parentWidget().findChildren(QToolButton)
            self.assertCountEqual(relation_buttons,[p.analyze_button,p.swap_networks_button,p.relation_view,p.relation_cidr_copy,p.relation_cidr_transfer,p.relation_save])
            for language in ('zh_CN','en_US'):
                self.app.language_manager.apply(language,persist=False)
                p.address_input.setText('::1');p.convert();p.analyze()
                for key in p.format_fields:
                    p.format_fields[key].setSelection(0,0)
                    menu=p.format_menu(key)
                    self.assertFalse(menu.actions()[0].isEnabled())
                    menu.actions()[1].trigger()
                    self.assertEqual(self.app.clipboard().text(),getattr(p.formats,key))
                    if language=='en_US':
                        for action in menu.actions():self.assertNotRegex(action.text(),r'[\u4e00-\u9fff]')
                    menu.deleteLater()
                field=p.format_fields['compressed'];field.setSelection(0,2)
                menu=p.format_menu('compressed');self.assertTrue(menu.actions()[0].isEnabled())
                menu.actions()[0].trigger();self.assertEqual(self.app.clipboard().text(),'::')
                menu.actions()[2].trigger();self.assertEqual(self.app.clipboard().text(),display(p.formats.as_text()))
                menu.deleteLater()
                menu=p.relation_menu(p.relation_fields['a']);menu.actions()[1].trigger()
                self.assertEqual(self.app.clipboard().text(),display(p.relation.as_text()));menu.deleteLater()
                p.address_input.setText('bad');self.assertFalse(p.copy_formats_action.isEnabled())
                p.network_a_input.setText('bad');self.assertFalse(p.copy_relation_action.isEnabled())
                p.network_a_input.setText('::/0')
        finally:
            self.app.language_manager.apply('zh_CN',persist=False)
            w.close();w.deleteLater()
