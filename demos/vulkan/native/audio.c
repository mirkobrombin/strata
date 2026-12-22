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
static SDL_Thread *producer;
static atomic_uint closing, queued, applied;
static unsigned lost;

typedef struct {
    double a, b, c, d;
    uint64_t event;
    int32_t value;
} Control;
static Control updates[128];

void strata_audio_control(double a, double b, double c, double d, uint64_t event, int32_t value) {
    unsigned end = atomic_load_explicit(&queued, memory_order_relaxed);
    unsigned start = atomic_load_explicit(&applied, memory_order_acquire);
    if (end - start == 128) {
        ++lost;
        return;
    }
    updates[end % 128] = (Control){a,b,c,d,event,value};
    atomic_store_explicit(&queued, end + 1, memory_order_release);
}

int32_t strata_audio_next(double *a, double *b, double *c, double *d, uint64_t *event, int32_t *value) {
    unsigned start = atomic_load_explicit(&applied, memory_order_relaxed);
    if (start == atomic_load_explicit(&queued, memory_order_acquire)) return 0;
    Control u = updates[start % 128];
    *a = u.a;
    *b = u.b;
    *c = u.c;
    *d = u.d;
    *event = u.event;
    *value = u.value;
    atomic_store_explicit(&applied, start + 1, memory_order_release);
    return 1;
}

int32_t strata_audio_demand(void) {
    while (!atomic_load_explicit(&closing, memory_order_acquire)) {
        unsigned end = atomic_load_explicit(&written, memory_order_relaxed);
        if (end - atomic_load_explicit(&consumed, memory_order_acquire) < 2048) return 1;
        SDL_Delay(1);
    }
    return 0;
}

static int32_t scene;
extern void strata_audio_worker(int32_t scene);
static int SDLCALL mix(void *unused) {
    (void)unused;
    strata_audio_worker(scene);
    return 0;
}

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

int32_t strata_audio_open(int32_t mode) {
    scene = mode;
    SDL_AudioSpec spec = { .freq = 48000, .format = AUDIO_S16SYS, .channels = 2,
                           .samples = 512, .callback = pull };
    if (SDL_InitSubSystem(SDL_INIT_AUDIO) == 0)
        device = SDL_OpenAudioDevice(NULL, 0, &spec, NULL, 0);
    if (!device) {
        fprintf(stderr, "Audio disabled: %s\n", SDL_GetError());
        return 0;
    }
    producer = SDL_CreateThread(mix, "strata-audio", NULL);
    if (!producer) {
        SDL_CloseAudioDevice(device);
        device = 0;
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
    if (!started && depth + 1 >= 2048) {
        started = 1;
        SDL_PauseAudioDevice(device, 0);
    }
}

void strata_audio_close(void) {
    if (!device) return;
    atomic_store_explicit(&closing, 1, memory_order_release);
    SDL_WaitThread(producer, NULL);
    SDL_CloseAudioDevice(device);
    fprintf(stderr, "Audio lost controls=%u\n", lost);
    device = 0;
    fprintf(stderr, "Audio delivered=%llu missing=%llu dropped=%llu peak=%u\n",
            (unsigned long long)delivered, (unsigned long long)missing,
            (unsigned long long)dropped, peak);
}
