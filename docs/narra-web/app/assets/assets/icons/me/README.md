# Me original Figma icons

Source: [Draft UI, Profile 824:12086](https://www.figma.com/design/qLX8bjgSigNvgF7rQBjs8J/Draft-UI?node-id=824-12086).

All 11 SVGs contain original exported geometry, including fill/stroke opacity and rounded corners. `export-manifest.json` records the full-frame source SHA-256, element selectors, original viewBoxes and output hashes. Reproduce with `python3 app/tool/export_me_icons.py /path/to/profile.svg` using the original Figma frame SVG. The source frame remains in the local design archive rather than bundling its embedded photos and outlined text in the app.

`MeFigmaIcon` renders them at their native size. Do not apply another disabled/secondary opacity to the assets. `avatar_edit` includes the original 28pt badge and pencil; `pencil` reuses that same path for the shelf editing affordance. `play` retains its original 24pt viewport inside the existing 44pt tap target. `your_move` is the original question-circle glyph, not a headset. Shared navigation assets are owned by the homepage icon task.

The supplied Figma frame has no editing/removal or empty/error-state variants. Existing removal and shared state controls remain functional; the editing completion control uses its localized Done label rather than inventing a Figma checkmark. Account/settings/store sheet controls retain their existing platform resources, outside this profile frame.
