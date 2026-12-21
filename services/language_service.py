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

"""Qt 翻译器和界面语言偏好；业务数据、用户输入和 JSON 不参与翻译。"""
from PyQt6.QtCore import QObject,pyqtSignal,QTranslator,QLocale,QCoreApplication
from PyQt6.QtWidgets import QApplication
from app_info import resource_path
from core.localized_text import render, text

LANGUAGE_NAMES = {'zh_CN': text('简体中文'), 'zh_TW': text('繁体中文'), 'en_US': text('英语')}
LANGUAGES = tuple(LANGUAGE_NAMES)


def display(value):
    app=QApplication.instance()
    manager=getattr(app,'language_manager',None)
    if manager is None or manager.name=='zh_CN':return str(value)
    return render(value,lambda source:QCoreApplication.translate('App',source))


class LanguageManager(QObject):
    changed=pyqtSignal(str)
    def __init__(self,application,settings):
        super().__init__(application)
        self.application=application
        self.settings=settings
        self.name='zh_CN'
        self.chinese = self._translator('assets/qtbase_zh_CN.qm')
        self.traditional_widgets = self._translator('assets/qtbase_zh_TW.qm')
        self.traditional = self._translator('assets/i18n/app_zh_hant.qm')
        self.english = self._translator('assets/i18n/app_en.qm')
        self.catalogs = {
            'zh_CN': (self.chinese,),
            'zh_TW': (self.traditional_widgets, self.traditional),
            'en_US': (self.english,),
        }
        saved=settings.value('appearance/language','zh_CN')
        self.apply(saved if saved in LANGUAGES else 'zh_CN',persist=False)

    def _translator(self, path):
        translator = QTranslator(self)
        if not translator.load(str(resource_path(path))):
            raise RuntimeError('Missing translation catalog: '+path)
        return translator

    def apply(self,name,persist=True):
        if name not in LANGUAGES:raise ValueError('Unsupported language: '+str(name))
        for translator in self.catalogs[self.name]:
            self.application.removeTranslator(translator)
        self.name=name
        self.application.setProperty('languageName',name)
        QLocale.setDefault(QLocale(name))
        for translator in self.catalogs[name]:
            self.application.installTranslator(translator)
        saved=True
        if persist:
            self.settings.setValue('appearance/language',name)
            self.settings.sync()
            saved=self.settings.status()==self.settings.Status.NoError
        self.changed.emit(name)
        return saved


def export_labels():
    """在 GUI 线程取得冻结的导出标签；工作线程始终使用此快照。"""
    from core.subnet_export import ExportLabels
    app = QApplication.instance()
    manager = getattr(app, 'language_manager', None)
    if manager is None or manager.name == 'zh_CN':
        return ExportLabels()
    translate = lambda source: QCoreApplication.translate('Export', source)
    return ExportLabels(translate('IPv6子网'), translate('序号'), translate('IPv6 子网'))
