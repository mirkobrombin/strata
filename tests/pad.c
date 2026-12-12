#include <assert.h>
#include "../engine/vulkan/native/window.c"

void strata_audio_close(void) {}

static int32_t down, edge, x, y, brake, throttle;

static void poll(void) {
    uint32_t held, pressed;
    SDL_Delay(20);
    assert(strata_controls(&held, &pressed, &down, &edge, &x, &y, &brake, &throttle) == 0);
}

int main(void) {
    assert(SDL_Init(SDL_INIT_VIDEO | SDL_INIT_GAMECONTROLLER) == 0);
    window = SDL_CreateWindow("Input test", 0, 0, 320, 240, SDL_WINDOW_SHOWN);
    assert(window);
    SDL_Surface *surface = SDL_GetWindowSurface(window);
    assert(surface);
    assert(SDL_FillRect(surface, NULL, 0) == 0);
    assert(SDL_UpdateWindowSurface(window) == 0);
    for (int i = 0; i < 80 && SDL_GetKeyboardFocus() != window; ++i) poll();
    assert(SDL_GetKeyboardFocus() == window);
    for (int pass = 0; pass < 2; ++pass) {
        int pad = SDL_JoystickAttachVirtual(SDL_JOYSTICK_TYPE_GAMECONTROLLER, 6, 15, 0);
        assert(pad >= 0);
        SDL_Joystick *js = SDL_JoystickOpen(pad);
        assert(js);
        poll();
        assert(controller && controller_id == SDL_JoystickInstanceID(js));
        assert(!SDL_JoystickSetVirtualAxis(js, SDL_CONTROLLER_AXIS_LEFTX, -18784));
        assert(!SDL_JoystickSetVirtualAxis(js, SDL_CONTROLLER_AXIS_TRIGGERRIGHT, 32767));
        assert(!SDL_JoystickSetVirtualButton(js, SDL_CONTROLLER_BUTTON_RIGHTSHOULDER, 1));
        poll();
        printf("connect %d x=%d throttle=%d buttons=%d edges=%d\n", pass, x, throttle, down, edge);
        fflush(stdout);
        assert(x == -18784 && throttle == 32767 && down == 1024 && edge == 1024);
        poll();
        assert(down == 1024 && !edge);
        SDL_JoystickClose(js);
        assert(!SDL_JoystickDetachVirtual(pad));
        poll();
        assert(!controller && !down && !edge && !x && !y && !brake && !throttle);
    }
    strata_shutdown(VK_NULL_HANDLE);
    return 0;
}
