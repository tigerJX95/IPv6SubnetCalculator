# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Stable navigation identifiers and localized tool names."""
from core.localized_text import text as tx

GROUPS = {
    'address': tx('地址换算'), 'nat64': tx('NAT64'),
    'dns': tx('DNS'), 'planning': tx('规划与 ULA'),
}
# key, title, group, icon
TOOLS = (
    ('format', tx('IPv6 地址格式转换'), 'address', 'copy'),
    ('relations', tx('双网段关系分析'), 'address', 'swap_networks'),
    ('range', tx('IPv6 地址范围转 CIDR'), 'address', 'view_cidrs'),
    ('offset', tx('IPv6 地址偏移计算'), 'address', 'jump'),
    ('nat64', tx('NAT64 地址换算'), 'nat64', 'calculate'),
    ('nat64_batch', tx('NAT64 批量换算'), 'nat64', 'copy_range'),
    ('pref64_discovery', tx('Pref64 离线识别'), 'nat64', 'locate_small'),
    ('reverse_dns', tx('IPv6 与反向 DNS 互转'), 'dns', 'swap_networks'),
    ('reverse_zones', tx('子网级反向 DNS 区域'), 'dns', 'view_cidrs'),
    ('prefix_demand', tx('按需求反推父前缀'), 'planning', 'calculate'),
    ('site_prefix', tx('站点前缀方案对比'), 'planning', 'aggregate'),
    ('ula', tx('ULA 前缀与子网定位'), 'planning', 'free_space'),
)
