# Figma source icons

Exact vector paths extracted from the original SVG frame exports of Draft UI:
- Home: `qLX8bjgSigNvgF7rQBjs8J` / `29:395`
- Bottom player/navigation: `824:14821`
- Inactive Home and active Me: `824:12086`

`source.json` records the full export SHA-256, original canvas bounds and asset hashes. Each SVG preserves original paths, fills, strokes and padding; translation only moves the source canvas to its local origin. Rewards selected uses the same source path at full opacity. Navigation inactive opacity is Figma's original 50%, not a gray replacement. The heart retains its layered highlights and gradients. No screenshots, raster images, fonts or manually redrawn paths are embedded.

Use `FigmaIcon` in `lib/shared/figma_icon.dart`. Keep interactive hit targets at least 44 logical pixels independently of these visual sizes. Native states without a supplied Figma icon (pause/loading) retain the existing implementation.

`choice_action.svg` is the unmodified browser SVG export of `1149:9004` (20×20, #B9A6F9), used only for the mini-player right-hand choice action. The small `choice.svg` status glyph remains unchanged. `1149:8923` defines the mini status row: 12px Onest Medium / 150% line height, 4px icon gap, localized episode number + bullet + Your move.
