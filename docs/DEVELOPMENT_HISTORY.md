# 开发历史 / Development History

## V1.50 输入校验、文件导入与 NAT64 提速

- 粘贴过长的网段、地址或定位条件时会提示错误，避免按截断后的内容计算或复制结果。
- 计算方案名称含生僻字或表情符号时，保存再打开可保留完整名称。名称超过 80 个字符时会提示修改。
- 打开计算方案、工具方案和规划项目时，先检查 JSON 嵌套深度和结构复杂度。重复字段提示会缩短过长的字段名，并转义控制字符。
- 地址格式转换统一用 `::ffff:192.0.2.1` 这样的混合写法显示和复制 IPv4 映射的 IPv6 地址。完整展开和二进制结果保持不变。
- NAT64 批量双向换算只解析一次前缀。Pref64 离线识别先筛选可能匹配的地址，保留原始行号、匹配依据和歧义提示。
- 修正 Windows 文件对话框对目录联接点的识别。打包检查增加对 Qt Interface Framework 和 Qt Remote Objects 相关组件的核查。

## V1.50 Input validation, file imports and faster NAT64 conversions

- The app flags pasted networks, addresses and lookup values that are too long, so results cannot be calculated or copied from truncated input.
- Calculation plan names containing supplementary characters, such as rare Chinese characters or emoji, now survive saving and reopening intact. The app flags names longer than 80 characters.
- Before loading a calculation plan, tool workspace or planning project, the app checks JSON nesting depth and structural complexity. Duplicate field warnings shorten long field names and escape control characters.
- Address conversion displays and copies IPv4-mapped IPv6 addresses in mixed notation, such as `::ffff:192.0.2.1`. Fully expanded and binary output remain unchanged.
- NAT64 conversion in either direction now parses the prefix once per batch. Offline Pref64 discovery filters potential matches first, preserving line numbers, supporting evidence and ambiguity warnings.
- Windows file dialogs now identify directory junctions correctly. Packaging checks cover additional components related to Qt Interface Framework and Qt Remote Objects.

## V1.49 分配输入、候选筛选与导出修复

- 单一规格分配会提示前缀或请求数量过长，避免按截断后的数值生成建议或保存项目。页码、复制和导出范围也会校验完整输入。
- 批量候选详情分别显示原始序号和筛选后的位置。搜索条件超过 200 个字符时提示错误，并暂停复制和导出筛选结果。
- 按序号导出时只标记出错的输入框，修正后刷新 TXT 和 Excel 的大小估算。两种格式共用一次采样。大范围导出确认期间若可用空间下降，写入前会重新检查并在空间可能不足时提醒。
- 切换语言时保留离线帮助的滚动位置，减少重复排版。修正三语帮助中的筛选示例、反向 DNS 术语和 ULA、NAT64 部署说明。
- 发布自检现在会完整核对英文和繁体中文译文及其编译资源。

## V1.49 Fixes for allocation inputs, candidate filters and exports

- When requesting subnets of a single size, you’ll see a warning if the prefix length or requested count is too long. The app no longer generates suggestions or saves projects using truncated values. It also checks the entire input for page numbers and ranges to copy or export.
- Candidate details show the original index separately from the position in the filtered results. Search terms longer than 200 characters trigger an error and prevent copying or exporting the filtered results.
- The export dialog highlights only the invalid field and refreshes size estimates after corrections. TXT and Excel estimates share one sample. If free disk space drops while you confirm a large export, the app checks again and warns you before writing if space may be insufficient.
- Offline help keeps its scroll position when you switch languages and avoids redundant layout work. Corrections cover filter examples, reverse DNS terminology and deployment guidance for ULAs and NAT64 in all three languages.
- The release self-check now verifies both the English and Traditional Chinese translation catalogs against their compiled resources.

## V1.48 子网计算与批量导出提速

- 加快子网预览、按序号定位和结果翻页。连续生成子网时复用地址中不变的部分。
- TXT 和 Excel 分批写入子网，缩短大范围导出的等待时间。保留完整序号，取消导出时原文件保持不变。
- 加快含重复网段的清单检查，保留每条记录的原始行号和重复统计。批量导出候选网段时，按保存时的界面语言生成状态标签。
- 子网总数超过 10 万时，默认选取前 1,000 条，并随范围变化显示文件大小估算。超大范围导出需额外确认，磁盘可用空间低于估算下限时阻止写入。

## V1.48 Faster subnet calculations and bulk exports

- Subnet previews, lookups by index and page changes are faster. Consecutive subnets reuse the parts of the address that stay the same.
- TXT and Excel exports now write subnets in batches to speed up large exports. Index values retain their full precision, and cancelling an export leaves the original file intact.
- Lists with duplicate subnets are faster to check. Each entry keeps its original line number, and duplicate counts are unchanged. Batch exports of candidate subnets reuse status labels in the language selected when saving.
- When there are more than 100,000 subnets, the export dialog selects the first 1,000 by default. Size estimates update as you edit the range. Very large exports require extra confirmation. The app blocks exports when free space falls below the estimated minimum.

## V1.47 三语界面修复与导入改进

- 修复英文和繁體中文界面中的简体残留，涉及子网结果表、批量候选序号、导航树和站点前缀分配表的提示或无障碍名称。校对离线帮助、菜单名称与 IPv6 专业术语。
- 拖放计算方案时先检查路径类型。仅接受本地 JSON 方案，拖放网络路径时显示提示。
- Windows EXE 在只读作业中构建和验证。自动追加 Release 附件前，独立发布作业重新核验 EXE 的 SHA-256。

## V1.47 Localization and plan import fixes

- Fixed untranslated hints and accessible names in the subnet results table, batch candidate selector, navigation tree and site prefix assignment table. Corrected offline help, menu labels and IPv6 terminology.
- Drag-and-drop checks the path type before opening a calculation plan. It accepts local JSON plans and shows a message when a network path is dropped.
- Windows EXE builds and verification run with read-only access. A separate publishing job checks the EXE SHA-256 before attaching it to a Release.

## V1.46 繁體中文与组播用途说明

- 语言菜单新增「繁體中文」，覆盖界面、离线帮助、对话框和导出标题。切换即时生效，并记住选择。
- 依据 RFC 4291 与 RFC 10028 标识请求节点组播前缀，补充动态组 ID 说明，并更新 NAT64 与站点前缀分配的草案状态。

## V1.46 Traditional Chinese and multicast guidance

- Added Traditional Chinese for the interface, offline help, dialogs and export headers. Language changes apply immediately and persist.
- Identify the solicited-node multicast prefix using RFC 4291 and RFC 10028, explain dynamic group IDs, and refresh the status of the NAT64 and end-site prefix assignment drafts.

## V1.45 站点分配表 Excel 导出与复核换向

- 站点前缀分配表支持保存为 Excel（.xlsx）。工作表保留站点编号前导零和 CIDR 字符串，支持筛选，滚动时固定表头。
- 规划项目变更复核支持一键交换基准与对比项目并重新计算。新增和移除按新方向显示，可直接复制或保存反向报告。

## V1.45 Site assignment Excel export and reverse project review

- Export site prefix assignments to Excel (.xlsx) with filterable columns and a frozen header. Site IDs retain leading zeros and CIDRs remain text.
- Swap the baseline and comparison projects to recalculate the review in the opposite direction. The refreshed report can be copied or saved.

## V1.44 站点前缀分配与规划项目复核 · 2026-12-10

- 在子网清单的查询窗口新增「规划项目变更复核」。选择两份规划项目 JSON，可一次检查父网段、目标前缀和请求数量的变化、CIDR 条目增减及地址覆盖差异。支持复制和保存 TXT 报告。
- 在「地址工具 → 规划与 ULA → 站点前缀方案对比」完成比较后，可选择前缀长度，按站点名称或编号生成分配表。自动带入当前子网清单的占用记录，按输入顺序分配对齐的空闲前缀。
- 显示剩余容量，容量不足时报告缺口。分配表可复制或保存为 TXT，纯 CIDR 清单也可单独复制、保存并重新导入。
- 将 V1.42 在中英文更新历史及软件内的日期订正为 2026-12-07。明确侧栏默认展开，记住手动选择，窄窗口仍可自动收起。

## V1.44 Site prefix assignment and project review · 2026-12-10

- Added Project change review to the Subnet List lookup window. Compare two planning project JSON files to see changes to the parent network, target prefix and requested count, along with added or removed CIDR entries and changes in address coverage. Copy the report or save it as TXT.
- After comparing site prefixes under Address Tools → Planning and ULA, select a prefix length and enter site names or IDs. The table assigns aligned free prefixes in input order, using occupied ranges copied from Subnet List.
- See the remaining capacity or the exact shortfall. Copy the table or save a TXT report. Plain CIDRs can also be copied or saved separately for reimport.
- Correct the V1.42 date to 2026-12-07 in both languages in the update history and the app. The sidebar defaults to expanded, remembers manual choices and can still collapse automatically in narrow windows.

## V1.42 NAT64 前缀校验 · 2026-12-07

- 修复 NAT64 单条及批量双向换算漏检 /96 前缀保留字节的问题。前缀第 64～71 位非零时，提示错误并阻止换算。
- 修复 Pref64 离线识别将不合规的 /96 样本列为候选的问题。混合输入中仍会识别有效样本并保留原始行号。

## V1.42 NAT64 prefix validation · 2026-12-07

- Fix single-address and batch NAT64 conversion in both directions to reject /96 prefixes with a nonzero reserved octet at bits 64–71 and show a prefix error.
- Exclude invalid /96 candidates during offline Pref64 discovery. Valid samples in mixed input retain their original line numbers.

## V1.41 地址选择策略说明 · 2026-12-03

- 在「地址类型与部署提示」及复制的计算摘要中说明 RFC 10076 对 ULA、已知本地前缀、IPv4 映射地址和 6to4 的主机地址选择策略。
- 双语离线帮助列出新旧策略优先级及适用条件，说明已知本地前缀需要主机网络信息，并说明双栈地址选择场景和 ULA 的全球可达属性。

## V1.41 Address selection guidance · 2026-12-03

- Explain the RFC 10076 host address selection policy for ULA, known-local prefixes, IPv4-mapped addresses and 6to4 in deployment guidance and copied calculation summaries.
- Document previous and updated policy precedence in bilingual offline Help, including the host information needed to identify known-local prefixes, dual-stack address selection scenarios and the global reachability of ULA.

## V1.40 侧边导航与工具方案 · 2026-12-01

- 重构主窗口为可折叠的左侧导航与右侧内容区，地址工具按换算、NAT64、DNS、规划与 ULA 分组，支持中英文名称搜索；每次显示一个工具，切换保留输入与结果，小窗口自动收起导航。采用带方向箭头的面板开关，统一折叠栏的计算器、结果表格、地址双向换算和清单图标，并优化另存为与随机 ULA 图标。修复子项缩进区的独立方块，选中项以连续整行的反差底色显示。
- 新增独立工具方案：命名并保存全部 12 项工具的输入、换算方向及当前工具，支持打开、保存和另存 JSON。恢复后清除派生结果，保留已生成的具体 ULA 前缀；支持未保存提醒、覆盖确认和保存冲突保护。
- 地址工具页的 Ctrl+S／Ctrl+O／Ctrl+Shift+S 操作工具方案，其他页面沿用计算方案；旧计算方案和规划项目格式保持兼容，更新双语帮助及对应界面截图。
- 优化关于页法律责任说明，按当前界面语言展示正文与参考链接，移除中文版重复的英文段落。
- 修复 Windows 下工具方案等 JSON 文件被外部等长改写时可能漏报保存冲突的问题，避免误覆盖；提交冲突时保留完整恢复副本。

## V1.40 Sidebar navigation and tool workspaces · 2026-12-01

- Reorganize the main window into a collapsible left navigation sidebar and a right content area. Group tools into conversion, NAT64, DNS, planning and ULA, with Chinese/English name search. Show one tool at a time, preserve inputs and results when switching, and collapse navigation at narrow widths. Use a directional panel toggle and recognizable calculator, results table, bidirectional conversion and checklist icons, plus clearer Save As and random ULA icons. Use a continuous, contrasting full-row selection, fixing the separate block in nested items.
- Add independent tool workspaces: name and save inputs, conversion directions and the current tool for all 12 tools. Open, save or save as JSON. Restoring clears derived results while preserving a generated ULA prefix, with unsaved-change reminders, overwrite confirmation and save conflict protection.
- Ctrl+S, Ctrl+O and Ctrl+Shift+S operate tool workspaces on Address Tools and calculation plans elsewhere. Existing calculation plans and planning projects remain compatible. Refresh bilingual help and matching interface screenshots.
- Refine the About legal notice so its body and reference labels follow the interface language, removing the duplicate English section from the Chinese document.
- Fix missed save conflicts after equal-length external edits to tool workspaces and other JSON plans on Windows, preventing unintended overwrites and preserving a complete recovery copy when the final commit conflicts.

## V1.39 NAT64 批量换算与 ULA 子网定位 · 2026-11-28

- 新增 NAT64 批量双向换算：支持六种 RFC 6052 前缀长度，保留输入顺序、重复地址及原始行号；任一地址无效时取消整批输出，可复制纯地址清单或保存完整 TXT 报告。
- 新增 ULA 前缀与子网定位：使用系统随机源生成 fd00::/8 内的 /48 前缀，或输入已有前缀，以 0000～ffff 的十六进制 Subnet ID 精确定位 /64 子网及地址范围。
- 修正 NAT64 对组播 IPv4 的目标地址提示；补充两项工具的双语帮助、实际界面截图与输入变更后的输出保护。

## V1.39 Batch NAT64 conversion and ULA subnet lookup · 2026-11-28

- Convert batches in either NAT64 direction using all six RFC 6052 prefix lengths. Preserve input order, duplicates and original line numbers; any invalid address cancels the entire output. Copy address-only lists or save full TXT reports.
- Generate a ULA /48 within fd00::/8 using the system random source, or enter an existing prefix. Locate an exact /64 subnet and its address range using a hexadecimal Subnet ID from 0000 to ffff.
- Correct multicast IPv4 destination guidance in NAT64 reports. Add bilingual help, actual interface screenshots and protection against exporting results after inputs change.

## V1.38 站点前缀对比与 Pref64 离线识别 · 2026-11-27

- 新增站点前缀方案对比：输入父网段与站点数量，对比 /48、/52、/56、/60、/64 的站点容量、每站点 /64 子网数及本次连续分配首末前缀，明确区分容量不足与无法细分。
- 新增 Pref64 离线识别：粘贴 ipv4only.arpa 的 AAAA 地址，按 RFC 7050 与 RFC 6052 分析六种前缀长度，保留多个候选、原始行号与单／双地址证据，并排除无法消解的歧义样本。
- 两项工具均支持报告复制与 TXT 保存；输入变化立即停用旧结果。更新双语帮助及实际界面截图，保留现行规范与修订草案的区别。

## V1.38 Site prefix comparison and offline Pref64 identification · 2026-11-27

- Compare site prefix options from a parent network and site count. See capacity, /64 subnets per site and the first/last prefix in the requested contiguous range for /48, /52, /56, /60 and /64; distinguish insufficient capacity from an unsplittable parent.
- Identify Pref64 candidates offline from pasted ipv4only.arpa AAAA addresses using the six RFC 6052 layouts and RFC 7050 markers. Preserve multiple candidates, original line numbers and single/two-address evidence; exclude unresolved ambiguity.
- Copy or save both reports as TXT; input edits immediately disable stale output. Refresh bilingual help and actual interface screenshots, keeping current specifications distinct from revision drafts.

## V1.37 前缀需求规划与反向 DNS 区域 · 2026-11-22

- 新增按需求反推父前缀：输入子网数量、每个子网前缀和额外预留，分别显示数学上最小父前缀与四位边界对齐方案，可复制结果或保存规划报告。
- 新增子网级反向 DNS 区域生成：非四位对齐网段精确拆分为最多 8 个区域，支持纯区域清单复制及 TXT 保存，不查询 DNS、不创建记录。
- NAT64 部署提示明确引用 RFC 6052，帮助文档区分现行规范与修订草案；补强地址等价表示和窄窗口布局验证。

## V1.37 Prefix demand planning and reverse DNS zones · 2026-11-22

- Size a parent prefix from subnet count, individual prefix and extra reserve. Compare the mathematical minimum with a nibble-aligned alternative, copy the result or save the planning report.
- Generate subnet reverse DNS zones. Non-nibble-aligned networks split into at most eight exact zones; copy the plain list or save TXT without querying DNS or creating records.
- Cite RFC 6052 explicitly in NAT64 deployment guidance and distinguish the current specification from its revision draft in Help. Extend equivalent-address and small-window checks.

## V1.36 NAT64 地址换算与显示修复 · 2026-11-20

- 修复 Windows 英文界面下地址工具页在小窗口中横向溢出的问题，NAT64 标签与方向选择适应可用宽度。
- 新增 NAT64 地址换算。支持按 RFC 6052 将 IPv4 地址嵌入指定前缀，或从 IPv6 地址提取 IPv4；可复制换算结果。
- 区分地址格式换算与部署限制。校验前缀对齐、地址归属和保留字节，提取时对非零保留后缀给出提示。
- 修复计算页「常用前缀」文字裁切；首次启动默认简体中文，保留已选择的界面语言。

## V1.36 NAT64 address conversion and display fix · 2026-11-20

- Fix horizontal overflow in Address Tools on Windows with English and small windows; NAT64 labels and direction selection adapt to the available width.
- Embed IPv4 addresses into a specified NAT64 prefix or extract them from IPv6 addresses using RFC 6052. Copy the converted address directly.
- Distinguish address conversion from deployment restrictions. Check prefix alignment, address membership and the reserved octet, and report a nonzero reserved suffix during extraction.
- Fix clipped text in the calculation page's prefix menu. First launch defaults to Simplified Chinese; a saved language choice is retained.

[历史更新](HISTORY.md) · [Update History](HISTORY_EN.md) · [开发历史 / Development history](DEVELOPMENT_HISTORY.md)

## V1.35 特殊用途地址识别与 IANA 登记详情 · 2026-11-16

- 补齐 DNS-SD、PCP、TURN、AMT、AS112 等 8 个 IANA 登记前缀。单一用途采用最具体的条目；跨越更细登记的网段（如 `2001::/23`）提示混合范围。
- 计算页和复制的摘要显示匹配的 IANA 前缀、登记表日期及源地址、目的地址、可转发、全球可达和协议保留属性。登记属性不代表实际网络连通性。

## V1.35 Special-purpose address classification and IANA registry details · 2026-11-16

- Recognize eight additional IANA prefixes, including DNS-SD, PCP, TURN, AMT and AS112. Use the most specific entry for a single use and flag mixed ranges such as `2001::/23` that contain more-specific entries.
- The calculation page and copied summary show the matching IANA prefix, registry date, and the source, destination, forwarding, global reachability and protocol reservation attributes. These attributes do not indicate actual network connectivity.

[历史更新](HISTORY.md) · [Update History](HISTORY_EN.md) · [开发历史 / Development history](DEVELOPMENT_HISTORY.md)

[返回开发说明 / Development notes](DEVELOPMENT.md)

## V1.34 双网段按地址范围筛选与复制 · 2026-11-15

- 双网段 CIDR 详情支持按起止 IPv6 地址筛选，例如 `::3 - ::8`。首尾地址都计入，统计和 TXT 导出只计算实际重叠的地址。
- 新增复制实际命中 CIDR 的按钮，结果可直接粘贴到子网清单。单地址、CIDR 和起止范围筛选均可使用。

## V1.34 Filter two-network CIDRs by address range and copy matches · 2026-11-15

- Filter two-network CIDR details by an inclusive IPv6 address range such as `::3 - ::8`. The match count and exact TXT export include only addresses in the overlap.
- Copy the exact matching CIDRs directly into Subnet List. This works with single-address, CIDR, and address-range filters.

## V1.33 双网段 CIDR 筛选统计与导出 · 2026-11-15

- 双网段 CIDR 详情分别显示可见条目的完整覆盖数和筛选范围内实际命中的地址数。例如，筛选 `::3` 命中 `::2/127` 时，完整覆盖 2 个地址，实际命中 1 个地址。
- 双网段 CIDR 详情可将筛选范围与当前类别的交集保存为 TXT。例如，可见条目为 `::2/127` 时，筛选 `::3` 只保存 `::3/128`。原有保存入口仍保留完整可见条目。

## V1.33 Two-network CIDR filter counts and export · 2026-11-15

- Two-network CIDR details show full coverage and the exact address count within the filter separately. For example, filtering for `::3` matches `::2/127`: the block covers 2 addresses, and 1 address matches the filter.
- Two-network CIDR details can save only the addresses shared by the filter and the current category as TXT. For example, filtering for `::3` in `::2/127` saves only `::3/128`. The existing save action still writes full visible CIDRs.

## V1.32 保存筛选后的 CIDR 清单 · 2026-11-11

- 双网段 CIDR 详情新增保存按钮，可将当前筛选结果保存为 UTF-8 TXT，每行一个 CIDR，可重新导入子网清单。
- 筛选栏显示可见 CIDR 条目合计覆盖的地址数，按完整条目计算，保留精确整数。
- 无匹配或输入无效时禁用保存；在选择文件或确认覆盖期间更改筛选条件会中止本次保存。
- 修复目标前缀输入被截断的问题：输入或粘贴四位前缀时明确报错，不再把 1280 当作 128 计算。

## V1.32 Save filtered CIDR lists · 2026-11-11

- Save the current two-network CIDR results as UTF-8 TXT, one CIDR per line, ready to import into Subnet List.
- The filter status shows how many addresses the visible CIDR blocks cover. It counts the whole blocks and preserves the exact total.
- Saving is disabled for invalid filters or empty results. Changing the filter while choosing a file or confirming an overwrite cancels the save.
- Fix target prefix truncation: four-digit prefixes entered or pasted into the field are rejected instead of calculating 1280 as 128.

## V1.31.1 方案保存与 CIDR 筛选修复

- 计算方案被其他程序修改或移除后，直接保存会提示重新打开或另存，保留磁盘上的内容和当前编辑。
- CIDR 详情会提示超长筛选条件，避免截断输入后显示并复制错误结果。

## V1.31.1 Plan saving and CIDR filter fixes

- If another application changes or removes a calculation plan, saving prompts you to reopen it or save to a different file, preserving both the on-disk contents and your edits.
- CIDR details reject oversized filter input instead of using truncated text to show and copy results.

## V1.31 双网段 CIDR 筛选与复制

- 在双网段 CIDR 详情输入 IPv6 地址，查找包含该地址的条目；输入 CIDR，查找所有与它重叠的条目。
- 实时显示匹配数，可一键复制全部筛选结果，每行一个 CIDR；仍可多选后只复制选中行。
- 清空筛选恢复完整列表；无匹配或输入无效时不允许复制筛选结果。

## V1.31 Filter and copy two-network CIDRs

- In Two-network CIDR details, enter an IPv6 address to find the entry that contains it, or enter a CIDR to find every overlapping entry.
- See the match count as you type. Copy all matches in one click, one CIDR per line, or select and copy individual rows.
- Clear the filter to restore the full list. Copying matches is disabled when the input is invalid or nothing matches.

## V1.30 双网段 CIDR 详情

- 双网段分析可打开所选类别的完整 CIDR 表格，逐条查看起始地址、结束地址和精确地址数。
- 表格支持多选，复制时只输出选中的 CIDR，每行一条，可粘贴到子网清单。
- 空类别不打开详情；修改网段、重新分析或改变类别时，旧详情会关闭。

## V1.30 Browse two-network CIDR details

- Open the complete CIDR table for the selected category to check each block's first address, last address and exact address count.
- Select multiple rows and copy only the chosen CIDRs, one per line, ready to paste into Subnet List.
- Details are unavailable for empty categories. Editing a network, rerunning the analysis or changing the category closes outdated details.

## V1.29 双网段结果保存

- 双网段分析新增保存菜单，可将所选类别的完整 CIDR 清单或完整关系报告保存为 TXT。
- CIDR 清单每行一条；完整报告包含全部六类结果，并使用保存时的界面语言。
- 输入或分析结果变化时中止旧保存；保存所选清单时，切换类别也会中止旧保存。

## V1.29 Save two-network results

- Save the complete CIDR list for the selected category or the full relationship report as TXT.
- The CIDR list has one entry per line. The full report includes all six categories in the interface language used at save time.
- Pending saves stop if the inputs or analysis change. Changing the category also stops a pending save of the selected list.

## V1.28 双网段并集与互斥部分

- 「并集」输出A 或 B 覆盖的全部地址，重叠地址只计算一次。
- 「互斥部分」只保留恰好属于其中一个网段的地址，排除交集。
- 两类结果均按地址升序生成最少 CIDR，不把网段之间的空档纳入结果。支持复制、送入子网清单及完整关系报告。

## V1.28 Union and symmetric difference for two networks

- Union covers all addresses in either network and counts overlaps only once.
- Symmetric difference keeps addresses that belong to exactly one network and excludes the intersection.
- Both results use the fewest CIDRs in ascending address order, leaving gaps uncovered. Copy them, send them to Subnet List or include them in the full relation report.

## V1.27 双网段 CIDR 转入子网清单

- 新增「交换 A/B」按钮：保留原始输入写法并立即重新分析，方便反向核对包含关系与独有网段。
- 在双网段分析中选择交集、A 独有、B 独有或间隔，可直接将完整 CIDR 清单送入「子网清单」并开始检查。
- 清单已有不同内容时先确认；取消或确认期间切换类别、修改网段，均保留原清单。
- 地址范围转 CIDR 的长地址总数适应窗口宽度，避免撑宽工具页。

## V1.27 Send relation CIDRs to Subnet List

- Swap A and B with one click and rerun the analysis. The original input spelling is preserved, making it easy to check containment and CIDR differences in the reverse direction.
- Send the full intersection, A-only, B-only or gap CIDR list directly to Subnet List and start checking.
- Replacing different existing input requires confirmation. Canceling, editing either network or changing the category during confirmation preserves the existing list.
- Long address totals in the address-range tool adapt to the window width without widening the tools page.

## V1.26 双网段精确 CIDR 分析

- 双网段关系分析新增交集、A 独有、B 独有和间隔四类 CIDR 输出。
- 每类显示精确地址数、CIDR 数及前三条预览，复制取得完整清单；空结果禁用复制。
- 完整关系报告收录四类清单。输入修改后清除旧结果，中英文切换保留分析状态。

## V1.26 Exact CIDRs for Two Networks

- Two-network analysis now outputs CIDRs for the intersection, A only, B only and the gap.
- Each category shows exact address and CIDR counts and up to three preview entries. Copy returns the complete list; empty categories disable copying.
- The full relation report includes all four lists. Input edits clear old results and language switching preserves the analysis.

## V1.25 候选语义查找与 CIDR 输出

- 候选详情新增搜索方式：文本包含、包含地址、网段重叠；地址／CIDR 按 IPv6 关系查找，不受压缩或展开写法影响，网段主机位自动规范化。
- 查找结果继续与基准占用状态和候选间重叠筛选取交集，保留原始序号与重复项，导航及 TXT／CSV／Excel 输出统一遵循结果。
- 范围报告菜单新增复制／保存筛选后的 CIDR 清单：输出整条规范化候选网段，去重并保留首次顺序，不合并包含或相邻网段。
- 非法地址／CIDR 会在查找框提示并禁用旧输出；输入、模式或筛选条件变化（含改回）会中止已打开的旧保存，重置恢复文本模式。
- 延续 Windows 报告区最小阅读高度和字体自适应布局，更新中英文帮助、实际截图与最新版本展示。
- 保留 Issue 模板配置，源码打包检查确保包含 `.github/ISSUE_TEMPLATE/config.yml`。

## V1.25 Candidate Address Queries and CIDR Output

- Candidate details add search modes: Text contains, Contains address and Network overlap. Address/CIDR modes use IPv6 relationships independent of compressed or expanded spelling; CIDR host bits are normalized.
- Queries intersect with baseline availability and candidate-overlap filters, retaining original indices and duplicates. Navigation and TXT/CSV/Excel output use the same matching records.
- The Report menu adds copy/save of filtered CIDRs: complete normalized candidate networks, deduplicated in first-input order, without merging contained or adjacent networks.
- Invalid addresses/CIDRs mark the query input and disable old output. Editing the query, mode or filters, including away and back, stops pending old saves. Reset restores Text contains mode.
- Retains readable minimum report height and font-adaptive Windows layout; updates both languages, actual screenshots and current-version documentation.
- Preserves the Issue template configuration; source packaging verifies `.github/ISSUE_TEMPLATE/config.yml` is included.

## V1.24 候选组合筛选与关键词搜索

- 修复 Windows 最小窗口下报告区被筛选行挤压的问题，为报告保留最小阅读高度，并根据字体及布局自动调整窗口最小尺寸。
- 候选详情新增重叠筛选：不限重叠、有候选重叠、无候选重叠，可与基准占用状态组合，识别对基准空闲但候选间冲突的网段。
- 新增关键词搜索，按原始输入和规范化 CIDR 做不区分大小写的文本包含匹配，与状态、重叠筛选取交集，保留原始序号、物理行号和重复项。
- 搜索在停止输入后更新，Enter 立即应用；底部导航、序号跳转及 TXT／CSV／Excel 范围输出统一遵循匹配结果。
- 输入改变立即清除旧详情并禁用旧输出；搜索或重叠条件改动后，即使改回原值，也会中止已打开的旧保存操作。
- 新增一键重置，恢复全部状态、全部重叠情况及空关键词；空结果可通过修改条件或重置恢复。
- 更新中英文说明、实际界面截图与离线帮助；当前页仅展示 V1.24，旧版收入“历史更新”文字链接。

## V1.24 Combined Candidate Filters and Keyword Search

- Fixes the candidate report being squeezed by filters at the minimum Windows window size. Reserves readable report height and lets the minimum window adapt to native fonts and layout.
- Candidate details add overlap filters: any, has candidate overlap or no candidate overlap. Combine them with baseline availability to find candidates that are free against the baseline but overlap each other.
- Adds case-insensitive literal substring search over original input and normalized CIDRs, intersected with availability and overlap filters while retaining original indices, physical lines and duplicates.
- Search updates after typing stops; Enter applies immediately. Bottom navigation, original-index jumps and TXT/CSV/Excel range output follow the same matching records.
- Edits immediately clear old details and disable old output. Changing search or overlap conditions cancels pending old saves even if the original value is restored.
- One-click reset restores all statuses, any overlap and an empty search. Empty results recover when conditions change or reset.
- Updates both languages, actual interface screenshots and offline help. Current pages show V1.24 only; Earlier releases move to the Update History text link.

## V1.23 地址工具增强与候选范围导出

- 新增 IPv6／完整 ip6.arpa 名称双向转换，支持大小写与末尾根点，提供名称、地址和完整报告右键复制；全程离线，不查询 DNS。
- 新增 IPv6 地址偏移计算，支持正负十进制整数、跨组进位／借位，以及可选 CIDR 范围限制；超出 IPv6 空间或限定网段时拒绝计算，不回绕。
- 新增 Excel（XLSX）导出，与 CSV 使用相同筛选记录；地址数量列明确保存为文本，直接打开也保留完整大整数，提供冻结表头、列筛选和列宽设置。
- 候选详情“范围报告”新增“保存当前范围为 CSV”，导出当前筛选范围的全部匹配记录。
- CSV 保留原始候选序号、物理行号、重复项、输入、规范化网段、状态、精确占用／空闲数量、全部候选中的重叠记录数及主机位规范化标记。
- 采用带 BOM 的 UTF-8、标准 CSV 引号和换行，表头与状态使用实际保存时的界面语言；地址数量以完整十进制保存，Excel 导入时请将数量列设为文本。
- 空范围禁用 CSV 输出；保存期间切换筛选范围、改动候选或关闭窗口会中止旧输出，保留覆盖确认及保存冲突保护。
- 中英文首页顶部保持纯文字，截图集中于中部软件截图区；文档检查新增顶部图片拦截，旧版更新通过“历史更新”文字链接查看。

## V1.23 Address Utilities and Candidate Range Export

- Adds bidirectional conversion between IPv6 addresses and complete ip6.arpa names, accepting uppercase and a trailing root dot, with context-menu copying of names, addresses and reports. No DNS queries are made.
- Adds signed decimal IPv6 address offsets with carry/borrow across groups and an optional CIDR restriction. Results outside IPv6 space or the restricted network are rejected without wrapping.
- Adds Excel (XLSX) export using the same filtered records as CSV. Address counts are explicit text cells for exact large integers on direct opening, with frozen headers, column filters and readable widths.
- The candidate detail Report menu adds “Save current range as CSV” for every record matching the browsing filter.
- CSV retains original candidate numbers, physical lines, duplicates, input, normalized networks, availability, exact occupied/free counts, overlap counts across all candidates and host-bit normalization flags.
- Uses UTF-8 with BOM, standard CSV quoting and line endings. Headers and statuses follow the interface language at actual save time. Counts use full decimal digits; import count columns as Text in Excel.
- Empty ranges disable CSV output. Filter changes, candidate edits or closing the window cancel pending old output, with overwrite confirmation and save conflict protection.
- Both home pages keep top sections text-only and place screenshots in the middle software gallery. Document checks reject top images; earlier notes use the Update History text link.

## V1.22 范围报告与候选重叠详情

- 候选详情新增“范围报告”菜单，可复制或保存当前浏览范围内全部匹配候选的 TXT 报告。
- 新增候选间重叠来源详情：列出与当前候选重叠的其他候选序号、原始行号、相同／包含关系、交集 CIDR 及精确地址数。
- 重叠来源按需对照本次全部候选，包含浏览范围之外的项；详情报告复制和 TXT 保存一并输出，空闲／占用 CIDR 仍按基准清单计算。
- 报告保留原始候选序号、物理行号、重复项、输入与规范化网段、可用性和精确地址数量；候选间重叠条数沿用本次全部候选的统计。
- 无匹配项时禁用范围报告输出；切换范围、修改候选或关闭窗口会中止旧报告保存，切换后再切回同一范围也不会继续旧保存。
- 在同一范围内前后浏览不影响整份范围报告保存；报告使用实际保存时的界面语言，沿用覆盖确认及保存冲突保护。
- 同步中英文菜单、使用说明和实际界面截图；首页与关于窗口仅展示最新版更新，旧版通过“历史更新”文字链接查看。

## V1.22 Range Reports and Candidate Overlap Details

- Candidate details add a Report menu to copy or save a TXT report of every candidate matching the current browsing filter.
- Adds candidate overlap sources: other original candidate numbers and source lines, equality/containment relationships, intersection CIDRs and exact address counts.
- Overlap sources are computed on demand against all original candidates, including entries outside the browsing filter. Complete detail reports include them in copy/TXT output; free/occupied CIDRs still use the baseline list.
- Reports retain original candidate numbers, physical line numbers, duplicates, input and normalized networks, availability and exact address counts. Candidate overlap counts retain the statistics for all original candidates.
- Empty ranges disable report output. Filter changes, candidate edits or closing the window cancel pending old-report saves, including changing away and back to the same filter.
- Navigating within the same range keeps the complete range report valid. Reports use the interface language at actual save time, with overwrite confirmation and save conflict protection.
- Updates both languages, user instructions and actual interface screenshots. Home pages and About show only current notes; earlier releases use the Update History text link.

## V1.21 候选详情按状态筛选

- 候选详情新增“浏览范围”：全部候选、全部空闲、部分占用、全部占用、存在占用冲突，支持在匹配候选之间连续浏览。
- 保留原始候选序号、物理行号和重复项，底部导航及序号跳转均遵循所选范围；显示匹配数与总数。
- 无匹配项时清空旧详情并禁用输出，切换范围后可恢复浏览；范围切换期间拒绝保存旧详情。
- 跳转按钮增加“跳转”文字，英文显示“Go”；中英文、浅深主题及最小窗口同步适配。
- 首页及关于窗口只展示 V1.21，旧版收入“历史更新”文字链接；同步使用说明和实际界面截图。

## V1.21 Browse Candidate Details by Status

- Candidate details add a Browse filter: all candidates, entirely free, partly occupied, fully occupied or any occupied overlap, with navigation between matching candidates.
- Retains original candidate numbers, physical source lines and duplicates. Bottom navigation and index jumps follow the filter; matched and total counts are shown.
- Empty filters clear old details and disable output. Changing the filter restores browsing and rejects pending saves of old details.
- The jump button adds a visible “Go” label; both languages, themes and the minimum window size are supported.
- Home pages and About show V1.21 only, with previous releases under the Update History text link; user instructions and actual interface screenshots are updated.


## V1.20 候选详情连续浏览与文档整理

- 批量候选详情采用与“子网结果”一致的底部固定导航栏，提供首项、上一项、下一项、末项、序号跳转与总数；自动同步批量页候选序号。
- 保留重复候选及原始行号，沿用同一基准快照与所选内部 CIDR 类别；首末项禁用越界按钮。
- 切换详情立即清除旧结果，保存期间切换候选时拒绝旧输出；不修改基准清单或批量检查结果。
- 首页与关于窗口仅展示当前版本更新，旧版本归入“历史更新”；关于窗口的历史与返回链接均可离线使用。
- 使用说明与更新日志分开维护，同步中英文文档及对应语言的实际界面截图。

## V1.20 Continuous Candidate Details and Documentation Cleanup

- Batch candidate details use a fixed bottom navigation bar matching Subnet Results: first, previous, next, last, index jump and total count, synchronized with the batch-page candidate number.
- Retains duplicate candidates, physical line numbers, the baseline snapshot and the selected internal CIDR category; boundary buttons are disabled.
- Switching details clears old results and rejects pending saves of the previous candidate, without changing the baseline list or batch results.
- Home pages and About show only the current release. Earlier releases move to Update History, with offline history/return links in About.
- User instructions remain separate from release notes; both languages and matching actual interface screenshots are updated.


## V1.19 批量候选导入与运行组件更新

- 修订：修复 Windows 正常文件被误判为读取期间变化，恢复计算方案、规划项目和候选清单导入。

- 批量可用性新增 TXT／CIDR 和规划项目 JSON 导入；JSON 只取清单文本，保留注释、空行和重复候选。
- 替换已有候选前确认；取消、文件错误或对话框期间内容变化时保留原输入和结果，成功导入后再手动检查。
- 优化普通文件读取和变化提示；清单悬停内容按原文显示特殊字符。
- PyQt6 与 Qt 运行组件升级至 6.12.0，使用 Riverbank 官方预发布源；保持现有 PyQt 界面与单文件构建方式。
- 保留候选详情、内部 CIDR 输出、地址工具右键复制及关于页排版；同步中英文说明与对应语言截图。

## V1.19 Batch Candidate Import and Runtime Update

- Revision: fixes unchanged Windows files being reported as modified during reading, restoring calculation-plan, planning-project and candidate imports.

- Batch Availability imports TXT/CIDR and planning-project JSON; JSON uses list text only, retaining comments, blank lines and duplicate candidates.
- Replacing candidates requires confirmation. Cancellation, file errors or dialog-time content changes preserve existing input/results; imported content is checked explicitly afterward.
- Improves ordinary-file reading and change messages; list tooltips display special characters literally.
- Updates PyQt6 and Qt runtime components to 6.12.0 from Riverbank's official pre-release index, retaining the existing PyQt interface and one-file build.
- Retains candidate details, internal CIDR output, address-tool context menus and About formatting; updates both languages and matching screenshots.

## V1.18 批量候选详情与界面整理

- 批量可用性新增候选详情：按输入顺序选择序号，查看候选对应的基准冲突原始行、精确空闲／占用范围，复制或保存候选内部的空闲／占用 CIDR。
- 保留重复候选及原始行号，详情输入只读，按需检查单条候选；使用同一基准快照，不改变占用清单，也不为候选互相预留。
- 切换候选、修改批量输入或关闭查询窗口时清除旧详情，保存期间发生上述变化时拒绝旧输出。
- 合入展示修订：报告明确区分“输入／所属网段”；使用说明与版本日志分开，关于窗口仅展示当前 V1.18 日志；各正文大标题居中并与下方小标题留白。
- 保留按附件决定是否构建 EXE 的 Release 工作流，以及不抓取历史标签的 main 祖先校验；本版不修改历史标签或仓库设置。

## V1.18 Batch Candidate Details and Interface Cleanup

- Batch Availability adds candidate details: select a number in input order to inspect baseline conflict source lines, exact free/occupied ranges, and copy or save CIDRs inside that candidate.
- Duplicate candidates and physical source line numbers are retained. Read-only details are computed on demand against the same baseline snapshot; they neither change the occupied list nor reserve space between candidates.
- Changing the selected candidate, editing batch input or closing inspection invalidates old details and rejects pending stale saves.
- Includes presentation revisions: explicit input/containing-network labels; separate user help and release notes, with only current V1.18 notes in About; centered main document titles with spacing before subheadings.
- Address-format and two-network results use context-menu copying instead of right-side copy icons, retaining continuous 128-bit binary and complete reports. Both languages, matching screenshots, i18n and security checks are updated.
- Retains attachment-aware EXE Release builds and main ancestry validation without fetching historical tags. This release does not change historical tags or repository settings.

## V1.17 展示修订 / Presentation revision

中文：关于所有文档大标题统一居中与下方留白；地址工具复制入口改为结果右键菜单，保留连续 128 位及完整报告。批量报告明确区分原始输入与所属网段；使用说明按功能编排，移除历史版本摘要；关于窗口新增独立版本更新页，仅展示当前 V1.17，中英文切换同步。

English: All About document titles use centered alignment and spacing. Address-tool context menus replace copy icons while preserving continuous 128-bit output and complete reports. Batch reports label original input and containing network explicitly. Help uses functional instructions without historical highlights. A separate About tab displays only current V1.17 release notes in the selected language.

# 开发说明 / Development Notes

本文采用中英对照，中文在前、英文在后。 / This document presents Chinese first, followed by English.

## V1.17 候选类别与标签检出 / Candidate Categories and Tag Checkout

`BatchAvailability.cidr_output()` 按占用／空闲整数计数筛选完整候选网段，统一规范化、首次顺序去重并保留包含项。`BatchAvailabilityPanel` 复用类别变更通知、数量刷新及对话框前后的输出身份保护；完整报告不受类别影响。专项测试位于 `tests/test_batch_categories.py`。

`BatchAvailability.cidr_output()` selects whole networks using exact occupied/free counts, retaining first-input order and containment after normalization/deduplication. The panel reuses category notifications, count updates and save identity guards; the complete report is unchanged. See `tests/test_batch_categories.py`.

Windows 构建检出深度改为 1 且不拉取标签。`tools/release_assets.py history` 先核对版本，判断浅克隆状态，只抓取 main；浅克隆使用 `--unshallow --no-tags` 补齐历史，再检查 HEAD 是否为 main 的祖先。抓取和祖先检查失败均拒绝发布，不删除远端标签。测试包含带大小写冲突标签的真实浅克隆。

Windows checkout uses depth 1 without tags. The history command validates the version, checks shallow state, fetches only main with `--unshallow --no-tags` when needed, then checks HEAD ancestry. Fetch/ancestry failures block publication. Remote tags are untouched; tests include a real shallow clone with case-variant tags.

## V1.15 候选网段可用性与本地化截图 / Candidate Availability and Localized Screenshots

`core/network_availability.py` 将占用并集区间裁剪到候选 CIDR 内，保留冲突的原始记录，再从候选中扣除裁剪后的占用并集；整个过程不枚举地址。`AvailabilityPanel` 与现有查询面板共用有数量上限的 CIDR 输出及报告保存保护。

`tools/check_doc_images.py` 根据 `docs/screenshots/catalog.json` 核对截图语言与 SHA-256。文件名以 `_EN` 结尾的本地化 Markdown 文档必须使用英文截图，其余 Markdown 文档必须使用中文截图；截图文件名明确标注语言代码。检查在 `build_manifest.py` 生成构建清单前及静态检查作业中运行。新增截图须人工核对，并更新对应目录记录。

`core/network_availability.py` clips occupied union intervals to a candidate CIDR, preserves original conflicting records, and subtracts the clipped union without enumerating addresses. `AvailabilityPanel` shares bounded CIDR output and report save guards with existing inspection panels.

`tools/check_doc_images.py` verifies screenshot language and SHA-256 against `docs/screenshots/catalog.json`. Localized Markdown filenames ending `_EN` require English assets; the remaining Markdown documents require Chinese assets. Screenshot filenames carry explicit locale codes. The check runs before `build_manifest.py` and in the static checks job. New captures must be reviewed and their catalog entries regenerated.

## V1.14 空闲容量总览 / Capacity Overview

`core/subnet_capacity.py` 基于完整空闲区间计算各前缀的容量，与分配建议共用 `aligned_blocks()`，确保对齐规则一致。计数使用精确整数，报告最多 129 行，不枚举地址。现有有界清单解析器负责校验占用记录及其是否位于父网段内。

`CapacityPanel` 复用只读清单快照和报告输出控制器。编辑父网段立即使旧结果失效；保存时在对话框返回后复核结果身份，并沿用文件版本冲突检查。容量总览独立于规划项目 JSON，不修改分配参数。

`core/subnet_capacity.py` calculates all prefix capacities from complete free-space intervals. `aligned_blocks()` is shared with allocation suggestions to preserve alignment semantics. Counts use integers, with at most 129 report rows and no address enumeration. The existing bounded list parser validates occupied records and parent containment.

`CapacityPanel` reuses the read-only inspection snapshot and report output controller. Parent edits invalidate results. Save operations validate result identity after dialogs and use the existing file version conflict checks. The overview is independent from project JSON and does not mutate allocation parameters.

## V1.13 翻译维护 / Translation Maintenance



## V1.13 查询与比较结果输出 / Inspection Output

`CidrOutput` 通过区间分解精确统计全部 CIDR 块，最多保留 5,000 条明细；不完整清单禁止序列化输出。地址归属查询的输出仅对规范化网段去重，不做聚合；覆盖比较则对所选数学集合生成精确聚合结果。保存对话框前后保留并复核结果、类别和输出对象的身份，避免写入过期数据。新增回归测试见 `tests/test_inspection_output.py`。

`CidrOutput` counts all exact blocks using interval decomposition and retains at most 5,000 CIDRs. Incomplete lists refuse serialization. Lookup output deduplicates normalized networks without aggregation; coverage output aggregates each selected mathematical set exactly. Output actions retain result, category and output identity across save dialogs. New regression coverage: `tests/test_inspection_output.py`.

# V1.12 清单分析扩展 / List Analysis Extensions

新增模块 `core/list_inspection.py`、`ui/list_inspection_dialog.py`。地址归属查询保留重复及包含记录，最长前缀优先；覆盖比较先归并区间，再做差集和交集，不枚举地址。独立窗口持有只读清单快照；查询和比较输入不持久化，导出报告复用现有保存冲突保护。JSON 格式不变。

New membership and coverage comparison modules use bounded parsing, interval unions and differences without enumerating addresses. The dialog holds a read-only source snapshot; reports reuse conflict-safe text saving. Project JSON remains unchanged.

# V1.12 开发说明 / Development Notes

规划项目在关闭和恢复前检查未保存输入。比较清单、父网段及分配参数，不把结果页签浏览视为内容修改；确认期间检查快照，保存取消或失败时中止操作。

# V1.11 开发说明 / Development Notes

新增 `core/planning_project.py`、`services/project_storage.py`、`ui/project_controller.py`。规划项目格式与计算方案分离，共用受限 JSON 读取和冲突保护写入。未完成的字段按草稿保留，恢复不信任派生结果。

