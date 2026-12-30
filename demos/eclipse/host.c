/* The tables of the picture and the functions that the page calls. */
#include "memory.c"
#include "eclipse.h"

static eclipse_Stage stage;
static eclipse_Paper paper;
static float items[480000];
static void *show;

#define EXPORT(name) __attribute__((export_name(name)))

EXPORT("start") void start(void) { paper.Items = items; show = eclipse_start(); }
/* Room for a file of the page, which gives it back with free. */
EXPORT("lend") void *lend(int bytes) { return malloc(bytes); }
EXPORT("open") int open(const double *numbers, int count) { return eclipse_open(show, numbers, count); }
EXPORT("work") double work(void) { return eclipse_work(show); }
EXPORT("time") void at(double time) { eclipse_time(show, time); }
EXPORT("place") void place(double north, double east) { eclipse_place(show, north, east); }
EXPORT("pick") int pick(double x, double y) { return eclipse_pick(show, x, y); }
EXPORT("look") void look(double north, double east, double by) { eclipse_look(show, north, east, by); }
EXPORT("reset") void reset(void) { eclipse_reset(show); }
EXPORT("tell") double tell(int which) { return eclipse_tell(show, which); }
EXPORT("frame") void frame(double seconds, int wide, int high, double scale) { eclipse_frame(show, &stage, &paper, seconds, wide, high, scale); }
/* The text of a file for the reader. The page copies it and gives it back. */
EXPORT("save") unsigned char *save(int which, double wide) { return eclipse_save(show, which, wide); }
EXPORT("free") void give(void *block) { free(block); }
