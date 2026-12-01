# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Bounded ordinary-file imports and atomic conflict-protected workspace writes."""
from core.localized_text import text as tx
from core.tool_workspace import workspace_from_payload, workspace_to_payload
from services.plan_storage import _load_document, _save_document

MAX_WORKSPACE_BYTES = 512 * 1024


def load_workspace(path):
    return _load_document(path, workspace_from_payload, MAX_WORKSPACE_BYTES,
                          tx('工具方案超过 512 KiB，无法打开。'))


def save_workspace(path, workspace, *, expected=None):
    return _save_document(path, workspace_to_payload(workspace), MAX_WORKSPACE_BYTES, expected=expected)
