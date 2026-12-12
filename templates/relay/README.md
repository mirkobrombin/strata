# Relay

Collect the five floating lights and enter the upper left gate. The gate turns gold once it opens. The first jump starts near the edge of the bottom ledge. Hold jump to reach the next ledge. Cross to the right, jump up through the thin shelf and double back.

Run `./strata --relay` in the extracted folder. Move with A/D or Left/Right. Press W, Up or Space to jump. Releasing jump early shortens the arc. A flag marks the new return point after a fall. Collected lights persist through falls. R reloads the level and Escape closes the window.

Edit `templates/relay/level.txt` as 13 rows of 24 ASCII cells with LF endings. There must be a final newline. The active room survives a failed reload. The file may contain up to eight lights. Each horizontal platform run, checkpoint, light, spawn or exit uses one of 20 room slots. The spawn, flags and gate must sit directly above platforms.

| Cell | Purpose |
|---|---|
| . | Air |
| # | Solid |
| = | Jump-through shelf |
| S | One start |
| C | Checkpoint |
| * | Light |
| E | One exit |

A different room folder can be selected with STRATA_LEVEL. Use `./headless --level templates/relay/level.txt templates/relay/route.txt` to verify recorded input. The output columns are tick, horizontal and vertical position in tenths of a pixel, light mask and falls. The route has one character per 60 Hz tick followed by LF. Use a or d for horizontal movement, uppercase A or D for movement with a jump, j for jump alone and a period for idle. Exit status 0 means the gate opened and the player entered it.

All shapes and the level are original. No external sprites, audio or fonts. Requires x86_64 Linux with glibc 2.38 or newer, SDL2 and Vulkan. Tested under Wayland. Verify the initial files with `sha256sum -c SHA256SUMS` before editing the room.
