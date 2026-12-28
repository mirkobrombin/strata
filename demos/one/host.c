/* The tables of the game and the functions that the page calls. */
#include "memory.c"
#include "one.h"

static one_Scene scene;
static one_Stage stage;
static one_Clay clay;
static one_Paper paper;
static one_Point points[620000];
static uint32_t order[2400000], cells[8];
static float field[8], batch[2400], items[480000];
static one_Solid solids[3000];
static int32_t boxes[131072];
static uint8_t ground[512 * 512 * 72], half[256 * 256 * 36], quarter[128 * 128 * 18], levels[256];
static double heights[512 * 512];
static one_Land land = {ground, half, quarter, heights};
static void *game;

#define EXPORT(name) __attribute__((export_name(name)))

EXPORT("start") void start(void) {
    clay.Points = points;
    clay.Order = order;
    clay.Field = field;
    clay.Cells = cells;
    scene.Cells = boxes;
    scene.Batch = batch;
    scene.Solids = solids;
    scene.SolidRoom = 3000;
    paper.Items = items;
    game = one_start(&scene, &stage, &clay, &land, levels);
}
/* The page calls it until it returns one. */
EXPORT("load") double load(void) { return one_load(game, &scene, &clay); }
EXPORT("listen") int listen(void) { return one_listen(game); }
EXPORT("around") int around(void) { return one_around(game); }
EXPORT("tell") double tell(int deed) { return one_tell(game, deed); }
EXPORT("recall") void recall(int deed, double value) { one_recall(game, deed, value); }
EXPORT("watch") void watch(double x, double y, double z, double yaw, double pitch) { one_watch(game, x, y, z, yaw, pitch); }
EXPORT("where") double where(int which) { return which == 11 ? (double)scene.SolidCount : one_where(game, which); }
EXPORT("bring") void bring(double x, double y, double z, double force) { one_bring(game, x, y, z, force); }
EXPORT("fit") void fit(int w, int h, double share) { one_fit(&stage, w, h, share); }
EXPORT("mood") int mood(void) { return one_mood(game); }
EXPORT("press") void press(int key) { one_press(game, key); }
EXPORT("frame") void frame(double seconds, double side, double ahead, double turn, double look, int w, int h, double scale) {
    one_frame(game, &scene, &stage, &clay, &paper, seconds, side, ahead, turn, look, w, h, scale);
}
