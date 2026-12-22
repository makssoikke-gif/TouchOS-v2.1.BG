TouchOS Native Apps — developer notes
=====================================

STATUS: SDK interface draft. This file describes the planned app contract;
it does NOT mean this firmware build can already launch .app files.

Apps will live in the Apps folder on the watch's FAT drive. The folder is
intended to be created automatically by the firmware formatter. Applications
will use the .app extension and be selected in the on-watch Apps browser.

Target hardware:
- RP2040, ARM Cortex-M0+, Thumb instruction set
- 240 x 240 RGB565 display
- CST816S touch controller
- QMI8658 accelerometer/gyroscope
- 8 MiB FAT16 data volume shared with USB mass storage

Important limitations:
A native app is machine code, not a sandboxed script. The RP2040 has no
memory-protection unit, so a faulty or malicious app can overwrite system
memory, hang the device, or corrupt data. Only run apps whose source you
trust. Do not assume that an app can be safely interrupted.

The final .app file format, load address, memory budget and stable ABI are
not yet frozen. Do not invent a binary header or use a random linker address.
Those details must match the runtime shipped in the firmware.

For now, use this document as context for planning an app, not as a claim
that the runtime is installed. Check the Native App Runtime design notes
before compiling anything. The example source is an API-shape illustration.
