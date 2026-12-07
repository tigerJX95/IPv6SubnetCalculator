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

"""从完整空闲区间按 CIDR 对齐统计容量并生成有界建议；不枚举地址。"""
from dataclasses import dataclass
from functools import cached_property
from ipaddress import IPv6Network
from itertools import groupby, islice
import re
from core.ipv6_core import InputError
from core.list_inspection import difference
from core.localized_text import text as tx, join_text as jt
from core.subnet_planning import FreeSpaceResult
from core.subnet_list import MAX_LIST_RECORDS, _check_stop, validate_list_text

MAX_ALLOCATION_SUGGESTIONS = MAX_LIST_RECORDS


def _number(value, minimum, maximum, message, field):
    value = str(value).strip()
    if field == 'prefix' and value.startswith('/'):
        value = value[1:]
    if not re.fullmatch(r'[0-9]{1,6}', value):
        raise InputError(message, field=field)
    number = int(value)
    if not minimum <= number <= maximum:
        raise InputError(message, field=field)
    return number


@dataclass(frozen=True)
class AllocationResult:
    free: object
    prefix: int
    requested: int
    capacity: int
    cidrs: tuple

    @property
    def sufficient(self):
        return self.capacity >= self.requested

    def cidr_text(self):
        return jt('\n', map(str, self.cidrs))

    def as_text(self):
        return jt('\n', [tx('IPv6 子网分配建议报告'),
            tx('父网段：{0}', self.free.parent),
            tx('目标前缀：/{0}', self.prefix),
            tx('可分配子网总数：{0:,}', self.capacity),
            tx('请求数量：{0:,}', self.requested),
            tx('建议数量：{0:,}', len(self.cidrs)),
            tx('每个子网地址数：{0:,}', 1 << (128-self.prefix)),
            tx('按地址从小到大选择完整且对齐的空闲子网；请求超过容量时不生成部分建议。'),
            tx('建议尚未占用；追加到清单前请确认用途、授权及实际网络状态。'),
            '', tx('建议 CIDR：'), self.cidr_text()])


def _request(free, prefix, count):
    target = _number(prefix, free.parent.prefixlen, 128,
        tx('目标前缀须为 /{0} 至 /128 的整数。', free.parent.prefixlen), 'prefix')
    requested = _number(count, 1, MAX_ALLOCATION_SUGGESTIONS,
        tx('请求数量须为 1 至 {0:,} 的整数。', MAX_ALLOCATION_SUGGESTIONS), 'count')
    return target, requested


def _aligned_networks(aligned, target, stop=None):
    block = 1 << (128-target)
    for first, available in aligned:
        for index in range(available):
            _check_stop(stop)
            yield IPv6Network((first + index * block, target))


def suggest_subnets(free, prefix, count):
    target, requested = _request(free, prefix, count)
    aligned = aligned_blocks(free.free_ranges, target)
    capacity = sum(available for _, available in aligned)
    suggestions = tuple(islice(_aligned_networks(aligned, target), requested)) if capacity >= requested else ()
    return AllocationResult(free, target, requested, capacity, suggestions)


def aligned_blocks(ranges, prefix, *, stop=None):
    """Return aligned first addresses and counts, without enumerating subnets."""
    block = 1 << (128-prefix)
    aligned = []
    for start, end in ranges:
        _check_stop(stop)
        first = ((start+block-1)//block)*block
        available = max(0, (end-first+1)//block)
        if available:
            aligned.append((first, available))
    return tuple(aligned)


@dataclass(frozen=True)
class AllocationDemand:
    line: int
    prefix: int
    count: int
    purpose: str

    def as_text(self):
        return tx('第 {0} 行：/{1} × {2:,}', self.line, self.prefix, self.count) + (
            tx('｜用途：{0}', self.purpose) if self.purpose else '')


@dataclass(frozen=True)
class AllocationGroup:
    demand: AllocationDemand
    cidrs: tuple[IPv6Network, ...]


@dataclass(frozen=True)
class AllocationShortage:
    demand: AllocationDemand
    capacity: int
    available_addresses: int

    def as_text(self):
        requested_addresses = self.demand.count << (128 - self.demand.prefix)
        reason = (tx('剩余空闲地址总量不足。') if self.available_addresses < requested_addresses
                  else tx('空闲地址总量足够，但完整且对齐的子网不足。'))
        return jt('\n', [tx('第 {0} 行请求 {1:,} 个 /{2}，当前可分配 {3:,} 个。',
                  self.demand.line, self.demand.count, self.demand.prefix, self.capacity), reason])


@dataclass(frozen=True)
class MultiAllocationResult:
    free: FreeSpaceResult
    demands: tuple[AllocationDemand, ...]
    groups: tuple[AllocationGroup, ...] = ()
    shortage: AllocationShortage | None = None

    @cached_property
    def cidrs(self):
        return tuple(network for group in self.groups for network in group.cidrs)

    @property
    def remaining_addresses(self):
        return self.free.free_addresses - sum(network.num_addresses for network in self.cidrs)

    def cidr_text(self):
        return jt('\n', map(str, self.cidrs))

    def as_text(self):
        lines = [tx('IPv6 多规格子网分配报告'), tx('父网段：{0}', self.free.parent),
                 tx('分配前空闲地址数：{0:,}', self.free.free_addresses)]
        if self.shortage is None:
            lines.append(tx('分配后预计空闲地址数：{0:,}', self.remaining_addresses))
        lines.extend(['', tx('分配需求：'), *(demand.as_text() for demand in self.demands)])
        if self.shortage is not None:
            lines.extend(['', self.shortage.as_text(), tx('本批未生成建议。')])
        else:
            lines.extend(['', tx('优先分配地址块较大的网段；同规格按需求行顺序取最低可用地址。'),
                          tx('建议尚未占用；追加到清单前请确认用途、授权及实际网络状态。')])
            for group in self.groups:
                lines.extend(['', group.demand.as_text(), *(str(network) for network in group.cidrs)])
        return jt('\n', lines)


def _allocation_demands(free, text, stop):
    demands = []
    total = 0
    _check_stop(stop)
    for line, value in validate_list_text(text, allow_empty=True):
        _check_stop(stop)
        if len(value) > 200:
            raise InputError(tx('第 {0} 行需求不能超过 200 个字符。', line))
        fields = value.split(maxsplit=2)
        if len(fields) < 2:
            raise InputError(tx('第 {0} 行需要填写前缀和数量。', line))
        try:
            prefix, count = _request(free, *fields[:2])
        except InputError as exc:
            raise InputError(tx('第 {0} 行：{1}', line, exc.args[0])) from exc
        total += count
        if total > MAX_ALLOCATION_SUGGESTIONS:
            raise InputError(tx('请求总数超出 {0:,} 个子网（第 {1} 行）。', MAX_ALLOCATION_SUGGESTIONS, line))
        demands.append(AllocationDemand(line, prefix, count, fields[2] if len(fields) == 3 else ''))
    if not demands:
        raise InputError(tx('请至少填写一行分配需求。'))
    return tuple(demands)


def suggest_mixed_subnets(free, text, *, stop=None):
    """Allocate the largest aligned blocks first; keep results in input order."""
    demands = _allocation_demands(free, text, stop)
    ranges = free.free_ranges
    available_addresses = free.free_addresses
    groups = {}
    by_prefix = groupby(sorted(demands, key=lambda demand: demand.prefix), key=lambda demand: demand.prefix)
    for prefix, same_prefix in by_prefix:
        aligned = aligned_blocks(ranges, prefix, stop=stop)
        capacity = sum(count for _, count in aligned)
        candidates = _aligned_networks(aligned, prefix, stop)
        used = []
        for demand in same_prefix:
            _check_stop(stop)
            if capacity < demand.count:
                return MultiAllocationResult(free, demands, shortage=AllocationShortage(demand, capacity, available_addresses))
            cidrs = tuple(islice(candidates, demand.count))
            groups[demand.line] = AllocationGroup(demand, cidrs)
            used.extend((int(network.network_address), int(network.broadcast_address)) for network in cidrs)
            capacity -= demand.count
            available_addresses -= demand.count << (128 - prefix)
        ranges = difference(ranges, used, stop=stop)
    _check_stop(stop)
    return MultiAllocationResult(free, demands, tuple(groups[demand.line] for demand in demands))
