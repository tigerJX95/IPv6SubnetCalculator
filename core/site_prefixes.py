# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Bounded site-prefix comparisons; describe alternatives without enumerating sites."""
from dataclasses import dataclass
from ipaddress import IPv6Network
from core.address_usage import describe_network
from core.candidate_xlsx import table_workbook
from core.ipv6_core import checked_input, InputError
from core.localized_text import text as tx, join_text as jt
from core.prefix_demand import _integer
from core.subnet_allocation import AllocationResult, suggest_subnets
from core.subnet_list import MAX_LIST_RECORDS, validate_list_text

SITE_PREFIXES = (48, 52, 56, 60, 64)


@dataclass(frozen=True)
class SiteOption:
    prefix: int
    capacity: int
    subnets64: int
    first: object = None
    last: object = None


@dataclass(frozen=True)
class SiteComparison:
    network: object
    count: int
    options: tuple

    def as_text(self):
        usage = describe_network(self.network)
        lines = [tx('站点前缀方案对比'), tx('父网段（已规范化）：{0}', self.network),
                 tx('所需站点数量：{0:,}', self.count), tx('地址用途：{0}', usage.name), usage.guidance]
        for option in self.options:
            lines.extend(['', tx('/{0}：容量 {1:,} 个站点；每站点含 {2:,} 个 /64 子网。',
                                 option.prefix, option.capacity, option.subnets64)])
            if not option.capacity:
                lines.append(tx('此前缀比父网段更短，无法从父网段中划分。'))
            elif option.first is None:
                lines.append(tx('容量不足，缺少 {0:,} 个站点前缀。', self.count-option.capacity))
            else:
                lines.append(tx('满足需求；剩余 {0:,} 个站点前缀。', option.capacity-self.count))
                lines.append(tx('本次连续分配范围：{0} → {1}', option.first, option.last))
        lines.append(tx('以上是互斥的规划方案，不可合并视为同时分配；未扣除已占用网段。'))
        lines.append(tx('RFC 6177 不要求所有站点统一使用 /48；请结合实际需求和已获分配的地址空间选择。'))
        return jt('\n', lines)


def compare_site_prefixes(network, count='16'):
    value = checked_input(network, 100, field='network')
    if '/' not in value or '%' in value:
        raise InputError(tx('请输入有效的 IPv6 CIDR，不带区域标识。'), field='network')
    try:
        parent = IPv6Network(value, strict=False)
    except ValueError as exc:
        raise InputError(tx('请输入有效的 IPv6 CIDR，不带区域标识。'), field='network') from exc
    required = _integer(count, 'count', 2**128,
                        tx('站点数量须为 1～2^128 的十进制整数，最多 39 位数字。'), minimum=1)
    options = []
    for prefix in SITE_PREFIXES:
        capacity = 1 << (prefix-parent.prefixlen) if prefix >= parent.prefixlen else 0
        first, last = None, None
        if required <= capacity:
            first = IPv6Network((int(parent.network_address), prefix))
            last = IPv6Network((int(parent.network_address)+(required-1)*(1 << (128-prefix)), prefix))
        options.append(SiteOption(prefix, capacity, 1 << (64-prefix), first, last))
    return SiteComparison(parent, required, tuple(options))


def parse_site_names(text):
    """Keep the user's site order and reject ambiguous rows before allocation."""
    names = {}
    limit = tx('站点清单最多包含 {0:,} 个名称或编号。', MAX_LIST_RECORDS)
    for line, name in validate_list_text(text, allow_empty=True, limit_message=limit):
        if len(name) > 128:
            raise InputError(tx('第 {0} 行的站点名称超过 128 个字符。', line))
        if not name.isprintable():
            raise InputError(tx('第 {0} 行的站点名称含不可显示的字符。', line))
        if name in names:
            raise InputError(tx('第 {0} 行与第 {1} 行的站点名称重复。', line, names[name]))
        names[name] = line
    if not names:
        raise InputError(tx('请每行输入一个站点名称或编号，最多 {0:,} 个。', MAX_LIST_RECORDS))
    return tuple(names)


@dataclass(frozen=True)
class SiteAssignment:
    allocation: AllocationResult
    rows: tuple[tuple[str, str], ...]

    def table_text(self):
        return jt('\n', [tx('站点名称或编号') + '\tCIDR',
                          *(name + '\t' + cidr for name, cidr in self.rows)])

    def as_xlsx(self, render=str):
        return table_workbook((render(tx('站点名称或编号')), 'CIDR'), self.rows,
                              render(tx('站点前缀分配表')), widths=(44, 49))

    def as_text(self):
        return jt('\n', [
            tx('站点前缀分配表'), tx('父网段：{0}', self.allocation.free.parent),
            tx('目标前缀：/{0}', self.allocation.prefix),
            tx('站点数：{0:,}，剩余可分配前缀：{1:,}', len(self.rows), self.allocation.capacity - len(self.rows)),
            '', self.table_text()])


def assign_site_prefixes(free, prefix, names):
    allocation = suggest_subnets(free, prefix, len(names))
    if not allocation.sufficient:
        raise InputError(tx('需要 {0:,} 个站点前缀，可分配 {1:,} 个，还缺 {2:,} 个。',
                            len(names), allocation.capacity, len(names) - allocation.capacity))
    return SiteAssignment(allocation, tuple(zip(names, map(str, allocation.cidrs))))
