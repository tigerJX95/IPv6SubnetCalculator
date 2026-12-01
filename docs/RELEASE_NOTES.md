# 版本更新 / Release Notes

## V1.40 侧边导航与工具方案 · 2026-12-01

- 重构主窗口为可折叠的左侧导航与右侧内容区，地址工具按换算、NAT64、DNS、规划与 ULA 分组，支持中英文名称搜索；每次显示一个工具，切换保留输入与结果，小窗口自动收起导航。采用带方向箭头的面板开关，统一折叠栏的计算器、结果表格、地址双向换算和清单图标，并优化另存为与随机 ULA 图标。修复子项缩进区的独立方块，选中项以连续整行的反差底色显示。
- 新增独立工具方案：命名并保存全部 12 项工具的输入、换算方向及当前工具，支持打开、保存和另存 JSON。恢复后清除派生结果，保留已生成的具体 ULA 前缀；支持未保存提醒、覆盖确认和保存冲突保护。
- 地址工具页的 Ctrl+S／Ctrl+O／Ctrl+Shift+S 操作工具方案，其他页面沿用计算方案；旧计算方案和规划项目格式保持兼容，更新双语帮助及对应界面截图。
- 优化关于页法律责任说明，按当前界面语言展示正文与参考链接，移除中文版重复的英文段落。
- 修复 Windows 下工具方案等 JSON 文件被外部等长改写时可能漏报保存冲突的问题，避免误覆盖；提交冲突时保留完整恢复副本。

[历史更新](HISTORY.md)

## V1.40 Sidebar navigation and tool workspaces · 2026-12-01

- Reorganize the main window into a collapsible left navigation sidebar and a right content area. Group tools into conversion, NAT64, DNS, planning and ULA, with Chinese/English name search. Show one tool at a time, preserve inputs and results when switching, and collapse navigation at narrow widths. Use a directional panel toggle and recognizable calculator, results table, bidirectional conversion and checklist icons, plus clearer Save As and random ULA icons. Use a continuous, contrasting full-row selection, fixing the separate block in nested items.
- Add independent tool workspaces: name and save inputs, conversion directions and the current tool for all 12 tools. Open, save or save as JSON. Restoring clears derived results while preserving a generated ULA prefix, with unsaved-change reminders, overwrite confirmation and save conflict protection.
- Ctrl+S, Ctrl+O and Ctrl+Shift+S operate tool workspaces on Address Tools and calculation plans elsewhere. Existing calculation plans and planning projects remain compatible. Refresh bilingual help and matching interface screenshots.
- Refine the About legal notice so its body and reference labels follow the interface language, removing the duplicate English section from the Chinese document.
- Fix missed save conflicts after equal-length external edits to tool workspaces and other JSON plans on Windows, preventing unintended overwrites and preserving a complete recovery copy when the final commit conflicts.

[Update History](HISTORY_EN.md)
