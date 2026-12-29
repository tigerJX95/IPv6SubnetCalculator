# 版本更新 / Release Notes

## V1.49 分配输入、候选筛选与导出修复

- 单一规格分配会提示前缀或请求数量过长，避免按截断后的数值生成建议或保存项目。页码、复制和导出范围也会校验完整输入。 (#36, #44)
- 批量候选详情分别显示原始序号和筛选后的位置。搜索条件超过 200 个字符时提示错误，并暂停复制和导出筛选结果。 (#37, #38)
- 按序号导出时只标记出错的输入框，修正后刷新 TXT 和 Excel 的大小估算。两种格式共用一次采样。大范围导出确认期间若可用空间下降，写入前会重新检查并在空间可能不足时提醒。 (#39, #40)
- 切换语言时保留离线帮助的滚动位置，减少重复排版。修正三语帮助中的筛选示例、反向 DNS 术语和 ULA、NAT64 部署说明。 (#41, #42)
- 发布自检现在会完整核对英文和繁体中文译文及其编译资源。 (#42)

Qt 原生运行库仍为 6.12.1。#30 和 #43 继续跟踪，本版更新了安全公告检查。

[历史更新](HISTORY.md)

## V1.49 Fixes for allocation inputs, candidate filters and exports

- When requesting subnets of a single size, you’ll see a warning if the prefix length or requested count is too long. The app no longer generates suggestions or saves projects using truncated values. It also checks the entire input for page numbers and ranges to copy or export. (#36, #44)
- Candidate details show the original index separately from the position in the filtered results. Search terms longer than 200 characters trigger an error and prevent copying or exporting the filtered results. (#37, #38)
- The export dialog highlights only the invalid field and refreshes size estimates after corrections. TXT and Excel estimates share one sample. If free disk space drops while you confirm a large export, the app checks again and warns you before writing if space may be insufficient. (#39, #40)
- Offline help keeps its scroll position when you switch languages and avoids redundant layout work. Corrections cover filter examples, reverse DNS terminology and deployment guidance for ULAs and NAT64 in all three languages. (#41, #42)
- The release self-check now verifies both the English and Traditional Chinese translation catalogs against their compiled resources. (#42)

The native Qt runtime remains at 6.12.1. This release updates the advisory checks. Issues #30 and #43 remain open.

[Update History](HISTORY_EN.md)
