[简体中文](NETWORK_AVAILABILITY.md) | [Home](../README_EN.md)

# Candidate Network Availability

In **Subnet List**, open the lookup window with the third, target-shaped icon in the top row and select **Network Availability**. The target icon is to the right of the planning project open and save buttons. Scroll the tab bar if necessary.

The current list represents occupied networks. Enter a complete IPv6 CIDR and click the check icon or press Enter. Host bits are normalized. Every list entry must be valid, and an empty list is allowed. Occupancy is based on the intersections of baseline networks with the candidate. Baseline networks may extend outside it.

## Example

Occupied list:

```text
# Occupied networks
2001:db8::/126
2001:db8::10/124
2001:db8::2/127
```

Enter candidate `2001:db8::/125`. It contains eight addresses. Source lines 2 and 4 overlap the candidate, but line 4 covers only addresses already covered by line 2. The candidate is partially occupied with four occupied and four free addresses. The occupied range is `2001:db8::/126` and the free range is `2001:db8::4/126`. Line 3 lies outside the candidate.

![Network availability in English](screenshots/availability_en_US_light.png)

## Output and persistence

The upper copy and save buttons output the full report with the original overlapping records and all the free and occupied ranges within the candidate. Select a category below the report to copy or save its exact CIDR list for reimport. Both categories are limited to addresses inside the candidate. If the selected category is empty or contains more than 5,000 CIDRs, the CIDR controls are disabled and the full report remains available.

Editing the candidate clears stale results. Changes to input, result or category during saving abort stale output. Reports follow the UI language. Overwrite confirmation and destination conflict protection remain active.

The window uses the list snapshot from when it opened. Close, edit the original list and reopen to refresh the baseline. Query inputs, output category and reports are not stored in planning project JSON. Save reports or CIDR TXT separately. Free means relative to the supplied list only and does not establish actual deployment availability.
