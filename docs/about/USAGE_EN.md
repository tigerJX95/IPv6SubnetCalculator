# User Guide

## Sidebar navigation and tool search

The main window has a navigation sidebar on the left and the active work area on the right. Language, theme and About controls are at the top.

| Setting or action | Description and example |
| --- | --- |
| Calculation / Results | Use the left entries to switch pages. Successful calculations still open Results. Your page, selection, highlighted range and calculation plan are retained. |
| Tool categories | Expand Address Tools and choose a tool under Address conversion, NAT64, DNS, or Planning and ULA. Only the selected tool is shown; switching preserves other tool inputs and results. |
| Subnet list and planning | Open the existing list/planning workspace for validation, relations, free space, aggregation and allocation suggestions. |
| Search tools | Enter part of a tool name in any of the three languages, or use a tool identifier. For example, `batch NAT64` finds Batch NAT64 conversion. Enter opens the first match. No matches leave current work intact; clearing search restores navigation. |
| Collapse / expand button | The panel-arrow button to the right of the Navigation heading switches between full navigation and an icon rail. Selection uses a contrasting full-row background. The rail's Address Tools button uses bidirectional conversion arrows and opens the complete tool menu; hover for entry names. The sidebar defaults to expanded. Manual choices are saved as preferences. |
| Narrow windows | Navigation automatically collapses below a window width of 1,180 pixels to make room for content. It can still be expanded manually. Scroll the right area when a tool is taller than the available space. |

**Example:** Search for `ULA` or `subnet lookup`, open the ULA tool and locate a Subnet ID. Switch to NAT64 and return: the prefix, ID and generated result remain. Switching language updates labels without rebuilding tools.

[View the sidebar navigation screenshot in your browser](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/screenshots/navigation_en_US_light.png)

## Saving and restoring tool workspaces

Each tool workspace stores raw inputs for all 12 address tools, the direction of both NAT64 tools, a workspace name and the current tool. Inputs can be saved as unfinished or invalid drafts within their length limits. Derived results, copy states, themes and sidebar preferences are not stored. Tool workspaces, calculation plans and planning projects are separate JSON formats, opened through their corresponding controls.

| Setting or action | Description and example |
| --- | --- |
| Tool workspace name | Optional name above the tool content, up to 80 characters; some emoji and other characters outside the Basic Multilingual Plane count as two UTF-16 code units. Names you enter remain unchanged when you switch languages. |
| Open icon / Ctrl+O | On Address Tools, select a tool workspace JSON. The file is validated before handling unsaved changes and confirming replacement. Canceling or choosing an invalid file preserves your work. |
| Save icon / Ctrl+S | Choose a path on first save, defaulting to `IPv6Tools.json`; subsequent saves update that file. The extension must be .json. Existing files require overwrite confirmation, and external changes prevent direct overwrite. |
| Save as icon / Ctrl+Shift+S | Save the current inputs to another JSON, for example to maintain separate lab or site workspaces. |
| Workspace file status | Shows the current filename and an unsaved-changes marker. Naming, opening or saving enables reminders. Navigating between tools alone does not mark inputs as changed. |
| Restored results | All derived tool results and their old copy/report actions are cleared; run the tools again. A generated ULA prefix is restored as its literal saved text, without random regeneration. |
| Input and file limits | JSON is limited to 512 KiB. Single-line inputs retain tool-specific limits; each multiline input allows 16 KiB and 256 lines. Duplicate JSON keys, unsupported tools/fields/versions and invalid Unicode are rejected without silently truncating inputs. |

**Example:** Enter a prefix and address list in Batch NAT64, name the workspace “Lab NAT64” and save. Generate a prefix in ULA and save the same workspace again. Reopening restores both tools' inputs, including that exact ULA prefix. Run each tool to produce its results.

On Address Tools, Ctrl+S, Ctrl+O and Ctrl+Shift+S operate tool workspaces; other main pages retain calculation-plan shortcuts. Existing calculation plans, planning projects and Ctrl+Enter list validation remain compatible. Changed named/saved workspaces offer Save, Discard or Cancel when closing or opening another tool workspace. Cancel preserves work. Editing an input and changing it back during a file dialog also cancels saving the earlier snapshot.

[View the tool workspace screenshot in your browser](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/screenshots/tool_workspace_en_US_light.png)

This guide explains current operations. Version changes are listed separately on the Release Notes tab.

## View IANA registry details

In Calculation, enter `2001:1::3/128` to see its designation as the DNS-SD Service Registration Protocol anycast address. The usage section and copied summary include the matched IANA prefix, registry date and attributes. Mixed ranges show general guidance; Not applicable and Not recorded correspond to N/A and blank entries, respectively. Neither means No. Registry attributes do not describe live connectivity. [IANA](https://www.iana.org/assignments/iana-ipv6-special-registry/iana-ipv6-special-registry.xhtml)

## ULA, IPv4 and 6to4 address selection

RFC 10076 updates the RFC 6724 default host address selection policy. Precedence helps rank eligible destinations once source addresses have been selected. Actual selection depends on host support, configuration, and available source and destination addresses. IANA lists ULAs as forwardable and marks their global reachability as No. [RFC 6724 §2.1](https://www.rfc-editor.org/rfc/rfc6724.html#section-2.1) · [RFC 10076 §3.1](https://www.rfc-editor.org/rfc/rfc10076.html#section-3.1) · [RFC 10076 §8](https://www.rfc-editor.org/rfc/rfc10076.html#section-8) · [IANA](https://www.iana.org/assignments/iana-ipv6-special-registry/iana-ipv6-special-registry.xhtml)

| Policy entry | RFC 6724 precedence | RFC 10076 precedence | Label |
| --- | ---: | ---: | ---: |
| Known-local ULA | — | 45 | 14 |
| `::/0` entry typically used for global unicast addresses | 40 | 40 | 1 |
| General ULA `fc00::/7` | 3 | 30 | 13 |
| IPv4 policy entry `::ffff:0:0/96` | 35 | 20 | 4 |
| 6to4 `2002::/16` | 30 | 5 | 2 |

Hosts identify known-local prefixes within `fd00::/8` using interface addresses or router advertisements. RIO information takes precedence over conflicting information such as PIOs. Hosts must add prefixes of length `/40` or longer from eligible RIOs to the known-local ULA list. They must not add entries from shorter RIO prefixes. For eligible PIOs and interface addresses not already covered by the list, hosts must add the corresponding `/48` prefix regardless of the PIO flags. RIOs and PIOs in advertisements with the SNAC Router flag, and interface addresses generated from PIOs seen only in those advertisements, are excluded from this identification. When advertisements become invalid or interface addresses are removed, hosts must remove the entries if there is no covering RIO or PIO. Identification of known-local prefixes in `fc00::/8` remains undefined. The calculator identifies the ULA type from the input; determining known-local status requires host network information. [RFC 10076 §3.3](https://www.rfc-editor.org/rfc/rfc10076.html#section-3.3)

For example, an eligible `fd12:3456:7800::/40` RIO identifies a known-local prefix. A `fd12:3456:7800::/39` RIO is too short to qualify. This `/40` allowance concerns host policy learning; it does not change RFC 4193's usual randomly generated `/48` ULA allocation scheme. Entering `fd12:3456:789a::1` alone cannot establish whether it is known-local to the current host.

RFC 10076 also removes the optional implementation exception for Rule 5.5: hosts must remember the prefixes advertised by next-hop routers and prefer source addresses from a prefix advertised by the selected next hop, reducing source and uplink mismatches in multi-exit networks. The calculator displays address guidance and policy explanations; it does not simulate the operating system's complete source/destination selection or modify local network settings. [RFC 10076 §3.2](https://www.rfc-editor.org/rfc/rfc10076.html#section-3.2)

If both source and destination match known-local prefixes recognized by the initiating host, an eligible ULA pair can be preferred over a global unicast or IPv4 pair. If the IPv6 candidate pairs a ULA source with a global unicast destination, their labels differ. An IPv4 pair with matching labels takes precedence. [RFC 10076 §5](https://www.rfc-editor.org/rfc/rfc10076.html#section-5)

## IPv6 multicast usage

The link-local prefix `ff02::1:ff00:0/104` is used for solicited-node multicast in Neighbor Discovery. [RFC 4291 §2.7.1](https://www.rfc-editor.org/rfc/rfc4291.html#section-2.7.1)

RFC 10028 revised dynamic multicast group ID allocations for MADCAP, source-specific multicast (SSM), private use, experimental use and solicited-node multicast. The group ID uses the low 32 bits. The multicast address format and scope also help determine its purpose. [RFC 10028 §3](https://www.rfc-editor.org/rfc/rfc10028.html#section-3)

## Planning project save and restore

- The Open and Save As icons at the top of Subnet List remain accessible on the Allocation Suggestions tab.
- Separate JSON preserves the original list (comments and blank lines included), parent network, target prefix length and count for **One prefix length**, and result tab. Multi-size requests are kept for the current session. Unfinished project drafts are supported.
- Files are validated before replacement confirmation. Restoring clears derived results; run checks or planning again. This format is separate from calculation plans. On Address Tools, Ctrl+S/Ctrl+O operate tool workspaces; other main pages retain calculation-plan shortcuts.
- Save conflict protection also applies to planning projects. Changes to inputs or tasks while a dialog is open invalidate the pending action. Changes to saved projects are marked as unsaved.
- Projects require manual saving. Before closing or opening another project, save, discard or cancel unsaved planning changes. Cancelled or failed saves preserve current work. Tab navigation alone does not trigger a reminder.


## Calculate a network

Enter an IPv6 CIDR such as **2026:1015:abcd::/48**, then a **Target subnet prefix length** such as **64** without a slash. Source and target prefix lengths range from 0 to 128. The target prefix must be at least as long as the source prefix. Click Calculate or press Enter in either input. Uppercase hexadecimal is normalized to lowercase; host bits are normalized to the containing network.

The summary contains the network range, subnet count, addresses per subnet and additional subnet bits. IPv6 has no broadcast address; the last address is the maximum address in the range. Address capacity is a mathematical count. Verify actual allocation, public routability and device configuration against your network design before deployment.

## Browse, select and locate

Results load one page at a time, with 25, 50, 100 or 200 records. Page indices and address counts retain integer precision even for the full IPv6 space. Use the navigation icons or enter a page number.

Locate an IPv6 address, subnet index, address range or index range. Ranges include both endpoints. The app selects the first matching row and highlights the matching range across pages. Clear highlighting and Clear selection are separate actions. Ctrl+click and Shift+click select records; Ctrl+A selects the current page, Ctrl+C copies and Esc clears manual selection. Turning pages or changing the page size clears manual selections. Switching work areas through the sidebar preserves them. Double-click or press Enter for subnet details.

## Copy and export

Copy selected subnets, the entire page, a bounded index range, exact statistics or the calculation summary using the relevant icons. Tooltips explain each action. Range copying is limited to 5,000 records per operation; export larger sets.

On the Results page, choose all subnets or an inclusive index range. If there are more than 100,000 subnets, the first 1,000 are selected by default. Editing the range updates the selected count and the estimated TXT and Excel file sizes. Only the TXT estimate appears above the Excel row limit.

- More than 100,000 selected rows require confirmation. Above 10,000,000 rows, a warning highlights CPU and disk usage. Above 100,000,000 rows, type `EXPORT` in uppercase to continue.
- The app blocks exports that exceed the maximum size of a single file or when free space falls below the estimated minimum. If the app cannot check disk space, select another location or limit the export to 100,000 rows.
- Actual size varies with address length and compression. You can export in batches or press Esc to cancel. The original file is replaced only after a successful write.

A worksheet supports 1,048,575 data rows plus its header. Use TXT above this limit. Review size estimates and available space before very large exports. Cancelling removes incomplete temporary files and preserves an existing destination. When the export range includes an index with more than 15 digits, the index column is saved as text. Excel headers and the worksheet name use the interface language at export start. English output uses “No.” and “IPv6 Subnet” as column headers and “IPv6 Subnets” as the worksheet name. Simplified and Traditional Chinese use their respective localized labels. Switching languages during export does not change that file. TXT contains one CIDR per line. Addresses, selected ranges and exact index values are unchanged.

## Calculation plans and drag-and-drop

Save the last successful calculation, plan name (up to 80 characters), notes (up to 2,000 characters), page size, current page, range, page selection and active main page as JSON. Use Ctrl+S, Ctrl+Shift+S for Save As or Ctrl+O to open. Recalculate edited parameters before saving. Calculation plans omit large subnet lists, Address Tools and Subnet List inputs and results, and the theme preference. Use the Subnet List import for standalone CIDR lists.

Drop one local .json plan anywhere in the main window, including inputs and tables. Validation precedes any replacement. Save, Discard or Cancel protects unsaved work; otherwise confirm replacement. The file is checked again after confirmation. Invalid files and cancellation preserve current work. Source files are not modified by importing, and no extra calculation or export action is triggered beyond restoring the saved calculation/view.

Multiple files, folders, network links, network share paths and unsupported formats are rejected. TXT/CIDR lists use Subnet List's Import icon. Finish or cancel background work before dropping a plan. Windows may block Explorer drops into an elevated application; use Open Plan in that case.

## Address tools

Convert one IPv6 address without a prefix or zone identifier into canonical lowercase compression, full expansion and binary. Binary is displayed in 16-bit groups and copied as 128 consecutive bits. IPv4-mapped IPv6 notation is supported.

For example, `::FFFF:C000:0201` and `::ffff:192.0.2.1` represent the same IPv4-mapped IPv6 address. Following RFC 5952 Section 5, the converter displays both as `::ffff:192.0.2.1` in compressed form. The expanded form retains all eight hexadecimal groups.

Two-network analysis identifies equality, containment in either direction, adjacency or separation, with exact overlapping and gap address counts. Adjacency alone does not imply the two CIDRs can merge into one. These tools do not change the calculator's parameters or result.

## Subnet lists

Paste or import a UTF-8 TXT/CIDR file (BOM allowed), one CIDR per line. Blank lines and whole-line # comments are ignored; inline comments, CSV and spreadsheets are unsupported. Limits apply independently: **5,000 entries to validate**, **1 MiB (1,048,576 bytes of UTF-8 text)** and **20,000 physical lines**, including blank/comment lines. Byte size is not a line count.

Validation retains source line numbers and original input. Invalid entries are excluded from relationship checks. Duplicate, containment and adjacent pairs are counted exactly; at most 1,000 detail pairs are retained. Copy normalized valid unique networks or the report. This deduplication does not remove contained networks or merge adjacent ranges. Background tasks can be cancelled without editing input or source files.

## Free space and aggregation

Free Space subtracts the union of occupied entries from the parent network. Every occupied entry must be valid and fully inside the parent; otherwise the entire operation is rejected. An empty list means the full parent is free. Counts are exact integers; overlapping or duplicate occupied entries are counted once.

Free CIDR details are capped at 5,000 while the exact CIDR total and every free interval remain available in the report. Copying a complete CIDR list is disabled if details are truncated. Exact address capacities are available in tooltips and reports.

Aggregation removes duplicate and covered networks and merges only precisely representable adjacent ranges. It preserves exact address coverage without rewriting input, but does not retain allocation hierarchy or business boundaries. Review those boundaries before deployment. Editing inputs invalidates old planning results; editing the parent clears only Free Space. Lists and planning results are not stored in calculation plans; copy input/reports to retain them.

## Language, themes and help

The upper-right icons are **Language → Theme → About**. The globe menu offers Simplified Chinese, Traditional Chinese and English. It displays all three language names in the current interface language and shows a check mark next to the active language. Switching is immediate and preserves inputs, results, pages, selections, location highlighting and list/planning state. Background tasks display completion status in the active language. The language preference is saved for the next launch. If saving fails, the app displays a warning and the language change still takes effect for this session. Names you enter, notes, paths, input text and original third-party licenses retain their original text.

The moon/sun icon or Ctrl+Shift+T switches Light/Dark and remembers the theme. F1 opens the reusable non-modal About window with information, this guide, third-party licenses and legal information. Esc closes dialogs. No Internet connection is required for calculation, switching languages or reading bundled documents.

## Input feedback

Invalid input receives a red border, warning indicator and specific explanation; bottom errors are bold. Editing clears the corresponding field marker and the next action validates again. List errors retain physical line numbers. Copy/export range errors appear inside their dialogs. A plan-file error marks the file status rather than valid current parameters.


## English samples

The source examples include `SubnetList_EN.txt`, `PlanningNetworks_EN.txt` and `OfficeNetwork_EN.json`. Their CIDRs, calculation parameters and view state match the Chinese samples; comments, names and notes use English. Choose a file according to your reading preference. Switching interface languages preserves imported text.


## Address range to CIDR

In Address Tools, enter inclusive first and last IPv6 addresses, then use the conversion icon or press Enter. Supports one address through the complete IPv6 space. The last address must be at least the first; omit CIDR prefixes and zone identifiers. Results cover exactly the range using minimal CIDRs and show an exact address count. Editing either address invalidates old results.

Icons copy the CIDR list or full report, or send the results to Subnet List for automatic checking. Different existing input requires confirmation with No as the default. Busy list tasks block transfer. Calculator results and calculation plans are preserved.


## Save and reuse list/planning text

Use the save icon above Subnet List:
- Original Input saves current editor text, including comments, blank lines and errors, even before checking.
- Valid Deduplicated CIDRs saves valid normalized networks in first-occurrence order after a successful check. Error rows remain available in the report.
- Check Report saves error records, exact totals and bounded relationship details.

The Free Space and Aggregation save icons offer complete CIDRs or planning reports. CIDR TXT has one network per line and can be reimported; reports are for reading and archiving. Truncated free-space details disable complete CIDR saving and transfer, while reports retain all free address intervals and exact counts. A zero-free-space result still supports a report.

Reports use the interface language at actual save time; original input stays unchanged. Overwriting requires confirmation, and failed writes preserve the existing file. If input/results change while a dialog is open, start saving again.

The Send Back for Checking icon returns complete planning results to Subnet List. Different existing input requires confirmation with No as the default. Accepted transfer clears old analysis and starts a new check. Busy tasks block transfer.

## Subnet allocation suggestions

Calculate the parent and occupied list in Free Space, then open Allocation. Enter a target prefix (64 or /64) and a count from 1 to 5,000. Click the calculation icon or press Enter. The target prefix must be at least as long as the parent prefix. Capacity counts aligned CIDR blocks; candidates start at the lowest available address. Insufficient capacity produces an exact count without partial suggestions.

Suggestions are not reserved. Copy CIDRs or a report, or save TXT. Confirm the append icon to retain existing content and comments, append candidates as occupied networks and recalculate free space. Record, byte and physical-line limits reject the append without changing input. Changes to the list, parent or request parameters invalidate old suggestions. Calculation plans and network device configuration are unaffected.

### Multi-size allocation

Calculate Free Space, open Allocation and select Multi-size allocation. Enter a prefix, count and optional purpose on each line, separated by spaces or tabs. This example requests four infrastructure subnets and two site subnets.

```text
/64 4 Infrastructure
/56 2 Sites
```

Each line can have up to 200 characters. Blank lines and comments starting with `#` are accepted. A batch can request up to 5,000 subnets. Use the calculation icon to start, or cancel while it runs. Larger blocks are placed first. Requests of the same size receive the lowest free addresses in line order. The preview retains each request line and purpose, and shows free addresses before and after allocation.

For parent `2001:db8:1200::/48` and occupied network `2001:db8:1200::/56`, this example places the sites at `2001:db8:1200:100::/56` and `2001:db8:1200:200::/56`. The four infrastructure blocks start at `2001:db8:1200:300::/64`.

If a request cannot fit, the result identifies the line and shows whether total free addresses or aligned subnets were insufficient. CIDR output and confirmed appends require a complete batch. The diagnostic report remains available. Multi-size requests are session input. The planning project JSON stores the list, parent and settings for **One prefix length**.


## List lookup and coverage comparison

- Added address membership lookup: list all containing networks and original line numbers, longest prefix first, including duplicates and containing entries.
- Added coverage comparison: compare the current list with pasted or imported TXT / planning project lists, with exact added, removed and common address counts and complete ranges. Equivalent CIDR splits do not create false changes.
- Open both tools from the lookup icon at the top of Subnet List. They use a snapshot from when the window opened and support copying and conflict-safe TXT report saving. Editing inputs clears old results.
- Each list retains the 5,000-record, 1 MiB and 20,000-line limits. An empty list lets you review cases in which all addresses were added or removed. Correct invalid records before querying or comparing.


## Project change review

Open the lookup button at the top of Subnet List and select Project change review. Choose the baseline JSON from before the change and the comparison JSON from after it, then select Compare planning projects. The report shows changes in the parent network, target prefix and requested count, additions and removals of normalized CIDR entries, and counts and ranges for added, removed and common address coverage.

Splitting one `/56` into two `/57` entries reports two additions and one removal while showing identical address coverage. Changes limited to list order, duplicates or comments leave normalized entries unchanged. Unfinished planning inputs can be reviewed. For invalid list entries, the report identifies the project and line numbers. Correct the file and select it again. Copy the report or save it as TXT. Use the swap button to reverse the baseline and comparison and recalculate the report.

## Candidate Network Availability

- Added Network Availability in the list tools window opened from the third, target-shaped icon at the top of Subnet List. Enter a candidate IPv6 CIDR to determine whether it is entirely free, partially occupied or fully occupied relative to the occupied address space in the baseline list.
- Reports preserve all original conflicting line numbers, including duplicates and containing entries. Occupancy counts the union within the candidate only; disjoint entries do not affect the result. Host bits are normalized.
- Copy or save minimal CIDRs for free or occupied coverage within the candidate. Empty results and outputs exceeding 5,000 CIDRs cannot produce empty or partial lists; complete range reports remain available. Nothing is appended or allocated automatically.
- Editing the candidate clears stale results. Saves retain overwrite confirmation and conflict protection. The window uses the list snapshot taken when opened; reopen to refresh it. Query parameters and results are not stored in planning project JSON.

## Free Capacity Overview

- Added a Free Capacity Overview tab in the Subnet List lookup window. Enter a parent network to count complete, aligned available subnets at every prefix from the parent prefix through /128.
- Shows free addresses, occupied union size, the largest available subnet and fragmented addresses that cannot form a complete subnet at each prefix. Equal-sized largest subnets use the lowest address.
- Uses complete free ranges even when the 5,000-CIDR preview is truncated. Counts are exact integers without enumerating IPv6 addresses. Rows partition the same free space differently and must not be added together.
- Copy a report in the selected language or save it as TXT with overwrite confirmation and conflict protection. Editing the parent clears results. The list snapshot is taken when the window opens; original projects are unchanged. Reopen to use an updated list.
- All occupied records must be valid and contained within the parent; an empty list leaves the entire parent free. Overview inputs and results are not stored in planning project JSON; save the report to retain them.

## CIDR Output for Lookup and Coverage Results

- Copy or save matching CIDRs from address lookup: normalized, deduplicated and ordered by longest prefix, retaining containing networks. Reports still preserve original line numbers and duplicate records.
- Select added, removed or common coverage and produce its exact minimal CIDR list. Copy or save TXT for reimport into Subnet List.
- Show the selected CIDR count. Empty categories cannot produce empty files; results exceeding 5,000 CIDRs disable list output while complete range reports remain available.
- Editing inputs invalidates output. Changing category or recalculating during a save dialog aborts stale output; overwrite confirmation and save conflict protection still apply.



## Batch Network Availability

Open Subnet List → the target-shaped lookup icon in the top row → Batch Availability. Enter one candidate CIDR per line, up to 5,000 (1 MiB and 20,000 physical lines per list). The baseline snapshot allows an empty occupied list; candidates cannot be empty. Invalid records reject the whole batch.

Example: baseline `2001:db8::/127`; candidates `2001:db8::/126`, `2001:db8::4/126`, and `2001:db8::/127` give partially occupied (2 occupied/2 free), entirely free (0/4), and fully occupied (2/0). Copy or save a complete report or the deduplicated CIDRs of entirely free candidates. Edits clear results; save guards reject stale output.

Candidates are independent and do not reserve space for each other. Duplicates and containment count as overlapping candidates; adjacent candidates do not. Entirely free candidates may overlap and cannot be assumed allocatable together. Address counts must not be added across overlaps. Results do not change the original list and are not saved in planning project JSON.

## About and Project Website

Use the upper-right information icon or F1. Read the user guide, the three latest versions' changes, original component licenses and legal information offline. Program Information links to the project homepage and release downloads. Release Notes links to the full history. These links and the screenshots linked in this guide open in the system browser when selected. Close with the title-bar close button or Esc. Select text to copy it.


## Batch candidate status output

Select entirely free, partially occupied, fully occupied, conflicting or all candidates in Batch Availability. The adjacent copy/save buttons output whole normalized candidate CIDRs, not their free/occupied fragments. Results are deduplicated in first-input order and retain containment. The full report is unaffected. For baseline `::/127` and candidate `::/126`, partially occupied output is `::/126`, while its free fragment is `::2/127`; use the single-network availability tab to output fragments. Empty categories disable CIDR output; category changes during saving cancel stale output.

## Input and containing network

In Batch Availability, “Input” retains your text and “containing network” shows the normalized CIDR. These labels do not indicate sorting or a range. For example, `2026:1051:3000:311a::/61` belongs to `2026:1051:3000:3118::/61`: the low three bits of the fourth hextet are cleared; the fourth group spans `3118` through `311f`. Candidate records remain in input order.

## Copy address tool results

Address conversion and network relationship results use right-click menus instead of copy icons. Select text and choose Copy selected text; right-click a format for Copy current format / Copy continuous 128 bits or Copy all address formats. Right-click relationship results for the complete report. Editing input clears stale results and disables the associated copy actions.

## Batch candidate details

After a successful batch check, choose a Candidate number (input order) above the report and click the adjacent locate icon. Numbers start at 1 and count valid candidates, excluding blank/comment lines; duplicate candidates remain separate. Details show the candidate number, original physical line number and containing network. The original input is read-only.

Details use the same baseline snapshot. Reports retain all intersecting baseline records and their original source lines, including duplicates and containment, plus exact free/occupied ranges. Choose Free CIDRs inside candidate or Occupied CIDRs inside candidate to copy/save internal fragments, unlike the batch page's whole candidate output. Empty or over-5,000 CIDR outputs are disabled; the complete range report remains available.

Example: baseline `::/127` and `::3/128`, candidate `::3/126`. Its containing network is `::/126`, three addresses are occupied and the free CIDR is `::2/128`. Occupied CIDRs are `::/127` and `::3/128`. Copying does not change the baseline.

Changing candidate number, editing batch input or closing inspection clears old details and rejects pending stale saves. Closing details or pressing Esc preserves batch results; reopen with the icon. Close and reopen inspection to refresh its baseline snapshot.

Use the Previous candidate details / Next candidate details icons in the fixed bottom navigation bar to browse in the same window and synchronize the batch-page index. The corresponding button is disabled at either boundary. Switching retains the free/occupied CIDR category, clears the old report and computes details for the current candidate. Duplicate candidates remain separate items, and switching during a save rejects the old output. For example, with `::3/126`, `::4/126`, `::3/126`, Next moves from item 1 to item 2 and then item 3, preserving the distinct physical lines of the duplicate entries.

First and Last move to either end of the list. Enter an index from 1 through the candidate count and press Enter or click Go. The total count appears on the right. Invalid or out-of-range input is marked while the current report remains visible.

## Import batch candidates

The folder icon below Batch Availability input imports UTF-8 TXT/CIDR (BOM allowed) or planning-project JSON. JSON imports list text only, without restoring the parent network, allocation parameters, result tab or baseline. Comments, blank lines and duplicates are retained. Click Check after import to generate results.

Limits remain 1 MiB of UTF-8 text, 20,000 physical lines and 5,000 candidates. Replacing existing input requires confirmation, defaulting to No. Cancellation, encoding/format/size errors, empty lists or input/result changes during dialogs preserve current candidates and results. Successfully importing different text clears old reports and details.

Example: import a TXT containing `# candidates`, `::3/126` and `::4/126`. The baseline remains the main-window snapshot. Against `::/127`, the two candidates are partially occupied and entirely free.

Only ordinary files are imported. Devices and pipes are rejected; retry after writing finishes if a file changes or is replaced during reading. Ordinary files on network shares may still be delayed by networking or filesystem behavior; this policy does not provide network access timeouts.

The planning JSON container is limited to 7 MiB to allow JSON escaping; its imported list still has the 1 MiB UTF-8 text limit.

## Browse candidate details by status

The Browse selector below the report controls detail navigation and range reports: All candidates, Entirely free, Partially occupied, Fully occupied or Overlaps occupied space. The last option includes partial and full occupancy against the baseline. First/Previous/Next/Last moves between matching entries while preserving original candidate numbers and duplicates. Changing the filter keeps the current candidate when it still matches; otherwise it shows the first match. Matched/Total counts candidate records; the bottom count is the number matching this filter.

Example: baseline `::/127` and `::3/128`; candidates in order `::3/126`, `::4/126`, `::3/126`, `::/127`. Partially occupied matches original items 1 and 3: Next moves from 1 to 3. Filtering for any overlap with occupied baseline addresses matches 1, 3 and 4.

The index field takes the original candidate number. Click Go or press Enter. In the partial filter, `3` opens item 3; `2` is rejected without changing the report. Select All candidates to reach a nonmatching entry. An empty filter clears old input/reports and disables navigation, jumps and report/CIDR output; another filter restores browsing. A filter change rejects pending saves of old details, even when the current candidate still matches.

Browsing filters do not alter the baseline, candidate input, full batch report, batch CIDR output category or internal free/occupied CIDR category. Inspection still uses the baseline snapshot from when the window opened. Reopening details defaults to All candidates.

## Copy and save the current range report

Choose Browse at the bottom of candidate details, then use Report → Copy current range report or Save current range report as TXT. The report contains all matching candidates, with original indices, physical source lines, duplicates, input, normalized networks, status, exact occupied/free address counts and overlap counts from all original candidates.

Example: baseline `::/127` and `::3/128`; candidates `::3/126`, `::4/126`, `::3/126`, `::/127`. Select Partially occupied and copy the range report. It contains original items 1 and 3, keeping both duplicate records, and shows two matches out of four original candidates. All candidates outputs all four. Comments and blank lines still count toward physical source line numbers.

The range report includes every match. The existing report copy/save controls above it still operate on the current single candidate. The full batch report and batch CIDR output category remain independent. Reports use the language at copy time or actual save time; original user input is preserved. Empty filters disable the menu and never create empty files.

Navigation within the same range does not invalidate saving the complete range report. Changing the filter, editing candidate input or closing details during file selection or overwrite confirmation cancels the old save. Changing away and back to the same filter also cancels it. Cancellation preserves current work; overwrite confirmation and save conflict protection apply.

## Inspect candidate overlap sources

Open candidate details and scroll down to Candidate Overlap Details. It lists other overlapping candidates with their original numbers, physical source lines, original input, normalized networks, equality/containment relationships, intersection CIDRs and exact address counts. The current record is excluded; other duplicate records remain separate. Adjacent disjoint networks are excluded.

Example candidates: `::3/126`, `::/127`, `::3/126`, `::4/126`. Item 1 normalizes to `::/126`: it contains item 2, with intersection `::/127` and two addresses; item 3 is equal, with intersection `::/126` and four addresses. Item 4 is adjacent and is not listed. Intersections may cover the same addresses and their counts must not be added directly.

Sources use all candidates from the batch, including entries outside the browsing filter. Candidate overlaps and baseline occupancy are shown separately: a candidate entirely free against the baseline can still overlap another candidate. Only the current item is analyzed on demand; no all-pairs detail matrix or candidate reservations are created.

The existing detail report copy/save controls include both baseline availability and candidate overlaps. Internal free/occupied CIDR controls still output fragments relative to the baseline. The Report menu outputs the selected range’s record summaries and original overlap counts. Navigation, empty filters, candidate edits and closure clear old overlap evidence and reject stale complete-report saves.

## Export the Current Range as CSV

After a batch candidate check in Subnet List → Query → Batch Availability, open candidate details, choose Browse, then Report → Save current range as CSV. The default filename is `IPv6_BatchRange_<category>.csv`. A missing extension is completed with `.csv`; other extensions are rejected. Empty ranges disable output.

Each candidate becomes one data record. Columns are: candidate index, original line, original input, normalized network, availability, occupied addresses, free addresses, overlapping candidate records (all candidates), and host bits normalized. Indices start at 1; physical lines include comments and blank lines. Input order and duplicates are retained. Overlap counts still refer to all candidates, including those outside the filter. No summary row is added.

For example, use baseline `::/127` and `::3/128`, with candidates `::3/126`, `::4/126`, `::3/126`, `::/127`. Exporting the partially occupied range produces original candidates 1 and 3. Both have normalized network `::/126`, occupied count 3, free count 1, overlap-record count 2 and host normalization Yes. Comments or blank lines before them increase their original line numbers.

Files use UTF-8 with BOM, standard CSV quotes, comma separators and CRLF line endings. Headers, statuses and Yes/No use the language at actual save time; original input stays unchanged. Counts are full decimal digits. **CSV quoting does not force Excel to treat cells as text**: use Data → From Text/CSV and set occupied/free address-count columns to Text before loading. For example, `::/0` against an empty baseline has `340282366920938463463374607431768211456` free addresses. Double-clicking the CSV can let Excel round large numbers automatically. Candidate address counts may overlap and cannot be added as an allocatable total.

Overwrite confirmation and save conflict protection apply. Changing the filter, including away and back, editing candidates or closing details during file selection or confirmation stops pending output. Navigation inside the same range remains valid. TXT reports, CIDR output and list content remain separate.

## Export the Current Range as Excel (XLSX)

In candidate details, choose Browse, then Report → Save current range as Excel (XLSX). The default filename is `IPv6_BatchRange_<category>.xlsx`; a missing extension is completed with `.xlsx`, and other extensions are rejected. Empty ranges disable output.

Excel contains the same nine columns and all matching records as CSV, retaining input order, original candidate numbers, physical lines and duplicates. The worksheet name, headers, statuses and Yes/No follow the language at actual save time. The first row is frozen; headers have filters, with readable widths and wrapped text.

Occupied/free address-count columns are explicitly text cells. **Opening XLSX directly preserves complete integers without the text-import setup required for CSV.** Original indices, source lines and overlap-record counts are sortable numeric cells; IPv6 and original input are text. There are no address-count sum formulas: overlapping candidate counts cannot be added as an allocatable total.

For example, check `::/0` against an empty baseline and export All candidates. The free-count cell retains `340282366920938463463374607431768211456`. The earlier partially occupied example exports only original candidates 1 and 3, including both duplicates. As with CSV/TXT, cancellation, filter changes (including away and back), candidate edits or closing stop pending old output. Overwrite confirmation applies, and changes by another program preserve that program's content.

## IPv6 and Reverse DNS Conversion

Choose IPv6 and Reverse DNS Conversion under Address Tools → DNS in the sidebar.

| Setting / action | Meaning | Example |
|---|---|---|
| IPv6 address or reverse DNS name | One IPv6 address or a complete `ip6.arpa` name with 32 one-digit hexadecimal labels | `2001:db8::1` |
| Calculate / Enter | Detect the conversion direction and show a normalized address and name | Paste the name to recover the address |
| Right-click → Copy reverse DNS name | Copy the normalized lowercase name without a trailing root dot | Check a PTR owner name |
| Right-click → Copy IPv6 address | Copy only the corresponding address | `2001:db8::1` |
| Right-click → Copy complete tool report | Copy the address, reverse DNS name and conversion notes | Keep a planning record |

For example, `::1` produces `1.` followed by 31 instances of `0.` and then `ip6.arpa`. Pasting the complete name back restores `::1`. Uppercase labels and a single trailing root dot are accepted. Reverse zones, wildcards, URLs, IPv4 addresses and IPv6 addresses with a zone identifier (`%`) are rejected. IPv4-mapped IPv6 addresses use all 128 bits. See [RFC 3596 §2.5](https://www.rfc-editor.org/rfc/rfc3596.html#section-2.5).

This converts addresses and names only. It does not look up hostnames, contact DNS, verify PTR existence or create records. Editing clears the previous report and disables result copying; correct invalid input and convert again.


## IPv6 Address Offset

Choose IPv6 Address Offset under Address Tools → Address conversion in the sidebar.

| Setting / action | Meaning | Example |
|---|---|---|
| Starting address | A single IPv6 address without CIDR or a scope identifier | `2001:db8::10` |
| Offset | Decimal integer, optional `+` or `-`, at most 39 digits; no hexadecimal, fractions or exponent notation | `16`, `-1`, `0` |
| Restricted network (optional) | Blank allows all IPv6 space; a CIDR requires both input and output inside it. Host bits are normalized | `2001:db8::/64` |
| Calculate / Enter | Use exact 128-bit arithmetic; restricted results also show distances from the first and last network addresses | `::ffff + 1` → `::1:0` |
| Right-click → Copy result address | Copy only the resulting IPv6 address | `2001:db8::20` |
| Right-click → Copy complete tool report | Include input, decimal offset, result and optional network/distances | Keep the planning calculation |

The default `2001:db8::10` plus decimal `16` gives `2001:db8::20`. An offset of `-1` gives `2001:db8::f`; zero keeps the same address. Within `::/126`, `::1 + 1` gives `::2`, two addresses from the start and one address from the end. `::3 + 1` is rejected as outside that network. `:: - 1` and the maximum IPv6 address plus 1 are rejected without wrapping.

Editing clears old results and disables copying until recalculation. Reports follow the interface language; switching language preserves input and results. Mathematical results do not prove allocation or deployment suitability. Both tools support light/dark themes and remain reachable by scrolling when the page exceeds the window.

## Combined Filters, Keyword Search and Reset

The bottom of candidate details adds a Candidate overlap selector, keyword input and reset icon. Reports scroll above these controls; navigation stays at the bottom. The three conditions intersect without changing candidate input, the baseline list or the complete batch report.

| Setting / action | Meaning | Example |
|---|---|---|
| Browse | Filter availability against the baseline | Entirely free |
| Candidate overlap | Ignore candidate overlap, Overlaps another candidate or No overlap with other candidates. Overlap is determined using all original candidates | Entirely free + Overlaps another candidate |
| Keyword | Case-insensitive literal substring match against original input or normalized CIDR; trims outer whitespace, at most 200 characters | `2001:DB8::1`, `/128` |
| Enter | Apply immediately; search also updates about 250 ms after typing stops | Edit then press Enter |
| Reset icon | Restore All candidates, Ignore candidate overlap and an empty keyword | Recover from no matches |
| Navigation and index jump | Browse only the intersection, retaining original indices; unmatched indices show an error | Next moves from original 4 to 6 |
| Range output | TXT copy/save, CSV and Excel use the same matching records | Export only original 4 and 6 |

For example, use baseline `::/128` and candidates `::1/126`, `::4/126`, `::1/126`, `2001:DB8::1/128`, `2001:db8::2/128`, `2001:db8::1/128`. Choose Entirely free + Overlaps another candidate and search `2001:db8::1`: original candidates 4 and 6 match. Both are free against the baseline but duplicate each other, so they are not separate simultaneous allocations. Clear the search term and select Entirely free + No overlap with other candidates to match 2 and 5. Duplicates retain physical source lines; overlap counts still use all six candidates.

Text contains uses literal substrings; select Contains address or Network overlap for IPv6 relationship queries. For example, `::/126` matches a normalized `::/126` network, but expanded and compressed spellings do not necessarily produce the same text matches. The separate address-membership query searches the baseline; Contains address in details searches this batch. All candidates removes only the status restriction; use reset to clear every condition.

Every keyword edit immediately clears old details and temporarily disables navigation, single-candidate copying and range output until application completes. Empty results disable output. Search, overlap or status changes during file selection/overwrite confirmation stop pending saves even if the original value is restored. Closing stops pending search. Language changes preserve the keyword and filters. TXT reports include overlap/search conditions; CSV/Excel retain their nine columns and contain only matching records.

## Find Candidates by Address Membership or CIDR Overlap

Choose a search mode in candidate details and enter the query beside it. Availability, candidate overlap and the query intersect. Results update after typing stops; Enter applies immediately.

| Mode / action | Meaning and limits | Example |
|---|---|---|
| Text contains (default) | Case-insensitive literal substring in original input or normalized CIDR; no regex | `/126` |
| Contains address | One IPv6 address; find every candidate covering it. Accepts compressed/expanded and IPv4-mapped IPv6 addresses. Rejects CIDR, IPv4 and IPv6 addresses with zone identifiers | `::2` matches input `::1/126`, normalized to `::/126` |
| Network overlap | One IPv6 CIDR; equality and either containment direction match, adjacency does not. Host bits are normalized | `::7/127` normalizes to `::6/127`, matching `::4/126` but not adjacent `::8/126` |
| Empty query | Adds no restriction; the other two filters still apply | Clear the query to browse the chosen status |
| Invalid query | Clears old details, marks the input and disables navigation/output; correct and apply to recover | Address mode rejects `::/64` |
| Reset | Restores All candidates, Ignore candidate overlap, Text contains and an empty query | Click the reset icon |

For example, use baseline `::/128` with candidates `::1/126`, `::4/126`, `::1/126`. Contains address with `0:0:0:0:0:0:0:2` matches original candidates 1 and 3, even though that spelling is not a substring of their normalized networks. Network overlap with `::4/127` matches only 2. Original lines and duplicates remain. Queries search this batch's candidates; the separate address-membership query continues to search the baseline list.

Changing mode preserves the input and reports a type mismatch if needed. Changing mode/query cancels pending old output even if restored. Language changes preserve the mode/query. Each address/CIDR is parsed once and existing network relationships are reused, without network queries or address enumeration.

## Copy or Save Current Range CIDRs

Choose Report → Copy current range CIDRs or Save current range CIDRs as TXT. The default filename is `IPv6_BatchRange_<category>_CIDRs.txt`, with one normalized IPv6 CIDR per line for reimport into Subnet List.

These are **complete matching candidate networks**, not the current candidate's internal free/occupied fragments. Equal networks are deduplicated in first-input order; contained networks remain and adjacent networks are not merged. Use the range report or CSV/Excel for original indices, physical lines and duplicate records.

In the preceding `::2` example, records 1 and 3 both normalize to `::/126`, so CIDR output contains only that line. If both `::/0` and `::/126` match, both remain; output does not collapse them to `::/0`. Availability/overlap filters do not reserve addresses, and copying does not edit the baseline.

Empty results, invalid queries, pending searches and closed windows disable output. TXT saving retains overwrite confirmation and conflict protection; query/mode changes cancel old saves.

## CIDRs for Two Networks

After analyzing A and B in Address Tools, select intersection, A only, B only or gap. The gap includes only addresses between separated networks. For `::/126` and `::1/128`, the intersection is `::1/128`, A only contains `::/128` and `::2/127`, and B only and the gap are empty. The copy icon copies the full list, one CIDR per line. The full relation report includes every category.

Select a category and click the Send to Subnet List icon next to Copy. The app transfers all CIDRs and starts checking them. For example, with A = `::/126` and B = `::1/128`, select A only to send `::/128` and `::2/127`. Choose No to keep different existing input.

Click the double-arrow button next to Analyze to swap A and B and rerun the analysis. The selected CIDR category stays the same. For example, if A contained B, the result becomes B contains A; select B only to see the former A-only list.

Union includes every address in A or B. Symmetric difference excludes the intersection. With A = `::/126` and B = `::1/128`, the union is `::/126`; the symmetric difference is `::/128` and `::2/127`. Neither result fills gaps between separated networks.

Click Save to write the selected CIDR list or the full relationship report as TXT. Reimport the list into Subnet List. The full report includes all six categories and remains available when the selected category is empty.

Click the eye icon to view all CIDRs in the selected category, with first and last addresses and counts. Select rows with Ctrl or Shift, then click Copy or press Ctrl+C to copy only those CIDRs.

In the details window, enter an IPv6 address to find the block that contains it, or enter a CIDR to show all overlapping entries. For A = `::/126` and B = `::1/128`, choose A only and filter by `::3` to see only `::2/127`. Use **Copy full matching CIDRs** to copy every visible entry in full. Clear the filter to restore the full table.

After filtering, click **Save full matching CIDRs as TXT** to export every visible CIDR in full, one per line. The count covers the full visible blocks: filtering by `::3` and matching only `::2/127` shows 2 covered addresses and 1 address matched within the filter. For a CIDR filter, the match count includes only addresses within that CIDR. Clear the filter to show only full coverage.

Use **Save CIDR intersections with the filter as TXT** to export CIDRs for the intersection of the selected category and the filter. In the example above it saves only `::3/128`. The standard Save button writes the full visible block, `::2/127`. The new action requires a valid filter with at least one match.

Use an address range such as `::3 - ::8` to filter by two inclusive endpoints. Click **Copy CIDR intersections with the filter** to copy the intersection as CIDRs for pasting into Subnet List. The standard Copy action copies full entries.

## NAT64 address conversion

Choose NAT64 address conversion under Address Tools → NAT64. Select the conversion direction, enter an aligned NAT64 prefix and one address, then click the calculation icon or press Enter. Supported prefix lengths are /32, /40, /48, /56, /64 and /96. Right-click the result to copy the converted address or full report. Editing either input or changing direction clears the old result.

Example: enter prefix `64:ff9b::/96` and IPv4 `192.0.2.33`; the result is `64:ff9b::c000:221`. To extract, select the reverse direction and enter that IPv6 address with the same prefix; the result is `192.0.2.33`. Use this documentation address only for examples. Under RFC 6052 Section 3.1, deployments must not use the Well-Known Prefix to represent non-global IPv4 addresses. The reserved octet at bits 64–71 must be zero. In the /96 layout it is part of the prefix and is checked before conversion. The app ignores the reserved suffix during extraction as specified in RFC 6052 and warns if the suffix is nonzero. This tool does not configure NAT64 or DNS64 or check network connectivity.

## Parent prefix sizing

Open Address Tools → Planning and ULA → Parent prefix sizing. Enter the required **subnet count** (not address count), the prefix of each subnet (0–128, default 64), and extra reserve (an integer percentage 0–100, default 0). Extra reserve is added to the original demand and rounded up. Click the calculation icon or press Enter. Right-click and choose **Copy prefix of the smallest fitting parent block** or copy the complete report. Use Save to write the report as TXT. Editing any field clears old output.

Example: 300 subnets of /64 with 10% extra reserve require 330 subnets. The smallest fitting parent block is a /55. It holds 512 /64 subnets and leaves 182 after the requested 330. The optional nibble-aligned /52 holds 4,096 /64 subnets. Alignment is an alternative, not a mandatory allocation rule. These results do not select a network address or allocate resources.

## Subnet reverse DNS zones

Open Address Tools → DNS → Subnet reverse DNS zones and enter an IPv6 CIDR. Host bits are normalized to the network. A prefix length divisible by four yields one `ip6.arpa` zone. Other networks split into at most eight zones at the next nibble boundary. Right-click to copy the zone names or the full report. Save writes the zone names to a UTF-8 TXT file, one per line. Input changes invalidate both copying and saving.

Example: `2001:db8:abcd::/48` produces `d.c.b.a.8.b.d.0.1.0.0.2.ip6.arpa`; `2001:db8:abcd::/57` produces eight /60 zones without extending coverage. `/0` produces `ip6.arpa`; `/128` produces the full 32-label reverse name. This is zone-name planning, not DNS delegation, DNS querying or PTR creation. See [RFC 3596](https://www.rfc-editor.org/rfc/rfc3596.html).

## NAT64 specification status

The deployment warning for non-global IPv4 addresses follows **RFC 6052 Section 3.1**. [NAT64 well-known prefix draft -14](https://datatracker.ietf.org/doc/html/draft-ietf-v6ops-nat64-wkp-1918-14) proposes revised conditions for non-global IPv4, with separate requirements by translator type and configuration. As of 2026-12-21 it remains in the publication process. Deployment guidance continues to follow RFC 6052.

## Site prefix comparison

Open Address Tools → Planning and ULA → Site prefix comparison.

- **Parent network**: an IPv6 CIDR, default `2001:db8:abcd::/48`. Host bits are normalized. Use allocated space for actual planning; documentation addresses are examples only.
- **Requested site count**: default 16; a decimal integer from 1 to 2^128, at most 39 digits. This counts sites, not addresses per site.
- **Calculate icon / Enter**: compare /48, /52, /56, /60 and /64. Each row shows total site capacity, /64 subnets per site and, where the demand fits, the first/last prefix in the requested contiguous range and remaining capacity. Insufficient capacity never generates an out-of-range allocation.
- **Save icon / right-click Copy complete tool report**: save UTF-8 TXT or copy a report in the current language. Editing either input immediately clears old output.

Example: parent `2001:db8:abcd::/48`, 16 sites. A /48 option holds only one site and cannot meet demand. A /52 option holds exactly 16 sites, with 4,096 /64 subnets per site, from `2001:db8:abcd::/52` to `2001:db8:abcd:f000::/52`. A /56 option holds 256 sites and leaves 240 after this request.

The rows are alternatives, not simultaneous allocations. Existing occupied space is not deducted; use Subnet List to check conflicts. [RFC 6177](https://www.rfc-editor.org/rfc/rfc6177.html) does not require every site to use /48. The recent [end-site prefix assignment draft -02](https://datatracker.ietf.org/doc/html/draft-ietf-v6ops-prefix-to-end-sites-02), dated 2026-11-15, is in Working Group Last Call and is not imposed as a software rule.

After comparing, choose **Open site prefix assignment table** and select a prefix length. Enter one unique site name or ID per line, up to 5,000 sites and 128 characters per name. Blank lines and lines starting with `#` are ignored. The number of named sites determines the request. Occupied CIDRs are copied from the current Subnet List and can be edited in the dialog. Generate the table to assign the lowest aligned free prefixes in site order. A shortage shows the exact number missing. Regenerate after editing an input.

Copy the table or plain CIDRs. The Save menu exports a UTF-8 TXT report or a CIDR-only file that can be imported directly into Subnet List. Excel (.xlsx) keeps leading zeros in site IDs and provides a frozen header and filters. The dialog keeps the original subnet list intact. Save any results you need before closing it.

## Offline Pref64 identification

Choose Address Tools → NAT64 → Offline Pref64 identification in the sidebar. This analyzes collected AAAA samples offline; it does not run DNS commands or change network settings.

- **AAAA addresses**: paste one IPv6 address from an AAAA response for `ipv4only.arpa` per line, without names, TTLs, command output or CIDR prefixes. Blank lines and # comments are allowed. Limits: 128 addresses, 256 physical lines and 16 KiB. An invalid line stops processing and reports its original physical line number.
- **Analyze possible Pref64 prefixes**: inspect the RFC 6052 /32, /40, /48, /56, /64 and /96 layouts for the RFC 7050 values `192.0.0.170` and `192.0.0.171`. Preserve the candidates in response order. If one marker is ambiguous, cross-check with the other and exclude unresolved samples. Samples with a nonzero reserved octet count as unmatched.
- **Report**: see each candidate, single/two-address evidence, original line numbers and unmatched/ambiguous totals. A single known IPv4 address can still yield a candidate, clearly labeled as single-address evidence. Nonzero suffixes are noted separately.
- **Right-click Copy the Pref64 prefix candidate list**: copy one prefix per line. Disabled when there are no candidates; the complete report can still be copied or saved as TXT. Editing input disables old output immediately.

Example: paste `64:ff9b::c000:aa` and `64:ff9b::c000:ab` on separate lines. The candidate is `64:ff9b::/96`, with evidence for `192.0.0.170` and `192.0.0.171`. Pasting only the first gives single-address evidence; `2001:db8::1` yields no candidate.

This tool reuses format rules from [RFC 7050](https://www.rfc-editor.org/rfc/rfc7050.html) and [RFC 6052](https://www.rfc-editor.org/rfc/rfc6052.html). It does not perform online discovery, DNSSEC, service authentication or connectivity validation. A format candidate establishes neither address rights nor a working NAT64 service.

## Batch NAT64 conversion

Choose Batch NAT64 conversion under Address Tools → NAT64 in the sidebar. Its state is independent of single-address conversion, Pref64 identification and subnet calculations.

| Setting or action | Description and example |
| --- | --- |
| Conversion direction | Defaults to embedding IPv4 into IPv6; alternatively extract IPv4 from IPv6. Changing direction immediately clears previous output. |
| NAT64 prefix | An aligned IPv6 CIDR with /32, /40, /48, /56, /64 or /96. The default is `64:ff9b::/96`. A custom /96 prefix must have a zero reserved octet. |
| Address list | One address per line for the chosen direction; at most 128 addresses, 16 KiB and 256 physical lines. Blank lines and # comments are allowed. Domains, CIDRs, zone identifiers and command output are rejected. Input order and duplicates are preserved. |
| Run icon | Validate the entire list; errors identify the physical line. Any invalid address cancels all output. Extraction checks prefix membership and the reserved byte; reports flag nonzero suffixes. |
| Result context menu | Copy the converted address-only list or the full report, including direction, prefix, original lines and per-address guidance. |
| Save icon | Save the full report as UTF-8 TXT. Changes to inputs during file selection cancel saving the old result. |

**Example:** With `64:ff9b::/96`, enter `192.0.2.33` and `198.51.100.7` on separate lines. The results are `64:ff9b::c000:221` and `64:ff9b::c633:6407`. Switch to extraction and paste both IPv6 addresses to recover the original list. These IPv4 examples are documentation addresses, so the report retains deployment restrictions. Format conversion does not prove NAT64 reachability.

[View the Batch NAT64 screenshot in your browser](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/screenshots/nat64_batch_en_US_light.png)

## ULA prefixes and subnet lookup

Choose ULA prefixes and subnet lookup under Address Tools → Planning and ULA. This tool uses the locally assigned address structure in [RFC 4193](https://www.rfc-editor.org/rfc/rfc4193.html): the `fd00::/8` prefix, 40-bit Global ID, 16-bit Subnet ID and 64-bit interface ID.

| Setting or action | Description and example |
| --- | --- |
| ULA /48 prefix | Enter an aligned existing /48 within fd00::/8. The fc00::/8 range, other lengths and nonzero host bits are rejected. The initial `fd12:3456:789a::/48` is a demonstration only; do not deploy it as a shared default across sites. |
| Subnet ID | Enter 1 to 4 hexadecimal digits from 0000 to ffff, without 0x; either letter case is accepted. This is a subnet identifier, not a prefix length or a decimal ordinal. |
| Generate icon | Use the system random source to create a new 40-bit Global ID and /48, then locate the current Subnet ID. Each click replaces the prefix; save deployed prefixes and keep them stable. |
| Locate icon or Enter | Calculate a /64 from the existing prefix and Subnet ID without regenerating the prefix. Results include the Global ID, normalized Subnet ID, calculated /64 subnet and full address range. |
| Result context menu | Copy the selected /64 CIDR or the full report. Select and copy the generated /48 directly in its input field. |
| Save icon | Save the full report as UTF-8 TXT. Any input edit immediately clears old results and disables output. Edits during file selection also cancel saving the old result. |

**Example:** Enter `fd12:3456:789a::/48` and `00ab` to obtain `fd12:3456:789a:ab::/64`, ranging from `fd12:3456:789a:ab::` to `fd12:3456:789a:ab:ffff:ffff:ffff:ffff`. A /48 provides 65,536 /64 subnets, with ffff as the final ID.

Random generation provides probabilistic uniqueness without central registration or a guarantee against conflicts. Use Subnet List or two-network analysis to check overlap before merging sites. ULA does not imply Internet reachability or replace a firewall.

[View the ULA subnet lookup screenshot in your browser](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/screenshots/ula_en_US_light.png)
