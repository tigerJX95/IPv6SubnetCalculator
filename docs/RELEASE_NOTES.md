# 版本更新 / Release Notes

## V1.44 站点前缀分配与规划项目复核 · 2026-12-10

- 在子网清单的查询窗口新增「规划项目变更复核」。选择两份规划项目 JSON，可一次检查父网段、目标前缀和请求数量的变化、CIDR 条目增减及地址覆盖差异。支持复制和保存 TXT 报告。
- 在「地址工具 → 规划与 ULA → 站点前缀方案对比」完成比较后，可选择前缀长度，按站点名称或编号生成分配表。自动带入当前子网清单的占用记录，按输入顺序分配对齐的空闲前缀。
- 显示剩余容量，容量不足时报告缺口。分配表可复制或保存为 TXT，纯 CIDR 清单也可单独复制、保存并重新导入。
- 将 V1.42 在中英文更新历史及软件内的日期订正为 2026-12-07。明确侧栏默认展开，记住手动选择，窄窗口仍可自动收起。

[历史更新](HISTORY.md)

## V1.44 Site prefix assignment and project review · 2026-12-10

- Added Project change review to the Subnet List lookup window. Compare two planning project JSON files to see changes to the parent network, target prefix and requested count, along with added or removed CIDR entries and changes in address coverage. Copy the report or save it as TXT.
- After comparing site prefixes under Address Tools → Planning and ULA, select a prefix length and enter site names or IDs. The table assigns aligned free prefixes in input order, using occupied ranges copied from Subnet List.
- See the remaining capacity or the exact shortfall. Copy the table or save a TXT report. Plain CIDRs can also be copied or saved separately for reimport.
- Correct the V1.42 date to 2026-12-07 in both languages in the update history and the app. The sidebar defaults to expanded, remembers manual choices and can still collapse automatically in narrow windows.

[Update History](HISTORY_EN.md)
