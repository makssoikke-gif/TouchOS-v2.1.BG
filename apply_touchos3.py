#!/usr/bin/env python3
"""Apply the TouchOS 3 foundation to an extracted TouchOS-v2.1.BG source tree."""
from pathlib import Path
import shutil
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: apply_touchos3.py <project-dir>")
root = Path(sys.argv[1]).resolve()

def edit(rel, replacements):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    for old, new in replacements:
        count = s.count(old)
        if count != 1:
            raise SystemExit(f"{rel}: expected one occurrence, found {count}: {old[:80]!r}")
        s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")

edit("CMakeLists.txt", [
    ("    src/app_myapps.c\n", "    src/app_myapps.c\n    src/app_themes.c\n"),
    ("    pico_stdlib\n", "    pico_stdlib\n    pico_multicore\n"),
])
edit("src/hal.h", [
    ("void     hal_display_mirror(bool mirrored);  /* horizontal flip of the picture (MADCTL MX); takes effect on the next frame */\n",
     "void     hal_display_mirror(bool mirrored);  /* horizontal flip of the picture (MADCTL MX); takes effect on the next frame */\nvoid     hal_fb_clear_parallel(uint16_t rgb565); /* clear framebuffer using both RP2040 cores when available */\n")
])
edit("src/hal_pico.c", [
    ('#include "hardware/sync.h"\n', '#include "hardware/sync.h"\n#include "pico/multicore.h"\n'),
    ("/* ============================================================== LCD (GC9A01) */\n", """/* Core 1 is a bounded pixel-fill worker. It owns no peripherals or OS state. */
#define CORE1_CLEAR_CMD 0xC1EA0000u
#define CORE1_CLEAR_ACK 0xACCE5501u
static void render_core1(void)
{
    for (;;) {
        uint32_t cmd = multicore_fifo_pop_blocking();
        if ((cmd & 0xFFFF0000u) == CORE1_CLEAR_CMD) {
            uint16_t c = (uint16_t)cmd;
            uint32_t v = ((uint32_t)c << 16) | c;
            uint32_t *p = (uint32_t *)&hal_fb[(SCR_W * SCR_H) / 2];
            for (int i = 0; i < (SCR_W * SCR_H) / 4; ++i) p[i] = v;
            __sync_synchronize();
            multicore_fifo_push_blocking(CORE1_CLEAR_ACK);
        }
    }
}

/* Core 0 fills the first half while Core 1 fills the second half. */
void hal_fb_clear_parallel(uint16_t c)
{
    multicore_fifo_push_blocking(CORE1_CLEAR_CMD | c);
    uint32_t v = ((uint32_t)c << 16) | c;
    uint32_t *p = (uint32_t *)hal_fb;
    for (int i = 0; i < (SCR_W * SCR_H) / 4; ++i) p[i] = v;
    (void)multicore_fifo_pop_blocking();
}

/* ============================================================== LCD (GC9A01) */
"""),
    ("    usb_msc_init();\n}", "    usb_msc_init();\n    multicore_launch_core1(render_core1);\n}"),
])
edit("src/gfx.c", [
    ("    uint32_t v = ((uint32_t)c << 16) | c;\n    uint32_t *p = (uint32_t *)FB;\n    for (int i = 0; i < SCR_W * SCR_H / 2; i++) p[i] = v;",
     "    hal_fb_clear_parallel(c);"),
])
edit("src/os.h", [
    ("    uint8_t  pad;\n", "    uint8_t  theme_id;       /* selected built-in colour theme, 0..3 */\n"),
    ("int         os_battery_pct(void);\n", "int         os_battery_pct(void);\nuint16_t    os_theme_bg(void);\nuint16_t    os_theme_panel(void);\nuint16_t    os_theme_accent(void);\nuint16_t    os_theme_muted(void);\nconst char *os_theme_name(void);\nvoid        os_theme_set(uint8_t id);\n"),
    ("app_settings, app_myapps;", "app_settings, app_myapps, app_themes;"),
])
edit("src/os.c", [
    ("const char *os_tr(const char *en, const char *ru) { return cfg.lang ? ru : en; }\n", """const char *os_tr(const char *en, const char *ru) { return cfg.lang ? ru : en; }

typedef struct { uint16_t bg, panel, accent, muted; const char *en, *ru; } theme_t;
static const theme_t themes[] = {
    { RGB(13, 16, 20), RGB(31, 37, 43), RGB(218, 164, 92), RGB(119, 130, 139), "Graphite", "Графит" },
    { RGB(10, 19, 28), RGB(24, 42, 55), RGB(75, 190, 174), RGB(105, 139, 151), "Harbor", "Гавань" },
    { RGB(22, 16, 28), RGB(43, 31, 52), RGB(191, 139, 220), RGB(139, 119, 151), "Plum", "Слива" },
    { RGB(24, 21, 17), RGB(48, 39, 28), RGB(224, 190, 112), RGB(145, 130, 105), "Sand", "Песок" },
};
static const theme_t *active_theme(void) { return &themes[cfg.theme_id < 4 ? cfg.theme_id : 0]; }
uint16_t os_theme_bg(void) { return active_theme()->bg; }
uint16_t os_theme_panel(void) { return active_theme()->panel; }
uint16_t os_theme_accent(void) { return active_theme()->accent; }
uint16_t os_theme_muted(void) { return active_theme()->muted; }
const char *os_theme_name(void) { return cfg.lang ? active_theme()->ru : active_theme()->en; }
void os_theme_set(uint8_t id) { cfg.theme_id = (uint8_t)(id % 4u); os_save(); }
"""),
    ("&app_flashlight, &app_paint, &app_snake, &app_2048, &app_flap, &app_tilt, &app_settings,",
     "&app_flashlight, &app_paint, &app_snake, &app_2048, &app_flap, &app_tilt, &app_settings, &app_themes,"),
    ("    gfx_clear(C_BG);\n\n    draw_status();", "    gfx_clear(os_theme_bg());\n\n    draw_status();"),
    ("if (!centre) col = gfx_mix(col, C_BG, 150);", "if (!centre) col = gfx_mix(col, os_theme_bg(), 150);"),
    ("gfx_ring(x, CY + 4, r + 5, r + 3, gfx_mix(a->color, C_BG, 120));",
     "gfx_ring(x, CY + 4, r + 5, r + 3, gfx_mix(os_theme_accent(), os_theme_bg(), 120));"),
    ("i == lau_index ? C_WHITE : C_GRAY);", "i == lau_index ? os_theme_accent() : os_theme_muted());"),
    ("    cfg.battery_hysteresis = cfg.battery_hysteresis ? 1 : 0;", "    cfg.battery_hysteresis = cfg.battery_hysteresis ? 1 : 0;\n    if (cfg.theme_id > 3) cfg.theme_id = 0;"),
])
edit("sim/hal_sim.c", [
    ("void hal_present(void) { sim_presents++; }", "void hal_fb_clear_parallel(uint16_t c) { for (int i = 0; i < SCR_W * SCR_H; ++i) hal_fb[i] = c; }\nvoid hal_present(void) { sim_presents++; }"),
])
for rel in ("sim/build.sh", "sim/test_logic_main.sh"):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    if s.count("src/app_myapps.c") != 1:
        raise SystemExit(f"{rel}: expected one app source list")
    p.write_text(s.replace("src/app_myapps.c", "src/app_myapps.c src/app_themes.c", 1), encoding="utf-8")

p = root / "sim/test_logic.c"
s = p.read_text(encoding="utf-8")
old = "    os_init();\n    hal_imu_t d;"
new = "    os_init();\n    assert(os_app_index(\\"Themes\\") >= 0);\n    os_theme_set(2);\n    assert(os_cfg()->theme_id == 2 && os_theme_bg() != 0);\n    os_theme_set(0);\n    hal_imu_t d;"
if s.count(old) != 1:
    raise SystemExit("sim/test_logic.c: test insertion point changed")
p.write_text(s.replace(old, new, 1), encoding="utf-8")

stub = root / "sim/pico_stubs/pico/multicore.h"
stub.parent.mkdir(parents=True, exist_ok=True)
stub.write_text("#pragma once\n#include <stdint.h>\nvoid multicore_launch_core1(void (*entry)(void));\nvoid multicore_fifo_push_blocking(uint32_t value);\nuint32_t multicore_fifo_pop_blocking(void);\n", encoding="utf-8")
overlay = Path(__file__).resolve().parent
shutil.copyfile(overlay / "touchos3/app_themes.c", root / "src/app_themes.c")
shutil.copyfile(overlay / "touchos3/TOUCHOS3_FOUNDATION.md", root / "docs/TOUCHOS3_FOUNDATION.md")
print("TouchOS 3 foundation applied")
