# 版本更新 / Release Notes

## V1.50 输入校验、文件导入与 NAT64 提速

- 粘贴过长的网段、地址或定位条件时会提示错误，避免按截断后的内容计算或复制结果。 (#46)
- 计算方案名称含生僻字或表情符号时，保存再打开可保留完整名称。名称超过 80 个字符时会提示修改。 (#47)
- 打开计算方案、工具方案和规划项目时，先检查 JSON 嵌套深度和结构复杂度。重复字段提示会缩短过长的字段名，并转义控制字符。 (#48, #49)
- 地址格式转换统一用 `::ffff:192.0.2.1` 这样的混合写法显示和复制 IPv4 映射的 IPv6 地址。完整展开和二进制结果保持不变。 (#53)
- NAT64 批量双向换算只解析一次前缀。Pref64 离线识别先筛选可能匹配的地址，保留原始行号、匹配依据和歧义提示。 (#54, #55)
- 修正 Windows 文件对话框对目录联接点的识别。打包检查增加对 Qt Interface Framework 和 Qt Remote Objects 相关组件的核查。 (#50, #51, #52)

Qt 原生运行库仍为 6.12.1。#30 和 #43 继续跟踪。

[历史更新](HISTORY.md)

## V1.50 Input validation, file imports and faster NAT64 conversions

- The app flags pasted networks, addresses and lookup values that are too long, so results cannot be calculated or copied from truncated input. (#46)
- Calculation plan names containing supplementary characters, such as rare Chinese characters or emoji, now survive saving and reopening intact. The app flags names longer than 80 characters. (#47)
- Before loading a calculation plan, tool workspace or planning project, the app checks JSON nesting depth and structural complexity. Duplicate field warnings shorten long field names and escape control characters. (#48, #49)
- Address conversion displays and copies IPv4-mapped IPv6 addresses in mixed notation, such as `::ffff:192.0.2.1`. Fully expanded and binary output remain unchanged. (#53)
- NAT64 conversion in either direction now parses the prefix once per batch. Offline Pref64 discovery filters potential matches first, preserving line numbers, supporting evidence and ambiguity warnings. (#54, #55)
- Windows file dialogs now identify directory junctions correctly. Packaging checks cover additional components related to Qt Interface Framework and Qt Remote Objects. (#50, #51, #52)

The native Qt runtime remains at 6.12.1. Issues #30 and #43 remain open.

[Update History](HISTORY_EN.md)
