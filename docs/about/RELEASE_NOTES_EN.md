# Release Notes

## V1.42 NAT64 prefix validation · 2026-12-11

- Fix single-address and batch NAT64 conversion in both directions to reject /96 prefixes with a nonzero reserved octet at bits 64–71 and show a prefix error.
- Exclude invalid /96 candidates during offline Pref64 discovery. Valid samples in mixed input retain their original line numbers.

[Update History](HISTORY_EN.md)
