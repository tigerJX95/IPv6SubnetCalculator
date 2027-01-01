# Update History

[Back to home](../README_EN.md)

## V1.50 Input validation, file imports and faster NAT64 conversions

- The app flags pasted networks, addresses and lookup values that are too long, so results cannot be calculated or copied from truncated input.
- Calculation plan names containing supplementary characters, such as rare Chinese characters or emoji, now survive saving and reopening intact. The app flags names longer than 80 characters.
- Before loading a calculation plan, tool workspace or planning project, the app checks JSON nesting depth and structural complexity. Duplicate field warnings shorten long field names and escape control characters.
- Address conversion displays and copies IPv4-mapped IPv6 addresses in mixed notation, such as `::ffff:192.0.2.1`. Fully expanded and binary output remain unchanged.
- NAT64 conversion in either direction now parses the prefix once per batch. Offline Pref64 discovery filters potential matches first, preserving line numbers, supporting evidence and ambiguity warnings.
- Windows file dialogs now identify directory junctions correctly. Packaging checks cover additional components related to Qt Interface Framework and Qt Remote Objects.

## V1.49 Fixes for allocation inputs, candidate filters and exports

- When requesting subnets of a single size, you’ll see a warning if the prefix length or requested count is too long. The app no longer generates suggestions or saves projects using truncated values. It also checks the entire input for page numbers and ranges to copy or export.
- Candidate details show the original index separately from the position in the filtered results. Search terms longer than 200 characters trigger an error and prevent copying or exporting the filtered results.
- The export dialog highlights only the invalid field and refreshes size estimates after corrections. TXT and Excel estimates share one sample. If free disk space drops while you confirm a large export, the app checks again and warns you before writing if space may be insufficient.
- Offline help keeps its scroll position when you switch languages and avoids redundant layout work. Corrections cover filter examples, reverse DNS terminology and deployment guidance for ULAs and NAT64 in all three languages.
- The release self-check now verifies both the English and Traditional Chinese translation catalogs against their compiled resources.

## V1.48 Faster subnet calculations and bulk exports

- Subnet previews, lookups by index and page changes are faster. Consecutive subnets reuse the parts of the address that stay the same.
- TXT and Excel exports now write subnets in batches to speed up large exports. Index values retain their full precision, and cancelling an export leaves the original file intact.
- Lists with duplicate subnets are faster to check. Each entry keeps its original line number, and duplicate counts are unchanged. Batch exports of candidate subnets reuse status labels in the language selected when saving.
- When there are more than 100,000 subnets, the export dialog selects the first 1,000 by default. Size estimates update as you edit the range. Very large exports require extra confirmation. The app blocks exports when free space falls below the estimated minimum.

## V1.47 Localization and plan import fixes

- Fixed untranslated hints and accessible names in the subnet results table, batch candidate selector, navigation tree and site prefix assignment table. Corrected offline help, menu labels and IPv6 terminology.
- Drag-and-drop checks the path type before opening a calculation plan. It accepts local JSON plans and shows a message when a network path is dropped.
- Windows EXE builds and verification run with read-only access. A separate publishing job checks the EXE SHA-256 before attaching it to a Release.

## V1.46 Traditional Chinese and multicast guidance

- Added Traditional Chinese to the interface, offline help, dialogs and export headers. The selected language takes effect immediately and is restored at the next launch.
- Recognize the solicited-node multicast prefix defined by RFC 4291. The help explains dynamic multicast group IDs as specified in RFC 10028 and reflects the status of the NAT64 and end-site prefix assignment drafts.

## V1.45 Site assignment Excel export and reverse project review

- Export site prefix assignments to Excel (.xlsx) with filterable columns and a frozen header. Site IDs retain leading zeros and CIDRs remain text.
- Swap the baseline and comparison projects to run the review again with their roles reversed. The refreshed report can be copied or saved.

## V1.44 Site prefix assignment and project review · 2026-12-10

- Added Project change review to the Subnet List lookup window. Compare two planning project JSON files to see changes to the parent network, target prefix and requested count, along with added or removed CIDR entries and changes in address coverage. Copy the report or save it as TXT.
- After comparing site prefixes under Address Tools → Planning and ULA, select a prefix length and enter site names or IDs. The table assigns aligned free prefixes in input order, using occupied ranges copied from Subnet List.
- See the remaining capacity or the exact shortfall. Copy the table or save a TXT report. Plain CIDRs can also be copied or saved separately for reimport.
- Corrected the V1.42 date to 2026-12-07 in the English and Chinese update histories, including the copies bundled with the app. The sidebar defaults to expanded, remembers manual choices and can still collapse automatically in narrow windows.

## V1.43 Multi-size subnet allocation · 2026-12-07

- Request several prefix lengths in one parent network from Subnet List → Allocation. Larger blocks are placed first, and the preview groups results by request line and shows remaining capacity.
- Identify the request line and cause when capacity is insufficient. Complete previews support CIDR copying, TXT reports and confirmed appends.
- Show the three latest versions in About with specific changes for each. The summaries are readable offline.
- Select View full update history to open the project's English history in the default browser.
- Complete the bilingual About documentation and correct tool paths, screenshot links and third-party runtime versions.

## V1.42 NAT64 prefix validation · 2026-12-07

- Fix single-address and batch NAT64 conversion in both directions to reject /96 prefixes with a nonzero reserved octet at bits 64–71 and show a prefix error.
- Exclude /96 candidates with a nonzero reserved octet during offline Pref64 identification. Valid samples in mixed input retain their original line numbers.

## V1.41 Address selection guidance · 2026-12-03

- Explain the RFC 10076 host address selection policy for ULA, known-local prefixes, IPv4-mapped addresses and 6to4 in deployment guidance and copied calculation summaries.
- Document previous and updated policy precedence in bilingual offline Help, including the host information needed to identify known-local prefixes, dual-stack address selection scenarios and the fact that ULAs are not globally reachable.

## V1.40 Sidebar navigation and tool workspaces · 2026-12-01

- Reorganize the main window into a collapsible left navigation sidebar and a right content area. Group tools into conversion, NAT64, DNS, planning and ULA, with Chinese/English name search. Show one tool at a time, preserve inputs and results when switching, and collapse navigation at narrow widths. Use a directional panel toggle and recognizable calculator, results table, bidirectional conversion and checklist icons, plus clearer Save As and random ULA icons. Use a continuous, contrasting full-row selection, fixing the separate block in nested items.
- Add independent tool workspaces: name and save inputs, conversion directions and the current tool for all 12 tools. Open, save or save as JSON. Restoring clears derived results while preserving a generated ULA prefix, with unsaved-change reminders, overwrite confirmation and save conflict protection.
- Ctrl+S, Ctrl+O and Ctrl+Shift+S operate tool workspaces on Address Tools and calculation plans elsewhere. Existing calculation plans and planning projects remain compatible. Refresh bilingual help and matching interface screenshots.
- Refine the About legal notice so its body and reference labels follow the interface language, removing the duplicate English section from the Chinese document.
- Fix missed save conflicts after equal-length external edits to tool workspaces and other JSON plans on Windows, preventing unintended overwrites and preserving a complete recovery copy when the final commit conflicts.

## V1.39 Batch NAT64 conversion and ULA subnet lookup · 2026-11-28

- Convert batches in either NAT64 direction using all six RFC 6052 prefix lengths. Preserve input order, duplicates and original line numbers; any invalid address cancels the entire output. Copy address-only lists or save full TXT reports.
- Generate a ULA /48 within fd00::/8 using the system random source, or enter an existing prefix. Locate an exact /64 subnet and its address range using a hexadecimal Subnet ID from 0000 to ffff.
- Correct multicast IPv4 destination guidance in NAT64 reports. Add bilingual help, actual interface screenshots and protection against exporting results after inputs change.

## V1.38 Site prefix comparison and offline Pref64 identification · 2026-11-27

- Compare site prefix options from a parent network and site count. See capacity, /64 subnets per site and the first/last prefix in the requested contiguous range for /48, /52, /56, /60 and /64; distinguish insufficient capacity from an unsplittable parent.
- Identify Pref64 candidates offline from pasted ipv4only.arpa AAAA addresses using the six RFC 6052 layouts and RFC 7050 markers. Preserve multiple candidates, original line numbers and single/two-address evidence; exclude unresolved ambiguity.
- Copy or save both reports as TXT; input edits immediately disable stale output. Refresh bilingual help and actual interface screenshots, keeping current specifications distinct from revision drafts.

## V1.37 Prefix demand planning and reverse DNS zones · 2026-11-22

- Find the smallest parent block that can hold the requested subnets and reserve. Compare it with a nibble-aligned alternative, then copy the result or save the planning report.
- Generate subnet reverse DNS zones. Non-nibble-aligned networks split into at most eight exact zones; copy the plain list or save TXT without querying DNS or creating records.
- Cite RFC 6052 explicitly in NAT64 deployment guidance and distinguish the current specification from its revision draft in Help. Extend equivalent-address and small-window checks.

## V1.36 NAT64 address conversion and display fix · 2026-11-20

- Fixed horizontal overflow in Address Tools in small windows on Windows with the English interface. NAT64 labels and the direction selector adapt to the available width.
- Embed IPv4 addresses into a specified NAT64 prefix or extract them from IPv6 addresses using RFC 6052. Copy the converted address directly.
- Distinguish address conversion from deployment restrictions. Check prefix alignment, address membership and the reserved octet, and report a nonzero reserved suffix during extraction.
- Fix clipped text in the calculation page's prefix menu. First launch defaults to Simplified Chinese; a saved language choice is retained.

## V1.35 Special-purpose address classification and IANA registry details · 2026-11-16

- Recognize eight additional IANA prefixes, including DNS-SD, PCP, TURN, AMT and AS112. Use the most specific entry for a single use and flag mixed ranges such as `2001::/23` that contain more-specific entries.
- The calculation page and copied summary show the matching IANA prefix, registry date, and the source, destination, forwarding, global reachability and protocol reservation attributes. These attributes do not indicate actual network connectivity.

## V1.34 Filter two-network CIDRs by address range and copy matches · 2026-11-15

- Filter two-network CIDR details by an inclusive IPv6 address range such as `::3 - ::8`. The match count and exact TXT export include only addresses in the overlap.
- Copy the exact matching CIDRs directly into Subnet List. This works with single-address, CIDR, and address-range filters.

## V1.33 Two-network CIDR filter counts and export · 2026-11-15

- Two-network CIDR details show full coverage and the exact address count within the filter separately. For example, filtering for `::3` matches `::2/127`: the block covers 2 addresses, and 1 address matches the filter.
- Two-network CIDR details can save only the addresses shared by the filter and the current category as TXT. For example, filtering for `::3` in `::2/127` saves only `::3/128`. The existing save action still writes full visible CIDRs.

## V1.32 Save filtered CIDR lists · 2026-11-11

- Save the current two-network CIDR results as UTF-8 TXT, one CIDR per line, ready to import into Subnet List.
- The filter status shows how many addresses the visible CIDR blocks cover. It counts the whole blocks and preserves the exact total.
- Saving is disabled for invalid filters or empty results. Changing the filter while choosing a file or confirming an overwrite cancels the save.
- Fix target prefix truncation: four-digit prefixes entered or pasted into the field are rejected instead of calculating 1280 as 128.

## V1.31.1 Plan saving and CIDR filter fixes

- If another application changes or removes a calculation plan, saving prompts you to reopen it or save to a different file, preserving both the on-disk contents and your edits.
- CIDR details reject oversized filter input instead of using truncated text to show and copy results.

## V1.31 Filter and copy two-network CIDRs

- In Two-network CIDR details, enter an IPv6 address to find the entry that contains it, or enter a CIDR to find every overlapping entry.
- See the match count as you type. Copy all matches in one click, one CIDR per line, or select and copy individual rows.
- Clear the filter to restore the full list. Copying matches is disabled when the input is invalid or nothing matches.

## V1.30 Browse two-network CIDR details

- Open the complete CIDR table for the selected category to check each block's first address, last address and exact address count.
- Select multiple rows and copy only the chosen CIDRs, one per line, ready to paste into Subnet List.
- Details are unavailable for empty categories. Editing a network, rerunning the analysis or changing the category closes outdated details.

## V1.29 Save two-network results

- Save the complete CIDR list for the selected category or the full relationship report as TXT.
- The CIDR list has one entry per line. The full report includes all six categories in the interface language used at save time.
- Pending saves stop if the inputs or analysis change. Changing the category also stops a pending save of the selected list.

## V1.28 Union and symmetric difference for two networks

- Union covers all addresses in either network and counts overlaps only once.
- Symmetric difference keeps addresses that belong to exactly one network and excludes the intersection.
- Both results use the fewest CIDRs in ascending address order, leaving gaps uncovered. Copy them, send them to Subnet List or include them in the full relation report.

## V1.27 Send relation CIDRs to Subnet List

- Swap A and B with one click and rerun the analysis. The original input spelling is preserved, making it easy to check containment and CIDR differences in the reverse direction.
- Send the full intersection, A-only, B-only or gap CIDR list directly to Subnet List and start checking.
- Replacing different existing input requires confirmation. Canceling, editing either network or changing the category during confirmation preserves the existing list.
- Long address totals in the address-range tool adapt to the window width without widening the tools page.

## V1.26 Exact CIDRs for Two Networks

- Two-network analysis now outputs CIDRs for the intersection, A only, B only and the gap.
- Each category shows exact address and CIDR counts and up to three preview entries. Copy returns the complete list; empty categories disable copying.
- The full relation report includes all four lists. Input edits clear old results and language switching preserves the analysis.

## V1.25 Candidate Address Queries and CIDR Output

- Candidate details add search modes: Text contains, Contains address and Network overlap. Address/CIDR modes use IPv6 relationships independent of compressed or expanded spelling; CIDR host bits are normalized.
- Queries intersect with baseline availability and candidate-overlap filters, retaining original indices and duplicates. Navigation and TXT/CSV/Excel output use the same matching records.
- The Report menu adds copy/save of filtered CIDRs: complete normalized candidate networks, deduplicated in first-input order, without merging contained or adjacent networks.
- Invalid addresses/CIDRs mark the query input and disable old output. Editing the query, mode or filters, including away and back, stops pending old saves. Reset restores Text contains mode.
- Retains readable minimum report height and font-adaptive Windows layout; updates both languages, actual screenshots and current-version documentation.
- Preserves the Issue template configuration; source packaging verifies `.github/ISSUE_TEMPLATE/config.yml` is included.

## V1.24 Combined Candidate Filters and Keyword Search

- Fixes the candidate report being squeezed by filters at the minimum Windows window size. Reserves readable report height and lets the minimum window adapt to native fonts and layout.
- Candidate details add overlap filters: any, has candidate overlap or no candidate overlap. Combine them with baseline availability to find candidates that are free against the baseline but overlap each other.
- Adds case-insensitive literal substring search over original input and normalized CIDRs, intersected with availability and overlap filters while retaining original indices, physical lines and duplicates.
- Search updates after typing stops; Enter applies immediately. Bottom navigation, original-index jumps and TXT/CSV/Excel range output follow the same matching records.
- Edits immediately clear old details and disable old output. Changing search or overlap conditions cancels pending old saves even if the original value is restored.
- One-click reset restores all statuses, any overlap and an empty search. Empty results recover when conditions change or reset.
- Updates both languages, actual interface screenshots and offline help. Current pages show V1.24 only; earlier releases are accessible through the Update History link.

## V1.23 Address Utilities and Candidate Range Export

- Adds bidirectional conversion between IPv6 addresses and complete ip6.arpa names, accepting uppercase and a trailing root dot, with context-menu copying of names, addresses and reports. No DNS queries are made.
- Adds signed decimal IPv6 address offsets with carry/borrow across groups and an optional CIDR restriction. Results outside IPv6 space or the restricted network are rejected without wrapping.
- Adds Excel (XLSX) export using the same filtered records as CSV. Address counts are explicit text cells for exact large integers on direct opening, with frozen headers, column filters and readable widths.
- The candidate detail Report menu adds “Save current range as CSV” for every record matching the browsing filter.
- CSV retains original candidate numbers, physical lines, duplicates, input, normalized networks, availability, exact occupied/free counts, overlap counts across all candidates and host-bit normalization flags.
- Uses UTF-8 with BOM, standard CSV quoting and line endings. Headers and statuses follow the interface language at actual save time. Counts use full decimal digits; import count columns as Text in Excel.
- Empty ranges disable CSV output. Filter changes, candidate edits or closing the window cancel pending old output, with overwrite confirmation and save conflict protection.
- Both home pages keep top sections text-only and place screenshots in the middle software gallery. Document checks reject top images; earlier notes use the Update History text link.

## V1.22 Range Reports and Candidate Overlap Details

- Candidate details add a Report menu to copy or save a TXT report of every candidate matching the current browsing filter.
- Adds candidate overlap sources: other original candidate numbers and source lines, equality/containment relationships, intersection CIDRs and exact address counts.
- Overlap sources are computed on demand against all original candidates, including entries outside the browsing filter. Complete detail reports include them in copy/TXT output; free/occupied CIDRs still use the baseline list.
- Reports retain original candidate numbers, physical line numbers, duplicates, input and normalized networks, availability and exact address counts. Candidate overlap counts retain the statistics for all original candidates.
- Empty ranges disable report output. Filter changes, candidate edits or closing the window cancel pending old-report saves, including changing away and back to the same filter.
- Navigating within the same range keeps the complete range report valid. Reports use the interface language at actual save time, with overwrite confirmation and save conflict protection.
- Updates both languages, user instructions and actual interface screenshots. Home pages and About show only current notes; earlier releases use the Update History text link.

## V1.21 Browse Candidate Details by Status

- Candidate details add a Browse filter: all candidates, entirely free, partly occupied, fully occupied or any occupied overlap, with navigation between matching candidates.
- Retains original candidate numbers, physical source lines and duplicates. Bottom navigation and index jumps follow the filter; matched and total counts are shown.
- Empty filters clear old details and disable output. Changing the filter restores browsing and rejects pending saves of old details.
- The jump button adds a visible “Go” label; both languages, themes and the minimum window size are supported.
- Home pages and About show V1.21 only, with previous releases under the Update History text link; user instructions and actual interface screenshots are updated.

## V1.20 Continuous Candidate Details and Documentation Cleanup

- Batch candidate details use a fixed bottom navigation bar matching Subnet Results: first, previous, next, last, index jump and total count, synchronized with the batch-page candidate number.
- Retains duplicate candidates, physical line numbers, the baseline snapshot and the selected internal CIDR category; boundary buttons are disabled.
- Switching details clears old results and rejects pending saves of the previous candidate, without changing the baseline list or batch results.
- Home pages and About show only the current release. Earlier releases move to Update History, with offline history/return links in About.
- User instructions remain separate from release notes; both languages and matching actual interface screenshots are updated.

## V1.19 Batch Candidate Import and Runtime Update

- Revision: fixes unchanged Windows files being reported as modified during reading, restoring calculation-plan, planning-project and candidate imports.

- Batch Availability imports TXT/CIDR and planning-project JSON; JSON uses list text only, retaining comments, blank lines and duplicate candidates.
- Replacing candidates requires confirmation. Cancellation, file errors or dialog-time content changes preserve existing input/results; imported content is checked explicitly afterward.
- Improves ordinary-file reading and change messages; list tooltips display special characters literally.
- Updates PyQt6 and Qt runtime components to 6.12.0 from Riverbank's official pre-release index, retaining the existing PyQt interface and one-file build.
- Retains candidate details, internal CIDR output, address-tool context menus and About formatting; updates both languages and matching screenshots.

## V1.18 Batch Candidate Details and Interface Cleanup

- Batch Availability adds candidate details: select a number in input order to inspect baseline conflict source lines, exact free/occupied ranges, and copy or save CIDRs inside that candidate.
- Duplicate candidates and physical source line numbers are retained. Read-only details are computed on demand against the same baseline snapshot; they neither change the occupied list nor reserve space between candidates.
- Changing the selected candidate, editing batch input or closing inspection invalidates old details and rejects pending stale saves.
- Includes presentation revisions: explicit input/containing-network labels; separate user help and release notes, with only current V1.18 notes in About; centered main document titles with spacing before subheadings.
- Address-format and two-network results use context-menu copying instead of right-side copy icons, retaining continuous 128-bit binary and complete reports. Both languages, matching screenshots, i18n and security checks are updated.
- Retains attachment-aware EXE Release builds and main ancestry validation without fetching historical tags. This release does not change historical tags or repository settings.

See [Batch Candidate Details](BATCH_DETAILS_EN.md).

## ✨ V1.17 Candidate Output by Status

- Batch Availability adds partially occupied, fully occupied, conflicting and all-candidate CIDR categories alongside entirely free candidates.
- Output contains whole normalized candidate networks, deduplicated in first-input order with containment retained. These are not free/occupied fragments. The complete report retains every record; candidates reserve no space for each other.
- Switching categories updates counts and availability immediately. Switching during a save cancels stale output; empty categories cannot produce empty lists.
- Windows builds check out the target commit without fetching all tags. Release validation fetches main history on demand, avoiding historical case-variant tag conflicts while retaining version/ancestry checks and all existing tags.

![Candidate categories in English](screenshots/batch_categories_en_US_light.png)

See [Batch Availability](BATCH_AVAILABILITY_EN.md) and [Release builds](RELEASE_BUILD_EN.md).

### V1.16 Release build policy

Published Releases with an existing complete EXE skip compilation. Releases without one build, verify and attach the Windows x64 single-file EXE. Manual runs retain output in Actions only. Attachments are checked again before upload to preserve manual files. See [Release build guide](RELEASE_BUILD_EN.md).

## ✨ V1.16 Batch Availability and About

- Added Batch Availability: one candidate IPv6 CIDR per line, up to 5,000. Check each against the occupied list as entirely free, partially occupied or fully occupied, retaining original line numbers and duplicate candidates.
- Reports show exact occupied/free address counts and the number of other overlapping candidate records. Checks are independent and reserve no space; candidates are not necessarily allocatable together.
- Copy or save complete reports and entirely free candidate CIDRs. CIDR output removes duplicates while preserving candidate boundaries and containment; empty output is disabled. Edits clear stale results and saves retain conflict protection.
- Updated About with the application icon, actual version, offline help, component licenses and legal information. Project home and release downloads are clickable links that open the default browser only on click. Use the title-bar close button or Esc; the duplicate footer close button was removed.
- Updated both languages, documentation and matching-language screenshots; retained V1.15 i18n and security checks.

See [Batch Availability](BATCH_AVAILABILITY_EN.md) and [About and Website Links](ABOUT_EN.md).

![English batch availability](screenshots/batch_availability_en_US_light.png)

![English About page](screenshots/about_en_US_light.png)

## ✨ V1.15 Candidate Network Availability

- Added Network Availability in the list tools window opened from the third, target-shaped icon at the top of Subnet List. Enter a candidate IPv6 CIDR to determine whether it is entirely free, partially occupied or fully occupied relative to the occupied list.
- Reports preserve all original conflicting line numbers, including duplicates and containing entries. Occupancy counts the union within the candidate only; disjoint entries do not affect the result. Host bits are normalized.
- Copy or save minimal CIDRs for free or occupied coverage within the candidate. Empty results and outputs exceeding 5,000 CIDRs cannot produce empty or partial lists; complete range reports remain available. Nothing is appended or allocated automatically.
- Editing the candidate clears stale results. Saves retain overwrite confirmation and conflict protection. The window uses the list snapshot taken when opened; reopen to refresh it. Query parameters and results are not stored in planning project JSON.
- Expanded the list tools tooltip. Chinese documents reference Chinese screenshots only, and English documents reference English screenshots only. Checks run before local builds and in GitHub quality checks.

![Candidate network availability in English](screenshots/availability_en_US_light.png)

## ✨ V1.14 Free Capacity Overview

- Added a Free Capacity Overview tab in the Subnet List lookup window. Enter a parent network to count complete, aligned available subnets at every prefix from the parent prefix through /128.
- Shows free addresses, occupied union size, the largest available subnet and fragmented addresses that cannot form a complete subnet at each prefix. Equal-sized largest subnets use the lowest address.
- Uses complete free ranges even when the 5,000-CIDR preview is truncated. Counts are exact integers without enumerating IPv6 addresses. Rows partition the same free space differently and must not be added together.
- Copy or save reports as TXT in the selected interface language, with overwrite confirmation and conflict protection. Editing the parent clears results. The list snapshot is taken when the window opens; original projects are unchanged. Reopen to use an updated list.
- All occupied records must be valid and contained within the parent; an empty list leaves the entire parent free. Overview inputs and results are not stored in planning project JSON; save the report to retain them.

## ✨ V1.13 CIDR Output for Lookup and Coverage Results

- Copy or save matching CIDRs from address lookup: normalized, deduplicated and ordered by longest prefix, retaining containing networks. Reports still preserve original line numbers and duplicate records.
- Select added, removed or common coverage and produce its exact minimal CIDR list. Copy or save TXT for reimport into Subnet List.
- Show the selected CIDR count. Empty categories cannot produce empty files; results exceeding 5,000 CIDRs disable list output while complete range reports remain available.
- Editing inputs invalidates output. Changing category or recalculating during a save dialog aborts stale output; overwrite confirmation and save conflict protection still apply.


### 🌐 Translation Maintenance and Error Display

- Added TS/QM consistency checks for messages, contexts, completion state, duplicates and format fields. Generation records detect missing recompilation and mismatched resources.
- Added source coverage checks for `text()` aliases, explicit translation calls and common UI text setters. Checks run before building; regression tests and application self-checks also validate catalog resources.
- Added a translation maintenance script that compiles and validates in a temporary directory before updating QM and its generation record. Failed compilation or validation preserves the existing QM.
- Malformed translation formats and missing translated lines fall back to the original message. Nested exceptions and background list errors retain localized structure; filenames and user content remain unchanged.
- Removed the range-separator regular expression from the catalog so parsing syntax is not translated. Added maintenance documentation and regression checks for damaged resources, missing translations and error display.

## ✨ V1.12 List Lookup, Coverage Comparison and Draft Protection

- Added address membership lookup: list all containing networks and original line numbers, longest prefix first, including duplicates and containing entries.
- Added coverage comparison: compare the current list with pasted or imported TXT / planning project lists, with exact added, removed and common address counts and complete ranges. Equivalent CIDR splits do not create false changes.
- Open both tools from the lookup icon at the top of Subnet List. They use a snapshot from when the window opened and support copying and conflict-safe TXT report saving. Editing inputs clears old results.
- Each list retains the 5,000-record, 1 MiB and 20,000-line limits. Empty lists support all-added or all-removed comparisons. Correct invalid records before querying or comparing.


- Save, discard or cancel unsaved planning changes before closing or opening another project.
- New drafts and saved projects display their modified state. Switching result tabs alone does not trigger a reminder.
- Cancelled, conflicting or failed saves preserve current work. Changes during confirmation abort the action.


## ✨ V1.11 Planning Project Save and Restore

- New open/save-as icons at the top of Subnet List remain accessible on the Allocation Suggestions tab.
- Separate JSON preserves the original list (comments and blank lines included), parent network, allocation prefix, requested count and result tab. Unfinished drafts are supported.
- Files are validated before replacement confirmation. Restoring clears derived results; run checks or planning again. This format is separate from calculation plans; Ctrl+S/Ctrl+O still operate calculation plans.
- Reuses save conflict protection and rejects stale actions when inputs or tasks change during dialogs. Changes to saved projects are marked as unsaved.
- Projects require manual saving; closing or replacing a project prompts for unsaved work.
- Qt pins retain the verified baseline. The pending security upgrade is not resolved by this feature release.

## V1.10 Allocation Suggestions and Save Protection

- 🐛 Plan saves, TXT saves and bulk TXT/XLSX exports retain the approval-time destination revision and check for conflicts at commit. Initially absent targets use atomic no-overwrite publication; cooperating application processes coordinate existing-file commits.
- 🐛 Conflicts preserve the destination and complete recovery output, with a reported recovery path. Cancellation still removes incomplete files. Directories, symbolic links and other nonregular targets cannot be overwritten.
- 🐛 Fixed saved-plan snapshot tracking. Changes during dialogs invalidate the save; later changes remain dirty.
- 🌐 Conflict and recovery messages support both interface languages.
- 📸 Removed standalone save-menu screenshots and their Chinese/English README references, retaining full application-window screenshots.

See [save conflict protection](SAVE_CONFLICTS.md) for recovery steps and concurrency limits.

✨ Count available subnets for a target prefix using all free intervals, including alignment and fragmentation, independently of truncated free CIDR details.
✨ Generate up to 5,000 candidates on request. Copy or save CIDRs and capacity reports as TXT. Insufficient capacity produces no partial suggestions.
✨ Confirm to append candidates to the occupied list, retain existing content and comments, and recalculate remaining free space.
🛡️ Recheck snapshots around confirmation and enforce existing record, byte and physical-line limits. Input changes invalidate old suggestions.
🌐 New controls, tooltips, reports, help and screenshots support Simplified Chinese and English. V1.9 bilingual fixes are retained.

## V1.9 List Output and Bilingual Revision

### 🐛 Bilingual Consistency Revision

- Fixed the English label “File Folder” appearing in Chinese file dialogs. Folder/type labels, sizes, dates and headers now follow the application language.
- Localized the component overview while preserving original license texts.
- Fixed Chinese punctuation remaining in assembled labels and messages.
- Added coverage for pages, menus, dialogs, errors, progress, help, file lists and live language switching.

### ✨ Save List and Planning Text

- Subnet List adds a save menu for original input, valid deduplicated CIDRs and check reports.
- Free Space and Aggregation save complete CIDR lists or planning reports. Reports use the interface language at save time.
- Original input retains editor comments, blank lines and user text; CIDR TXT can be reimported.
- Overwriting requires confirmation. Temporary-file writes replace the destination only on success, preserving existing files after failure.

### ✨ Continue Checking Planning Results

- Send complete free/aggregated CIDRs back to Subnet List for automatic validation and relationship checks.
- Replacing existing input defaults to No. Busy tasks and changed source results preserve current work.
- Truncated free-space details disable complete CIDR saving and transfer; reports retain all free address intervals and exact counts.

### 🐛 State and Documentation

- Revalidates input and result snapshots after save dialogs to reject stale output.
- New actions support both languages, themes and minimum window size with tooltips.
- Updated bilingual READMEs, offline help and actual application screenshots.
