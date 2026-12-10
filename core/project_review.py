# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Review the coverage, CIDR entries and planning inputs in saved projects."""
from dataclasses import dataclass
from ipaddress import IPv6Network
import re
from core.ipv6_core import InputError, calculate
from core.list_inspection import CoverageComparison, compare_record_coverage
from core.localized_text import text as tx, join_text as jt
from core.subnet_planning import _records


@dataclass(frozen=True)
class ProjectReview:
    coverage: CoverageComparison
    added: tuple[IPv6Network, ...]
    removed: tuple[IPv6Network, ...]
    unchanged: int
    changes: tuple

    def as_text(self, baseline_name, candidate_name):
        lines = [
            tx('规划项目变更复核报告'),
            tx('基准项目：{0}', _visible(baseline_name)),
            tx('对比项目：{0}', _visible(candidate_name)), '',
            tx('规划参数变化'), *(self.changes or (tx('无'),)), '',
            tx('规范化 CIDR 条目变化'),
            tx('新增 {0:,} 条，移除 {1:,} 条，相同 {2:,} 条。', len(self.added), len(self.removed), self.unchanged),
            tx('条目比较忽略顺序、重复项和注释。'), '',
            tx('地址覆盖汇总'), *self.coverage.summary_lines(), '',
            tx('新增 CIDR 条目：'), *(list(map(str, self.added)) or [tx('无')]), '',
            tx('移除 CIDR 条目：'), *(list(map(str, self.removed)) or [tx('无')]), '',
            *self.coverage.range_details(),
        ]
        return jt('\n', lines)


def _visible(value):
    return value if value.isprintable() else repr(value)


def _parent_value(value):
    try:
        return str(calculate(value, '128', preview_limit=0).network)
    except InputError:
        return value


def _number_value(value, *, prefix=False):
    digits = value.removeprefix('/') if prefix else value
    if re.fullmatch(r'[0-9]{1,6}', digits):
        number = int(digits)
        if prefix and number <= 128:
            return f'/{number}'
        if not prefix and number > 0:
            return str(number)
    return value


def _parameters(project):
    return (_parent_value(project.parent.strip()),
            _number_value(project.prefix.strip(), prefix=True),
            _number_value(project.count.strip()))


def _read_records(project, side):
    try:
        return _records(project.text, None, allow_empty=True)
    except InputError as exc:
        raise InputError(tx('{0}的清单无法比较：{1}', side, exc.args[0])) from exc


def review_projects(baseline, candidate):
    first = _read_records(baseline, tx('基准项目'))
    second = _read_records(candidate, tx('对比项目'))
    coverage = compare_record_coverage(first, second)
    before = {record.network for record in first}
    after = {record.network for record in second}
    fields = (tx('父网段'), tx('目标前缀'), tx('请求数量'))
    changes = tuple(
        tx('{0}：{1} → {2}', field, _visible(old) if old else tx('未填写'), _visible(new) if new else tx('未填写'))
        for field, old, new in zip(fields, _parameters(baseline), _parameters(candidate)) if old != new
    )
    return ProjectReview(coverage, tuple(sorted(after-before)), tuple(sorted(before-after)),
                         len(after & before), changes)
