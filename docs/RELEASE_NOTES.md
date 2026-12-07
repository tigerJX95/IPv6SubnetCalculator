# 版本更新 / Release Notes

## V1.42 NAT64 前缀校验 · 2026-12-11

- 修复 NAT64 单条及批量双向换算漏检 /96 前缀保留字节的问题。前缀第 64～71 位非零时，提示错误并阻止换算。
- 修复 Pref64 离线识别将不合规的 /96 样本列为候选的问题。混合输入中仍会识别有效样本并保留原始行号。

[历史更新](HISTORY.md)

## V1.42 NAT64 prefix validation · 2026-12-11

- Fix single-address and batch NAT64 conversion in both directions to reject /96 prefixes with a nonzero reserved octet at bits 64–71 and show a prefix error.
- Exclude invalid /96 candidates during offline Pref64 discovery. Valid samples in mixed input retain their original line numbers.

[Update History](HISTORY_EN.md)
