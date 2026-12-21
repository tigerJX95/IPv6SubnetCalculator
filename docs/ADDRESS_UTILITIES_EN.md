# IPv6 Reverse DNS and Address Offsets

[Home](../README_EN.md)

In **Address Tools**, open the **DNS** group for **IPv6 and Reverse DNS Conversion** or **Address conversion** for **IPv6 Address Offset**. Each tool has its own inputs and results. Press Enter in an input field or click its calculation icon.

## IPv6 and Reverse DNS Conversion

| Setting / action | Meaning | Example |
|---|---|---|
| IPv6 or reverse DNS name | One IPv6 address or a complete `ip6.arpa` name with 32 labels of one hexadecimal digit each | `2001:db8::1` |
| Calculate / Enter | Detect the conversion direction and show a normalized address and name | Paste the name to recover the address |
| Right-click → Copy reverse DNS name | Copy the normalized lowercase name without a trailing root dot | Check a PTR owner name |
| Right-click → Copy IPv6 address | Copy only the corresponding address | `2001:db8::1` |
| Right-click → Copy complete tool report | Copy the address, reverse DNS name and a note on what was checked | Keep a planning record |

For example, `::1` produces `1.` followed by 31 instances of `0.` and then `ip6.arpa`. Paste the complete name to recover `::1`. The input accepts uppercase hexadecimal digits and one trailing dot. The name must identify a complete address. Reverse DNS zone names with fewer digits, wildcards, URLs, IPv4 addresses and IPv6 addresses with zone identifiers are rejected. IPv4-mapped IPv6 addresses use all 128 bits. See [RFC 3596 §2.5](https://www.rfc-editor.org/rfc/rfc3596.html#section-2.5).

This is an offline conversion. It does not query DNS, verify PTR records or create them. Editing clears the previous result and disables copying until you convert again.

![English reverse DNS conversion](screenshots/reverse_dns_en_US_light.png)

## IPv6 Address Offset

| Setting / action | Meaning | Example |
|---|---|---|
| Starting address | A single IPv6 address without CIDR or a scope identifier | `2001:db8::10` |
| Offset | A decimal integer of at most 39 digits with an optional `+` or `-` sign | `16`, `-1`, `0` |
| Restricted network (optional) | Enter a CIDR to keep both addresses inside that network. Host bits are normalized. Leave blank to allow the entire IPv6 address space | `2001:db8::/64` |
| Calculate / Enter | Use exact 128-bit arithmetic; restricted results also show distances from the first and last network addresses | `::ffff + 1` → `::1:0` |
| Right-click → Copy result address | Copy only the resulting IPv6 address | `2001:db8::20` |
| Right-click → Copy complete tool report | Include input, decimal offset, result and optional network/distances | Keep the planning calculation |

The default `2001:db8::10` plus decimal `16` gives `2001:db8::20`. An offset of `-1` gives `2001:db8::f`. Zero leaves the address unchanged. With the network restricted to `::/126`, `::1 + 1` gives `::2`, a distance of two from the first address and one from the last. `::3 + 1` falls outside that network. Subtracting 1 from `::` or adding 1 to the highest IPv6 address exceeds the IPv6 range and is rejected.

Editing clears old results and disables copying until recalculation. Reports follow the interface language; switching language preserves input and results. Mathematical results do not prove allocation or deployment suitability. Both tools support light/dark themes and remain reachable by scrolling when the page exceeds the window.

![English address offsets](screenshots/address_offset_en_US_light.png)
