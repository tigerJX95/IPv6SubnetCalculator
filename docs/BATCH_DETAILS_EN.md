[简体中文](BATCH_DETAILS.md) | [Home](../README_EN.md)

# Batch Candidate Details


## Batch candidate details

After a successful batch check, select a candidate number above the report and click the adjacent locate icon. Candidate numbers are one-based and count only candidate records. Source line numbers also count blank lines and comments. Duplicates keep separate candidate and source line numbers. Details display the normalized candidate network and preserve the original input as read-only text.

Details use the same baseline snapshot. The report lists every baseline record that intersects the candidate, including duplicate and contained records, together with its original line number. The candidate's occupied addresses are the union of those intersections, and its remaining addresses are free. Use the CIDR category controls to copy or save either exact set. The controls are disabled for empty lists or lists longer than 5,000 CIDRs. The full report remains available.

For example, enter `::3/126` with baseline records `::/127` and `::3/128`. The candidate normalizes to `::/126`. The occupied CIDRs are `::/127` and `::3/128`, covering three addresses. The only free address is `::2/128`.

Changing candidate number, editing batch input or closing inspection clears old details and rejects pending stale saves. Closing details or pressing Esc preserves batch results; reopen with the icon. Close and reopen inspection to refresh its baseline snapshot.

## Settings and actions

| Item | Purpose and limits | Example |
|---|---|---|
| Candidate number | 1 through the checked candidate count, up to 5,000; input order and duplicates retained | Item 3 may equal item 1 |
| Locate icon | Opens details on demand; disabled before a successful batch check | Choose 1, then click |
| Original line | Physical line in candidate input, counting comments and blanks | First candidate after two comment lines is line 3 |
| Read-only input | Retains original text and host bits; normalized network is shown separately | `::3/126` belongs to `::/126` |
| Report copy/save | Report for the current candidate, including overlapping baseline records, their source line numbers and all free and occupied ranges | Save `IPv6_NetworkAvailability.txt` |
| CIDR category | Free or occupied fragments inside the candidate | Free: `::2/128` |
| CIDR copy/save | Smallest exact CIDR list for the selected category. Disabled for an empty list or more than 5,000 CIDRs | Save `IPv6_available_CIDRs.txt` |
| Previous / Next | Move between matching candidates in the same window. The CIDR category stays selected and the batch view's candidate number follows the current item | Next moves from item 1 to item 2 |
| First / Last | Bottom buttons go directly to either filtered boundary, disabled at that boundary | Last goes to item 5,000 |
| Index and Go | Enter 1 through the total and press Enter or click Go; invalid input preserves the report | Enter 3 for item 3 |
| Total count | Counts all checked candidates, including duplicates | of 3 |
| Browse filter | Filters details by status, retaining original indices and invalidating pending saves | Partial matches original items 1 and 3 |
| Matched / Total | Counts original records, including duplicate candidates | Matched 2 / Total 4 |
| Report menu | Copy/save every match in the current range; disabled when empty | Partial filter reports original items 1 and 3 |
| Candidate overlap details | Report section lists overlap sources and exact intersections across all candidates, including outside the filter | Item 1 overlaps items 2 and 3 |
| Close/Esc | Return without changing input or the baseline | Reopen with the locate icon |

![English batch candidate entry](screenshots/batch_categories_en_US_light.png)

![English candidate details](screenshots/batch_detail_en_US_light.png)

Details separate overlap with occupied baseline records from overlap with other candidate records. The batch report also shows candidate overlap counts. Detailed intersections are calculated on demand for the current candidate.

The batch CIDR output category does not filter candidate numbers in the detail selector; the detail browsing filter is independent. Choose All candidates to browse every checked entry in input order.

Use the Previous candidate details / Next candidate details icons in the fixed bottom navigation bar to browse in the same window and synchronize the batch-page index. The corresponding button is disabled at either boundary. Switching retains the free/occupied CIDR category, clears the old report and computes details for the current candidate. Duplicate candidates remain separate items, and switching during a save rejects the old output. For example, with `::3/126`, `::4/126`, `::3/126`, Next moves from item 1 to item 2 and then item 3, preserving the distinct physical lines of the duplicate entries.

The bottom bar uses the same icon style as Subnet Results. First/Last moves to either boundary. Enter an index from 1 through the candidate count, then press Enter or click Go. For example, `3` opens item 3; the total count appears on the right. Invalid or out-of-range input is marked without changing the report. The bar stays below the report and does not scroll with it.

## Browse candidate details by status

The **Browse** selector controls which candidate records appear in navigation and range reports. It filters by availability against the occupied baseline. **Overlaps occupied space** includes both partially and fully occupied candidates. Use the first, previous, next and last buttons to move among matches by original candidate number. If the current item stops matching after a filter change, the first match is shown. The matched and total counts both count candidate records, including duplicates.

For example, use baseline records `::/127` and `::3/128`, and candidates `::3/126`, `::4/126`, `::3/126` and `::/127` in that order. The partially occupied filter matches items 1 and 3, so Next moves from 1 to 3. Filtering for overlap with the occupied baseline matches items 1, 3 and 4.

The index field takes the original candidate number. Click Go or press Enter. In the partial filter, `3` opens item 3; `2` is rejected without changing the report. Select All candidates to reach a nonmatching entry. An empty filter clears old input/reports and disables navigation, jumps and report/CIDR output; another filter restores browsing. A filter change rejects pending saves of old details, even when the current candidate still matches.

Browsing filters do not alter the baseline, candidate input, full batch report, batch CIDR output category or internal free/occupied CIDR category. Inspection still uses the baseline snapshot from when the window opened. Reopening details defaults to All candidates.

![English candidate detail status filter](screenshots/batch_filter_en_US_light.png)

## Copy and save the current range report

Choose Browse at the bottom of candidate details, then use Report → Copy current range report or Save current range report as TXT. The report contains all matching candidates, with original indices, physical source lines, duplicates, input, normalized networks, status, exact occupied/free address counts and overlap counts from all original candidates.

Example: baseline `::/127` and `::3/128`; candidates `::3/126`, `::4/126`, `::3/126`, `::/127`. Select Partially occupied and copy the range report. It contains original items 1 and 3, keeping both duplicate records, and shows two matches out of four original candidates. All candidates outputs all four. Comments and blank lines still count toward physical source line numbers.

The range report includes every match. The existing report copy/save controls above it still operate on the current single candidate. The full batch report and batch CIDR output category remain independent. Reports use the language at copy time or actual save time; original user input is preserved. Empty filters disable the menu and never create empty files.

Navigation within the same range does not invalidate saving the complete range report. Changing the filter, editing candidate input or closing details during file selection or overwrite confirmation cancels the old save. Changing away and back to the same filter also cancels it. Cancellation preserves current work; overwrite confirmation and save conflict protection apply.

![English range report menu](screenshots/batch_range_menu_en_US_light.png)

## Inspect candidate overlap sources

Open candidate details and scroll down to Candidate Overlap Details. It lists other overlapping candidates with their original numbers, physical source lines, original input, normalized networks, equality/containment relationships, intersection CIDRs and exact address counts. The current record is excluded; other duplicate records remain separate. Adjacent disjoint networks are excluded.

Example candidates: `::3/126`, `::/127`, `::3/126`, `::4/126`. Item 1 normalizes to `::/126`: it contains item 2, with intersection `::/127` and two addresses; item 3 is equal, with intersection `::/126` and four addresses. Item 4 is adjacent and is not listed. Intersections may cover the same addresses and their counts must not be added directly.

Sources use all candidates from the batch, including entries outside the browsing filter. Candidate overlaps and baseline occupancy are shown separately: a candidate entirely free against the baseline can still overlap another candidate. Only the current item is analyzed on demand; no all-pairs detail matrix or candidate reservations are created.

The existing detail report copy/save controls include both baseline availability and candidate overlaps. Internal free/occupied CIDR controls still output fragments relative to the baseline. The Report menu outputs the selected range’s record summaries and original overlap counts. Navigation, empty filters, candidate edits and closure clear old overlap evidence and reject stale complete-report saves.

![English candidate overlap sources](screenshots/batch_overlap_en_US_light.png)

## Export the Current Range as CSV

After checking candidates in **Subnet List → Batch Availability**, open candidate details, select a browsing filter and use **Report → Save current range as CSV**. The default filename is `IPv6_BatchRange_<category>.csv`. The program adds `.csv` if you omit the extension and rejects any other extension. Export is disabled when no candidates match.

Each candidate becomes one data record. Columns are: candidate index, original line, original input, normalized network, availability, occupied addresses, free addresses, overlapping candidate records (all candidates), and host bits normalized. Indices start at 1; physical lines include comments and blank lines. Input order and duplicates are retained. Overlap counts still refer to all candidates, including those outside the filter. No summary row is added.

For example, use baseline `::/127` and `::3/128`, with candidates `::3/126`, `::4/126`, `::3/126`, `::/127`. Exporting the partly occupied range produces original candidates 1 and 3. Both have normalized network `::/126`, occupied count 3, free count 1, overlap-record count 2 and host normalization Yes. Comments or blank lines before them increase their original line numbers.

Files use UTF-8 with BOM, standard CSV quotes, comma separators and CRLF line endings. Headers, statuses and Yes/No use the language at actual save time; original input stays unchanged. Counts are full decimal digits. **CSV quoting does not force Excel to treat cells as text**: use Data → From Text/CSV and set occupied/free address-count columns to Text before loading. For example, `::/0` against an empty baseline has `340282366920938463463374607431768211456` free addresses. Double-clicking the CSV can let Excel round large numbers automatically. Candidate address counts may overlap and cannot be added as an allocatable total.

Overwrite confirmation and save conflict protection apply. Changing the filter, including away and back, editing candidates or closing details during file selection or confirmation stops pending output. Navigation inside the same range remains valid. TXT reports, CIDR output and list content remain separate.

[CSV example](../examples/batch_range_en_US.csv)

## Export the Current Range as Excel (XLSX)

In candidate details, choose Browse, then Report → Save current range as Excel (XLSX). The default filename is `IPv6_BatchRange_<category>.xlsx`; a missing extension is completed with `.xlsx`, and other extensions are rejected. Empty ranges disable output.

Excel contains the same nine columns and all matching records as CSV, retaining input order, original candidate numbers, physical lines and duplicates. The worksheet name, headers, statuses and Yes/No follow the language at actual save time. The first row is frozen; headers have filters, with readable widths and wrapped text.

Occupied/free address-count columns are explicitly text cells. **Opening XLSX directly preserves complete integers without the text-import setup required for CSV.** Original indices, source lines and overlap-record counts are sortable numeric cells; IPv6 and original input are text. There are no address-count sum formulas: overlapping candidate counts cannot be added as an allocatable total.

For example, check `::/0` against an empty baseline and export All candidates. The free-count cell retains `340282366920938463463374607431768211456`. The earlier partly occupied example exports only original candidates 1 and 3, including both duplicates. As with CSV/TXT, cancellation, filter changes (including away and back), candidate edits or closing stop pending old output. Overwrite confirmation applies, and changes by another program preserve that program's content.

## Combined Filters, Keyword Search and Reset

The bottom of candidate details adds a Candidate overlap selector, keyword input and reset icon. Reports scroll above these controls; navigation stays at the bottom. The three conditions intersect without changing candidate input, the baseline list or the complete batch report.

| Setting / action | Meaning | Example |
|---|---|---|
| Browse | Filter availability against the baseline | Entirely free |
| Candidate overlap | Include both overlapping and non-overlapping candidates, or restrict results to either group. Overlaps are calculated against all original candidates | Entirely free + overlaps another candidate |
| Keyword | Case-insensitive literal substring match against original input or normalized CIDR; trims outer whitespace, at most 200 characters | `2001:DB8::1`, `/128` |
| Enter | Apply immediately; search also updates about 250 ms after typing stops | Edit then press Enter |
| Reset icon | Clear both filters and the query, and restore text search mode | Recover from no matches |
| Navigation and index jump | Browse only the intersection, retaining original indices; unmatched indices show an error | Next moves from original 4 to 6 |
| Range output | TXT copy/save, CSV and Excel use the same matching records | Export only original 4 and 6 |

For example, use baseline `::/128` and candidates `::1/126`, `::4/126`, `::1/126`, `2001:DB8::1/128`, `2001:db8::2/128` and `2001:db8::1/128`. Select **Entirely free** and **Overlaps another candidate**, then search for `2001:db8::1`. Candidates 4 and 6 match. Both are free against the baseline and cover the same address. Clear the query and select **No overlap with other candidates** to find items 2 and 5. Duplicates keep their source line numbers and overlap counts still use all six candidates.

Text contains uses literal substrings; select Contains address or Network overlap for IPv6 relationship queries. For example, `::/126` matches a normalized `::/126` network, but expanded and compressed spellings do not necessarily produce the same text matches. The separate address-membership query searches the baseline; Contains address in details searches this batch. All candidates removes only the status restriction; use reset to clear every condition.

Every keyword edit immediately clears old details and temporarily disables navigation, single-candidate copying and range output until application completes. Empty results disable output. Search, overlap or status changes during file selection/overwrite confirmation stop pending saves even if the original value is restored. Closing stops pending search. Language changes preserve the keyword and filters. TXT reports include overlap/search conditions; CSV/Excel retain their nine columns and contain only matching records.

![Combined candidate filters](screenshots/batch_search_en_US_light.png)

## Find Candidates by Address Membership or CIDR Overlap

Choose a search mode in candidate details and enter the query beside it. Availability, candidate overlap and the query intersect. Results update after typing stops; Enter applies immediately.

| Mode / action | Meaning and limits | Example |
|---|---|---|
| Text contains (default) | Case-insensitive literal substring in original input or normalized CIDR; no regex | `/126` |
| Contains address | Enter one IPv6 address to find every candidate that includes it. Compressed, expanded and IPv4-mapped IPv6 addresses are supported | `::2` matches input `::1/126`, normalized to `::/126` |
| Network overlap | Enter one complete IPv6 CIDR. A candidate matches if it shares any address with that CIDR. Host bits are normalized | `::7/127` normalizes to `::6/127` and matches `::4/126` |
| Empty query | Adds no restriction; the other two filters still apply | Clear the query to browse the chosen status |
| Invalid query | Clears old details, marks the input and disables navigation/output; correct and apply to recover | Address mode rejects `::/64` |
| Reset | Clears both filters and the query, and restores **Text contains** | Click the reset icon |

For example, use baseline `::/128` with candidates `::1/126`, `::4/126`, `::1/126`. Contains address with `0:0:0:0:0:0:0:2` matches original candidates 1 and 3, even though that spelling is not a substring of their normalized networks. Network overlap with `::4/127` matches only 2. Original lines and duplicates remain. Queries search this batch's candidates; the separate address-membership query continues to search the baseline list.

Changing mode preserves the input and reports a type mismatch if needed. Changing mode/query cancels pending old output even if restored. Language changes preserve the mode/query. Each address/CIDR is parsed once and existing network relationships are reused, without network queries or address enumeration.

## Copy or Save Current Range CIDRs

Choose Report → Copy current range CIDRs or Save current range CIDRs as TXT. The default filename is `IPv6_BatchRange_<category>_CIDRs.txt`, with one normalized IPv6 CIDR per line for reimport into Subnet List.

The output contains **complete matching candidate networks**. A CIDR overlap query selects which records to include. Each selected candidate keeps its original network boundary, even if the query covers only part of it. Identical networks are included once in first-input order. Contained and adjacent networks remain separate. To keep source line numbers, original candidate numbers and duplicates, use the range report, CSV or XLSX.

In the preceding `::2` example, records 1 and 3 both normalize to `::/126`, so CIDR output contains only that line. If both `::/0` and `::/126` match, both remain; output does not collapse them to `::/0`. Availability/overlap filters do not reserve addresses, and copying does not edit the baseline.

Empty results, invalid queries, pending searches and closed windows disable output. TXT saving retains overwrite confirmation and conflict protection; query/mode changes cancel old saves.

![Address membership query](screenshots/batch_address_search_en_US_light.png)

![Network overlap query](screenshots/batch_network_search_en_US_light.png)
