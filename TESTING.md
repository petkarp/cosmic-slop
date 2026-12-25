# Checking a patch series

Run [`./verify`](verify) from this repository to check every base revision, patch order and final source tree. Then use the [build commands](README.md#build-and-test) in separate checkouts. The following checks exercise behavior that a matching Git tree cannot establish.

## Terminal

- Run a long-lived command such as `watch date` in a tab. Detach the tab, drag it back and confirm that the same command continues running.
- Run the included Kitty graphics demo. Scroll, switch tabs and resize. Check that the image follows its terminal content and does not appear in another tab.
- Test normal typing and keyboard shortcuts in both a shell and a Kitty keyboard protocol client.
- Close Settings and type in the previously active tab without clicking. Try selecting text, Ctrl-hovering a link and using a mouse-aware terminal app during output.

## Terminal pointer stress test

A three-second fire animation ran in a 172-column, 38-row terminal under a nested COSMIC compositor using software rendering. A synthetic pointer moved over the window at a requested 1 ms interval. The test counted Wayland `damage_buffer` requests during the animation as a proxy for frame submissions, including the start and end boundaries when calculating gaps.

| Build | Stationary submissions | Moving submissions | Longest gap while moving |
| --- | ---: | ---: | ---: |
| Previously installed build | 62 | 6 | 1,309 ms |
| [Terminal f04e5b5](https://github.com/petkarp/cosmic-term/commit/f04e5b5beab7753f03078dd057642c00d3d491c1) | 66 | 69 | 55 ms |

This is one comparison on one machine. The animation kept generating output during the old build’s stall. Physical display FPS and key-to-screen latency require separate measurements. One additional run at an 8 ms pointer interval crashed in the Wayland client library during shutdown. Six follow-up runs exited cleanly. The cause remains unknown.

## Compositor

Test a separate session first. Keep the previous launcher and avoid replacing the executable of a running compositor.

| Scenario | What to check |
| --- | --- |
| Rapid reversal | Minimize and restore the same window before it finishes moving. Repeat with a floating window, a single tiled window and two tiles. The window should reverse without teleporting and finish at the original bounds. |
| Maximize | Toggle maximize several times during motion. Try a slow client as well. A restored tile should remain visible without waiting for pointer movement. |
| Replacement | Choose a profile in Chrome. The neighboring tile should stay put if the new window arrives during the vacancy hold. A genuine close should still expand the remaining tile. |
| Drag | Drag a tile over a neighbor, pause without moving, then change sides and drop. The preview should follow a sustained hover. Crossing a target briefly or abandoning a drag should not leave a placeholder. |
| Reconnect | Unplug a monitor with uneven tiles and reconnect in the same login. Check workspace order, split ratios and focus. Repeat after changing a split while undocked. |
| Live resize | Drag a divider next to a slow client. Check that glyphs keep their shape and the final divider position survives release. |
| Fullscreen | Reverse a fullscreen transition midway. Check for transparent frames and unintended dock motion. |
| Workspace Grid | Minimize a window and verify its preview and count disappear. Restore it. |
| Grid layout | Try one full-height window beside two vertically stacked windows. Check relative positions, label overlays and close buttons at rest and during entry and exit. |

For a refresh-rate comparison use the same workload, display resolution, blur strength and power profile at each refresh rate. Compare the rate of late presentations and the 95th percentile of render-to-submit durations. Try both a blurred surface and an opaque control. Run on a fixed-refresh KMS output for the adaptive policy. A nested window cannot validate the physical presentation deadline. The [dashboard guide](https://github.com/petkarp/cosmic-comp/blob/bb5ca3d02de4d39f71d67c78176584e8e554cd08/performance-dashboard/README.md) explains the diagnostic tools.

## Dock

Run the patched App List inside a COSMIC dock. Sweep the pointer over icons and quickly reverse direction, then leave the dock. Check that nearby icons respond smoothly and settle back, that running indicators stay still and that click and drag targets remain in their slots. Check both horizontal and vertical docks. Small padding can limit visible growth.

## Current patch verification

All three series reproduced the [recorded source trees](trees) from fresh upstream downloads. The Terminal release suite passed 35 tests with one ignored. The following older results cover a different snapshot.

## Results for the v24 patch set

- All three series reproduced the trees recorded at that time from fresh upstream downloads.
- Release builds passed 40 compositor library tests and 3 App List tests. Terminal was checked against the fork's source tree only.
- In a nested compositor with synthetic clients, five rapid minimize/restore or maximize/unmaximize sequences ended at the original bounds. Both ordinary restore and a deliberately stalled client produced zero blank frames in the sampled tile region. Genie shape checks passed for tiled, floating, paired, bottom-dock and side-dock cases.
- Drag dwell and refresh-budget thresholds were unit tested. Physical frame pacing, energy usage, interactive dragging and magnification on a live dock remain unmeasured.
