/* The tables of the picture and the functions that the page calls. */
#include "memory.c"
#include "apophis.h"

static apophis_Stage stage;
static apophis_Paper paper;
static float items[480000];
static double known[7 * 1000];
static void *show;

#define EXPORT(name) __attribute__((export_name(name)))

/* The page writes the rows of horizons.csv here before it starts. */
EXPORT("known") double *places(void) { return known; }
EXPORT("start") void start(int rows) {
    paper.Items = items;
    show = apophis_start(known, rows);
}
/* Room for a file of the page, which gives it back with free. */
EXPORT("lend") void *lend(int bytes) { return malloc(bytes); }
EXPORT("open") int open(const double *numbers, int count) { return apophis_open(show, numbers, count); }
EXPORT("work") double work(void) { return apophis_work(show); }
EXPORT("time") void at(double time) { apophis_time(show, time); }
EXPORT("look") void look(double turn, double lift, double by, int earth) { apophis_look(show, turn, lift, by, earth); }
EXPORT("reset") void reset(void) { apophis_reset(show); }
EXPORT("tell") double tell(int which) { return apophis_tell(show, which); }
EXPORT("frame") void frame(double seconds, int wide, int high, double scale) { apophis_frame(show, &stage, &paper, seconds, wide, high, scale); }
/* The text of a file for the reader. The page copies it and gives it back. */
EXPORT("save") unsigned char *save(int which, double wide) { return apophis_save(show, which, wide); }
EXPORT("free") void give(void *block) { free(block); }
