/* The tables of the picture and the functions that the page calls. */
#include "memory.c"
#include "globe.h"

static globe_Stage stage;
static globe_Paper paper;
static float items[480000], values[360 * 180];
static short heights[360 * 180];

#define EXPORT(name) __attribute__((export_name(name)))

EXPORT("start") void start(void) { paper.Items = items; globe_start(&paper, values, heights); }
EXPORT("frame") void frame(int wide, int high, double scale, double north, double east, double size) { globe_frame(&stage, &paper, wide, high, scale, north, east, size); }
