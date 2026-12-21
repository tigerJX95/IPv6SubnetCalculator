[简体中文](BATCH_AVAILABILITY.md) | [Home](../README_EN.md) | [Download releases](https://github.com/tigerJX95/IPv6SubnetCalculator/releases)

# Batch Network Availability

In **Subnet List**, open the lookup window with the third, target-shaped icon in the top row and select **Batch Availability**. Scroll the tab bar if necessary. The window takes a snapshot of the occupied list when it opens. To refresh the baseline, close the window, edit the list and reopen it.

## Output categories

The output category determines which **complete candidate networks** the adjacent controls copy or save. Use the upper report controls for the full batch report.

| Category | Condition | Baseline `::/127`, candidates `::/126`, `::4/126`, `::/127` |
|---|---|---|
| Entirely free | Zero occupied addresses | `::4/126` |
| Partially occupied | Both occupied and free addresses | `::/126` |
| Fully occupied | Zero free addresses | `::/127` |
| Overlaps the occupied baseline | At least one address is occupied, including partially and fully occupied candidates | `::/126`, `::/127` |
| All candidates | No occupancy filter | `::/126`, `::4/126`, `::/127` |

The CIDR list uses normalized networks and retains only the first occurrence of each identical network. It keeps contained networks as separate entries and preserves candidate boundaries. Changing categories leaves the input and full report intact. Changing the selected category or replacing the calculation result while a save dialog is open cancels the pending CIDR export. When no candidates match, the CIDR controls are disabled and the complete report remains available.

![English category selection](screenshots/batch_categories_en_US_light.png)

## Inputs and controls

| Item | Behavior and rules | Example |
|---|---|---|
| Occupied baseline | Uses the main window list. Every record must be valid. An empty baseline is allowed | `2001:db8::/127` |
| Candidate input | Enter one complete IPv6 CIDR per line. Blank lines and `#` comments still count toward original line numbers. Host bits are normalized | `2001:db8::3/126` becomes `2001:db8::/126` |
| Check icon | Validates both lists before processing the whole batch; any invalid record rejects the batch | Click the check icon below the input |
| Upper copy/save icons | Output the complete report with each candidate's status, occupied and free address counts, overlap count and host-bit normalization flag | Save `IPv6_BatchAvailability.txt` |
| Output category | Select candidate occupancy status; normalize and deduplicate in first-input order; containment retained, no aggregation | Both `::/125` and `::/126` are retained |
| Category copy/save icons | Output pure CIDRs for reimport into Subnet List; disabled when the selected category is empty | Save `IPv6_free_candidates_CIDRs.txt` |

Each list has its own limit of 5,000 records, 1 MiB of UTF-8 text and 20,000 source lines. A CIDR may contain up to 200 characters. Enter at least one candidate. Each candidate must be an IPv6 network with a valid prefix length and no zone identifier.

## Example

Occupied baseline:

```text
2001:db8::/127
```

Candidate input:

```text
2001:db8::/126
2001:db8::4/126
2001:db8::/127
2001:db8::4/126
```

| Candidate line | State | Occupied/free addresses | Other overlapping candidate records |
|---|---|---|---|
| 1 | Partially occupied | 2/2 | 1 |
| 2 | Entirely free | 0/4 | 1 |
| 3 | Fully occupied | 2/0 | 1 |
| 4 | Entirely free | 0/4 | 1 |

The report retains duplicate lines 2 and 4. Entirely free candidate CIDR output contains just `2001:db8::4/126`.

![English batch availability](screenshots/batch_availability_en_US_light.png)

## Result boundaries

The program checks each candidate independently against the occupied baseline. The count of overlapping candidate records includes duplicates and containment. Adjacent records and the candidate itself are excluded. Two candidates that are entirely free against the baseline may still share addresses, so their address counts cannot be added to estimate allocatable capacity.

Calculations use exact integers and count each occupied address only once. Only the parts of baseline networks that intersect the candidate contribute to occupancy. Editing candidates immediately clears results and cancels pending output. The program asks before overwriting files and checks whether another process modified the destination.

Save candidate inputs and reports separately to keep them outside the planning project. The occupancy result describes coverage by the supplied baseline. Actual network usage and allocation rights must be verified separately.

## Candidate details

Select a candidate number after checking, then click the locate icon to inspect baseline conflicts and internal CIDRs. See [settings and example](BATCH_DETAILS_EN.md).

## Import batch candidates

The folder icon below Batch Availability input imports UTF-8 TXT/CIDR (BOM allowed) or planning-project JSON. JSON imports list text only, without restoring the parent network, allocation parameters, result tab or baseline. Comments, blank lines and duplicates are retained. Click Check after import to generate results.

Limits remain 1 MiB of UTF-8 text, 20,000 physical lines and 5,000 candidates. Replacing existing input requires confirmation, defaulting to No. Cancellation, encoding/format/size errors, empty lists or input/result changes during dialogs preserve current candidates and results. Successfully importing different text clears old reports and details.

Example: import a TXT containing `# candidates`, `::3/126` and `::4/126`. The baseline remains the main-window snapshot. Against `::/127`, the two candidates are partially occupied and entirely free.

Only ordinary files are imported. Devices and pipes are rejected; retry after writing finishes if a file changes or is replaced during reading. Ordinary files on network shares may still be delayed by networking or filesystem behavior; this policy does not provide network access timeouts.

The planning JSON container is limited to 7 MiB to allow JSON escaping; its imported list still has the 1 MiB UTF-8 text limit.

![Imported candidates in English](screenshots/batch_import_en_US_light.png)
