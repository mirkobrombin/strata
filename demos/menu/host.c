/* The tables of the game and the functions that the page calls. */
#include "memory.c"
#include "menu.h"

static menu_Scene scene;
static menu_Stage stage;
static menu_Clay clay;
static menu_Paper paper;
static menu_Point points[200000];
static uint32_t order[1200000], cells[8];
static float field[8], batch[2400], items[480000];
static int32_t boxes[131072];
static void *game;

#define EXPORT(name) __attribute__((export_name(name)))

EXPORT("start") void start(void) {
    clay.Points = points;
    clay.Order = order;
    clay.Field = field;
    clay.Cells = cells;
    scene.Cells = boxes;
    scene.Batch = batch;
    paper.Items = items;
    game = menu_start(&scene, &stage, &clay);
}
EXPORT("ready") int ready(void) { return menu_ready(&scene, &clay); }
EXPORT("fit") void fit(int w, int h, double share) { menu_fit(&stage, w, h, share); }
EXPORT("frame") void frame(double seconds, int w, int h, double scale) { menu_frame(game, &scene, &stage, &paper, seconds, w, h, scale); }
EXPORT("hand") int hand(int kind, double x, double y) { return menu_hand(game, kind, x, y); }
EXPORT("letter") void letter(int code) { menu_letter(game, code); }
EXPORT("take") int take_(int kind) { return menu_take(game, kind); }
EXPORT("step") void step(int which) { menu_step(game, which); }
EXPORT("writes") int writes(void) { return menu_writes(game); }
