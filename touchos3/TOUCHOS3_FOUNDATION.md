# TouchOS 3 — Foundation milestone

This milestone is intentionally incremental. It does not replace the proven v2.1 application loop or change the `main` branch.

## RP2040 dual-core design

The RP2040 has two Cortex-M0+ cores, not a hardware GPU. TouchOS 3 therefore treats Core 1 as a bounded graphics/compute worker rather than pretending it is a GPU:

- Core 0 remains the owner of the OS frame loop, input, apps, USB servicing, settings and display DMA.
- Core 1 initially handles one deterministic operation: clearing the RGB565 framebuffer in parallel with Core 0. The framebuffer is split into two non-overlapping halves; the FIFO acknowledgement is the ownership barrier before drawing continues.
- Core 1 does not access the display controller, FAT, USB, app state or HAL peripherals.
- The worker is synchronous at the public API boundary. No app can leave a job running into the next frame, and the simulator keeps a single-core implementation with identical output.

This is a low-risk first step, not a promise of doubled frame rate. Further jobs should be added only when they are bounded, measurable and own disjoint memory. JPEG decode and video prefetch are candidates, but require a deliberate buffer/ownership design first.

## Visual direction and Themes

The new Themes app exposes four restrained palettes: Graphite, Harbor, Plum and Sand. The selected palette is stored in the existing settings byte, so this change does not enlarge the settings record or invalidate existing user settings. The launcher background, selected carousel ring and page indicator use theme tokens.

The initial milestone uses solid-color palettes only. Arbitrary RGB editing and JPEG wallpapers are not enabled yet. A full RGB565 framebuffer is 115,200 bytes; the current firmware is already SRAM-constrained, so adding a second full-screen wallpaper buffer would be irresponsible without a measured memory map and a streaming/tile design.

## LVGL decision

LVGL is not pulled into this milestone. The current OS has a compact custom renderer, circular display layout and native app ABI. LVGL would introduce a second widget/layout model and draw-buffer requirements; it should be evaluated against actual free SRAM, flash size, frame time and the cost of adapting every existing app. The visual direction can borrow the clean hierarchy and motion discipline of watch operating systems without importing clock faces or time-centric navigation.

## Guardrails

- No changes to `main.c` or the stable `main` branch.
- Core 1 jobs must have bounded execution, explicit ownership and a completion barrier.
- USB MSC ownership rules and the single-threaded FAT implementation remain unchanged.
- No filesystem or display calls from Core 1.
- Keep simulator parity and Pico HAL syntax checks in CI.
- Do not delete legacy code until references and build/test coverage prove it is unused.

## Next engineering steps

1. Measure clear-only and full-frame timings on hardware before expanding the worker API.
2. Add a bounded job descriptor/queue for image decode or conversion, with explicit buffer ownership.
3. Add a custom RGB color picker and safe JPEG wallpaper pipeline using scanline/tile storage rather than another full framebuffer.
4. Review the full source for genuinely dead code with symbol/reference analysis; remove only verified dead paths.
5. Benchmark LVGL in a separate experiment branch before any integration decision.
