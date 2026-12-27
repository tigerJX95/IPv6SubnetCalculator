# 版本更新 / Release Notes

## V1.47 三语界面修复与导入改进

- 修复英文和繁體中文界面中的简体残留，涉及子网结果表、批量候选序号、导航树和站点前缀分配表的提示或无障碍名称。校对离线帮助、菜单名称与 IPv6 专业术语。
- 拖放计算方案时先检查路径类型。仅接受本地 JSON 方案，拖放网络路径时显示提示。
- Windows EXE 在只读作业中构建和验证。自动追加 Release 附件前，独立发布作业重新核验 EXE 的 SHA-256。

[历史更新](HISTORY.md)

## V1.47 Localization and plan import fixes

- Fixed untranslated hints and accessible names in the subnet results table, batch candidate selector, navigation tree and site prefix assignment table. Corrected offline help, menu labels and IPv6 terminology.
- Drag-and-drop checks the path type before opening a calculation plan. It accepts local JSON plans and shows a message when a network path is dropped.
- Windows EXE builds and verification run with read-only access. A separate publishing job checks the EXE SHA-256 before attaching it to a Release.

[Update History](HISTORY_EN.md)
