# Release Notes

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

[View full update history](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/HISTORY_EN.md)
