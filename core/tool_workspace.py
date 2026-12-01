# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Versioned input-only tool workspaces, independent of calculation/planning files."""
from dataclasses import dataclass
from core.ipv6_core import InputError
from core.localized_text import text as tx

FORMAT = 'IPv6SubnetCalculator.ToolWorkspace'
# Limits match editor UTF-16 units; multiline inputs use bounded UTF-8 bytes.
TOOL_FIELDS = {
    'format': {'address': 200},
    'relations': {'network_a': 200, 'network_b': 200},
    'range': {'start': 200, 'end': 200},
    'reverse_dns': {'address': 200},
    'offset': {'address': 200, 'offset': 200, 'network': 200},
    'nat64': {'prefix': 100, 'address': 100, 'extract': bool},
    'prefix_demand': {'count': 100, 'target': 100, 'reserve': 100},
    'reverse_zones': {'network': 100},
    'site_prefix': {'network': 100, 'count': 100},
    'pref64_discovery': {'samples': 'multiline'},
    'nat64_batch': {'prefix': 100, 'addresses': 'multiline', 'extract': bool},
    'ula': {'prefix': 100, 'subnet_id': 100},
}


def _text(value, limit, *, multiline=False):
    if not isinstance(value, str):
        raise InputError(tx('工具方案的名称和输入须为文本。'))
    try:
        encoded = value.encode('utf-8')
        units = len(value.encode('utf-16-le'))//2
    except UnicodeError as exc:
        raise InputError(tx('工具方案包含无效的 Unicode 字符。')) from exc
    if '\0' in value or (not multiline and any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise InputError(tx('工具方案包含不支持的控制字符。'))
    if (multiline and (len(encoded) > 16384 or len(value.splitlines()) > 256)
            or not multiline and units > limit):
        raise InputError(tx('工具方案的名称或输入超过长度限制。'))
    return value


@dataclass(frozen=True)
class ToolWorkspace:
    name: str
    selected_tool: str
    states: tuple

    def parameters(self, key):
        return dict(dict(self.states)[key])

    @property
    def document(self):
        # Navigating is a view change, not an unsaved input edit.
        return self.name, self.states


def workspace_from_payload(payload):
    if not isinstance(payload, dict) or payload.get('format') != FORMAT:
        raise InputError(tx('这不是有效的 IPv6 工具方案文件。'))
    if type(payload.get('version')) is not int or payload['version'] != 1:
        raise InputError(tx('工具方案格式版本不支持。'))
    if set(payload) != {'format', 'version', 'name', 'selected_tool', 'tools'}:
        raise InputError(tx('工具方案字段缺失或包含不支持的字段。'))
    name = _text(payload['name'], 80)
    selected = payload['selected_tool']
    if not isinstance(selected, str) or selected not in TOOL_FIELDS:
        raise InputError(tx('工具方案中的工具编号无效。'))
    tools = payload['tools']
    if not isinstance(tools, dict) or set(tools) != set(TOOL_FIELDS):
        raise InputError(tx('工具方案的工具集合不完整或不受支持。'))
    states = []
    for key, fields in TOOL_FIELDS.items():
        values = tools[key]
        if not isinstance(values, dict) or set(values) != set(fields):
            raise InputError(tx('工具方案的输入字段不完整或不受支持。'))
        for field, limit in fields.items():
            if limit is bool:
                if type(values[field]) is not bool:
                    raise InputError(tx('工具方案的换算方向须为布尔值。'))
            else:
                _text(values[field], limit, multiline=limit == 'multiline')
        states.append((key, tuple((field, values[field]) for field in fields)))
    return ToolWorkspace(name, selected, tuple(states))


def workspace_to_payload(workspace):
    payload = dict(format=FORMAT, version=1, name=workspace.name,
                   selected_tool=workspace.selected_tool,
                   tools={key: dict(values) for key, values in workspace.states})
    workspace_from_payload(payload)
    return payload
