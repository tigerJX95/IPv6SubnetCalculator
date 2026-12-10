# Release Notes

## V1.44 Site prefix assignment and project review · 2026-12-10

- Added Project change review to the Subnet List lookup window. Compare two planning project JSON files to see changes to the parent network, target prefix and requested count, along with added or removed CIDR entries and changes in address coverage. Copy the report or save it as TXT.
- After comparing site prefixes under Address Tools → Planning and ULA, select a prefix length and enter site names or IDs. The table assigns aligned free prefixes in input order, using occupied ranges copied from Subnet List.
- See the remaining capacity or the exact shortfall. Copy the table or save a TXT report. Plain CIDRs can also be copied or saved separately for reimport.
- Correct the V1.42 date to 2026-12-07 in both languages in the update history and the app. The sidebar defaults to expanded, remembers manual choices and can still collapse automatically in narrow windows.

## V1.43 Multi-size subnet allocation · 2026-12-07

- Request several prefix lengths in one parent network from Subnet List → Allocation. Larger blocks are placed first, and the preview groups results by request line and shows remaining capacity.
- Identify the request line and cause when capacity is insufficient. Complete previews support CIDR copying, TXT reports and confirmed appends.
- Show the three latest versions in About with specific changes for each. The summaries are readable offline.
- Select View full update history to open the project's English history in the default browser.
- Complete the bilingual About documentation and correct tool paths, screenshot links and third-party runtime versions.

## V1.42 NAT64 prefix validation · 2026-12-07

- Fix single-address and batch NAT64 conversion in both directions to reject /96 prefixes with a nonzero reserved octet at bits 64–71 and show a prefix error.
- Exclude invalid /96 candidates during offline Pref64 discovery. Valid samples in mixed input retain their original line numbers.

[View full update history](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/HISTORY_EN.md)
