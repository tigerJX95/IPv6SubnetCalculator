# Release Notes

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

[View full update history](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/HISTORY_EN.md)
