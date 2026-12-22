#pragma once
/*
 * TouchOS Native App SDK — interface draft.
 * This is a design reference, not yet a stable binary ABI.
 */
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

#define TOUCHOS_APP_ABI_DRAFT 1u
#define TOUCHOS_SCREEN_WIDTH  240
#define TOUCHOS_SCREEN_HEIGHT 240

typedef struct {
    bool down, pressed, released, tap;
    uint8_t swipe; /* 0 none, 1 left, 2 right, 3 up, 4 down */
    int16_t x, y, start_x, start_y, dx, dy;
    uint32_t held_ms;
} touchos_input_t;

typedef struct {
    bool valid;
    float ax, ay, az;
    float gx, gy, gz;
    float temperature_c;
} touchos_imu_t;

typedef struct {
    uint32_t struct_size;
    uint32_t abi_version;
    uint32_t (*millis)(void);
    uint32_t (*random_u32)(void);
    bool (*read_imu)(touchos_imu_t *out);
    void (*clear)(uint16_t rgb565);
    void (*pixel)(int x, int y, uint16_t rgb565);
    void (*fill_rect)(int x, int y, int w, int h, uint16_t rgb565);
    void (*fill_circle)(int x, int y, int radius, uint16_t rgb565);
    void (*text)(int x, int y, const char *utf8, int scale, uint16_t fg);
} touchos_api_draft_t;

typedef struct {
    uint32_t struct_size;
    uint32_t abi_version;
    const char *name;
    uint16_t color;
    uint16_t reserved;
    bool (*start)(const touchos_api_draft_t *api);
    void (*frame)(const touchos_input_t *input, float dt_seconds);
    void (*stop)(void);
} touchos_app_draft_t;

#ifdef __cplusplus
}
#endif
