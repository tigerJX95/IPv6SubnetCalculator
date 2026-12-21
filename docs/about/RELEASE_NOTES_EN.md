# Release Notes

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

[View full update history](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/HISTORY_EN.md)
