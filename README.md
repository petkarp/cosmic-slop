# ![COSMIC SLOP](assets/cosmic-slop.png)

## TL;DR

Ten unofficial patches for the COSMIC desktop, terminal and dock.

- **Smoother motion.** Workspace Grid follows the display’s refresh rate, targeting **60 FPS at 60 Hz** and **100 FPS at 100 Hz**. The compositor reduces expensive blur work when frames run late.
- **Lower input latency.** The compositor skips redundant redraws and adjusts when rendering starts on each display. The included latency probe lets you measure the result on your hardware.
- **Ghostty inside COSMIC Terminal.** **libghostty-vt** powers terminal emulation. Display inline images, use the Kitty keyboard protocol and drag live tabs between windows.
- **Windows that follow your input.** Reverse a minimize or maximize animation mid-flight, preview a new tile layout while dragging, and resize without stretching terminal text.
- **A spatial overview and a magnifying dock.** Super+V keeps previews where your windows are. Dock icons grow near the pointer while their click targets stay put.

Frame rates are targets. Actual latency and frame pacing depend on your hardware and workload. [See what was tested](TESTING.md#results-for-the-v24-patch-set) · [Browse the patches](#patch-guide) · [Try them](#apply-and-verify)

## Source repositories

Each series starts at a pinned [System76 upstream commit](bases). The patches are ordinary Git diffs, so you can read them here, apply them without a fork, or port one change to your own branch.

| Component | Upstream base | Source and history |
| --- | --- | --- |
| COSMIC Terminal | [d40b703](https://github.com/pop-os/cosmic-term/tree/d40b703ae4772c4f3a1a1773574259bd9b1551ca) | [Terminal fork](https://github.com/petkarp/cosmic-term) |
| COSMIC Compositor | [2b5c481](https://github.com/pop-os/cosmic-comp/tree/2b5c481f8bd4ad8d6b9cce6a8c2e6837204a544d) | [Compositor fork](https://github.com/petkarp/cosmic-comp) |
| COSMIC Applets | [a01d2a8](https://github.com/pop-os/cosmic-applets/tree/a01d2a8d077ddfa193536ca9f5ea2cbd909ad22d) | [App List source](https://github.com/pop-os/cosmic-applets/tree/a01d2a8d077ddfa193536ca9f5ea2cbd909ad22d/cosmic-app-list) |

## Patch guide

Within a component, apply the numbered files in order. Components can be built independently. The linked patch files are the source of truth. Fork links show the history where available.

### COSMIC Terminal

| Patch | What changes | How it works |
| --- | --- | --- |
| [01 · Detachable tabs](patches/cosmic-term/01-tabs.patch) | Move a running terminal between windows or detach it into a new one. | [Tab drag handling](https://github.com/petkarp/cosmic-term/commit/5f5fcbcba7d5b9dc3e975c9518c5704089b5e339) transfers the live session and adds a drag preview and menu actions. |
| [02 · Kitty graphics](patches/cosmic-term/02-graphics.patch) | Display inline images in terminal tabs. | A [Rust and C bridge](https://github.com/petkarp/cosmic-term/commit/572fc24abd5b9f54e2be53d0688e45550a2b08b5) connects the renderer to libghostty-vt. Includes a graphics demo. |
| [03 · VT engine and keyboard](patches/cosmic-term/03-vt.patch) | Use Ghostty terminal emulation and support the Kitty keyboard protocol. | [The migration](https://github.com/petkarp/cosmic-term/commit/8c918b0ca1efb93c095e321577ba4283879a02c6) connects PTY I/O, screen state and key encoding to the new engine. |

### COSMIC Compositor

| Patch | What changes | How it works |
| --- | --- | --- |
| [01 · Rendering and diagnostics](patches/cosmic-comp/01-rendering.patch) | Reduce redundant redraws, capture copies and allocations. Measure frame timing and power use. | Combines work through the [upstream merge](https://github.com/petkarp/cosmic-comp/commit/b8d7bc7e3ee18089179dbe4ef93ee4eafec152e7) into one diff. Includes per-output scheduling, damage tracking, reusable blur textures and the [performance dashboard](https://github.com/petkarp/cosmic-comp/tree/e35ac887f3128710ea6deb5cd1938f6c40dfba29/performance-dashboard). |
| [02 · Window motion](patches/cosmic-comp/02-motion.patch) | Animate tiled reflow, close, focus and Genie minimize/restore. | [Springs, clipping and a shader](https://github.com/petkarp/cosmic-comp/commit/a4b798f66a01ef7c7bc1ef0b66477eae24fe518b) keep text at native size during reflow and draw the outgoing window over its neighbors. |
| [03 · Workspace Grid](patches/cosmic-comp/03-grid.patch) | Preview workspaces with windows in their desktop positions and labels over each preview. | Adds a [standalone overview](https://github.com/petkarp/cosmic-comp/tree/e35ac887f3128710ea6deb5cd1938f6c40dfba29/workspace-grid) with refresh-aware transitions. Its build script fetches [cosmic-workspaces-epoch](https://github.com/pop-os/cosmic-workspaces-epoch/tree/2d649141055844da53d8f76fe82b5bdf44b4517f) and applies the bundled overview and Iced changes. |
| [04 · Restore and replacement windows](patches/cosmic-comp/04-restore.patch) | Avoid a blank tile on unmaximize and a brief expansion when a window such as Chrome’s profile chooser gets replaced. | The v23 snapshot keeps the live tile underneath a temporary preview, samples motion toward presentation time and briefly holds a vacant slot. |
| [05 · Interruptible motion and drag previews](patches/cosmic-comp/05-interruptions.patch) | Reverse Genie and maximize transitions and move neighboring tiles during a drag. | The v24 changes track position and velocity per window. A stable initial hover over a new target takes 115 ms when dragging from a placeholder, then 70 ms on subsequent targets. The 155 ms preview eases to a stop before moving to the latest candidate. |
| [06 · Adaptive blur budget](patches/cosmic-comp/06-frame-budget.patch) | Give each fixed-refresh output a separate threshold for simplifying expensive blur. | The v24 scheduler uses the refresh interval and measured render-to-submit time. Three consecutive pressured frames trigger reduced capture resolution. Thirty comfortable frames restore quality. |

### Dock

[01 · Icon magnification](patches/cosmic-applets/01-magnify.patch) grows the icon under the pointer and nearby icons with a distance falloff. Only the image grows, so click targets, running indicators and drag positions stay fixed. Growth is limited by the dock padding. The current COSMIC panel hosts **cosmic-app-list** from cosmic-applets. The [older cosmic-dock](https://github.com/pop-os/cosmic-dock) is a GNOME Shell extension and needs no patch here.

### What the frame budget measures

A 60 Hz monitor has 16.67 ms per refresh. At 100 Hz it has 10 ms. The high threshold is 75% of that interval, or about 12.5 ms and 7.5 ms respectively. A missed presentation also counts. Recovery requires on-time frames at or below 50%. Variable refresh and the NVIDIA vendor exception bypass this policy.

Only strong blur changes. Four-pass blur can start at quarter width and height instead of half with `COSMIC_HALF_RES_BLUR=1`. The output resolution, window content and input sampling stay unchanged. Scenes without eligible blur see no workload reduction from this patch. These are control thresholds, not benchmark results.

## Apply and verify

Run from the root of this repository with Git and Bash. Choose a new directory for each component. The [helper](apply) fetches only the pinned upstream revision, stages each patch and prints the resulting Git tree ID. It leaves installed applications and the running desktop alone.

```bash
./apply cosmic-term ../patched-term
./apply cosmic-comp ../patched-comp
./apply cosmic-applets ../patched-applets
git -C ../patched-comp diff --cached --stat
```

Run [`./verify`](verify) to recreate all three series in temporary directories and compare them with the [expected Git trees](trees). This requires network access and does not compile or run the patched applications.

For manual application, check out the matching commit in [bases](bases) on a clean branch. Run `git apply --index` on each numbered file in that component's directory. Review the staged diff and commit it before making more changes. To discard a trial build, leave the checkout unused and keep launching the packaged binaries.

## Build and test

See the [behavioral checks](TESTING.md) for what to test after building. Install the native dependencies listed by each upstream project first. Run the commands from the corresponding patched source directory.

| Component | Commands |
| --- | --- |
| Terminal | With Zig 0.17.0, run `scripts/build-ghostty.sh`, then `cargo build --release`. Inside the new terminal run `python3 examples/ghostty-graphics/demo.py`. |
| Compositor | `cargo test --release --lib` and `cargo build --release`. Test in a nested session before changing a login launcher. Keep the previous launcher available for rollback. |
| Grid | `bash workspace-grid/build.sh`. Follow the included `workspace-grid/README.md` for launching and shortcut setup. |
| Dock | `cargo test --locked --release -p cosmic-app-list` and `cargo build --locked --release -p cosmic-app-list`. The applet requires a panel host to run. |

## Add or update a patch

1. Reproduce the series with `./apply`, commit the staged baseline locally, and make one focused change.
2. Stage only the intended files, including new source files. Review `git diff --cached` and run the component's tests.
3. From the component checkout, export `git diff --cached --binary > /path/to/cosmic-slop/patches/COMPONENT/NN-description.patch`. Use the next two-digit number.
4. Add a direct link and explain the user-visible change, implementation, dependencies and limits here. If moving the base, update `bases`, the links and any affected patches together.
5. Apply again in a fresh directory. Compare `git write-tree` there and in the source checkout. Update [trees](trees) with the verified ID and run `./verify`. Matching IDs verify file content and permissions. They do not measure display latency or battery life.

These are unofficial changes. Upstream code and bundled changes retain their respective license notices.
