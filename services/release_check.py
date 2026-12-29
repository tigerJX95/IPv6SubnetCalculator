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

"""可由源码和打包程序调用的隔离检查，不更改用户偏好或剪贴板。"""
from core.localized_text import text as tx
import json
import os
import platform
import sys
import tempfile
from pathlib import Path
from time import monotonic
from ipaddress import IPv6Address
from xml.etree import ElementTree
from zipfile import ZipFile
from PyQt6.QtCore import QObject, QTimer, QSettings, qVersion, PYQT_VERSION_STR
from PyQt6.QtGui import QIcon
from app_info import APP_VERSION, DEFAULT_NETWORK, resource_path
from core.ipv6_core import calculate, InputError
from services.export_service import ExportService
from services.build_info import current_build_info
from services.language_service import display


def environment_info():
    return dict(app_version=APP_VERSION, source_sha256=current_build_info()['source_sha256'], python=platform.python_version(),
                os=platform.system(), platform=platform.platform(),
                architecture=platform.machine(), qt=qVersion(), pyqt=PYQT_VERSION_STR,
                frozen=bool(getattr(sys, 'frozen', False)))


def write_report(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.ipv6-check-', suffix='.json', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


class ReleaseCheck(QObject):
    def __init__(self, application, window, directory, report_path):
        super().__init__(application)
        self.application, self.window = application, window
        self.directory, self.report_path = Path(directory), Path(report_path)
        self.started = monotonic()
        self.last_beat = self.started
        self.heartbeat_gaps = []
        self.export_gaps = {'txt': [], 'xlsx': []}
        self.checks = []
        self.error = None
        self.finished = False
        self.cycle = 0
        self.phase = None
        self.service = ExportService(self)
        self.service.completed.connect(self.completed_export)
        self.heartbeat = QTimer(self)
        self.heartbeat.setInterval(10)
        self.heartbeat.timeout.connect(self.beat)
        self.timeout = QTimer(self)
        self.timeout.setSingleShot(True)
        self.timeout.timeout.connect(lambda: self.fail('检查超过 45 秒，已请求取消导出。'))

    def beat(self):
        now = monotonic()
        self.heartbeat_gaps.append((now-self.last_beat)*1000)
        if self.service.busy and self.phase in self.export_gaps:
            self.export_gaps[self.phase].append((now-self.last_beat)*1000)
        self.last_beat = now

    def schedule(self, function):
        def guarded():
            if self.finished or self.error:
                return
            try:
                function()
            except Exception as exc:
                self.fail(str(exc) or type(exc).__name__)
        QTimer.singleShot(0, guarded)

    def require(self, condition, message):
        if not condition:
            raise AssertionError(message)

    def start(self):
        self.heartbeat.start()
        self.timeout.start(45000)
        self.schedule(self.check_resources_and_boundaries)

    def check_resources_and_boundaries(self):
        from services.translation_catalog import CATALOGS, audit_catalog
        for language in CATALOGS:
            catalog = audit_catalog(resource_path('.'), language=language)
            self.require(not catalog['errors'], f'Translation catalog checks failed ({language}): '+'; '.join(catalog['errors']))
        self.checks.append('translation_catalog_integrity_and_templates')
        from ui.widgets import IconButton
        self.window.show()
        self.require(self.window.tabs.count() == 4, '工具标签页缺失')
        self.window.calculate()
        page = self.window.results_page
        self.require(page.model.rowCount() == 100, '默认结果行数不正确')
        self.require(self.window.result.subnet_count == 65536, '默认子网总数不正确')
        for button in self.window.findChildren(IconButton):
            for state, icon in button._icons.items():
                self.require(not icon.isNull(), f'缺少图标：{button.objectName()}/{state}')
        for theme in ('dark', 'light'):
            self.application.theme_manager.apply(theme, persist=False)
            arrow = QIcon(str(resource_path(f'assets/chevron_{theme}.svg')))
            self.require(not arrow.pixmap(12, 8).isNull(), f'无法加载 {theme} 下拉箭头')
        for filename in ('LICENSE', 'NOTICE', 'THIRD_PARTY_NOTICES.md',
                         'docs/licenses/PyQt6_GPLv3.txt', 'docs/licenses/Qt_LGPLv3.txt',
                         'docs/licenses/PyQt6_sip_LICENSE.txt'):
            self.require(resource_path(filename).is_file(), '缺少许可资源：'+filename)
        from services.about_content import LICENSE_DOCUMENTS
        self.window.show_about()
        about = self.window.about_dialog
        self.require(about.tabs.count() == 5, '关于窗口页面缺失')
        self.require(APP_VERSION in about.information.toPlainText(), '关于版本不一致')
        self.require(DEFAULT_NETWORK in about.usage.toPlainText(), '离线帮助缺失')
        self.require('无担保' in about.legal.toPlainText(), '法律说明缺失')
        for index, (_, filename) in enumerate(LICENSE_DOCUMENTS):
            about.license_selector.setCurrentIndex(index)
            self.require(len(about.licenses.toPlainText()) > 100, '内置许可内容缺失：'+filename)
            self.require('无法读取内置文档' not in about.licenses.toPlainText(), '无法读取许可：'+filename)
        about.license_selector.setCurrentIndex(0)
        for theme in ('dark', 'light'):
            self.application.theme_manager.apply(theme, persist=False)
            for index in range(about.tabs.count()):
                about.tabs.setCurrentIndex(index)
                self.application.processEvents()
        about.close()
        self.require(PYQT_VERSION_STR == '6.12.1' and qVersion() == '6.12.1', 'Runtime components do not match this release')
        self.checks.append('matched_qt_binding_runtime_versions')
        self.checks.append('about_help_licenses_legal_offline')
        calculation = self.window.calculation_page
        self.require(calculation.copy_summary_button.isEnabled(), '摘要复制入口不可用')
        self.require('目标子网前缀：/64' in calculation.summary_text(), '摘要缺少目标前缀')
        self.require('可划分子网数：65,536' in calculation.summary_text(), '摘要子网总数不正确')
        snapshot = calculation.summary_text()
        calculation.target_input.setText('128')
        self.require(calculation.summary_text() == snapshot, '摘要混入尚未计算的输入')
        self.checks.append('calculation_summary_snapshot')
        tools = self.window.address_tools_page
        self.require(not tools.copy_formats_action.isEnabled(), '未转换时应禁用格式复制')
        tools.address_input.setText('::ffff:192.0.2.1')
        tools.convert()
        self.require(tools.formats.expanded == '0000:0000:0000:0000:0000:ffff:c000:0201', '映射地址展开不完整')
        self.require(len(tools.formats.binary) == 128, '二进制位数不正确')
        tools.network_a_input.setText('::/0')
        tools.network_b_input.setText('::/0')
        tools.analyze()
        self.require(tools.relation.overlap_count == 2**128, '最大空间重叠数量不正确')
        tools.network_a_input.setText('::/127')
        tools.network_b_input.setText('::2/128')
        tools.analyze()
        self.require(tools.relation.kind == 'adjacent', '不同前缀相邻判断不正确')
        tools.network_b_input.setText('bad')
        tools.analyze()
        self.require(not tools.copy_relation_action.isEnabled(), '非法分析后未禁用复制')
        tools.network_a_input.setText('::/126')
        tools.network_b_input.setText('::1/128')
        tools.analyze()
        tools.relation_category.setCurrentIndex(tools.relation_category.findData('a_only'))
        tools.relation_cidr_copy.click()
        self.require(self.application.clipboard().text() == '::/128\n::2/127',
                     'Two-network difference CIDRs are not exact')
        tools.network_b_input.setText('bad')
        self.require(not tools.relation_cidr_copy.isEnabled(), 'Edited relation retained CIDR output')
        self.checks.append('two_network_exact_cidr_sets_and_copy_invalidation')
        tools.network_a_input.setText(DEFAULT_NETWORK)
        tools.network_b_input.setText('2026:1015:abcd::/64')
        tools.analyze()
        self.require(tools.relation.kind == 'a_contains_b', '包含方向不正确')
        self.checks.append('address_formats_and_network_relations')
        reverse = tools.reverse_dns_panel
        reverse.inputs['address'].setText('2001:db8::1')
        self.require(reverse.run(), 'Reverse DNS conversion failed')
        name = reverse.result.name
        reverse.inputs['address'].setText(name.upper()+'.')
        self.require(reverse.result is None and reverse.run()
                     and str(reverse.result.address) == '2001:db8::1', 'Reverse DNS round trip failed')
        reverse.inputs['address'].setText('*.ip6.arpa')
        self.require(not reverse.run() and not reverse.copy_result_action.isEnabled(), 'Invalid reverse zone retained output')
        self.checks.append('reverse_dns_roundtrip_and_input_invalidation')
        offset = tools.offset_panel
        offset.inputs['address'].setText('::1')
        offset.inputs['offset'].setText('1')
        offset.inputs['network'].setText('::/126')
        self.require(offset.run() and str(offset.result.address) == '::2', 'Address offset calculation failed')
        offset.inputs['offset'].setText('3')
        self.require(offset.result is None and not offset.run()
                     and not offset.copy_result_action.isEnabled(), 'Network boundary allowed stale offset')
        self.checks.append('address_offset_exact_math_network_bounds_and_invalidation')
        nat64 = tools.nat64_panel
        nat64.inputs['prefix'].setText('64:ff9b::/96')
        nat64.inputs['address'].setText('192.0.2.33')
        self.require(nat64.run() and str(nat64.result.address) == '64:ff9b::c000:221', 'NAT64 embedding failed')
        nat64.mode.setCurrentIndex(1)
        self.require(nat64.result is None and not nat64.copy_result_action.isEnabled(), 'NAT64 mode change retained output')
        nat64.inputs['address'].setText('64:ff9b::c000:221')
        self.require(nat64.run() and str(nat64.result.address) == '192.0.2.33', 'NAT64 extraction failed')
        nat64.inputs['address'].setText('2001:db8::1')
        self.require(not nat64.run() and not nat64.copy_result_action.isEnabled(), 'NAT64 invalid input retained output')
        self.checks.append('nat64_bidirectional_conversion_and_invalidation')
        demand = tools.prefix_demand_panel
        demand.inputs['count'].setText('300')
        demand.inputs['target'].setText('64')
        demand.inputs['reserve'].setText('10')
        self.require(demand.run() and demand.result.required == 330
                     and demand.result.minimum_prefix == 55 and demand.result.aligned_prefix == 52,
                     'Demand prefix sizing failed')
        demand.inputs['count'].setText('bad')
        self.require(demand.result is None and not demand.run() and not demand.save_button.isEnabled(),
                     'Edited demand retained output')
        zones = tools.reverse_zones_panel
        zones.inputs['network'].setText('2001:db8:abcd::/57')
        self.require(zones.run() and len(zones.result.zones) == 8
                     and all(n.prefixlen == 60 for n in zones.result.networks), 'Reverse-zone partition failed')
        zones.inputs['network'].setText('bad')
        self.require(zones.result is None and not zones.run() and not zones.save_button.isEnabled(),
                     'Edited reverse-zone input retained output')
        self.checks.append('prefix_demand_and_reverse_zones_exact_bounds_and_invalidation')
        sites = tools.site_prefix_panel
        sites.inputs['network'].setText('2001:db8:abcd::/48')
        sites.inputs['count'].setText('16')
        self.require(sites.run() and sites.result.options[1].capacity == 16
                     and str(sites.result.options[1].last) == '2001:db8:abcd:f000::/52',
                     'Site prefix comparison failed')
        sites.inputs['count'].setText('0')
        self.require(not sites.run() and not sites.save_button.isEnabled(), 'Stale site report retained')
        self.checks.append('site_prefix_comparison_exact_ranges_and_invalidation')
        pref64 = tools.pref64_discovery_panel
        pref64.inputs['samples'].setPlainText('64:ff9b::c000:aa\n64:ff9b::c000:ab')
        self.require(pref64.run() and pref64.result.prefix_text() == '64:ff9b::/96'
                     and len(pref64.result.candidates[0].evidence) == 2, 'Offline Pref64 samples failed')
        pref64.inputs['samples'].setPlainText('2001:db8::1')
        self.require(pref64.result is None and pref64.run() and not pref64.copy_prefixes_action.isEnabled(),
                     'Unmatched Pref64 sample retained candidate output')
        self.checks.append('offline_pref64_candidates_and_output_invalidation')
        batch = tools.nat64_batch_panel
        batch.inputs['addresses'].setPlainText('192.0.2.33\n198.51.100.7')
        self.require(batch.run() and batch.result.address_text() == '64:ff9b::c000:221\n64:ff9b::c633:6407',
                     'Batch NAT64 addresses failed')
        batch.inputs['addresses'].setPlainText('192.0.2.33\nbad')
        self.require(batch.result is None and not batch.run() and not batch.save_button.isEnabled(),
                     'Batch NAT64 error retained partial output')
        self.checks.append('nat64_batch_exact_lines_and_all_or_nothing_invalidation')
        ula = tools.ula_panel
        ula.inputs['prefix'].setText('fd12:3456:789a::/48')
        ula.inputs['subnet_id'].setText('ffff')
        self.require(ula.run() and str(ula.result.subnet) == 'fd12:3456:789a:ffff::/64', 'ULA subnet ID failed')
        ula.inputs['subnet_id'].setText('10000')
        self.require(ula.result is None and not ula.run() and not ula.copy_result_action.isEnabled(),
                     'ULA invalid ID retained output')
        self.checks.append('ula_subnet_id_exact_bounds_and_invalidation')
        from ui.tool_catalog import TOOLS
        for key,label,group,icon in TOOLS:
            self.window.navigate(2,key)
            self.require([name for name,panel in tools.tool_sections.items() if panel.isVisible()]==[key],
                         'Sidebar did not show exactly one tool')
        self.window.navigation.search.setText('NAT64')
        self.require(len(self.window.navigation.matches)==3,'Sidebar group search failed')
        self.window.navigation.search.clear()
        self.checks.append('sidebar_single_tool_navigation_search_and_state_preservation')
        from services.tool_workspace_storage import save_workspace,load_workspace
        controller=self.window.tool_workspace_controller
        controller.name.setText('Self-check tools')
        tools.ula_panel.inputs['subnet_id'].setText('00ab')
        self.window.navigate(2,'ula')
        workspace=controller.snapshot()
        tool_path=self.directory/'tools.json'
        save_workspace(tool_path,workspace)
        tools.ula_panel.inputs['subnet_id'].setText('ffff')
        controller.apply(load_workspace(tool_path))
        self.require(controller.snapshot()==workspace and tools.ula_panel.result is None,
                     'Tool workspace did not restore literal inputs without results')
        controller.name.clear()
        controller.saved_document=controller.document()
        self.checks.append('tool_workspace_literal_inputs_restore_and_result_invalidation')
        tools.convert()
        tools.analyze()



        from services.plan_storage import save_plan, load_plan
        calculation.target_input.setText('64')
        plan = self.window.plan_controller.snapshot()
        path = self.directory/'计算方案.json'
        save_plan(path, plan)
        restored = load_plan(path)
        self.require(restored == plan, '方案 JSON 往返不一致')
        self.window.plan_controller.apply(restored)
        self.require(self.window.result.subnet_count == 65536, '方案恢复计算不正确')
        self.checks.append('plan_save_and_restore_with_unicode_path')
        self.require(self.window.plan_controller.open_path(path), '共用方案导入入口失败')
        self.require(self.window.plan_controller.snapshot()==restored, '共用导入入口未恢复方案状态')
        # 自检只读临时方案，不触发桌面拖放或用户确认。
        self.window.plan_controller.path=None
        self.window.plan_controller.saved_document=None
        from PyQt6.QtCore import QCoreApplication
        self.require('全选' in QCoreApplication.translate('QLineEdit','Select All'), '缺少 Qt 中文标准菜单')
        self.require(resource_path('assets/qtbase_zh_CN.qm').is_file(), '缺少内置中文翻译')
        calculation.target_input.setText('47')
        self.window.calculate()
        self.require(calculation.target_input.property('invalid'), '目标前缀错误缺少红框')
        self.require(self.window.feedback.text().startswith('⚠'), '错误缺少警示标识')
        self.require(self.window.feedback.property('severity')=='error', '错误提示状态不正确')
        calculation.target_input.setText('64')
        self.require(not calculation.target_input.property('invalid'), '编辑后红框未清除')
        self.window.calculate()
        self.checks.append('shared_plan_import_chinese_catalog_and_input_error_recovery')

        self.checks.append('default_calculation_and_resources')
        from core.file_commit import SaveConflict
        from core.subnet_export import export_all
        from ipaddress import IPv6Network
        destination=self.directory/'collision.txt'
        def concurrent_write(done,total):
            destination.write_text('external writer',encoding='utf-8')
        try:
            export_all(destination,IPv6Network('::/126'),128,'txt',progress=concurrent_write)
        except SaveConflict as exc:
            self.require(destination.read_text()=='external writer','Conflicting destination was overwritten')
            self.require(exc.recovery.read_text()=='::/128\n::1/128\n::2/128\n::3/128\n','Complete export recovery missing')
        else:
            raise AssertionError('Save conflict was not detected')
        self.checks.append('save_conflict_preserves_other_writer_and_complete_output')
        from unittest.mock import patch
        from services.project_storage import save_project
        from core.planning_project import PlanningProject
        from ui.standard_dialogs import QMessageBox
        project = PlanningProject('# preserved comment\n::/128', '::/0', '128', '2', 4)
        project_path = self.directory/'规划项目.json'
        save_project(project_path, project)
        controller = self.window.subnet_list_page.project_controller
        previous = controller.snapshot()
        self.window.subnet_list_page.editor.setPlainText('# unsaved draft')
        draft = controller.snapshot()
        with patch('ui.project_controller.QMessageBox.question', return_value=QMessageBox.StandardButton.Cancel):
            self.require(not controller.confirm_discard(), 'Unsaved draft cancellation failed')
        self.require(controller.snapshot() == draft, 'Unsaved confirmation changed inputs')
        self.checks.append('planning_unsaved_cancel_preserves_draft')
        self.window.subnet_list_page.editor.setPlainText(previous.text)
        controller.saved = previous
        with patch('ui.project_controller.QFileDialog.getOpenFileName', return_value=(str(project_path), '')), patch('ui.project_controller.QMessageBox.question', return_value=QMessageBox.StandardButton.Yes):
            self.require(controller.open(), 'Planning project restore failed')
        self.require(controller.snapshot() == project, 'Planning inputs changed during round trip')
        self.require(self.window.subnet_list_page.planning.free_result is None, 'Stale planning result retained')
        list_page = self.window.subnet_list_page
        list_page.editor.setPlainText(previous.text)
        list_page.planning.parent_input.setText(previous.parent)
        list_page.planning.allocation.prefix_input.setText(previous.prefix)
        list_page.planning.allocation.count_input.setText(previous.count)
        list_page.result_tabs.setCurrentIndex(previous.tab)
        controller.path = controller.saved = None
        controller.label.setText(tx('规划项目：未保存'))
        self.checks.append('planning_project_inputs_restore_without_stale_results')

        from ui.list_inspection_dialog import ListInspectionDialog
        inspection = ListInspectionDialog(list_page)
        inspection.lookup.source = '::/0\n::/127'
        inspection.lookup.input.setText('::1')
        self.require(inspection.lookup.run(), 'Membership lookup failed')
        self.require(len(inspection.lookup.result.matches) == 2, 'Membership omitted a containing network')
        self.require(inspection.lookup.cidr_output.as_text() == '::/127\n::/0', 'Membership CIDR output incorrect')
        self.checks.append('membership_cidr_output_preserves_containment')
        self.checks.append('list_address_membership_preserves_all_matches')
        inspection.comparison.source = '::/127'
        inspection.comparison.input.setPlainText('::1/128\n::2/128')
        self.require(inspection.comparison.run(), 'Coverage comparison failed')
        result = inspection.comparison.result
        self.require(result.added == ((2, 2),) and result.removed == ((0, 0),), 'Coverage delta incorrect')
        for index, expected in [(0, '::2/128'), (1, '::/128'), (2, '::1/128')]:
            inspection.comparison.category.setCurrentIndex(index)
            self.require(inspection.comparison.cidr_output.as_text() == expected, 'Coverage CIDR category incorrect')
        self.checks.append('coverage_cidr_categories_exact_and_importable')
        inspection.comparison.input.setPlainText('::/0')
        self.require(inspection.comparison.result is None, 'Edited comparison retained stale result')
        inspection.capacity.source = '::/128\n::3/128'
        inspection.capacity.input.setText('::/126')
        self.require(inspection.capacity.run(), 'Capacity overview failed')
        capacity = inspection.capacity.result
        self.require(capacity.rows[1].capacity == 0 and capacity.rows[1].fragmented_addresses == 2,
                     'Capacity ignored address alignment')
        self.require(str(capacity.largest) == '::1/128', 'Largest free subnet incorrect')
        inspection.capacity.input.setText('::/0')
        self.require(inspection.capacity.result is None, 'Edited parent retained stale capacity')
        self.checks.append('free_capacity_all_prefixes_alignment_and_invalidation')
        inspection.availability.source = '::/128\n::3/128'
        inspection.availability.input.setText('::/126')
        self.require(inspection.availability.run(), 'Candidate availability failed')
        candidate = inspection.availability.result
        self.require(len(candidate.conflicts) == 2 and candidate.occupied == ((0, 0), (3, 3)),
                     'Candidate conflict clipping failed')
        self.require(inspection.availability.cidr_output.as_text() == '::1/128\n::2/128',
                     'Candidate available CIDRs incorrect')
        inspection.availability.input.setText('::/127')
        self.require(inspection.availability.result is None, 'Edited candidate retained stale output')
        self.checks.append('candidate_network_availability_conflicts_exact_cidrs_and_invalidation')
        inspection.batch_availability.source = '::/127'
        inspection.batch_availability.input.setPlainText('::/126\n::4/126\n::4/126')
        self.require(inspection.batch_availability.run(), 'Batch availability failed')
        batch = inspection.batch_availability.result
        self.require([e.occupied for e in batch.entries] == [2, 0, 0], 'Batch occupancy incorrect')
        self.require([e.overlaps for e in batch.entries] == [0, 1, 1], 'Batch candidate overlap incorrect')
        self.require(batch.cidr_output('free_candidates').as_text() == '::4/126', 'Batch free CIDRs incorrect')
        self.require(batch.cidr_output('partial_candidates').as_text() == '::/126', 'Partial candidate boundary changed')
        self.require(batch.cidr_output('occupied_candidates').count == 0, 'Empty occupied category incorrect')
        self.require(batch.cidr_output('all_candidates').as_text() == '::/126\n::4/126', 'All candidate order changed')
        report_snapshot = inspection.batch_availability.report.toPlainText()
        inspection.batch_availability.category.setCurrentIndex(1)
        self.require(inspection.batch_availability.cidr_output.as_text() == '::/126', 'Category UI output incorrect')
        self.require(inspection.batch_availability.report.toPlainText() == report_snapshot, 'Category changed full report')
        self.checks.append('batch_candidate_status_categories_preserve_whole_networks_and_report')
        detail = inspection.batch_availability.open_detail()
        self.require(detail.panel.result.network.prefixlen == 126, 'Batch detail candidate mismatch')
        self.require(detail.panel.result.occupied == ((0, 1),), 'Batch detail baseline mismatch')
        self.require(detail.panel.cidr_output.as_text() == '::2/127', 'Batch detail free CIDRs incorrect')
        detail.last_button.click()
        self.require([m.ordinal for m in detail.panel.overlap_result.matches] == [2],
                     'Candidate overlap details lost the duplicate source candidate')
        self.require(detail.panel.overlap_result.matches[0].intersection.num_addresses == 4,
                     'Candidate overlap intersection capacity is incorrect')
        self.checks.append('candidate_overlap_sources_exact_intersections_and_original_ordinals')
        self.require(detail.ordinal == 3 and inspection.batch_availability.detail_index.value() == 3,
                     'Batch detail last navigation did not synchronize')
        self.require(not detail.last_button.isEnabled(), 'Last candidate allowed boundary navigation')
        detail.first_button.click()
        detail.index_input.setText('2')
        detail.jump_button.click()
        self.require(detail.ordinal == 2 and detail.panel.input.text() == '::4/126',
                     'Batch detail index jump failed')
        detail.first_button.click()
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('free_candidates'))
        self.require(detail.ordinals == (2, 3) and detail.ordinal == 2,
                     'Filtered details lost original candidate numbers')
        detail.next_button.click()
        self.require(detail.ordinal == 3, 'Filtered duplicate candidate was skipped')
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('occupied_candidates'))
        self.require(detail.panel.result is None and not detail.jump_button.isEnabled(),
                     'Empty detail filter retained old output')
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('all_candidates'))
        self.require(detail.ordinal == 1 and detail.panel.result is not None,
                     'Empty detail filter did not recover')
        self.checks.append('batch_candidate_detail_filter_original_ordinals_empty_recovery')
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('free_candidates'))
        detail.copy_range_action.trigger()
        self.require(self.application.clipboard().text() == display(batch.range_as_text('free_candidates')),
                     'Filtered range report copy did not preserve all matching records')
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('occupied_candidates'))
        self.require(not detail.range_report_button.isEnabled(), 'Empty range report remained enabled')
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('all_candidates'))
        self.checks.append('batch_range_report_preserves_records_and_empty_output_disabled')
        import csv
        import io
        csv_rows = list(csv.reader(io.StringIO(batch.range_as_csv('free_candidates', display).lstrip('\ufeff'))))
        self.require(len(csv_rows) == 3 and [row[0] for row in csv_rows[1:]] == ['2', '3']
                     and all(row[6] == '4' for row in csv_rows[1:]), 'CSV changed exact candidate records')
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('occupied_candidates'))
        self.require(not detail.save_range_csv_action.isEnabled(), 'Empty range CSV remained enabled')
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('all_candidates'))
        self.checks.append('batch_csv_exact_values_localized_rows_and_empty_output')
        import zipfile
        from core.batch_availability import check_batch_availability
        xlsx = check_batch_availability('', '::/0').range_as_xlsx('all_candidates', display)
        with zipfile.ZipFile(io.BytesIO(xlsx)) as workbook:
            xml = workbook.read('xl/worksheets/sheet1.xml').decode('utf-8')
        self.require('r="G2" s="2" t="inlineStr"' in xml and str(2**128) in xml
                     and '<autoFilter ref="A1:I2"' in xml, 'Excel lost exact count cells or filtering')
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('occupied_candidates'))
        self.require(not detail.save_range_xlsx_action.isEnabled(), 'Empty range Excel remained enabled')
        detail.browse_filter.setCurrentIndex(detail.browse_filter.findData('all_candidates'))
        self.checks.append('batch_excel_exact_text_counts_and_empty_output')
        detail.overlap_filter.setCurrentIndex(detail.overlap_filter.findData('with_overlap'))
        self.require(detail.ordinals == (2, 3), 'Candidate overlap filter lost original duplicates')
        detail.overlap_filter.setCurrentIndex(detail.overlap_filter.findData('without_overlap'))
        self.require(detail.ordinals == (1,), 'Non-overlap filter used baseline availability')
        self.checks.append('candidate_overlap_filter_matches_original_records')
        detail.reset_filters()
        detail.search_input.setText('::4')
        self.require(not detail.range_current() and detail.panel.result is None,
                     'Pending search retained stale output')
        detail.apply_browse_filter()
        self.require(detail.ordinals == (2, 3), 'Keyword search lost original records')
        detail.reset_filters()
        self.require(detail.ordinals == (1, 2, 3) and not detail.search_timer.isActive(),
                     'Reset did not restore all original candidates')
        self.checks.append('candidate_keyword_debounce_reset_and_output_invalidation')
        detail.resize(600, 460)
        self.application.processEvents()
        self.require(detail.panel.report.height() >= 120,
                     'Candidate details lost minimum report reading space')
        self.checks.append('candidate_detail_native_minimum_report_space')
        detail.search_mode.setCurrentIndex(detail.search_mode.findData('address'))
        detail.search_input.setText('::2')
        detail.apply_browse_filter()
        self.require(detail.ordinals == (1,), 'Address membership query failed')
        detail.search_mode.setCurrentIndex(detail.search_mode.findData('network'))
        detail.search_input.setText('::6/127')
        detail.apply_browse_filter()
        self.require(detail.ordinals == (2, 3), 'CIDR overlap query lost duplicate candidates')
        self.checks.append('candidate_structured_address_and_network_queries')
        detail.copy_range_cidrs_action.trigger()
        self.require(self.application.clipboard().text() == '::4/126', 'Filtered CIDRs were not normalized/deduplicated')
        detail.search_input.setText('invalid')
        detail.apply_browse_filter()
        self.require(not detail.copy_range_cidrs_action.isEnabled() and not detail.save_range_cidrs_action.isEnabled(),
                     'Invalid query retained CIDR output')
        detail.reset_filters()
        self.checks.append('candidate_filtered_cidr_copy_and_empty_output')
        detail.first_button.click()
        inspection.batch_availability.detail_index.setValue(2)
        self.require(detail.panel.result is None, 'Changed candidate retained stale detail')
        self.checks.append('batch_candidate_details_snapshot_conflicts_and_invalidation')
        imported = self.directory/'candidates.txt'
        imported.write_text('# candidates\n::3/126\n::4/126', encoding='utf-8')
        from ui.standard_dialogs import QMessageBox as StandardBox
        with patch('ui.list_inspection_dialog.QFileDialog.getOpenFileName', return_value=(str(imported), '')), \
                patch('ui.list_inspection_dialog.QMessageBox.question', return_value=StandardBox.StandardButton.Yes):
            self.require(inspection.batch_availability.import_file(), 'Batch candidate import failed')
        self.require(inspection.batch_availability.result is None, 'Import retained old batch report')
        self.require(inspection.batch_availability.value() == imported.read_text(encoding='utf-8'), 'Imported candidate text changed')
        self.checks.append('batch_candidate_import_text_only_and_result_invalidation')
        from services.input_files import read_input_file
        try:
            read_input_file(self.directory, 1024, 'limit')
        except InputError:
            pass
        else:
            raise AssertionError('Special import path was accepted')
        self.checks.append('ordinary_file_import_rejects_special_paths')
        from ui.text_safety import literal_tooltip
        from PyQt6.QtGui import QTextDocument
        document = QTextDocument()
        payload = '<img src="file:///not-loaded.png"> & <b>literal</b>'
        document.setHtml(literal_tooltip(payload))
        self.require(document.toPlainText() == payload, 'Tooltip interpreted imported markup')
        self.checks.append('literal_tooltips_preserve_untrusted_markup')
        inspection.batch_availability.input.setPlainText('::/0')
        self.require(inspection.batch_availability.result is None, 'Batch stale result retained')
        self.checks.append('batch_availability_independent_candidates_overlap_and_invalidation')
        inspection.deleteLater()
        self.checks.append('list_coverage_comparison_exact_delta_and_invalidation')


        self.window.calculation_page.network_input.setText('::/0')
        self.window.calculation_page.target_input.setText('128')
        self.window.calculate()
        page.show_page(page.total_pages)
        self.require(page.model.records[-1] == (2**128, 'ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff/128'),
                     '最大 IPv6 结果末页不正确')
        self.require(page.model.rowCount() <= 200, '表格超出单页记录上限')
        self.require(f'可划分子网数：{2**128:,}' in calculation.summary_text(), '摘要最大整数丢失精度')
        self.checks.append('maximum_ipv6_space_and_last_page')
        self.window.calculation_page.network_input.setText(DEFAULT_NETWORK)
        self.window.calculation_page.target_input.setText('64')
        self.window.calculate()
        panel=self.window.address_tools_page.range_panel
        panel.start_input.setText('::1');panel.end_input.setText('::ff');panel.convert()
        self.require(panel.result.address_count==255,'Range address count mismatch')
        self.require(sum(n.num_addresses for n in panel.result.cidrs)==255,'Range coverage mismatch')
        original=panel.result
        self.application.language_manager.apply('en_US',persist=False)
        self.require(panel.result is original and 'CIDRs:' in panel.summary.text(),'Range state/translation mismatch')
        self.application.language_manager.apply('zh_CN',persist=False)
        panel.start_input.setText('2026:1015:abcd::1');panel.end_input.setText('2026:1015:abcd::ff')
        self.checks.append('address_range_exact_coverage_and_bilingual_state')
        self.check_language_state()
        self.check_file_metadata_language()
        self.schedule(self.start_list_check)

    def check_file_metadata_language(self):
        from ui.standard_dialogs import QFileDialog
        folder=self.directory/'FolderTypeCheck'
        folder.mkdir()
        dialog=QFileDialog(self.window)
        try:
            dialog.setDirectory(str(self.directory))
            proxy=dialog.file_types
            original=proxy.sourceModel().index(str(folder))
            self.require(original.isValid(),'Folder index missing')
            index=proxy.mapFromSource(original.siblingAtColumn(2))
            self.require(proxy.data(index)=='文件夹','Chinese folder type missing')
            self.application.language_manager.apply('en_US',persist=False)
            self.require(proxy.data(index)=='Folder','English folder type missing')
            about=self.window.about_dialog
            about.license_selector.setCurrentIndex(0)
            self.require('Third-Party Components' in about.licenses.toPlainText(),'English component overview missing')
            self.require(not any('\u4e00'<=c<='\u9fff' for c in about.licenses.toPlainText()),'Chinese text in English overview')
            self.checks.append('file_metadata_and_component_overview_follow_language')
        finally:
            self.application.language_manager.apply('zh_CN',persist=False)
            dialog.deleteLater()

    def check_language_state(self):
        manager=self.application.language_manager
        page=self.window.results_page
        page.select_index(104)
        before=self.window.plan_controller.snapshot()
        result=self.window.result
        about=self.window.about_dialog
        about.tabs.setCurrentIndex(2)
        about.license_selector.setCurrentIndex(1)
        original=about.licenses.toPlainText()
        manager.apply('en_US',persist=False)
        self.require(self.window.tabs.tabText(0)=='Calculation','English tab missing')
        self.require('IPv6 Subnet Calculator' in self.window.windowTitle(),'English title missing')
        self.require(self.window.plan_controller.snapshot()==before,'Language switch changed calculation view')
        self.require(self.window.result is result,'Language switch recalculated result')
        self.require(about.tabs.currentIndex()==2 and about.license_selector.currentIndex()==1,'Language switch changed About selection')
        self.require(about.licenses.toPlainText()==original,'License original changed')
        self.require('User Guide' in about.usage.toPlainText(),'English offline guide missing')
        self.require('Runtime Components' in about.information.toPlainText(),'English program information missing')
        manager.apply('zh_TW',persist=False)
        self.require(self.window.tabs.tabText(0)=='子網計算', 'Traditional Chinese tab missing')
        self.require('使用說明' in about.usage.toPlainText(), 'Traditional Chinese offline guide missing')
        self.require(about.licenses.toPlainText()==original, 'License original changed')
        self.require(self.window.result is result, 'Traditional Chinese switch recalculated result')
        manager.apply('zh_CN',persist=False)
        self.require(self.window.tabs.tabText(0)=='子网计算','Chinese restoration missing')
        self.require(self.window.plan_controller.snapshot()==before,'Chinese restoration changed view')
        about.tabs.setCurrentIndex(0)
        about.license_selector.setCurrentIndex(0)
        page.clear_selection()
        self.checks.append('bilingual_live_switch_preserves_calculation_view_and_license_originals')

    def start_list_check(self):
        from services.subnet_list_service import load_subnet_list
        path = self.directory/'已有子网清单.txt'
        path.write_text('# 示例\n2026:1015:abcd::/48\n2026:1015:abcd:1::/64\n'
                        '2026:1015:abcd:1::1/64\n2026:1015:abcd:2::/64\nbad', encoding='utf-8-sig')
        page = self.window.subnet_list_page
        page.editor.setPlainText(load_subnet_list(path))
        page.service.completed.connect(self.completed_list_check)
        self.phase = 'list_check'
        page.analyze()

    def completed_list_check(self, outcome):
        if self.error:
            self.finish()
            return
        try:
            kind, result = outcome
            page = self.window.subnet_list_page
            if self.phase == 'list_check':
                self.require(kind == 'ok', '清单后台检查失败：'+str(result))
                self.require((result.valid_count, result.error_count) == (4, 1), '清单逐行校验不正确')
                self.require((result.duplicate_pairs, result.containment_pairs, result.adjacent_pairs) == (1,3,2),
                             '清单关系统计不正确')
                self.require(page.record_model.rowCount() == 5, '清单结果模型不完整')
                self.require(len(result.normalized_text().splitlines()) == 3, '清单去重不正确')
                self.checks.append('subnet_list_unicode_import_and_background_relations')
                from services.text_output import save_text_atomic
                from services.language_service import display
                self.require(page.output_controller.actions['networks'].isEnabled(),'List output action disabled')
                text_path=self.directory/'有效清单.txt'
                save_text_atomic(text_path,str(result.normalized_text())+'\n')
                self.require(len(text_path.read_text(encoding='utf-8').splitlines())==3,'Saved CIDR count mismatch')
                self.application.language_manager.apply('en_US',persist=False)
                report_path=self.directory/'检查报告.txt'
                save_text_atomic(report_path,display(result.as_text()))
                self.require('IPv6 Subnet List Check Report' in report_path.read_text(encoding='utf-8'),'English saved report missing')
                self.application.language_manager.apply('zh_CN',persist=False)
                self.checks.append('list_txt_output_and_localized_report')
                self.phase = 'planning_free'
                page.editor.setPlainText('::/127\n::2/127')
                page.planning.parent_input.setText('::/124')
                page.start_planning('free')
            elif self.phase == 'planning_free':
                self.require(kind == 'ok', '后台空闲空间计算失败：'+str(result))
                self.require(result.occupied_addresses == 4 and result.free_addresses == 12, '空闲容量不正确')
                self.require(result.cidr_text() == '::4/126\n::8/125', '空闲 CIDR 覆盖不正确')
                self.require(page.planning.copy_free_button.isEnabled(), '完整空闲结果无法复制')
                self.checks.append('parent_free_space_exact_union_and_difference')
                allocation=page.planning.allocation
                allocation.prefix_input.setText('126');allocation.count_input.setText('2')
                allocation.generate()
                suggested=allocation.result
                self.require(suggested.capacity==3 and suggested.cidr_text()=='::4/126\n::8/126','Allocation alignment or count mismatch')
                self.application.language_manager.apply('en_US',persist=False)
                from services.language_service import display
                self.require('Total available subnets: 3' in display(suggested.as_text()),'English allocation report missing')
                self.require(allocation.result is suggested and page.editor.toPlainText()=='::/127\n::2/127','Language switch changed allocation state')
                self.application.language_manager.apply('zh_CN',persist=False)
                self.checks.append('aligned_allocation_exact_capacity_bilingual_snapshot')
                self.phase = 'planning_mixed_allocation'
                allocation.mode.setCurrentIndex(1)
                allocation.demand_input.setPlainText('/128 2 Hosts\n/126 1 Site')
                allocation.generate()
            elif self.phase == 'planning_mixed_allocation':
                from services.language_service import display
                allocation = page.planning.allocation
                self.require(kind == 'ok' and allocation.result is result, 'Mixed allocation did not complete')
                self.require(result.cidr_text() == '::8/128\n::9/128\n::4/126', 'Mixed allocation order or alignment mismatch')
                self.require(result.remaining_addresses == 6, 'Mixed allocation capacity mismatch')
                self.application.language_manager.apply('en_US', persist=False)
                self.require('IPv6 Multi-size Subnet Allocation Report' in display(result.as_text()), 'English mixed allocation report missing')
                self.application.language_manager.apply('zh_CN', persist=False)
                allocation.demand_input.clear()
                self.require(allocation.result is None and not allocation.append_button.isEnabled(), 'Stale mixed allocation output retained')
                allocation.mode.setCurrentIndex(0)
                self.checks.append('mixed_allocation_order_capacity_and_output_invalidation')
                self.phase = 'planning_aggregate'
                page.start_planning('aggregate')
            elif self.phase == 'planning_aggregate':
                self.require(kind == 'ok', '后台 CIDR 整理失败：'+str(result))
                self.require(result.cidr_text() == '::/126' and result.address_count == 4, 'CIDR 等价整理不正确')
                self.require(page.editor.toPlainText() == '::/127\n::2/127', 'CIDR 整理改写了原始输入')
                self.checks.append('cidr_aggregation_preserves_coverage_and_input')
                from services.text_output import save_text_atomic
                self.require(page.output_controller.actions['aggregate_cidrs'].isEnabled(),'Planning output action disabled')
                self.require(page.planning.send_aggregate_button.isEnabled(),'Planning transfer disabled')
                output=self.directory/'整理结果.txt'
                save_text_atomic(output,str(result.cidr_text())+'\n')
                self.require(output.read_text(encoding='utf-8')=='::/126\n','Planning TXT mismatch')
                self.checks.append('planning_txt_output_and_transfer_actions')
                self.phase = 'list_cancel'
                page.editor.setPlainText('\n'.join(['::/0']*5000))
                page.analyze()
                page.cancel()
            else:
                self.require(kind == 'cancel', '清单取消未返回取消状态')
                self.require(page.analysis is None, '清单取消后显示了未完成结果')
                self.require(len(page.editor.toPlainText().splitlines()) == 5000, '清单取消丢失输入')
                page.editor.clear()
                self.checks.append('subnet_list_cancel_preserves_input')
                self.schedule(self.navigation_cycle)
        except Exception as exc:
            self.fail(str(exc) or type(exc).__name__)

    def navigation_cycle(self):
        page = self.window.results_page
        step = self.cycle
        if step >= 100:
            self.checks.append('100_navigation_selection_cycles')
            self.start_export('txt')
            return
        page.page_size_combo.setCurrentIndex(step % 4)
        first = 1 + step*311
        page.locator_mode_combo.setCurrentIndex(3)
        page.locator_input.setText(f'{first}-{first+250}')
        page.locate()
        self.require(page.selected_indices() == [first], '定位选择状态不正确')
        self.window.tabs.setCurrentIndex(0)
        self.window.tabs.setCurrentIndex(2)
        self.require(self.window.address_tools_page.relation.kind == 'a_contains_b', '工具结果状态丢失')
        self.window.tabs.setCurrentIndex(1)
        self.require(page.selected_indices() == [first], '切换标签后选择丢失')
        if step % 10 == 0:
            self.application.theme_manager.apply('dark' if step % 20 else 'light', persist=False)
            self.window.resize(900 if step % 20 else 1080, 620 if step % 20 else 800)
        page.clear_selection()
        self.require(page.locator_range == (first, first+250), '清除选择误清除了定位范围')
        page.show_page(page.total_pages)
        self.require(page.model.records[-1][0] == 65536, '末页数据不正确')
        self.cycle += 1
        self.schedule(self.navigation_cycle)

    def start_export(self, fmt):
        self.phase = fmt
        self.phase_started = monotonic()
        self.last_beat = self.phase_started
        filename = '子网结果.'+fmt if fmt != 'cancel' else '取消保留.txt'
        self.current_path = self.directory/filename
        result = calculate('::/0', '128', preview_limit=0)
        if fmt == 'cancel':
            self.current_path.write_bytes(b'original')
            self.service.start(self.current_path, result, 'txt', 1, result.subnet_count)
            QTimer.singleShot(0, self.service.cancel)
        else:
            if fmt == 'xlsx':
                self.application.language_manager.apply('en_US',persist=False)
            self.service.start(self.current_path, result, fmt, 1, 100000 if fmt == 'txt' else 20000)
            if fmt == 'xlsx':
                self.application.language_manager.apply('zh_CN',persist=False)

    def completed_export(self, outcome):
        if self.error:
            self.finish()
            return
        try:
            kind, payload = outcome
            if self.phase == 'cancel':
                self.require(kind == 'cancel', '取消导出未返回取消状态')
                self.require(self.current_path.read_bytes() == b'original', '取消导出覆盖了原文件')
                self.require(not list(self.directory.glob('.ipv6-export-*')), '取消后遗留临时文件')
                self.checks.append('cancel_preserves_original_and_cleans_temporary_file')
                self.finish()
                return
            self.require(kind == 'ok', '后台导出失败：'+str(payload))
            if self.phase == 'txt':
                with self.current_path.open(encoding='utf-8') as stream:
                    rows = sum(1 for _ in stream)
                self.require(rows == 100000, 'TXT 行数不正确')
            else:
                with ZipFile(self.current_path) as archive:
                    self.require(archive.testzip() is None, 'XLSX 压缩包损坏')
                    ns={'x':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
                    # Reviewed XML scope: parses only XLSX XML generated by this self-check
                    book=ElementTree.fromstring(archive.read('xl/workbook.xml'))  # nosec B314
                    self.require(book.find('x:sheets/x:sheet',ns).get('name')=='IPv6 Subnets',
                                 'English sheet name missing')
                    with archive.open('xl/worksheets/sheet1.xml') as header_stream:
                        # Reviewed XML scope: parses only XLSX XML generated by this self-check
                        for _,element in ElementTree.iterparse(header_stream,events=('end',)):  # nosec B314
                            if element.tag.endswith('}row'):
                                headers=[cell.findtext('x:is/x:t',namespaces=ns) for cell in element]
                                self.require(headers==['No.','IPv6 Subnet'],'English export headers missing')
                                break
                    self.checks.append('english_xlsx_headers_and_frozen_export_language')
                    with archive.open('xl/worksheets/sheet1.xml') as stream:
                        rows = 0
                        # Reviewed XML scope: parses only XLSX XML generated by this self-check
                        for _, element in ElementTree.iterparse(stream, events=('end',)):  # nosec B314
                            if element.tag.endswith('}row'):
                                rows += 1
                                element.clear()
                    self.require(rows == 20001, 'XLSX 行数不正确')
            self.checks.append(f'background_{self.phase}_export_with_unicode_path')
            self.schedule(lambda: self.start_export('xlsx' if self.phase == 'txt' else 'cancel'))
        except Exception as exc:
            self.fail(str(exc) or type(exc).__name__)

    def fail(self, message):
        if self.finished:
            return
        self.error = message
        if self.window.subnet_list_page.service.busy:
            self.window.subnet_list_page.cancel()
        if self.service.busy:
            self.service.cancel()
        else:
            self.finish()

    def finish(self):
        if self.finished or self.service.busy or self.window.subnet_list_page.service.busy:
            return
        self.finished = True
        self.timeout.stop()
        self.heartbeat.stop()
        self.window.subnet_list_page.project_controller.saved = self.window.subnet_list_page.project_controller.snapshot()
        self.window.close()
        self.window.deleteLater()
        payload = dict(environment=environment_info(), status='failed' if self.error else 'passed',
                       checks=self.checks, navigation_cycles=self.cycle,
                       elapsed_seconds=round(monotonic()-self.started, 4),
                       event_loop=dict(ticks=len(self.heartbeat_gaps),
                           maximum_observed_gap_ms=round(max(self.heartbeat_gaps, default=0), 3)),
                       background_event_loop={fmt: dict(ticks=len(gaps),
                           maximum_observed_gap_ms=round(max(gaps, default=0), 3))
                           for fmt, gaps in self.export_gaps.items()})
        if self.error:
            payload['error'] = self.error
        try:
            write_report(self.report_path, payload)
        except OSError:
            self.application.exit(2)
            return
        self.application.exit(1 if self.error else 0)


def run_self_check(report_path):
    from app import create_application
    from ui.main_window import MainWindow
    report_path = Path(report_path).resolve()
    try:
        write_report(report_path, dict(status='running', environment=environment_info()))
    except (OSError, ValueError):
        return 2
    with tempfile.TemporaryDirectory(prefix='IPv6校验-') as directory:
        settings = QSettings(str(Path(directory)/'preferences.ini'), QSettings.Format.IniFormat)
        application = create_application([], settings=settings)
        application.setQuitOnLastWindowClosed(False)
        checker = ReleaseCheck(application, MainWindow(), directory, report_path)
        checker.start()
        return application.exec()
