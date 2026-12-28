# 版本更新 / Release Notes

## V1.48 子网计算与批量导出提速

- 加快子网预览、按序号定位和结果翻页。连续生成子网时复用地址中不变的部分。
- TXT 和 Excel 分批写入子网，缩短大范围导出的等待时间。保留完整序号，取消导出时原文件保持不变。
- 加快含重复网段的清单检查，保留每条记录的原始行号和重复统计。批量导出候选网段时，按保存时的界面语言生成状态标签。

[历史更新](HISTORY.md)

## V1.48 Faster subnet calculations and bulk exports

- Subnet previews, lookups by index and page changes are faster. Consecutive subnets reuse the parts of the address that stay the same.
- TXT and Excel exports now write subnets in batches to speed up large exports. Index values retain their full precision, and cancelling an export leaves the original file intact.
- Lists with duplicate subnets are faster to check. Each entry keeps its original line number, and duplicate counts are unchanged. Batch exports of candidate subnets reuse status labels in the language selected when saving.

[Update History](HISTORY_EN.md)
