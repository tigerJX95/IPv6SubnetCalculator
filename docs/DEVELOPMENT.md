# 开发说明 / Development Notes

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


[历史更新](HISTORY.md) · [Update History](HISTORY_EN.md) · [开发历史 / Development history](DEVELOPMENT_HISTORY.md)

## 运行与构建 / Run and Build

安装 Python 3.10 或更新版本后，在项目根目录执行：

With Python 3.10 or newer installed, run from the project root:

```console
python -m pip install -r requirements.txt
python main.py
```

Windows 下运行 `build.cmd`，会安装固定版本的界面依赖和 PyInstaller，生成 `dist/IPv6SubnetCalculator_V1.40.exe`。构建需要联网下载依赖；生成后的程序离线运行，不要求目标电脑安装 Python。EXE 的架构取决于所用 Python 的架构，建议使用 Windows x64 Python。

On Windows, `build.cmd` installs the pinned interface dependencies and PyInstaller, then creates `dist/IPv6SubnetCalculator_V1.40.exe`. Building requires internet access to download dependencies. The resulting application works offline without Python on the target computer. Its architecture follows the Python interpreter used; Windows x64 Python is recommended.

可选运行 `python tools/package_release.py` 生成 `dist/IPv6SubnetCalculator_V1.40_Windows.zip`，包含 EXE、项目 `LICENSE`／`NOTICE` 及第三方许可文件。Windows 用户默认直接下载 EXE；ZIP 仅为可选归档，源码包单独提供。发布前运行 `verify.cmd` 检查本次 EXE。

Optionally run `python tools/package_release.py` to create `dist/IPv6SubnetCalculator_V1.40_Windows.zip`, containing the EXE, project LICENSE/NOTICE, and third-party license files. Publish the EXE as the default Windows download; the ZIP is optional and source is provided separately. Run `verify.cmd` before publishing to check the executable from this build.

## 模块职责 / Module Responsibilities

| 路径 / Path | 职责 / Responsibility |
|---|---|
| `main.py` | 启动入口 / Entry point |
| `app.py`, `app_info.py` | Qt 初始化、版本和资源路径 / Qt initialization, metadata, and resource paths |
| `core/calculation_plan.py` | 方案数据格式及校验 / Plan schema and validation |
| `services/plan_storage.py` | 有限 JSON 读写及原子替换 / Bounded JSON I/O and atomic replacement |
| `ui/plan_controller.py` | 方案保存、打开、另存为及恢复 / Save, open, Save As and restore |
| `core/ipv6_core.py` | IPv6 计算与输入校验 / Calculations and input validation |
| `core/address_conversion.py`, `core/network_relations.py` | 格式转换与双网段关系，复用输入校验 / Address conversion and network relations, reusing input validation |
| `core/calculation_summary.py` | 计算快照转纯文本摘要，不依赖 Qt / Pure-text calculation snapshot formatting, independent of Qt |
| `core/subnet_tools.py` | 定位、范围复制和选择统计 / Location, range copying, and selection statistics |
| `core/subnet_export.py`, `core/export_estimate.py` | 文件写入及容量估算 / File writing and size estimates |
| `core/address_usage.py`, `core/formatting.py` | 地址用途和精确数值显示 / Usage guidance and numeric formatting |
| `ui/main_window.py` | 页面及服务协调 / Page and service coordination |
| `ui/address_tools_page.py` | 独立地址工具界面 / Independent address tools UI |
| `ui/calculation_page.py` | 参数和计算摘要 / Parameters and summaries |
| `ui/results_page.py`, `ui/subnet_model.py` | 分页、定位、选择及当前页模型 / Pagination, location, selection, and current-page model |
| `ui/dialogs.py`, `ui/widgets.py` | 弹窗、图标与公共界面组件 / Dialogs, icons, and shared interface components |
| `ui/fonts.py` | 全局、等宽与二进制字体集中配置 / Central interface, monospaced, and binary font settings |
| `ui/theme.py` | 浅色／深色语义配色、应用切换与偏好保存 / Light/dark semantic colors, switching, and preference storage |
| `ui/export_controller.py` | 文件选择、确认和进度窗口 / File selection, confirmations, and progress UI |
| `services/clipboard_service.py` | 剪贴板与复制失败处理 / Clipboard access and error handling |
| `services/build_info.py`, `services/release_check.py` | 构建指纹及隔离自检 / Build fingerprint and isolated self-check |
| `tools/verify.py`, `tools/performance.py`, `tools/build_manifest.py` | 源码／EXE 验证、性能测量和构建清单 / Source/EXE verification, performance measurement, and build manifest |
| `core/subnet_planning.py` | 闭区间并集、父网段差集、精确最简 CIDR 覆盖 / Interval union, difference and minimal CIDR coverage |
| `ui/planning_views.py` | 两项规划结果、输入失效与复制边界 / Planning views, invalidation and copy bounds |
| `core/subnet_list.py` | 有界清单校验、精确关系计数与明细截断 / Bounded validation, exact pair totals and bounded details |
| `services/subnet_list_service.py` | UTF-8 文件读取、后台检查与取消 / UTF-8 loading, worker lifecycle and cancellation |
| `ui/subnet_list_page.py` | 独立清单页与虚拟表格 / Separate list page and table models |
| `ui/about_dialog.py` | 关于窗口、离线文档阅读及主题显示 / About window and offline document readers |
| `services/about_content.py` | 文档白名单、版本信息与资源读取 / Document allowlist, runtime information and loading |
| `docs/about/` | 内置使用说明和法律责任文本 / Embedded usage and legal text |
| `tools/package_release.py` | 整理 EXE 与许可文件，原子写入 Windows 发布 ZIP / Collect the EXE and licenses and atomically write the Windows release ZIP |
| `services/export_service.py` | 后台线程、进度、取消及完成通知 / Worker lifecycle, progress, cancellation, and completion |

`core` 不依赖 Qt。界面仅加载当前页；不能把 IPv6 的全量子网数量作为 Qt 表格行数。跨线程计数信号使用 Python 对象以保留大整数。窗口退出需先等待导出线程完成，不能强制终止正在写文件的线程。

`core` has no Qt dependency. The table loads only the current page; never use the entire IPv6 subnet count as a Qt row count. Cross-thread counters use Python objects to preserve large integers. Closing waits for export completion or cancellation; do not forcibly terminate a thread writing files.

## 检查 / Checks

```console
python -m unittest discover -s tests -v
```

Qt 界面测试使用实际控件与事件。无显示服务器的 Linux 环境可设置 `QT_QPA_PLATFORM=offscreen`。计算、范围、导出和精度测试与界面测试分别维护，未保留失效的 Tk 控件测试。

Qt tests exercise actual widgets and events. On headless Linux, set `QT_QPA_PLATFORM=offscreen`. Calculation, range, export, and precision checks are maintained separately from interface tests; obsolete Tk widget tests are not retained.

## 主题 / Themes

`ThemeManager` 使用 `QSettings('IPv6SubnetCalculator', 'Preferences')` 保存 `appearance/theme`，默认浅色。设置存储在当前用户配置中，不写入源码目录；偏好无法保存时仍允许本次切换并显示反馈。测试使用临时 INI 文件，不修改用户偏好。

`ThemeManager` stores `appearance/theme` using `QSettings('IPv6SubnetCalculator', 'Preferences')`, defaulting to light. Settings are per-user and do not write to the source folder. A preference write failure still allows the current switch and reports that it was not saved. Tests use a temporary INI file.

主题仅通过统一样式表设置控件颜色，不混用全局 `setPalette`。计算页滚动视口和内容明确设置背景，定位高亮从当前主题读取；主题变化只刷新显示，不重建计算结果或重置选择。原生系统文件选择器和窗口标题栏由操作系统绘制。

Widget colors come from one stylesheet, without mixing in global `setPalette`. Calculation scroll contents and viewport have explicit backgrounds; range highlighting reads the active theme. Switching refreshes appearance without rebuilding results or resetting selections. Native file dialogs and window title bars are drawn by the operating system.

## 发布源码与许可 / Source and License Distribution

项目自有内容采用 `GPL-3.0-or-later`；根目录 `LICENSE` 保存未经修改的 GPLv3 正文，`NOTICE` 明确许可版本、范围与无担保声明。第三方许可文件独立保留。

Project-authored content uses `GPL-3.0-or-later`. The root `LICENSE` contains the unmodified GPLv3 text; `NOTICE` identifies the versions, scope, and lack of warranty. Third-party license files are retained separately.

`build.cmd` 会将项目与第三方许可嵌入程序，并在 `dist/IPv6SubnetCalculator_V1.40_Licenses/` 输出可直接阅读的副本。该目录可作为独立许可附件保留；EXE 已嵌入许可文件。发布时提供与 EXE 对应版本的完整源码及构建材料（包括 `build.cmd`、`requirements.txt`、资源和开发说明）。源码可放在同一 Release 的源码附件中；确保该 Release 对应正确的提交和标签，不要仅链接到持续变化的主分支。

`build.cmd` embeds project and third-party license files in the application and also writes readable copies to `dist/IPv6SubnetCalculator_V1.40_Licenses/`. Retain that folder as an optional standalone license attachment; licenses are also embedded in the EXE. Provide the complete matching application source and build materials, including `build.cmd`, `requirements.txt`, assets, and these instructions. A source archive can accompany the same Release; use the matching commit and tag rather than linking only to a changing main branch.

程序包含的第三方组件仍须按各自许可履行源码、版权和再分发义务。完整源码的提供范围包括适用许可证要求的依赖源码；仅附上项目的 Python 文件或上游主页链接并不自动满足所有第三方二进制分发条件。组件版本及获取入口见 `THIRD_PARTY_NOTICES.md`，发布时应保留所用版本的依赖源码及构建信息。

Bundled third-party components retain their own source, attribution, and redistribution obligations. The source offer must also cover dependency source where required by the applicable licenses; providing only the application's Python files or an upstream home-page link does not automatically satisfy all third-party binary distribution conditions. Versions and upstream entry points are listed in `THIRD_PARTY_NOTICES.md`. Retain the dependency sources and build information for the versions actually shipped.

## 自动验证 / Automated Verification

Windows 下先运行 `build.cmd`，再运行 `verify.cmd`。验证入口执行回归测试、性能测量、源码程序检查和本次构建的 EXE 检查，将结果保存在 `verification/`，不加入 Git。

On Windows, run `build.cmd` followed by `verify.cmd`. Verification runs regression tests, performance measurements, source-application checks, and checks of the executable from this build. Reports are written to `verification/`, which is excluded from Git.

只检查源码可运行： / For source-only checks:

```console
python tools/verify.py --report-dir verification
```

指定打包程序可运行： / To include a packaged application:

```console
python tools/verify.py --exe dist/IPv6SubnetCalculator_V1.40.exe --report-dir verification
```

`summary.json` 保存环境、逐阶段结果及性能数据；`SUMMARY.md` 为简要结果，`tests.log` 保存回归日志；`source.json` 和 `executable.json` 分别记录源码与打包程序检查。源码检查通过时，未提供的 EXE 仍标记为 `not_run`。只有在 Windows 上执行且 EXE 检查通过后，`windows_automated_checks` 才标记为通过；人工验证始终独立登记，见 [Windows 验证](WINDOWS_ACCEPTANCE.md)。

`summary.json` records the environment, stage results, and performance metrics. `SUMMARY.md` is a short summary, and `tests.log` contains regression output. `source.json` and `executable.json` hold application checks. Without an executable, its stage remains `not_run`. Windows automated checks are marked passed only on Windows after a matching executable passes. Manual verification remains separate; see [Windows Verification](WINDOWS_ACCEPTANCE.md).

自检通过 `--self-check REPORT_JSON` 启动，使用临时偏好与临时导出目录，不修改正常主题设置或剪贴板。覆盖默认计算、完整 IPv6 空间末页、100 轮导航／选择、两种主题与许可资源、中文路径后台导出，以及取消后的原文件保留和临时文件清理。性能记录包括后台导出期间事件循环采样间隔，不将其解释为整个程序的帧率或响应时间上限。

The `--self-check REPORT_JSON` entry point uses temporary preferences and export files without modifying normal theme settings or the clipboard. It checks default calculations, the final page of the full IPv6 space, 100 navigation/selection cycles, both themes and license resources, background exports to Unicode paths, and cancellation cleanup. Background event-loop gaps are sampled; these samples are not a program-wide frame-rate or response-time guarantee.

构建前生成 `build_manifest.json`，记录运行源码及资源的 SHA-256 指纹，并嵌入 EXE。验证时同时核对版本和指纹，避免把同版本旧 EXE 当成本次源码产物；清单无需提交，`build.cmd` 会重新生成。

A pre-build `build_manifest.json` records a SHA-256 fingerprint of runtime source and resources and is embedded in the executable. Verification compares both version and fingerprint to detect stale executables with the same version. The generated manifest is excluded from Git and regenerated by `build.cmd`.

性能数据来自当前机器的重复测量，不设置依赖硬件的固定速度门槛。导出内存数据由 `tracemalloc` 记录，仅表示 Python 分配量，不包含 Qt 原生分配或完整进程内存。检查入口对意外的导出内存增长设置粗粒度回归保护。

Performance timings are measurements of the current machine, without fixed hardware-dependent speed thresholds. Export memory is measured with `tracemalloc` and covers Python allocations only, excluding native Qt allocations and total process memory. A coarse guard detects unexpected export-memory growth.

## 计算摘要复制 / Calculation Summary Copying

`CalculationPage.set_result()` 根据成功计算的不可变结果生成摘要快照；输入编辑不改变快照，计算失败清空快照并禁用图标。页面通过信号交给主窗口调用统一 `ClipboardService`。摘要格式维护在 `core/calculation_summary.py`，不枚举子网，不使用浮点数。自检验证快照与最大整数，不更改系统剪贴板；剪贴板交互由 Qt 回归测试覆盖。

`CalculationPage.set_result()` formats an immutable successful-result snapshot. Input edits leave it unchanged; calculation failure clears it and disables the action. A signal lets MainWindow invoke the shared `ClipboardService`. Formatting lives in `core/calculation_summary.py`, without subnet enumeration or floating-point counts. Self-checks validate snapshots and maximum counts without touching the clipboard; Qt regression tests cover clipboard interaction.

## 地址工具 / Address Tools

格式转换复用 `validate_ipv6_address()`；完整展开明确生成 8 组十六进制，避免 Python 版本对 IPv4 映射尾部的显示差异。压缩表示沿用当前 Python `ipaddress`，IPv4 映射地址可能显示点分十进制尾部。关系分析复用 `calculate(..., preview_limit=0)` 的 CIDR 校验和规范化，以整数边界及 `subnet_of()` 判断，不遍历地址。间隔统计不含两段自身，首尾不环绕。

Conversion reuses `validate_ipv6_address()`. Expanded output explicitly generates eight hexadecimal groups to avoid Python-version differences for IPv4-mapped tails. Compressed notation follows the host Python `ipaddress` and may use a dotted-decimal mapped tail. Network analysis reuses `calculate(..., preview_limit=0)` for validation/normalization and uses integer bounds and `subnet_of()` without enumeration. Gap counts exclude both networks and boundaries never wrap.

输入编辑仅使对应工具结果失效。全部复制经过统一 `ClipboardService`。四个标签页共享主题但独立保留数据状态。参考：[Python ipaddress 文档](https://docs.python.org/3.12/library/ipaddress.html)。

Input edits invalidate only the corresponding tool. All copying uses `ClipboardService`. The four tabs share themes while retaining independent data. Reference: [Python ipaddress documentation](https://docs.python.org/3.12/library/ipaddress.html).

## 🐛 Windows 验证编码与窗口切换 / Verification Encoding and Window Switching

测试中读写源码、JSON 和 TXT 均明确指定 UTF-8，不依赖 Windows 默认区域编码。新增 GBK 默认编码回归，覆盖源码指纹变化场景；不要仅靠设置 `PYTHONIOENCODING` 修复文件编码，该设置仅影响标准流。

Test reads/writes of source, JSON and TXT explicitly use UTF-8 instead of the Windows locale default. A GBK-default regression covers source fingerprint modification. `PYTHONIOENCODING` controls standard streams and does not replace explicit file encodings.

完整回归会反复创建／关闭窗口、切换主题、改变窗口大小及最小化恢复；Windows 上可见快速闪动是这些自动操作的结果。表格始终只加载当前页，不会为巨量 IPv6 结果创建全量行。普通 EXE 启动不执行这些测试操作。自动回归在临时目录修改源码副本，不修改实际项目源码。

The full suite repeatedly creates/closes windows, switches themes, resizes, and minimizes/restores. Rapid visible changes on Windows result from those automated actions. The table loads only the current page even for huge IPv6 result sets. Normal EXE startup does not execute these tests. Fingerprint tests modify temporary source copies, not the working project.

## 字体 / Typography

`ui/fonts.py` 集中配置界面字体 12 pt、等宽文本 12 pt、密集二进制文本 11 pt 及标题 28 px。页面、数据模型、公共值标签和悬停提示使用统一配置；弹窗继承应用字体。序号列宽使用实际字体度量，表格默认行高 38。小窗口中计算页和工具页使用滚动、长文本换行。

`ui/fonts.py` centralizes 12 pt interface text, 12 pt monospaced text, 11 pt dense binary text, and the 28 px title. Pages, the data model, shared value labels, and tooltips use these settings; dialogs inherit the application font. Index-column sizing uses font metrics, with a default row height of 38. Calculation and Address Tools use scrolling/wrapping in smaller windows.

## 方案文件 / Plan Files

`core/calculation_plan.py` 定义格式与校验；`services/plan_storage.py` 负责有大小上限的 UTF-8 JSON 读写及原子替换；`ui/plan_controller.py` 协调文件选择、未保存提示和界面恢复。保存后只在参数、名称或备注变化时提示未保存，浏览变化仅随下一次保存记录。

The core defines schema/validation, the storage service handles bounded UTF-8 JSON and atomic replacement, and PlanController coordinates dialogs, unsaved prompts and restoration. Only parameter/name/note changes trigger unsaved prompts; view changes are captured on the next save.

方案格式见 [PLAN_FORMAT.md](PLAN_FORMAT.md)。方案保存恢复、异常保护与最大空间恢复均独立测试；`--self-check` 也包含临时中文路径的方案往返。

See [PLAN_FORMAT.md](PLAN_FORMAT.md). Dedicated tests cover restoration, failures and maximum-space plans; self-check includes a temporary Unicode-path roundtrip.

## 关于窗口资源 / About Resources

`services/about_content.py` 维护文档白名单与运行版本信息，`ui/about_dialog.py` 维护布局与阅读交互，`docs/about/USAGE.md` 和 `LEGAL.md` 可独立更新。`build.cmd` 将 `docs/about/` 与许可文件一并嵌入 EXE；这些文档也纳入构建指纹，自检逐项读取内容，避免源码与发布程序内容不一致。只有用户主动点击 HTTPS 上游链接时才调用系统浏览器。

The content service owns the document allowlist and runtime versions; the dialog owns presentation. The usage/legal documents can be maintained separately. The build embeds them alongside licenses, includes them in the source/resource fingerprint, and verifies their contents through the packaged self-check. Only user-activated HTTPS links open the system browser.

## 清单检查约束 / List Check Bounds

以网段分组并按网络起始地址和前缀排序；IPv6 CIDR 为层叠或不相交区间，祖先栈最多 129 层。重复采用组合计数，包含和相邻采用分组乘积计数，不枚举地址或全部关系对；最多保留 1,000 对明细。单次输入限制 5,000 条、1 MiB、20,000 行。`QAbstractTableModel` 仅提供可见行数据；后台线程通过 Event 取消，主窗口退出等待完成，线程不访问控件。性能记录包含 5,000 条独立网段与重复最坏输出的样本。

Networks are grouped and sorted by start address/prefix. CIDRs form laminar intervals with at most 129 ancestor levels. Counts use combinations/group products rather than address or full pair enumeration; at most 1,000 details are retained. Input bounds are 5,000 entries, 1 MiB and 20,000 lines. Table models avoid per-row widgets. An Event cancels the worker, and window closure waits for completion. Workers never access UI objects.

## 规划算法 / Planning Algorithms

复用逐行校验器，排序闭区间后合并重叠或首尾相接区间；空闲空间通过线性差集扫描获得。按首地址二进制对齐和剩余长度拆分 CIDR，既不枚举地址，也不扩展区间。空闲 CIDR 可高度碎片化：总数逐块精确计数，最多保留 5,000 个 IPv6Network 对象；全部空闲闭区间最多占用条数加一。整理结果不多于输入 CIDR 条数。整数容量始终使用 Python 整数，未转浮点。规划同样纳入源码／打包自检，修改输入清空旧结果，主窗口退出等待工作线程结束。

Validation is shared. Sorted closed intervals are merged, free gaps are obtained by a linear scan, and aligned CIDRs are emitted by bit operations without address enumeration or coverage expansion. Free-space totals are exact while at most 5,000 CIDR objects are retained; gap intervals are bounded by input count plus one. Aggregated CIDRs cannot outnumber the input. Capacities remain integers. Source/frozen checks cover both planners and existing worker lifecycle protections apply.


## 导入与展示边界

- ui/plan_drop_controller.py：仅拦截主窗口中的文件 URL，QTimer 结束原生拖放回调后调用 PlanController.open_path；不处理其他弹窗或普通文本拖放。
- ui/plan_controller.py：打开与拖放共用加载、先校验、未保存决策及恢复流程；拖放额外确认未修改工作的替换；不调用 MainWindow.calculate。
- ui/input_feedback.py：字段错误属性、警示 action、辅助说明及编辑后清除；ui/theme.py 统一两主题红框和加粗错误。
- ui/standard_dialogs.py：标准弹窗中文按钮、纯文本内容、Qt 非原生文件选择器；app.py 安装随包 Qt 中文资源，英文系统同样中文。
- services/error_messages.py：常见文件系统错误以中文原因、原路径和系统错误码展示。
- 后续 i18n 的阶段、状态保留与验证要求见 [I18N_PLAN.md](I18N_PLAN.md)。


## 国际化 / Internationalization

翻译目录和控件绑定说明见 [I18N_PLAN.md](I18N_PLAN.md)。QTranslator 仅位于 services/UI，core/localized_text.py 不依赖 Qt。业务错误与报告保留模板参数，Qt 消息信号使用 object 传递源消息，防止切换前展开为固定语言。普通用户文本不会按译文表替换。UI 逻辑使用源标签或稳定索引／数据，不依赖可见译文。

维护环境使用 Qt Linguist/lrelease 编译 TS；提供源码包含已编译 QM，Windows build.cmd 无需 PySide 或其他 GUI 框架。


## README 写作规范 / README Style

README 面向使用者，保留功能、使用方法、运行截图、下载入口与许可证。删除过程性表达、助手与用户之间的对话、源码覆盖指示、测试安排、验证待办，以及类似“不会在当前电脑执行生成脚本”的额外解释。开发、构建和验证信息分别放入开发说明与验证文档；确实影响使用判断的功能边界和输入上限仍应准确说明。中英文采用同一规则。

Keep README user-facing: capabilities, usage, screenshots, downloads and licensing. Put handoff instructions, development/build details, testing arrangements and verification tasks in dedicated documents. Avoid conversational or unnecessary defensive wording. Retain limits and functional boundaries that users need for informed use. Apply the same rule in both languages.


## 导出语言快照 / Export Language Snapshot

`services/language_service.export_labels()` 在 GUI 线程通过 Qt 翻译目录的 `Export` 上下文取得不可变 `ExportLabels`，由 `ExportService.start()` 传给后台线程，再传给核心写入器。后台不访问 Qt 翻译器，不读取全局语言，也不逐行翻译；切换语言只影响后续任务及当前界面。独立调用 `core.subnet_export.export_all()` 省略 `labels` 时保持中文默认值。列文字与工作表名写入前按 XML 文本／属性规则转义。

`export_labels()` resolves an immutable label snapshot on the GUI thread using the Qt catalog's `Export` context. The service passes it to the worker and core writer. Workers never consult Qt translators or global language state. Direct core API calls default to Chinese when labels are omitted. Labels are escaped for their XML text/attribute positions.

当前提供 XLSX 与 TXT 导出，未实现 CSV；TXT 是可重新导入的纯 CIDR 清单，不加入语言相关表头。`tests/test_export_language.py` 检查实际工作簿内容、两方向中途切换、文件选择器中途切换、超长序号、取消保护及模板目录覆盖。

The supported export formats are XLSX and TXT. CSV is not implemented. TXT remains a reimportable CIDR list without localized headers. Regression tests inspect actual workbook XML and cover language changes, precision and cancellation.


## 示例与截图语言 / Sample and Screenshot Languages

英文截图须使用 `examples/*_EN.txt` 及 `OfficeNetwork_EN.json`；中文使用原有示例。英文规划清单首行应为 `# Parent network: 2026:1015:abcd::/48`。检查编辑区、方案名称、备注和临时文件名，不能只检查界面标签。更换示例内容后重新运行、拍摄，不直接修改图片中文字。原始输入中的注释属于用户数据，语言切换不得自动翻译。

Use the English examples for English captures, including comments, plan names, notes and temporary filenames. Recapture the running application rather than editing text in images. Language switching must preserve user-entered content.


## 地址范围模块 / Address Range Modules

- `core/address_range.py`：无 Qt 依赖，校验两端地址及顺序，使用整数区间的标准 CIDR 汇总，保留精确计数；不枚举地址。
- `ui/address_range_panel.py`：独立输入、错误定位、结果失效、复制和发送信号。
- `ui/range_transfer_controller.py`：忙碌检查、默认“否”的替换确认、确认后状态复核及自动检查；不修改计算方案。

The core uses `ipaddress.summarize_address_range` without enumerating addresses. The separate panel handles validation, result invalidation and copying. A controller protects existing list input before transfer and starts validation; calculation plans remain unchanged.


## 文本输出模块 / Text Output Modules

`services/text_output.py` 对完整 UTF-8 文本执行同目录临时文件写入及 `os.replace`；失败清理临时文件。`ui/list_output_controller.py` 管理按结果状态启用的双语菜单、扩展名、覆盖确认、对话框后的快照复核和保存时报告翻译。此输出针对有界清单和报告，采用同步文本写入；主计算器大量子网导出继续使用后台流式写入。

The text service atomically replaces a destination after writing UTF-8 in the same directory. The controller handles localized menus, extensions, overwrite confirmation, snapshot checks and save-time report language. These bounded list/report writes are synchronous; bulk calculator exports retain their streaming background worker.

规划回流复用 `RangeTransferController`，携带结果身份校验回调；确认前后检查清单任务、输入及来源结果。空闲明细未完整或无 CIDR 时禁用清单保存及回流，报告仍可保存完整区间和精确统计。新增回归见 `tests/test_list_output.py`。

Planning transfer reuses the existing controller with a source-result identity guard. Truncated or empty CIDR results do not enable list saving/transfer; full interval reports remain available. Regression tests cover output content and dialog transaction protections.



`ui/file_dialog_model.py` 用恒等代理仅转换文件列表展示元数据，避免依赖操作系统返回的类型语言；文件名、路径、图标、过滤、排序和选中索引沿用源模型。语言改变仅通知当前视图的展示列及表头，不重置模型。

The identity proxy localizes metadata without changing source paths, names, icons, filtering, sorting or selection. Language changes update display columns and headers without resetting the model.




## 分配建议 / Allocation Suggestions

`core/subnet_allocation.py` 使用完整空闲闭区间：块大小 B=2^(128-prefix)，区间首个可用块边界为 ceil(start/B)*B，容量为 max(0,floor((end-first+1)/B))。总数为精确整数，建议按地址升序最多生成 5,000 个；不足请求时不返回部分清单。复杂度取决于区间数和请求数，不取决于 IPv6 地址总量。

`ui/allocation_view.py` 提供独立结果页及确认追加；不把建议自动写入计算方案。清单或父网段变化时清除空闲快照及建议，请求参数变化仅清除建议。确认前校验完整合并文本上限，确认后重核结果身份、原清单、任务状态；成功后复用后台空闲计算。TXT 保存复用现有原子替换和对话框快照保护。

The core counts aligned blocks from complete free intervals using exact integers. Generation is bounded by the request, never by total IPv6 capacity. The separate view invalidates stale suggestions and checks both text limits and snapshots around confirmation. Existing atomic TXT saving and background free-space calculation are reused. New tests cover independent explicit-set comparisons, fragmented and full-space boundaries, bilingual reports, append confirmation and stale-state rejection.




文件提交共用 `core/file_commit.py`，将确认时的文件版本经服务传入工作线程；并发边界见 [保存冲突保护](SAVE_CONFLICTS.md)。

File commits share `core/file_commit.py`, passing confirmation-time revisions through services to workers. See [save conflict protection](SAVE_CONFLICTS.md) for concurrency limits.

完整验证使用 tools/run_regression.py 输出 regression.json，含唯一运行标识、预期/实际测试数、失败与错误数及运行源码指纹。tools/verify.py 只接受完整且匹配本次运行的证据；services/release_contract.py 规定必需自检工作流。

The regression runner emits structured counts, failures/errors, a run identifier and source fingerprint. The verifier rejects missing, incomplete or stale evidence, and requires the self-check workflow contract.


## Release 构建 / Release build

发布 Release 时按 EXE 附件有无决定自动构建；手动运行只保留 Actions 产物。见 [中文说明](RELEASE_BUILD.md) / [English guide](RELEASE_BUILD_EN.md)。

Release publication checks whether an EXE attachment exists before deciding to build. Manual runs retain output in Actions only. See the [Chinese guide](RELEASE_BUILD.md) or [English guide](RELEASE_BUILD_EN.md).


## 候选详情筛选 / Candidate detail filtering

`BatchAvailability.candidate_ordinals()` 返回原始 1 起始序号，包含重复项；CIDR 输出复用相同状态条件，再按网段去重。详情只分析当前项，筛选不预计算交叉冲突明细。切换范围重新生成当前详情对象，保存身份校验可拒绝旧输出；空范围保留筛选入口以便恢复。

`candidate_ordinals()` returns original one-based indices including duplicates. CIDR output uses the same status conditions before network deduplication. Details are computed only for the current candidate. Filter changes replace result identity to reject stale saves; empty filters keep the selector available for recovery.

## 当前范围报告 / Current range reports

`BatchAvailability.range_as_text()` 复用状态匹配序号，按原始顺序输出完整记录；禁止空范围序列化。报告仅使用批量检查缓存的计数，不重新计算所有候选内部范围。详情窗口的筛选修订号每次变化递增，保存校验同时检查窗口、基准结果身份、修订号和筛选类别；同范围内浏览不改变修订号。

`range_as_text()` uses matched original indices and refuses empty reports. It reports cached batch metrics without calculating every candidate’s internal ranges. The dialog increments a revision on filter changes. Save guards check window state, batch-result identity, filter revision and category; within-filter navigation retains the same revision.

## 候选间重叠来源 / Candidate overlap sources

`candidate_overlaps()` 只扫描当前项与其余候选，以 IPv6 网络边界判断相交。CIDR 相交时取较长前缀为精确交集，排除自身但保留其他重复记录；返回原始序号，不按浏览筛选缩小来源。`BatchCandidatePanel` 分开保留基准与候选重叠结果，完整报告保存同时核对两者身份，CIDR 输出不改变。

`candidate_overlaps()` scans the current candidate against the others using network boundaries. For overlapping CIDRs the longer prefix is the exact intersection. Self is excluded and other duplicates are retained, regardless of the browsing filter. The detail panel keeps baseline and candidate-overlap results separately and checks both identities for complete report saves.


## CSV 序列化与保存 / CSV Serialization and Saving

`BatchAvailability.range_as_csv(category, render)` 复用原始候选筛选，按记录输出完整十进制数量，不调用逐候选重叠来源分析。先翻译表头／状态再由标准库 `csv.writer` 转义，加入 UTF-8 BOM；UI 传入 `display`。`ListOutputController._save()` 默认保留 TXT，CSV 调用指定 `.csv`，使用回调在文件选择／覆盖确认后才生成内容，沿用范围修订号与文件快照保护。CSV 没有列类型，Excel 应将地址数量按文本导入。

`BatchAvailability.range_as_csv(category, render)` reuses original-record filtering, writes full decimal counts and does not invoke per-candidate overlap-source analysis. Headers/statuses are translated before standard-library CSV quoting, with a UTF-8 BOM; the UI supplies `display`. `ListOutputController._save()` retains TXT defaults; CSV selects `.csv` and a callback that generates content after file selection/overwrite confirmation, guarded by the filter revision and file snapshot. CSV has no column types: import address counts as Text in Excel.

首页截图位于 `## 📸` 软件截图区。`tools/check_doc_images.py` 同时检查中英文图片归属、内容摘要及首页顶部不得出现图片；功能图应在中部软件截图区或对应操作说明引用。

Home-page images belong in the `## 📸` software gallery. `tools/check_doc_images.py` checks image language, hashes and the text-only top layout. Feature screenshots belong in the middle gallery or their operating guide.


Excel 使用 `core/candidate_xlsx.py` 以标准库写出 OOXML，不增加运行依赖。CSV 与 XLSX 共用 `range_table()`；地址数量单元格为 `inlineStr`，序号／行号／重叠条数为有限数值。文本只写文本单元格，不生成公式或外部链接。`save_bytes_atomic()` 与原 TXT／CSV 路径共用临时文件提交和冲突保护。

Excel uses standard-library OOXML generation in `core/candidate_xlsx.py`, with no additional runtime dependencies. CSV and XLSX share `range_table()`. Address counts use `inlineStr` cells; indices, source lines and overlap counts are bounded numeric cells. Text remains text; no formulas or external links are generated. `save_bytes_atomic()` shares temporary-file commit and conflict protection with TXT/CSV.


## 新增地址工具 / Additional Address Tools

`core/address_utilities.py` 实现完整 32 标签 ip6.arpa 双向转换和有界地址偏移。使用标准库 IPv6 整数，不枚举地址、不查询网络。`ui/address_utility_panel.py` 维护独立结果、输入错误定位、实时语言展示和右键复制；任意输入变化即清除旧结果。测试覆盖 RFC 示例、随机往返、映射地址、零值、上下界、进位／借位、可选网段及最小窗口滚动。

`core/address_utilities.py` implements complete 32-label ip6.arpa conversion and bounded address offsets using standard-library IPv6 integers, without address enumeration or network queries. `ui/address_utility_panel.py` owns independent results, field errors, live language rendering and context-menu copying; every input edit invalidates old output. Tests cover the RFC example, randomized round trips, mapped addresses, zero, both boundaries, carry/borrow, optional CIDRs and scrolling at the minimum window size.


## 候选组合筛选实现 / Combined Candidate Filtering

`candidate_ordinals(category, *, overlap, query)` 复用缓存重叠计数，按输入顺序取状态、重叠与关键词交集；范围 TXT／CSV／XLSX 通过同一选择器生成。关键词为有界文本匹配，不运行正则或地址查询。UI 使用单次 250ms 定时器合并连续输入，编辑时立即递增范围修订号并禁用旧输出；Enter 或切换下拉框立即应用，关闭时停止定时器。筛选后的重叠数量仍基于完整候选集。

`candidate_ordinals(category, *, overlap, query)` reuses cached overlap counts and intersects availability, overlap and keyword matches in input order. TXT/CSV/XLSX use that same selector. Search is bounded literal matching, not regex or membership. A single-shot 250ms UI timer combines typing; every edit immediately increments the range revision and disables old output. Enter or selector changes apply immediately; closing stops the timer. Overlap counts continue to refer to all original candidates.


## 候选查找与 CIDR 输出实现 / Candidate Query and CIDR Output

`candidate_ordinals(..., query_mode)` 支持 text/address/network。结构化查询复用 `validate_ipv6_address()`、`calculate(..., preview_limit=0)` 及标准库成员／overlaps 判断，条件只解析一次。`cidr_output(..., **filters)` 与范围报告使用同一选择器，保留首次顺序去重，不做集合合并。UI 无效查询立即清除旧结果，搜索模式变更纳入范围修订号。保持 Windows 报告区至少 120px 和原生字体自适应最小布局。

`candidate_ordinals(..., query_mode)` supports text/address/network. Structured queries reuse `validate_ipv6_address()`, `calculate(..., preview_limit=0)` and standard-library membership/overlap checks, parsing once per query. `cidr_output(..., **filters)` uses the report selector and deduplicates in first-input order without set aggregation. Invalid queries clear UI output; mode changes increment the range revision. The 120px Windows report minimum and native font-adaptive layout remain.

打包必须包含仓库中的 `.github/ISSUE_TEMPLATE/config.yml` 并保留其原始内容；它与 EXE 无关，但用于禁止空白 Issue 入口。

Source packaging must include the repository's `.github/ISSUE_TEMPLATE/config.yml` unchanged. It is not an EXE resource; it controls the blank Issue entry.

## V1.40 工具实现 / Tool implementation

`core/site_prefixes.py` 以整数边界计算五个站点方案，不枚举站点；`core/pref64_discovery.py` 有界读取 AAAA 样本，复用 NAT64 布局并处理重复标记歧义。`ui/site_discovery_panel.py` 负责双语展示、输入失效及报告保存；两项功能均不发起网络请求。

The site comparison uses integer boundaries for five alternatives without enumeration. Pref64 analysis bounds pasted AAAA samples, reuses NAT64 layouts and handles duplicate-marker ambiguity. The shared panel handles localization, invalidation and report saving; both tools remain offline. Tests: `tests/test_site_discovery.py`.

构建使用 `requirements-build.lock`；界面运行与 CI 工具分别使用 `requirements-runtime.lock` 和 `requirements-ci.lock`。更新依赖输入后，以 uv 0.13.9 运行 `python tools/update_dependency_locks.py` 重新生成三个锁文件，并完整验证后提交。

Builds use `requirements-build.lock`; runtime and check tools use `requirements-runtime.lock` and `requirements-ci.lock`. After changing dependency inputs, regenerate all three with uv 0.13.9 and `python tools/update_dependency_locks.py`, then validate before committing.


## V1.40 工具实现 / Tool implementation

`core/nat64_batch.py` 有界解析地址，复用六种 NAT64 布局，整批成功后才构建结果；保留重复地址与物理行号。`core/ula.py` 使用 `secrets.token_bytes(5)` 生成 40 位 Global ID，以整数移位定位 16 位 Subnet ID，保持 /48 与 /64 边界。`ui/network_utility_panel.py` 统一处理独立结果、双语展示、右键复制及保存时的快照验证。

Batch NAT64 conversion bounds input, reuses all six address layouts and constructs output only after all rows succeed, preserving duplicates and physical lines. ULA generation uses five bytes from the system random source; integer operations map 16-bit Subnet IDs within /48 boundaries. Both panels retain independent results, live localization, context copying and snapshot validation during saving. Tests: `tests/test_network_utilities.py`.


## V1.40 导航与工具方案实现 / Navigation and tool workspaces

`ui/navigation_sidebar.py` 使用稳定工具编号导航，中文／英文名称共同参与搜索；窄窗口自动收起，语言与主题切换保留控件和状态。`ui/address_tools_page.py` 只展示当前工具，保留其余工具实例。`ui/tool_catalog.py` 集中定义分组与标题。`ui/line_icons.py` 使用原创线条矢量图标，面板箭头跟随展开状态切换，适配主题、禁用状态和高 DPI。

Navigation uses stable tool identifiers and searches Chinese/English labels together. Narrow windows collapse automatically. Language/theme changes preserve widgets and state; the tools page shows one section while retaining the other instances.

`core/tool_workspace.py` 定义独立、版本化、仅含输入的方案格式。`services/tool_workspace_storage.py` 复用有界普通文件读取和原子冲突保护。`ui/tool_workspace_controller.py` 完整校验后恢复所有工具并清除派生结果；保存／打开对话框后检查输入修订号与文件指纹，阻止旧快照写入或恢复。原始 ULA 前缀按文本存储。单行长度以 UTF-16 单元核对，避免原生输入控件截断补充平面字符。

The independent versioned workspace format stores inputs only. Bounded ordinary-file reads and atomic conflict protection are reused. Restoring validates all fields before modifying widgets and clears derived results. Input revisions and file fingerprints prevent stale dialog writes/restores; ULA prefixes remain literal text. Single-line limits use UTF-16 units to prevent native editor truncation of supplementary characters.

快捷键按当前主页面选择工具方案或计算方案；旧方案格式不变。窗口退出后，在 Qt/Python 仍有效时销毁导航与接收信号的控件。新增测试：`tests/test_navigation_sidebar.py`、`tests/test_tool_workspace.py`。

Shortcuts dispatch to tool workspaces or calculation plans by current main page without changing old file formats. On exit, navigation and signal receivers are destroyed while Qt and Python remain alive. Tests: `tests/test_navigation_sidebar.py`, `tests/test_tool_workspace.py`.
