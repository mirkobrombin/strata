/* The functions that a page calls. The state of each part stays with the program. */
#include "memory.c"
#include "tsunami.h"
#include "tsunami_page.h"

static tsunami_page_View view;
static tsunami_page_Stage stage;
static tsunami_page_Paper paper;
static float items[480000];
static double patches[1200];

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
EXPORT("correct") int correct(double *levels, size_t count, double latitude, double longitude, const uint8_t *fault, const uint8_t *speeds, int minutes, double step) { return tsunami_correct(levels, count, latitude, longitude, fault, speeds, minutes, step); }
EXPORT("measure") int measure(const double *computed, const double *record, size_t count, double *out) { return tsunami_measure(computed, record, count, out); }
/* Texts and files that the page copies and gives back with free. */
EXPORT("print") uint8_t *print(const double *numbers, size_t count) { return tsunami_print(numbers, count); }
EXPORT("draw") uint8_t *draw(const uint8_t *title, const uint8_t *name, const uint8_t *second_name, const double *record, const double *computed, const double *second, size_t count, double from, double to, double wide, double high, int dark) {
    return tsunami_draw(title, name, second_name, record, computed, second, count, from, to, wide, high, dark);
}
EXPORT("record") uint8_t *record(const uint8_t *heights, size_t heightsSize, const uint8_t *near, size_t nearSize, const uint8_t *fault, const uint8_t *stations, int minutes, int floods, int nested, const double *levels, size_t count) {
    return tsunami_record(heights, heightsSize, near, nearSize, fault, stations, minutes, floods, nested, levels, count);
}
EXPORT("netcdf") uint8_t *netcdf(int minutes, const float *highest, const float *arrival, double *size) { return tsunami_netcdf(minutes, highest, arrival, size); }

/* The globe. */
EXPORT("look") void look(int what, int dark) { paper.Items = items; view.Patches = patches; view.What = what; view.Dark = dark; }
EXPORT("heights") void heights(const int16_t *at, double west, double south, double size, int columns, int rows) { tsunami_page_heights(&paper, at, west, south, size, columns, rows); }
EXPORT("numbers") void numbers(const float *at, double size, int columns, int rows) { tsunami_page_field(&view, &paper, at, size, columns, rows); }
EXPORT("nothing") void nothing(void) { tsunami_page_nothing(&paper); }
EXPORT("rupture") int rupture(const uint8_t *fault) { return tsunami_page_rupture(&view, fault); }
EXPORT("frame") void frame(int wide, int high, double scale, double north, double east, double radius) { tsunami_page_frame(&view, &stage, &paper, wide, high, scale, north, east, radius); }
EXPORT("pin") void pin(double north, double east, double *out) { tsunami_page_pin(&view, north, east, out); }
EXPORT("under") int under(double x, double y, double *out) { return tsunami_page_under(&view, x, y, out); }
