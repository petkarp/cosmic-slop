# ![COSMIC SLOP](assets/cosmic-slop.png)

## TL;DR

18 unofficial patches for COSMIC Terminal, the compositor, Workspace Grid and the dock.

- **Unplug your monitor and pick up where you left off.** Reconnect during the same login to [restore workspaces, tile proportions and focus](#cosmic-compositor). Changes you made while undocked take priority.
- **Keep Terminal moving under heavy output.** The [libghostty-vt terminal](#cosmic-terminal) reuses unchanged rows and refreshes text at redraw time. It also supports inline images, the Kitty keyboard protocol and detachable live tabs.
- **Resize without stretching text.** Tiled dividers follow your pointer while apps redraw. Redirect a drag mid-motion, reverse fullscreen transitions and [tune animations live](#customize-your-desktop).
- **See your desktop in Super+V.** Workspace Grid keeps windows in their desktop positions and hides minimized windows by default. [Dock magnification](#dock) enlarges nearby icons while click targets stay fixed.
- **Target 60 FPS at 60 Hz and 100 FPS at 100 Hz.** Grid follows the display refresh rate. The compositor schedules redraws per display, reduces hidden workspace wakeups and [adjusts expensive blur](#what-the-frame-budget-measures) when frames run late.
- **Measure latency and energy.** The [performance dashboard](https://github.com/petkarp/cosmic-comp/tree/bb5ca3d02de4d39f71d67c78176584e8e554cd08/performance-dashboard) includes a presentation benchmark, commit-to-presentation latency probe and CSV energy logging on supported hardware.

[Browse patches](#patch-guide) · [Apply and verify](#apply-and-verify) · [Run the checks](TESTING.md)

## Performance

### Two 60 Hz displays on one laptop

A 15-second presentation probe ran on both displays together. Each recorded **897 intervals with zero gaps over 25 ms**. Separate latency tests show why two displays can deliver the same FPS and still feel different.

| Display | Presentation rate | Frame interval · p95 | Commit to presentation · median | Commit to presentation · p95 |
| --- | ---: | ---: | ---: | ---: |
| Built-in | 60.00 FPS | 16.68 ms | 10.53 ms | 18.15 ms |
| External | 60.00 FPS | 16.67 ms | 16.07 ms | 27.51 ms |

Measured on an Intel Core Ultra 5 238V running compositor v36. The probe updates one pixel. Latency starts when the client commits a frame, so it excludes physical input and app processing. Full-screen workloads and 100 Hz displays need separate tests.

### Before and after

| Nested test | Before | After |
| --- | ---: | ---: |
| [Terminal](TESTING.md#terminal-pointer-stress-test) · longest pause during rapid pointer motion | 1,309 ms | **55 ms** |
| Terminal · frame submissions in the same three seconds | 6 | **69** |
| [Live resize](TESTING.md#live-resize-accuracy) · median horizontal divider error | 40 px | **0 px** |
| Live resize · median vertical divider error | 36 px | **0 px** |

Terminal compares the previous installation with `f04e5b5`. Resize compares v27 with v28 while a client delays its redraw by 120 ms. Zero error means the divider matched the requested position in the sampled images. The app could still be redrawing.

[Methods and limitations](TESTING.md#display-pacing-and-latency) · [Timing samples](benchmarks) · [Recalculate the tables](benchmarks/report.py)

## Source repositories

Each series starts at a pinned [System76 upstream commit](bases). The patches are ordinary Git diffs, so you can read them here, apply them without a fork, or port one change to your own branch.

| Component | Upstream base | Source and history |
| --- | --- | --- |
| COSMIC Terminal | [d40b703](https://github.com/pop-os/cosmic-term/tree/d40b703ae4772c4f3a1a1773574259bd9b1551ca) | [Terminal snapshot](https://github.com/petkarp/cosmic-term/tree/f04e5b5beab7753f03078dd057642c00d3d491c1) |
| COSMIC Compositor | [2b5c481](https://github.com/pop-os/cosmic-comp/tree/2b5c481f8bd4ad8d6b9cce6a8c2e6837204a544d) | [Compositor snapshot · v37](https://github.com/petkarp/cosmic-comp/tree/bb5ca3d02de4d39f71d67c78176584e8e554cd08) |
| COSMIC Applets | [a01d2a8](https://github.com/pop-os/cosmic-applets/tree/a01d2a8d077ddfa193536ca9f5ea2cbd909ad22d) | [App List source](https://github.com/pop-os/cosmic-applets/tree/a01d2a8d077ddfa193536ca9f5ea2cbd909ad22d/cosmic-app-list) |

## Patch guide

Within a component, apply the numbered files in order. Components can be built independently. The linked patch files are the source of truth. Fork links show the history where available.

### COSMIC Terminal

| Patch | What changes | How it works |
| --- | --- | --- |
| [01 · Detachable tabs](patches/cosmic-term/01-tabs.patch) | Move a running terminal between windows or detach it into a new one. | [Tab drag handling](https://github.com/petkarp/cosmic-term/commit/5f5fcbcba7d5b9dc3e975c9518c5704089b5e339) transfers the live session and adds a drag preview and menu actions. |
| [02 · Kitty graphics](patches/cosmic-term/02-graphics.patch) | Display inline images in terminal tabs. | A [Rust and C bridge](https://github.com/petkarp/cosmic-term/commit/572fc24abd5b9f54e2be53d0688e45550a2b08b5) connects the renderer to libghostty-vt. Includes a graphics demo. |
| [03 · VT engine and keyboard](patches/cosmic-term/03-vt.patch) | Use Ghostty terminal emulation and support the Kitty keyboard protocol. | [The migration](https://github.com/petkarp/cosmic-term/commit/8c918b0ca1efb93c095e321577ba4283879a02c6) connects PTY I/O, screen state and key encoding to the new engine. |
| [04 · Keyboard focus](patches/cosmic-term/04-focus.patch) | Type immediately after closing Settings. | [Restore focus](https://github.com/petkarp/cosmic-term/commit/2c950b3657a1b5fd1d58dabf5f80cf9ff2497c04) to the terminal when Settings closes. |
| [05 · Redraw under load](patches/cosmic-term/05-redraw.patch) | Keep animations and fast output visible while moving the pointer. | [Reuse unchanged rows](https://github.com/petkarp/cosmic-term/commit/f04e5b5beab7753f03078dd057642c00d3d491c1), combine pending PTY wakeups and defer text refresh until redraw. Link matching runs on demand. |

### COSMIC Compositor

| Patch | What changes | How it works |
| --- | --- | --- |
| [01 · Rendering and diagnostics](patches/cosmic-comp/01-rendering.patch) | Reduce redundant redraws, capture copies and allocations. Measure frame timing and power use. | Combines work through the [upstream merge](https://github.com/petkarp/cosmic-comp/commit/b8d7bc7e3ee18089179dbe4ef93ee4eafec152e7) into one diff. Includes per-output scheduling, damage tracking, reusable blur textures and the [performance dashboard](https://github.com/petkarp/cosmic-comp/tree/e35ac887f3128710ea6deb5cd1938f6c40dfba29/performance-dashboard). |
| [02 · Window motion](patches/cosmic-comp/02-motion.patch) | Animate tiled reflow, close, focus and Genie minimize/restore. | [Springs, clipping and a shader](https://github.com/petkarp/cosmic-comp/commit/a4b798f66a01ef7c7bc1ef0b66477eae24fe518b) keep text at native size during reflow and draw the outgoing window over its neighbors. |
| [03 · Workspace Grid](patches/cosmic-comp/03-grid.patch) | Preview workspaces with windows in their desktop positions and labels over each preview. | Adds a [standalone overview](https://github.com/petkarp/cosmic-comp/tree/e35ac887f3128710ea6deb5cd1938f6c40dfba29/workspace-grid) with refresh-aware transitions. Its build script fetches [cosmic-workspaces-epoch](https://github.com/pop-os/cosmic-workspaces-epoch/tree/2d649141055844da53d8f76fe82b5bdf44b4517f) and applies the bundled overview and Iced changes. |
| [04 · Restore and replacement windows](patches/cosmic-comp/04-restore.patch) | Avoid a blank tile on unmaximize and a brief expansion when a window such as Chrome’s profile chooser gets replaced. | The v23 snapshot keeps the live tile underneath a temporary preview, samples motion toward presentation time and briefly holds a vacant slot. |
| [05 · Interruptible motion and drag previews](patches/cosmic-comp/05-interruptions.patch) | Reverse Genie and maximize transitions and move neighboring tiles during a drag. | The v24 changes track position and velocity per window. A stable initial hover over a new target takes 115 ms when dragging from a placeholder, then 70 ms on subsequent targets. Patch 07 lets a new target redirect the 155 ms preview in flight. |
| [06 · Adaptive blur budget](patches/cosmic-comp/06-frame-budget.patch) | Give each fixed-refresh output a separate threshold for simplifying expensive blur. | The v24 scheduler uses the refresh interval and measured render-to-submit time. Three consecutive pressured frames trigger reduced capture resolution. Thirty comfortable frames restore quality. |
| [07 · Input and drag](patches/cosmic-comp/07-input.patch) | Change targets while dragging a tile or flick between workspaces. | [Retarget moving tiles](https://github.com/petkarp/cosmic-comp/commit/97754846ab51347ea033790858b9197fbc57b17e), sample recent swipe velocity and avoid redundant input redraws. |
| [08 · Live resize and settings](patches/cosmic-comp/08-live-resize.patch) | Resize slow apps smoothly, tune motion and give replacement windows time to appear. | [Clip existing content](https://github.com/petkarp/cosmic-comp/commit/182d9cd5ed2e08af8a1466aa506990241d66b5e0) and fill exposed edges until the app catches up. Per-app delays cover cases like Chrome’s profile chooser. |
| [09 · Workspace restoration](patches/cosmic-comp/09-workspaces.patch) | Recover a monitor’s layout and focus after reconnecting. Hide minimized windows in Grid. | [Match displays](https://github.com/petkarp/cosmic-comp/blob/bb5ca3d02de4d39f71d67c78176584e8e554cd08/src/shell/restore.rs) by identity and connector. Use the same port if identity is unavailable. Pinned windows stay on the fallback display. |
| [10 · Scheduling and energy](patches/cosmic-comp/10-scheduling.patch) | Reduce idle work and compare energy use across runs. | Refine fixed-refresh deadlines, [reduce hidden workspace wakeups](https://github.com/petkarp/cosmic-comp/commit/b228328802a4502a8e86731679b790e80fd8b897) and log package and platform joules separately. |
| [11 · Fullscreen and benchmarking](patches/cosmic-comp/11-fullscreen.patch) | Enter and leave fullscreen without a dock animation. Measure presentation timing and hardware plane use. | [Keep the window opaque](https://github.com/petkarp/cosmic-comp/commit/5dc793c0bb0d606559367d86c9540930432c18b6) and allow reversals. Layered fullscreen overlay attempts are opt-in and hardware dependent. |
| [12 · Scheduler checks](patches/cosmic-comp/12-verification.patch) | Check timing and retry behavior before changing scheduling. | Adds [timing proofs, retry models and a vblank sampler](https://github.com/petkarp/cosmic-comp/tree/bb5ca3d02de4d39f71d67c78176584e8e554cd08/verification). These are developer tools. |

### Dock

[01 · Icon magnification](patches/cosmic-applets/01-magnify.patch) grows the icon under the pointer and nearby icons with a distance falloff. Only the image grows, so click targets, running indicators and drag positions stay fixed. Growth is limited by the dock padding. The current COSMIC panel hosts **cosmic-app-list** from cosmic-applets. The [older cosmic-dock](https://github.com/pop-os/cosmic-dock) is a GNOME Shell extension and needs no patch here.

### Customize your desktop

After building the patched components, edit these files under `~/.config/cosmic/` or `$XDG_CONFIG_HOME/cosmic/`.

| File | What to try |
| --- | --- |
| [`com.system76.CosmicComp/v1/animations`](https://github.com/petkarp/cosmic-comp/blob/bb5ca3d02de4d39f71d67c78176584e8e554cd08/examples/animations) | Save `(window_open_ms: 85, open_curve: Smooth, minimize_style: Scale)` to try a shorter opening and simpler minimize effect. Save `()` to restore defaults. |
| [`com.system76.CosmicComp/v1/window_replacement`](https://github.com/petkarp/cosmic-comp/blob/bb5ca3d02de4d39f71d67c78176584e8e554cd08/README.md#tiled-window-replacement) | Adjust the default 150 ms vacancy hold or add an app rule. Chrome’s profile chooser gets 450 ms by default. |
| [`io.github.petkarp.WorkspaceGrid/v1/show_minimized`](https://github.com/petkarp/cosmic-comp/blob/bb5ca3d02de4d39f71d67c78176584e8e554cd08/workspace-grid/README.md) | Set to `true` to include minimized windows in Super+V. |

On battery, automatic motion saving caps configurable animations at 120 ms and uses Scale. Set `auto_battery_saver: false` in the animations record to keep your usual effects. This leaves the system power profile unchanged.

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
