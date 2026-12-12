#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <SDL2/SDL.h>

#define CAPACITY 8192u
_Static_assert(ATOMIC_INT_LOCK_FREE == 2, "audio indices require lock-free atomics");

typedef struct {
    int16_t left, right;
} Stereo;

static SDL_AudioDeviceID device;
static Stereo fifo[CAPACITY];
static atomic_uint written, consumed;
static uint64_t missing, dropped, delivered;
static unsigned peak;
static int started;

static void SDLCALL pull(void *context, Uint8 *stream, int length) {
    (void)context;
    unsigned read = atomic_load_explicit(&consumed, memory_order_relaxed);
    unsigned available = atomic_load_explicit(&written, memory_order_acquire) - read;
    unsigned frames = (unsigned)length / sizeof(Stereo);
    unsigned count = available < frames ? available : frames;
    unsigned index = read % CAPACITY;
    unsigned first = CAPACITY - index;
    if (first > count) first = count;
    SDL_memcpy(stream, fifo + index, first * sizeof(Stereo));
    SDL_memcpy(stream + first * sizeof(Stereo), fifo, (count - first) * sizeof(Stereo));
    SDL_memset(stream + count * sizeof(Stereo), 0, length - count * sizeof(Stereo));
    atomic_store_explicit(&consumed, read + count, memory_order_release);
    missing += frames - count;
    delivered += count;
}

int32_t strata_audio_open(void) {
    SDL_AudioSpec spec = { .freq = 48000, .format = AUDIO_S16SYS, .channels = 2,
                           .samples = 512, .callback = pull };
    if (SDL_InitSubSystem(SDL_INIT_AUDIO) == 0)
        device = SDL_OpenAudioDevice(NULL, 0, &spec, NULL, 0);
    if (!device) {
        fprintf(stderr, "Audio disabled: %s\n", SDL_GetError());
        return 0;
    }
    fprintf(stderr, "Audio driver %s\n", SDL_GetCurrentAudioDriver());
    return 1;
}

void strata_audio_push(int32_t left, int32_t right) {
    unsigned end = atomic_load_explicit(&written, memory_order_relaxed);
    unsigned depth = end - atomic_load_explicit(&consumed, memory_order_acquire);
    if (depth >= CAPACITY) {
        ++dropped;
        return;
    }
    fifo[end % CAPACITY] = (Stereo){(int16_t)left, (int16_t)right};
    atomic_store_explicit(&written, end + 1, memory_order_release);
    if (depth + 1 > peak) peak = depth + 1;
    if (!started && depth + 1 >= 4096) {
        started = 1;
        SDL_PauseAudioDevice(device, 0);
    }
}

void strata_audio_close(void) {
    if (!device) return;
    SDL_CloseAudioDevice(device);
    device = 0;
    fprintf(stderr, "Audio delivered=%llu missing=%llu dropped=%llu peak=%u\n",
            (unsigned long long)delivered, (unsigned long long)missing,
            (unsigned long long)dropped, peak);
}
