# Release Notes

## V1.43 Multi-size subnet allocation

- Request several prefix lengths in one parent network from Subnet List → Allocation. Larger blocks are placed first, and the preview groups results by request line and shows remaining capacity.
- Identify the request line and cause when capacity is insufficient. Complete previews support CIDR copying, TXT reports and confirmed appends.
- Show the three latest versions in About with specific changes for each. The summaries are readable offline.
- Select View full update history to open the project's English history in the default browser.
- Complete the bilingual About documentation and correct tool paths, screenshot links and third-party runtime versions.

## V1.42 NAT64 prefix validation · 2026-12-11

- Fix single-address and batch NAT64 conversion in both directions to reject /96 prefixes with a nonzero reserved octet at bits 64–71 and show a prefix error.
- Exclude invalid /96 candidates during offline Pref64 discovery. Valid samples in mixed input retain their original line numbers.

## V1.41 Address selection guidance · 2026-12-03

- Explain the RFC 10076 host address selection policy for ULA, known-local prefixes, IPv4-mapped addresses and 6to4 in deployment guidance and copied calculation summaries.
- Document previous and updated policy precedence in bilingual offline Help, including the host information needed to identify known-local prefixes, dual-stack address selection scenarios and the global reachability of ULA.

[View full update history](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/HISTORY_EN.md)
