/* The tables of the carousel and the functions that the page calls. */
#include "memory.c"
#include "carousel.h"

static carousel_Scene scene;
static carousel_Stage stage;
static carousel_Clay clay;
static carousel_Point points[60000];
static uint32_t order[240000], cells[2000000];
static float field[2000000], batch[4000 * 36];
static carousel_Solid solids[8000];
static int32_t boxes[131072];
static void *hall;

#define EXPORT(name) __attribute__((export_name(name)))

EXPORT("start") void start(void) {
    clay.Points = points;
    clay.Order = order;
    clay.Field = field;
    clay.Cells = cells;
    scene.Cells = boxes;
    scene.Batch = batch;
    scene.BatchRoom = 4000;
    scene.Solids = solids;
    scene.SolidRoom = 8000;
    hall = carousel_start(&scene, &stage, &clay);
}
EXPORT("fit") void fit(int w, int h, double share) { carousel_fit(&stage, w, h, share); }
EXPORT("choose") void choose(int effect) { carousel_choose(hall, effect); }
EXPORT("dress") void dress(int theme) { carousel_dress(hall, theme); }
EXPORT("turn") void turn(double by, int held) { carousel_turn(hall, by, held); }
EXPORT("calm") void calm(void) { carousel_calm(hall); }
EXPORT("point") int point(double x, double y) { return carousel_point(hall, x, y); }
EXPORT("down") int down(double x, double y) { return carousel_down(hall, x, y); }
EXPORT("pull") void pull(double x, double y) { carousel_pull(hall, x, y); }
EXPORT("up") void up(double x, double y, int was) { carousel_up(hall, x, y, was); }
EXPORT("key") int key(int which) { return carousel_key(hall, which); }
EXPORT("spell") int spell(int at) { return carousel_spell(hall, at); }
EXPORT("play") void play(void) { carousel_play(hall); }
EXPORT("tell") double tell(int which) { return carousel_tell(hall, which); }
EXPORT("step") int step(double aspect, double seconds) { return carousel_step(hall, aspect, seconds); }
EXPORT("draw") void draw(void) { carousel_draw(hall, &scene, &stage); }
