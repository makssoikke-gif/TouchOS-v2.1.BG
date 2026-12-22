/*
 * TouchOS native app example — interface illustration only.
 * It cannot yet be built into a runnable .app file because the firmware
 * loader, final ABI and linker layout are still under development.
 */
#include "touchos_app.h"

static const touchos_api_draft_t *g_api;

static bool hello_start(const touchos_api_draft_t *api)
{
    if (!api || api->abi_version != TOUCHOS_APP_ABI_DRAFT) return false;
    g_api = api;
    return true;
}

static void hello_frame(const touchos_input_t *input, float dt)
{
    (void)dt;
    if (!g_api) return;
    g_api->clear(0x1082);
    g_api->fill_circle(120, 94, 38, 0x07FF);
    g_api->text(80, 151, "HELLO", 2, 0xFFFF);
    if (input && input->tap) {
        g_api->fill_rect(45, 184, 150, 22, 0xF800);
        g_api->text(57, 187, "TOUCH!", 1, 0xFFFF);
    }
}

static void hello_stop(void)
{
    g_api = 0;
}

const touchos_app_draft_t touchos_app = {
    sizeof(touchos_app_draft_t),
    TOUCHOS_APP_ABI_DRAFT,
    "Hello TouchOS",
    0x07FF,
    0,
    hello_start,
    hello_frame,
    hello_stop
};
