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

"""子网导出磁盘占用的参考区间，并非容量保证。"""
from __future__ import annotations
from core.localized_text import text as tx, join_text as jt
from ipaddress import IPv6Address, IPv6Network
from .ipv6_core import validate_subnet_parameters

GIB = 1024 ** 3
MIB = 1024 ** 2
CONFIRM_ROWS = 100_000
WARN_ROWS = 10_000_000
TYPE_CONFIRM_ROWS = 100_000_000
MAX_FILE_BYTES = (1 << 63) - 1


def exceeds_file_limit(count: int, prefix: int) -> bool:
    """Even the shortest TXT line needs ::, a slash, the prefix and LF."""
    return count * (4 + len(str(prefix))) > MAX_FILE_BYTES


def estimate_export_range(network: IPv6Network, prefix: int, fmt: str, count: int, start_index: int = 0) -> tuple[int, int]:
    """在子网序号范围内分布采样，返回近似容量区间。"""
    if fmt not in ('txt', 'xlsx'):
        raise ValueError(tx('导出估算参数无效'))
    return estimate_export_sizes(network, prefix, count, start_index)[fmt]


def estimate_export_sizes(network: IPv6Network, prefix: int, count: int, start_index: int = 0) -> dict[str, tuple[int, int]]:
    """Share one bounded set of address samples across the two format estimates."""
    validate_subnet_parameters(network, prefix)
    total = 1 << (prefix - network.prefixlen)
    if (isinstance(count, bool) or isinstance(start_index, bool) or
            not isinstance(count, int) or not isinstance(start_index, int) or
            count <= 0 or start_index < 0 or start_index + count > total):
        raise ValueError(tx('导出估算参数无效'))

    sample_count = min(128, count)
    denominator = max(sample_count - 1, 1)
    shift = 128 - prefix
    base = int(network.network_address) + (start_index << shift)
    # IPv6 text and the prefix suffix are ASCII. Keep the existing two-byte
    # newline allowance so the disk guard uses the same estimates as before.
    suffix_bytes = len(str(prefix)) + 3
    address_bytes = sum(
        len(str(IPv6Address(base + ((i * (count - 1) // denominator) << shift))))
        for i in range(sample_count)
    )
    average = (suffix_bytes * sample_count + address_bytes) / sample_count
    raw = count * (average + 105)
    return {
        'txt': (int(count * average * 0.8), int(count * average * 1.3) + 1024),
        'xlsx': (1024 + int(raw * 0.05), 4096 + int(raw * 0.30)),
    }


def format_size_range(low: int, high: int) -> str:
    if high < 1024:
        return tx('{0:,}～{1:,} B', low, high)
    if high < 256 * 1024:
        return tx('{0:,.2f}～{1:,.2f} KiB', low / 1024, high / 1024)
    unit, divisor = ('GiB', GIB) if high >= GIB else ('MiB', MIB)
    return tx('{0:,.2f}～{1:,.2f} {2}', low / divisor, high / divisor, unit)
