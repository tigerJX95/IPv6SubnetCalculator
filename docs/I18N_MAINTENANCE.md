# 翻译维护 / Translation Maintenance

## 文件与机制 / Files and mechanism

`text()` 调用使用简体中文模板。英文和繁體中文分别在 `assets/i18n/app_en.ts` 与 `assets/i18n/app_zh_hant.ts` 中维护。Qt 在运行时加载对应的 QM 文件。各自的 `.catalog.json` 记录生成时 TS 和 QM 的 SHA-256，用于发现漏编译和错配。TS 统一采用 LF 换行，QM 按原始字节校验。核心计算和序列化使用原始数据。

Calls to `text()` use Simplified Chinese templates. Maintain English translations in `assets/i18n/app_en.ts` and Traditional Chinese translations in `assets/i18n/app_zh_hant.ts`. Qt loads the corresponding QM files at runtime. Each `.catalog.json` records the SHA-256 of its TS and QM pair to detect stale or mismatched compilations. The TS digest uses LF line endings, and the QM digest uses the original bytes. Calculations and serialization use the original data.

## 更新 / Updating

1. 给展示模板添加 `text()` 标记，在两份 TS 的 App 上下文补齐译文。导出表头使用 Export 上下文。路径、正则表达式、用户备注和协议字段保留原文。
2. 保留全部格式字段、格式说明及转换标记，例如 `{0:,}`、`{1!r}`。允许调整字段顺序。不得留下空译文、unfinished 状态或重复上下文／源文条目。
3. 使用已安装的 Qt Linguist 工具编译并检查：

```console
python tools/update_translations.py --lrelease "C:\Qt\Tools\QtLinguist\lrelease.exe"
python tools/check_i18n.py --report verification/i18n.json
```

`--lrelease` 使用实际可执行文件路径；也可从 PATH 查找 `lrelease` 或 `pyside6-lrelease`。普通使用和 `build.cmd` 只使用预编译 QM，不要求安装翻译编译器，也不引入 PySide 运行依赖。`tools/build_manifest.py` 在生成构建清单之前执行翻译检查，失败即停止构建。

Add marked display templates and matching entries to both TS catalogs. Use the App context for the interface and the Export context for workbook labels. Preserve format fields, specifiers and conversions. You can reorder fields when needed. Run the commands above with the location of your Qt Linguist executable. The updater validates both compiled catalogs before replacing the QM files and writing their generation records. The application and normal builds use the supplied QM files. Build-manifest generation runs the checks and stops on failure.

## 检查边界 / Check scope

- 自动比对两份 TS 的每条有效译文及其上下文，并检查生成记录、空／未完成译文、重复键和格式字段。语言菜单中的名称也使用相应语言的译文。
- AST 扫描覆盖 core/ui/services 与入口文件中的 `text()` 导入别名、显式翻译调用和常用界面文本构造／设置方法。Qt 原生 QLineEdit 上下文使用 Qt 自带目录。注释、用户数据、许可证原文不按关键词自动改写。
- 扫描不是任意动态 Python 代码的完整证明；新增展示封装或动态生成内容仍需扩展检测规则，并做实际界面回归。动态 text() 模板会被拒绝，以便源模板可静态核对。
- 运行时格式回退只保护译文错误；源模板自身的编程错误仍需修复。操作系统未知错误及第三方原始信息不保证逐字自动翻译。

The checker compares each active TS message with its compiled translation in context. It verifies the generation records, rejects empty or unfinished translations and duplicate keys, and checks format fields. Language menu labels use the current interface language. The source scan recognizes imported `text()` aliases, explicit translation calls and common UI construction and setter APIs. New UI wrappers and generated text need scan coverage and UI tests. User data, parsing syntax and original licenses retain their original wording. If a translation fails to format, the application displays the source template. External errors may appear in the language of the operating system or library that raised them.


