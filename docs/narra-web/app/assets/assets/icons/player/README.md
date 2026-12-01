# Player icons

Draft UI `qLX8bjgSigNvgF7rQBjs8J`, page `14:5` (Player). `source.json` records node ids and file hashes.

- Figma SVG exports, unmodified: `caret_down` `star` `dots_vertical` `headphones` `timer` `pause` `play` `spinner` `retry` `microphone` `speed_1x`.
- Revision of 2026-11-30 (section `2416:6695`), Figma SVG export, unmodified: `episodes` (24px custom icon: three lines and a play triangle; replaces `list_bullets` in the top bar). The file draws the three right-hand icons at 24px; the app shows them at 20px (owner 2026-11-30, after trying 24 on the phone), so `episodes` is scaled down from its 24px frame.
- Panels (batch 3), Figma SVG exports, unmodified: `check` `sort_ascending` `lock_simple_fill` `lock_simple` `close` `microphone_duotone` `hand_tap_duotone` (the duotone icons keep their two layers; do not recolour them).
- Story End (batch 4), Figma SVG exports, unmodified: `arrows_counter_clockwise` (Replay Episode) `arrow_u_up_left` (Start Over), both 16px Bold, black on the light buttons.
- Phosphor Icons (MIT, github.com/phosphor-icons/core), for states the file has no node for: `star_fill` (saved), `hand_tap` (Tap to Choose, Bold), `arrow_line_down` (Bold, reserved for the Your Move "back to latest" state), `sort_descending` (Bold, the Episodes sort toggle), `share_network` `flag` `quotes` `copy` (Fill, the floating menus), `lock_simple_open` `copy_bold` `flag_bold` (Bold, the Player toasts — the menus keep the Fill `copy` / `flag`), `headphones_duotone` (Duotone 24px, Lean Back in the Play Mode panel — owner 2026-11-29, instead of the file's moon-stars; the bottom bar keeps the Bold `headphones`). Only `fill="currentColor"` was replaced and a 20px size added.
- `speed_0_75x` `speed_1_25x` `speed_1_5x` `speed_2x`: outlines of Funnel Display (OFL, see `OFL-FunnelDisplay.txt`) at wght 700 / 16px, the instance that reproduces the Figma `1x` vector (ink width 17.213 vs 17.2165). Height is the 20px frame with the baseline at 15.5; width is the ink width, and the button's frame hugs it (owner 2026-11-29: no fixed 20px slot, so the gap to the next button stays 24). `speed_1x` is the full 20px Figma frame; its ink starts 1.5 in and is 17.216 wide. No font is bundled for these.

Use `PlayerIcon` in `lib/features/player/player_style.dart`; colour is applied with a filter, hit targets are sized separately.
