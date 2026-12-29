# Release Notes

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

[View full update history](https://github.com/tigerJX95/IPv6SubnetCalculator/blob/main/docs/HISTORY_EN.md)
