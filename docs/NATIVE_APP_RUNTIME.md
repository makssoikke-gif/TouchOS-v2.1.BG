# Native App Runtime — implementation notes

## Current source facts

The firmware is a cooperative frame-loop OS. Existing built-in apps use
enter/frame/leave callbacks and share the input_t structure. The main loop
runs at approximately 30 frames per second. The renderer writes to a global
RGB565 framebuffer. The HAL already exposes touch, IMU, timing, brightness,
USB servicing and display presentation.

The FAT layer is intentionally single-threaded and non-reentrant. It refuses
filesystem access while a USB host owns the drive (FAT_BUSY) and remounts
after USB handoff. Any future app filesystem API must preserve this rule.

The existing formatter creates top-level Docs, Media and Logs directories.
Apps is not currently created by the formatter.

## Why native loading needs a deliberate memory design

RP2040 is a Cortex-M0+ with 264 KiB SRAM and no MPU. A native application
runs with the same privilege as the OS. There is no hardware isolation:
bad pointers or unbounded loops can crash the firmware. A watchdog reset is
recovery, not a sandbox.

A loader cannot simply read an arbitrary ELF file and call its entry point.
ELF relocations, Thumb function pointers, static data, stack usage, C runtime
initialization and the location of the framebuffer all need defined handling.
A fixed-address flat image is possible, but only after the linker layout
reserves a verified RAM region and the firmware checks image bounds and ABI.

## Draft lifecycle

1. Validate file header, format version, image length and checksum.
2. Load into a reserved executable region.
3. Validate ABI version and entry points.
4. Call start once.
5. Call frame once per OS frame with input and bounded dt.
6. Call stop when returning to the launcher.

No application should own the main loop, call HAL internals directly, or
disable USB servicing. Filesystem calls must fail cleanly while USB owns
the volume.

## Not implemented yet

- Runtime loader and executable memory reservation
- Final .app container/header and checksum
- Stable, versioned ABI and complete graphics/input/IMU/filesystem API
- Apps folder creation and on-watch Apps browser
- Native app compiler/linker toolchain and reproducible .app packaging
- Runtime and SDK CI tests on the simulator

The SDK header under sdk/include is deliberately marked draft. It is an
API-shape sketch, not a compatibility promise. Do not compile deployable
apps against it yet.
