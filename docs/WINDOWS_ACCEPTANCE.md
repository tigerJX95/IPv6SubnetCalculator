## V1.49 操作验收 / Operation checks

- 单一规格分配中分别粘贴 `/00640` 与数量 `0001234`。确认提示输入过长，修正前无法生成或保存截断的值。 / Paste `/00640` and `0001234` into the prefix and count fields in separate trials. Check that neither can be used to generate or save a truncated value.
- 基准分两行输入 `::/127` 和 `::3/128`，候选依次为 `::3/126`、`::4/126`、`::3/126`、`::/127`。选择“部分占用”，翻到第二项，核对三语界面均显示原始序号 3、匹配位置 2/2。 / Use `::/127` and `::3/128` as the baseline with those four candidates in order. In the partially occupied subset, verify original index 3 and match 2 of 2 in all three languages.
- 将 `2001:db8::/32` 划分到 `/64`，按序号范围导出。输入非法起始序号后确认，再改回 1，检查错误标记和容量估算。测试时取消保存。 / Split `2001:db8::/32` into `/64` subnets. Choose an index range, confirm an invalid first index, then restore 1. Check the field marker and size estimates. Cancel before saving.

## V1.48 操作验收 / Operation checks

- 将 `2001:db8::/32` 划分到 `/64`，检查导出默认选取 1～1,000。分别输入结束序号 100,000、100,001、10,000,001 和 100,000,001，核对容量估算、警告与确认级别。大范围测试请在确认时取消，无需写入大文件。 / Split `2001:db8::/32` into `/64` subnets. Verify the default range of 1–1,000. Try end indices 100,000, 100,001, 10,000,001 and 100,000,001. Check size estimates and warnings. Cancel large exports at confirmation.
- 在空间充足的目标盘检查超过一亿条时输入小写 `export` 不能确认，大写 `EXPORT` 才启用确认按钮。按 Esc 退出。对 `::/0` 划分至 `/128`，检查无法导出全部且仍可选取末尾两条。 / On a drive with sufficient space, verify that only uppercase `EXPORT` enables confirmation above 100 million rows. Press Esc. For `::/0` split into `/128`, verify that exporting all is blocked and selecting the final two entries still works.

## V1.46 操作验收 / Operation checks

- 安装或启动后打开地球菜单，在简体中文、繁體中文、English 之间切换。检查计算结果和输入保持原样，重启后恢复所选语言。/ Switch among all three languages and verify that inputs and results survive, and the selection persists after restarting.
- 在繁體中文模式下打开文件选择器、确认框和「關於」，核对帮助、最近三个版本及更新历史链接。导出子网清单 XLSX，检查工作表名和表头。/ In Traditional Chinese, check file selection, confirmation, Help, the three recent release entries and the history link. Export a subnet-list workbook and verify the sheet name and column headers.

## V1.40 操作验收 / Operation checks · 2026-12-01

- 打开工具方案后，在外部将名称由“计划A”改为等长的“计划B”，立即在程序中保存；应拒绝覆盖并保留外部内容，程序中的未保存输入仍可另存。提交阶段发生冲突时应留下完整恢复 JSON。 / Open a tool workspace, externally change its name from “Plan A” to the equal-length “Plan B”, and immediately save in the application. The save must reject overwriting, preserve the external contents, and leave local inputs available for Save As. A conflict during the final commit must retain a complete recovery JSON.

- 在中英文、深浅主题及 100%／125%／150%／200% 缩放下，检查“导航”右侧的面板开关：展开时箭头向左，折叠时向右；按 Enter／空格可切换。选中子项应以连续整行反差底色显示，缩进区不出现独立方块；折叠栏地址工具使用双向换算箭头。折叠栏悬停提示应说明页面，地址工具按钮可打开全部工具菜单，切换后保留输入与结果。 / In both languages and themes at 100%, 125%, 150% and 200% scaling, check the panel toggle to the right of Navigation: left arrow when expanded and right arrow when collapsed; Enter and Space toggle it. Selected child rows have a continuous contrasting background without separate indentation blocks; Address Tools uses bidirectional conversion arrows. Rail tooltips identify pages, the tools menu lists every tool, and navigation preserves inputs and results.
- 保存包含 ULA 前缀和 NAT64 方向的工具方案，修改输入后重新打开；确认恢复具体输入、清除旧结果、不重新生成 ULA；取消退出时继续保留未保存内容。 / Save a tool workspace with a ULA prefix and NAT64 direction, change inputs, and reopen it. Verify literal input restoration, cleared derived results, no ULA regeneration, and preservation of unsaved content when exit is cancelled.

## V1.39 操作验收 / Operation checks · 2026-11-28

- 计算 `2001:1::3/128`，检查中英文任播名称、IANA 属性和复制摘要；改为 `2001::/23`，确认显示混合范围且不沿用单项登记。 / Calculate `2001:1::3/128` and check the anycast name, IANA attributes and copied summary in both languages. Change to `2001::/23` and check that the mixed range does not show single-entry attributes.

## V1.34 操作验收 / Operation checks · 2026-11-15

- 筛选 `::3 - ::8`，检查起止地址均计入、复制与保存的交集一致；反向范围、缺少端点或无匹配时，禁用复制和保存交集。 / Filter by `::3 - ::8`. Check that both endpoints count and that copied and saved overlaps agree. Reversed, incomplete, or unmatched ranges disable exact copy and save.

## V1.33 操作验收 / Operation checks · 2026-11-15

- 筛选 `::3`，验证原有保存输出完整的 `::2/127`，新增导出只输出 `::3/128`；无效或无匹配时禁用。 / Filter for `::3` and verify that the existing save writes `::2/127` while the new export writes only `::3/128`. Check that invalid and unmatched filters disable export.

- 在双网段 CIDR 详情筛选 `::3`，若唯一匹配条目为 `::2/127`，检查覆盖数为 2、命中数为 1；筛选无匹配时命中数为 0，清空筛选后仅显示覆盖数。分别检查中英文。 / In two-network CIDR details, filter for `::3` with `::2/127` as the only match. Check coverage of 2 and a match count of 1. An unmatched query shows 0 matches, and clearing the filter shows coverage only. Check both languages.

## V1.32 操作验收 / Operation checks · 2026-11-11

- 输入或粘贴 1280、0640、0000，确认拒绝计算；修正为 128 后恢复正常。 / Enter or paste 1280, 0640 and 0000, verify rejection, then correct to 128 and calculate.
- 筛选双网段详情并保存 TXT，检查精确地址数、文件行序与可见条目一致，以及空结果、取消和覆盖确认。 / Filter two-network details and save TXT. Check the exact address count, saved order, empty results, cancellation, and overwrite confirmation.

## V1.31.1 操作验收 / Operation checks

- 打开已保存的方案，用另一程序修改同一文件，再按 Ctrl+S；检查外部内容和本地编辑均保留，另存正常。 / Open a saved plan, edit it in another program, then press Ctrl+S. Check that both edits survive and Save As works.
- 粘贴超过 200 字符的 CIDR 筛选文本，检查提示和复制状态；缩短为有效查询后应恢复。 / Paste a CIDR filter longer than 200 characters, check the error and disabled copy action, then shorten it to a valid query.

## V1.31 新增操作验收 / New operation checks

- 筛选同一组 CIDR：输入单地址定位包含条目，输入 CIDR 匹配全部重叠条目；检查无匹配、非法输入、清空筛选及复制可见结果。 / Filter by address and overlapping CIDR, then check no matches, invalid input, clearing the filter and copying visible results.
- 焦点在筛选框时 Ctrl+C 复制输入文本，焦点在表格时 Ctrl+C 复制选中 CIDR；中英文和浅色、深色主题下均可操作。 / Ctrl+C copies selected input text in the filter and selected CIDRs in the table. Check both languages and themes.

## V1.30 新增操作验收 / New operation checks

- 验证完整 CIDR 详情的顺序、起止地址、多选复制、空类别与结果失效。 / Check CIDR detail order, endpoints, multi-row copying, empty categories and invalidation.

## V1.29 新增操作验收 / New operation checks

- 检查双网段 TXT 保存、空类别、切换类别后的旧保存及覆盖冲突。 / Check relation TXT saves, empty categories, category changes during save and overwrite conflicts.

## V1.28 新增操作验收 / New operation checks

- 验证并集与互斥部分在包含、相邻、独立和相同网段下的计数、复制及转入子网清单。 / Check union and symmetric difference counts, copying and transfer for contained, adjacent, separated and identical networks.

## V1.27 新增操作验收 / New operation checks

- 交换包含关系中的 A/B，核对原始文本、方向、当前类别和复制结果。 / Swap A/B in a containment example and check raw inputs, direction, selected category and clipboard.
- 验证双网段 CIDR 转入清单、拒绝替换、确认期间切换类别，以及最小窗口下的范围总数。 / Verify relation transfer, declining replacement, changing category during confirmation, and range totals at minimum window width.

## V1.26 新增操作验收 / New operation checks

- Verify category counts, complete clipboard output, empty categories, input invalidation and both languages/themes. / 检查类别计数、完整复制、空类别、输入变更失效及双语双主题。

## V1.25 新增操作验收 / New operation checks

- 对压缩／展开写法执行地址归属查找，验证重复候选和原始序号保留；CIDR 重叠须包含包含关系、排除相邻。 / Verify address queries across spellings, duplicate/original identities, containment matches and excluded adjacency.
- 非法 IPv6、IPv4、区域标识或缺少前缀须提示并禁用旧输出，清空／修正／重置可恢复。 / Invalid queries disable old output; clearing, correction and reset recover.
- 比较范围报告、CSV／Excel 与筛选 CIDR，确认记录保留重复、CIDR 仅去重而不合并包含／相邻网段。 / Reports retain records; filtered CIDRs only deduplicate without merging.
- 文件选择／覆盖确认期间切换搜索方式再切回，旧输出须中止；最小窗口、中英文和较大字体下报告仍至少 120px。 / Mode changes away/back cancel pending saves; both languages and larger fonts preserve at least 120px report space.

## V1.24 新增操作验收 / New operation checks

- 验证“全部空闲＋有候选重叠＋关键词”交集、原始序号跳转、空结果和一键重置。 / Verify availability/overlap/keyword intersections, original-index jumps, empty results and reset.
- 连续输入时旧报告与导出立即禁用，停止后更新；Enter 立即更新，关闭后不恢复旧窗口。 / Edits immediately disable old output; idle/Enter apply, and closing prevents delayed restoration.
- TXT／CSV／Excel 使用同一匹配记录；保存期间改动搜索／筛选再改回也应中止旧保存。 / All output formats use identical matching records; changing filters away and back cancels pending saves.
- 核对中英文、浅深主题及最小窗口布局，确认重叠来源仍可包含筛选范围之外的候选。 / Check both languages/themes and minimum size; overlap details may still list sources outside the filter.

## V1.23 新增操作验收 / New operation checks

- 在地址工具滚动到底部，分别验证完整 ip6.arpa 双向转换及正负地址偏移；检查越界拒绝、可选网段、右键复制、切换语言与最小窗口滚动。 / Scroll to the new address tools and verify reverse DNS round trips, signed offsets, bounds, optional CIDRs, context-menu copying, language switching and minimum-size scrolling.
- 导出 Excel（XLSX）并直接打开：九列与 CSV 相同，原始序号和重复记录保留；`/0` 的地址数量为完整文本，表头冻结、筛选和列宽可用。中英文菜单、表头及工作表名分别核对。 / Export and directly open XLSX: compare nine columns to CSV, retain original indices/duplicates, verify complete `/0` counts as text, frozen headers, filters and widths; check both languages.
- 在中英文界面分别导出“部分占用”范围 CSV，验证原始第 1、3 项和重复记录保留；UTF-8 BOM 正确，中文不乱码。 / Export the partly occupied range in both languages; check original indices 1 and 3, duplicates and UTF-8 BOM.
- 在 Excel 使用“数据 → 从文本/CSV”导入，将地址数量列设置为文本，验证 `/0` 的 `340282366920938463463374607431768211456` 完整保留。 / Import using Data → From Text/CSV, set count columns to Text, and verify the complete `/0` count.
- 文件选择／覆盖确认期间切换语言，确认 CSV 标签使用最终语言；同一范围内导航仍可保存。 / Change language during file selection or confirmation; verify final-language labels and navigation within one range.
- 切换范围后再切回、编辑候选或关闭窗口应中止旧保存；取消、扩展名错误和外部文件修改应保留原内容。 / Changing away and back, editing candidates or closing must stop pending saves; cancellation, invalid extensions and external file changes preserve original content.

## V1.22 新增操作验收 / New operation checks



1. 按四项示例选择部分占用，使用范围报告菜单复制和 TXT 保存；核对序号 1、3、重复项、原始行及精确计数。/ Copy/save the partial filter in the four-item example; verify original items 1/3, duplicates, source lines and exact counts.
2. 保存期间切换范围、切换后切回、关闭窗口均应拒绝旧输出；同范围前后浏览允许保存，文件采用实际保存时语言。/ Filter changes, away/back and closure reject old saves; within-filter navigation stays valid and output follows save-time language.
3. 空范围菜单禁用；中英文浅深主题和最小窗口下，确认 Report 菜单和底部导航完整。/ Empty filters disable Report; verify menu/navigation in both languages/themes at minimum size.
4. 使用四项重叠来源示例，核对重复／包含／相邻、原始行号、交集与地址数；复制及保存完整详情包含两部分，英文模式无中文界面残留。/ Verify the four-candidate overlap example, relationships, source lines, exact intersections/counts and complete bilingual copy/save output.

## 新增操作验收 / New operation checks

1. 用说明中的四项候选逐个切换五种范围，核对原始序号、重复项、匹配总数及首末边界；不在范围内的跳转保留报告。/ Switch all five filters with the four documented candidates; verify indices, duplicates, counts, boundaries and rejected nonmatching jumps.
2. 选择没有匹配项的范围，确认旧详情和输出清空；切回全部候选可恢复。保存对话框期间切换范围应拒绝旧输出。/ Empty filters clear details/output and recover on All; switching during saving rejects old output.
3. 中英文浅深主题与最小窗口下，确认“跳转／Go”文字完整、范围控件可用；关于窗口只显示最新版更新，历史链接打开 V1.20。/ Verify visible Go text and filters in both languages/themes at minimum size; current notes/history show the right release.

## 新增操作验收 / New operation checks

1. 批量检查三项（含重复项），在详情底部通过首项、前后项、末项及序号跳转浏览，检查总数、原始行号、边界禁用和 CIDR 类别保持；无效序号保留当前报告。/ Browse three candidates including duplicates using the bottom First/Previous/Next/Last buttons and index jump; verify count, source lines, boundaries and retained CIDR category. Invalid indices retain the current report.
2. 保存期间切换详情，确认不写入旧输出；修改候选后旧详情失效。/ Switch during saving to reject stale output; editing candidates invalidates details.
3. 关于窗口从最新版进入历史更新并返回；离线切换中英文、浅深主题，确认标题居中和链接正常。/ Navigate current notes/history offline; switch languages and themes and verify centered titles and links.

## 新增操作验收 / New operation checks

1. 关于窗口确认 PyQt6 与 Qt 均显示 6.12.1；安装时通过带哈希的 requirements-build.lock 使用官方 PyPI 源。/ Confirm both runtime versions in About and the hash-locked official PyPI installation.
2. 批量可用性导入 TXT／CIDR 或规划项目 JSON，确认仅候选文本变化，基准、父网段和分配参数保持原样。/ Import candidates without restoring baseline or allocation parameters.
3. 已有候选时确认替换；取消、无效编码和超限文件应保留原结果。/ Check replacement confirmation and preservation on cancellation or errors.
4. 在中英文、浅深色主题下检查文件夹入口、候选详情、关于页标题及右键复制。/ Inspect both languages/themes, candidate details, document headings and context menus.

## 新增人工验收（待 Windows 执行） / New manual acceptance (pending Windows)

1. 基准输入 `::/127` 与 `::3/128`，批量候选输入 `::3/126`、`::4/126` 及重复的 `::3/126`，确认候选序号上限为 3。/ With this baseline and these candidates, confirm the candidate number limit is 3.
2. 查看第 1 项详情：输入只读、所属网段为 `::/126`，冲突原始行完整，空闲 CIDR 为 `::2/128`，占用 CIDR 为 `::/127` 与 `::3/128`。/ Inspect read-only input, containing network, conflict lines and exact free/occupied CIDRs.
3. 复制／保存详情报告及两个 CIDR 类别，重新导入 CIDR；修改批量输入、切换序号、关闭或 Esc 返回后，不应留下可保存的旧详情。/ Copy/save reports and both categories; reimport CIDRs and verify stale-detail guards.
4. 切换中英文和浅深色，缩小窗口检查序号和详情按钮可见、报告可滚动；原批量报告、输入、基准清单不被改写。/ Check both languages/themes and minimum windows without changing batch data.
5. 关于窗口检查五个页签：使用说明没有历史更新摘要；版本更新仅为 V1.18；正文大标题居中并与小标题留白。/ Check the five About tabs, current notes and heading spacing.
6. 地址工具右侧复制图标已移除；结果右键复制选中文本、当前／全部格式、连续 128 位二进制及完整关系报告；非法输入后不得复制旧结果。/ Verify context-menu copying and stale-result invalidation in Address Tools.

## 查询输出检查 / Inspection output checks

- 检查归属查询的去重 CIDR 复制和 TXT 保存，再导入验证；报告仍保留重复行。
- 检查新增／移除／共同覆盖输出方向、类别切换、空结果及 5,000 条限制。
- 检查保存取消、覆盖拒绝和冲突；保存框打开时切换类别不应保存旧内容。
- 检查中英、深浅主题、最小窗口及高 DPI 下新增控件。

# 清单查询与覆盖比较 / List Lookup and Coverage Comparison

- 点击子网清单顶部查询图标；确认地址归属查询列出全部匹配网段和原始行号，最长前缀优先。
- 对比 TXT 和规划项目 JSON；确认新增／移除方向、空清单与等价拆分，原规划项目不变。
- 检查中英、深浅主题、最小窗口、键盘操作、报告复制和 TXT 保存；取消覆盖或目标冲突时保留已有文件。
- Verify all matches and line numbers, exact comparison direction, imports, unchanged source projects, themes, languages, minimum size, clipboard and conflict-safe saving on Windows.

# 手工检查 / Manual checks

1. 新建规划草稿后关闭，分别选择保存、放弃、取消；取消或保存失败应保留窗口与原文。
2. 仅切换结果页签再关闭，不应出现规划修改提示。
3. 打开其他项目时先保存当前草稿；取消文件选择或保存冲突时保留原工作。
4. 后台检查中关闭，任务取消后应出现未保存提示；取消退出后窗口可继续使用。
5. 在简体中文、English、浅色、深色和高 DPI 下检查提示按钮、状态标签与窗口布局。

# Windows 验证 / Windows Verification

V1.10 增加清单／规划 TXT 保存与结果回流。需要在 Windows 中验证语言切换、显示缩放及打包资源，既有功能验证继续保留。

V1.10 adds list/planning TXT saves and protected result transfer. Verify switching, DPI and packaged resources on Windows alongside existing workflows.

## 自动检查 / Automated Checks

1. 在源码根目录运行 `build.cmd`，构建当前版本。/ Run `build.cmd` from the source root.
2. 运行 `verify.cmd`，等待结束。/ Run `verify.cmd` and wait for completion.
3. 查看 `verification/SUMMARY.md` 和 `verification/summary.json`，保留报告。/ Review and retain both reports.

源码程序与 EXE 会分别运行同一组隔离检查。报告应显示正确版本、相同源码／资源指纹、各阶段通过及 `windows_automated_checks: passed`。导出样本为 100,000 条 TXT 与 20,000 条 XLSX。源码回归还覆盖 8,385 种合法前缀组合、随机网段、150 轮连续界面操作，以及导出失败恢复。

The source application and executable run the same isolated checks. Reports should show the expected version, matching source/resource fingerprints, passed stages, and `windows_automated_checks: passed`. Export samples use 100,000 TXT rows and 20,000 XLSX rows. Source regression additionally covers 8,385 valid prefix pairs, seeded random networks, 150 continuous UI-operation cycles, and export-error recovery.

自动检查会连续打开／关闭窗口、切换主题、调整窗口大小和最小化恢复，Windows 上可能看到快速闪动；这是测试脚本的主动操作，普通 EXE 启动不执行这些动作。请在检查期间避免手动操作这些窗口。完整回归包含剪贴板功能测试，结束时恢复检查前的剪贴板数据。

Automated checks open/close windows, switch themes, resize and minimize/restore. Rapid visible changes on Windows are scripted actions; normal EXE startup does not perform them. Avoid interacting with test windows during the run. The full regression suite includes clipboard tests and restores the original clipboard data when it finishes.

## 人工检查 / Manual Checks

| 场景 / Scenario | 验证内容 / Expected behavior | 结果 / Result |
|---|---|---|
| 中英切换 / Languages | 地球入口位置、两语言浅深主题、错误／悬停／弹窗／表格／帮助即时更新；保留结果、页码、选择、定位、清单、规划及关于阅读状态 / Verify all translated surfaces and retained work | 待验证 / Pending |
| 重启与兼容 / Restart and compatibility | 重启恢复语言；中文名称备注及方案跨语言保存一致；后台任务完成采用当前语言；标准文件选择器输入文件名不变 / Verify persistence, data compatibility and asynchronous completion | 待验证 / Pending |
| 方案拖放 / Plan drops | 中文路径 JSON 拖到标题、输入框、编辑区和表格；确认／取消及未保存的保存／不保存／取消；坏文件、多文件、文件夹和 TXT 明确拒绝；不改源文件，不额外执行计算或导出；后台任务时阻止 / Check whole-window drops, transaction safety and busy handling | 待验证 / Pending |
| 输入提示 / Input feedback | 两种主题测试网络、目标前缀、地址工具、定位、范围、父网段及清单错误；红框、警示图标、加粗原因，编辑后恢复 / Verify visible errors and recovery in both themes | 待验证 / Pending |
| 中文弹窗 / Chinese dialogs | 英文 Windows 显示语言下检查打开／保存、覆盖、未保存、错误、导出确认、文件浏览和右键菜单；所有标准按钮为中文 / Check standard dialog text/buttons with English Windows display language | 待验证 / Pending |
| Windows 环境 / Environment | 记录 Windows 版本、Python 架构、显示缩放比例 / Record Windows version, Python architecture and display scaling | 待验证 / Pending |
| 独立启动 / Portable startup | EXE 在未安装 Python 的 Windows 机器上启动；路径含空格或中文时资源完整 / Launch on Windows without Python, including paths with spaces or Unicode | 待验证 / Pending |
| 显示与主题 / Display and themes | 在常用缩放比例及最小窗口下查看四个页面、详情和导出弹窗；内容可读、无异常黑底、提示完整 / Check all four pages and dialogs at normal scaling and minimum size | 待验证 / Pending |
| 状态保留 / State retention | 定位、选择后切换主题／标签及最小化恢复，页码、范围和滚动位置符合预期；重启记住主题 / Verify navigation, selections, scrolling and saved theme | 待验证 / Pending |
| 计算边界 / Calculation boundaries | 默认示例、原前缀等于目标前缀、`::/0 → /128`、单地址 `/128` 及非法输入均正确 / Check default, equal prefixes, full space, single address and invalid input | 待验证 / Pending |
| 摘要复制 / Summary copying | 两种主题复制到记事本，检查网络、目标前缀、范围、精确容量和用途提示；编辑输入后复制旧摘要，重算后更新；非法重算禁用 / Paste in Notepad in both themes, verify exact data and guidance, edited-input snapshot behavior, valid update and invalid-input disabling | 待验证 / Pending |
| 计算方案 / Calculation plans | 中文名称备注、最大空间末页、多选和范围高亮往返；损坏文件保留当前工作；文件锁定保存失败保留原文件；关闭和打开前保存／放弃／取消均正确 / Unicode metadata, maximum-space views, selections, corruption, locked files and unsaved prompts | 待验证 / Pending |
| 子网清单 / Subnet lists | UTF-8／BOM 中文文件路径、错误行号、规范化与去重复制、重复／包含／相邻计数；5,000 条与海量关系明细上限；取消和退出安全；两种主题及最小窗口正常 / Check Unicode import, exact counts, bounded details, clipboard, cancellation, closing and themes | 待验证 / Pending |
| 空闲空间与整理 / Planning | 检查空清单、完全占用、重复包含、越界拒绝、精确容量、整理覆盖不变、明细截断禁用复制、取消退出、浅深色透明关于图标 / Check empty/full occupancy, overlap, rejection, exact counts/coverage, bounded-copy protection, cancellation and transparent icon | 待验证 / Pending |
| 关于与许可 / About and licenses | 顶部图标／F1 打开；四页完整；七份许可文档离线可读；版本正确；两种主题与缩放正常；Esc 关闭；不改变当前计算与方案 / Verify entry, pages, seven offline documents, version, themes/scaling, Esc and retained calculation/plan | 待验证 / Pending |
| 地址格式 / Address formats | 转换大写、展开、全零、全一和 IPv4 映射地址；逐项及全部粘贴到记事本，二进制完整 128 位 / Verify case, expansion, zero/max/mapped addresses, individual/all copy and exact 128-bit binary | 待验证 / Pending |
| 双网段关系 / Network relationships | 检查相同、双向包含、相邻、独立、主机位规范化与非法输入；复制报告包含双方范围、精确重叠和间隔数 / Check all relationships, normalization, invalid inputs and complete report copying | 待验证 / Pending |
| 文件与 Excel / Files and Excel | 中文路径保存成功；Excel 可打开；超长序号完整；覆盖已被 Excel 占用的文件时明确报错且原文件保留 / Verify Unicode paths, workbook opening, exact long indices and locked destinations | 待验证 / Pending |
| 取消与退出 / Cancellation and exit | 导出中取消或关闭程序，正常结束并清理临时文件；失败后可以重新导出 / Verify cleanup and retry after cancellation, close and errors | 待验证 / Pending |
| 持续使用 / Extended session | 至少一次 30 分钟日常计算、翻页、定位、复制和导出使用，记录卡顿、崩溃或资源异常 / Record any hangs, crashes or resource anomalies during a 30-minute normal-use session | 待验证 / Pending |

测试文件建议放在临时目录，保留原文件副本用于覆盖与取消检查。报告中记录实际机器的耗时；Linux 自动检查及短时操作循环不计作 Windows 人工或长时间稳定性验证。

Use a temporary test folder and keep copies of originals for overwrite/cancellation checks. Record timings from the actual machine. Linux checks and short operation loops are recorded separately from Windows manual and extended-session verification.


## 导出专项 / Export Verification

- [ ] 中文 XLSX：表头“序号”“IPv6 子网”，工作表“IPv6子网”；英文为“No.”“IPv6 Subnet”，工作表“IPv6 Subnets”。在实际 Excel 中打开确认。
- [ ] 从第 100 项开始导出，确认保留实际序号及对应 CIDR；完整 IPv6 空间的末两项序号保留全部数字。
- [ ] 在保存文件选择器中切换语言再开始，文件使用最终开始时的语言。
- [ ] 大范围导出期间切换语言，文件内部语言一致，完成提示使用当前界面语言。
- [ ] TXT 中英文结果一致，每行一个 CIDR，可重新导入；取消导出保留原文件并清理临时文件。
- [ ] 最小窗口和两种主题下，页签滚动按钮悬停分别为中文或英文。

Check actual Excel opening, both header languages and sheet names, non-first ranges and exact large indices. Switch languages in the picker and during export; verify task-start file language and current-language feedback. Reimport TXT, cancel an export and inspect tab-scroll tooltips in both themes.


## 示例 / Examples

- [ ] 打开 `PlanningNetworks_EN.txt`，确认首行是英文 Parent network，五条网段及规划结果与中文样例一致。
- [ ] 英文清单和方案示例的注释、名称、备注使用英文；切换语言不修改已导入内容。
- [ ] README 中英文规划截图显示英文注释。

Open the English examples and compare matching CIDRs and results. Confirm switching languages preserves their original text and the README planning image uses English comments.


## 地址范围 / Address Ranges

- [ ] 范围 `2026:1015:abcd::1`～`2026:1015:abcd::ff`：255 个地址，精确 CIDR 清单；单地址为 `/128`，完整 IPv6 空间为 `::/0`，精确计数为 2^128。
- [ ] 非法／反向地址定位正确字段，修改后清除错误并禁用旧结果操作。
- [ ] 两主题、最小窗口及中英文切换下可阅读、复制并保留结果。
- [ ] 发送至空清单自动检查；已有内容时“否”保留原文，“是”替换并检查；忙碌时不覆盖。

Check inclusive bounds, exact counts, invalid-order recovery, copy/report language, minimum-size access and safe transfer to existing/busy lists.


## 文本保存与回流 / Text Output and Transfer

- [ ] 中英文、两主题：保存菜单文案、悬停提示及启用状态正确。
- [ ] 原始输入保留空行、注释与中文内容；有效 CIDR 文件可重新导入，报告包含错误行及精确数量。
- [ ] 空闲与整理结果分别保存清单及报告；空闲明细截断时只能保存报告，无空闲结果仍可保存报告。
- [ ] 取消保存／拒绝覆盖保留原文件；文件占用或权限失败后可重试，临时文件清理。
- [ ] 保存窗口期间切换语言，报告采用保存时语言；修改输入、父网段或来源结果后拒绝旧快照。
- [ ] 规划回流默认“否”；确认后替换并自动检查；取消及忙碌时保留当前工作。

Verify output content, reimport, incomplete/empty results, overwrite and failure recovery, dialog-time changes, save-time language and protected planning transfer on Windows.



- [ ] 简体中文模式：导出／打开／保存等文件选择器中，普通文件夹类型为“文件夹”，其他类型、大小单位及日期不受 Windows 显示语言影响。
- [ ] English 模式：Folder、文件类型与日期均使用英文展示。
- [ ] 窗口保持打开时来回切换，目录、选中文件、筛选项和输入文件名不丢失。
- [ ] 关于中的程序信息、帮助、法律说明和组件概览对应当前语言，许可证原文不变。
- [ ] 文件不存在提示、保存／放弃／取消确认及输入框右键菜单语言一致。

Verify these cases on Windows in both OS display languages where available; Linux offscreen and simulated native-type strings do not replace Windows verification.


## 分配建议 / Allocation

- 两主题、中英文、900×620 与高 DPI 下检查新页签、标签、五个操作图标和悬停提示。 / Check both themes/languages, minimum size and high DPI.
- 空清单计算 /48，查询 /64 的容量应为 65,536；占用一个 /64 后应为 65,535。 / Verify exact aligned capacity.
- 生成两个候选，拒绝追加时保持全部内容；接受后保留注释并增加两条占用，重算后容量减少两个。 / Verify decline, append and recalculation.
- 修改清单、父网段或数量，旧建议不得复制、保存或追加；超过限制时保留输入。 / Verify stale-state and limit protection.
- 复制、保存 CIDR 和报告，切换语言后内容准确，原有计算方案不变。 / Verify outputs, language switching and calculator independence.
- 在 Windows 125% 缩放下切换“多规格分配”，输入 `/64 4 基础设施` 和 `/56 2 站点`。以 `2001:db8:1200::/48` 为父网段、`2001:db8:1200::/56` 为占用，核对站点获得 `:100::/56`、`:200::/56`，基础设施从 `:300::/64` 起分配。 / At 125% scaling, verify largest-first placement, input-line grouping and both language/theme settings.
- 在 `::/126` 内占用 `::/128` 和 `::2/128` 后，申请一个 `/127`。核对第 1 行提示缺少对齐子网，CIDR 复制和追加不可用，诊断报告可保存。 / Verify fragmentation diagnostics, diagnostic report saving and blocked partial output.


## 保存冲突修订 / Save Conflict Revision

- 用两个程序实例同时保存新文件、同时覆盖同一旧版本，确认只有一个提交，另一份完整内容可恢复。 / Two instances, new/existing targets: one commit, one recoverable output.
- 长 TXT/XLSX 导出期间用编辑器新建、修改或替换同名目标；确认不静默覆盖，恢复 TXT/XLSX/JSON 内容可用。 / Detect rival writes during export and verify complete recovery files.
- 覆盖确认期间目标变化、方案内容变化、取消、文件占用和权限失败均须保留原内容；取消不留下未完成恢复文件。 / Check confirmation changes, cancellation, locking and permission failures.
- 核对浅深主题、中英文冲突提示及恢复路径。 / Verify both themes/languages and recovery paths.
- 确认新验证报告具有 regression.json、非零测试数、匹配运行标识和完整工作流。Windows 命名互斥、NTFS/exFAT 与网络目录行为仍须实机验证。 / Verify structured evidence and native Windows/filesystem behavior.
- Qt 升级尚未完成，不将 Qt 6.11.2 自检通过记为 D01 已修复。 / Functional checks on Qt 6.11.2 do not close D01.

### V1.40 规划工具 / Planning tools

- 在中英文及浅深色主题下，以 900×620 窗口打开地址工具，确认没有横向滚动，输入、计算和保存图标可访问。
- 需求填 300、前缀 64、额外预留 10，确认含预留数量 330、最小父前缀 /55、对齐方案 /52；复制结果、保存报告，再修改输入，确认旧输出禁用。
- 反向区域填 `2001:db8:abcd::/57`，确认 8 个 /60 区域；保存 TXT 应只有区域名，每行一个，修改输入后不能继续保存旧结果。
- For both languages and themes, open Address Tools at 900×620 and check that fields and action icons remain accessible without horizontal page scrolling.
- Demand 300, prefix 64, reserve 10 must give required count 330, minimum /55 and aligned /52. Copy and save, then edit an input and confirm old output is disabled.
- `2001:db8:abcd::/57` must produce eight /60 zones. TXT must contain only one zone name per line. Editing input must disable saving the old result.


## V1.40 导航与工具方案 / Navigation and tool workspaces

1. 在中文／英文、浅色／深色下，检查展开导航、图标栏菜单、搜索与 900×620 最小窗口；进入每项工具，确认输入可用且没有横向溢出。/ Check expanded navigation, icon menus, search and all tools at 900×620 in both languages and themes.
2. 保存含 NAT64 提取方向及已生成 ULA 前缀的工具方案；修改后打开原文件，确认输入恢复、结果清空，计算方案和清单不变。/ Restore a workspace containing NAT64 extraction and a generated ULA prefix; verify literal inputs, cleared results and unchanged calculation/list work.
3. 验证地址工具页快捷键、另存、取消覆盖、未保存取消退出及外部改写保护；正常退出后进程应结束。/ Check context shortcuts, Save As, canceled overwrites, canceled exits and external changes; the process should exit cleanly.
