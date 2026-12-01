# Release Notes

## V1.40 Sidebar navigation and tool workspaces · 2026-12-01

- Reorganize the main window into a collapsible left navigation sidebar and a right content area. Group tools into conversion, NAT64, DNS, planning and ULA, with Chinese/English name search. Show one tool at a time, preserve inputs and results when switching, and collapse navigation at narrow widths. Use a directional panel toggle and recognizable calculator, results table, bidirectional conversion and checklist icons, plus clearer Save As and random ULA icons. Use a continuous, contrasting full-row selection, fixing the separate block in nested items.
- Add independent tool workspaces: name and save inputs, conversion directions and the current tool for all 12 tools. Open, save or save as JSON. Restoring clears derived results while preserving a generated ULA prefix, with unsaved-change reminders, overwrite confirmation and save conflict protection.
- Ctrl+S, Ctrl+O and Ctrl+Shift+S operate tool workspaces on Address Tools and calculation plans elsewhere. Existing calculation plans and planning projects remain compatible. Refresh bilingual help and matching interface screenshots.
- Refine the About legal notice so its body and reference labels follow the interface language, removing the duplicate English section from the Chinese document.
- Fix missed save conflicts after equal-length external edits to tool workspaces and other JSON plans on Windows, preventing unintended overwrites and preserving a complete recovery copy when the final commit conflicts.

[Update History](HISTORY_EN.md)
