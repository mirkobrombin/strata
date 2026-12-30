/* The functions that a page calls. The state of each part stays with the program. */
#include "memory.c"
#include "tsunami.h"

#define EXPORT(name) __attribute__((export_name(name)))

/* Room for files and tables that the page writes, and for what it reads. */
EXPORT("room") void *room(size_t size) { return malloc(size); }
EXPORT("free") void give(void *block) { free(block); }

EXPORT("open") void *open(const uint8_t *heights, size_t heightsSize, const uint8_t *near, size_t nearSize, const uint8_t *fault, int minutes, int floods, int nested, int which, int parts) {
    return tsunami_open(heights, heightsSize, near, nearSize, fault, minutes, floods, nested, which, parts);
}
EXPORT("close") void end(void *at) { tsunami_close(at); }
EXPORT("tell") double tell(void *at, int which) { return tsunami_tell(at, which); }
EXPORT("edge") double *edge(void *at) { return tsunami_edge(at); }
EXPORT("give") void hand(void *at, int north) { tsunami_give(at, north); }
EXPORT("take") void take(void *at, int north) { tsunami_take(at, north); }
EXPORT("advance") void advance(void *at) { tsunami_advance(at); }
EXPORT("watch") void watch(void *at, double minute) { tsunami_watch(at, minute); }
EXPORT("level") double level(void *at, double latitude, double longitude) { return tsunami_level(at, latitude, longitude); }
EXPORT("field") void field(void *at, int which, float *out) { tsunami_field(at, which, out); }
