/* Themes: restrained colour palettes for the launcher and system accents. */
#include "os.h"

static void enter(void) {}
static void leave(void) {}

static void frame(const input_t *in, float dt)
{
    (void)dt;
    if (in->tap) {
        if (in->y >= 64 && in->y < 184) {
            int row = (in->y - 64) / 30;
            if (row >= 0 && row < 4) os_theme_set((uint8_t)row);
        }
        if (in->x < 48 && in->y < 48) os_home();
    }

    gfx_clear(os_theme_bg());
    gfx_text_c(CX, 15, TT("Themes", "Темы"), 2, C_WHITE);
    gfx_text_c(CX, 39, TT("SYSTEM PALETTE", "ПАЛИТРА СИСТЕМЫ"), 1, os_theme_muted());

    static const char *const en[] = { "Graphite", "Harbor", "Plum", "Sand" };
    static const char *const ru[] = { "Графит", "Гавань", "Слива", "Песок" };
    static const uint16_t swatch[] = { RGB(218,164,92), RGB(75,190,174), RGB(191,139,220), RGB(224,190,112) };
    for (int i = 0; i < 4; ++i) {
        int y = 66 + i * 31;
        bool selected = os_cfg()->theme_id == (uint8_t)i;
        gfx_fill_rrect(35, y, 170, 26, 7, selected ? os_theme_panel() : C_DGRAY);
        gfx_fill_circle(49, y + 13, 7, swatch[i]);
        gfx_text(64, y + 5, os_cfg()->lang ? ru[i] : en[i], 1, selected ? C_WHITE : C_LGRAY, GFX_TRANSPARENT);
        if (selected) gfx_text(180, y + 5, "OK", 1, os_theme_accent(), GFX_TRANSPARENT);
    }
    gfx_fill_rrect(34, 202, 172, 22, 7, os_theme_panel());
    gfx_text_c(CX, 205, TT("Accent preview", "Цвет акцента"), 1, os_theme_accent());
    gfx_text_c(CX, 229, TT("Tap a palette", "Нажми на палитру"), 1, os_theme_muted());
}

static void icon(int cx, int cy)
{
    gfx_fill_circle(cx, cy, 22, RGB(46, 49, 54));
    gfx_fill_circle(cx - 8, cy, 7, RGB(218,164,92));
    gfx_fill_circle(cx + 8, cy - 7, 7, RGB(75,190,174));
    gfx_fill_circle(cx + 8, cy + 8, 7, RGB(191,139,220));
}

const app_t app_themes = { "Themes", "Темы", RGB(218,164,92), 0, icon, enter, frame, leave };
