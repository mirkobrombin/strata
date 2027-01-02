/* The tables of the demo and the functions that the page calls. */
#include "memory.c"
#include "keys.h"

static float left[128], right[128], facts[200];
static uint8_t words[1 << 19];
static void *desk;

static keys_Scene scene;
static keys_Stage stage;
static keys_Clay clay;
static keys_Paper paper;
static keys_Point points[60000];
static uint32_t order[240000], cells[400000];
static float field[400000], batch[4000 * 36], items[480000];
static keys_Solid solids[2000];
static int32_t boxes[131072];
static void *game;

#define EXPORT(name) __attribute__((export_name(name)))

/* Where the sound is made. */
EXPORT("desk_start") void desk_start(double rate) { desk = keys_desk_start(rate); }
EXPORT("desk_do") void desk_do(int wish, double a, double b, double c) { keys_desk_do(desk, wish, a, b, c); }
EXPORT("desk_make") int desk_make(int samples) { return keys_desk_make(desk, samples, left, right); }
EXPORT("desk_left") float *desk_left(void) { return left; }
EXPORT("desk_right") float *desk_right(void) { return right; }
EXPORT("desk_report") float *desk_report(void) { keys_desk_report(desk, facts); return facts; }
EXPORT("desk_keep") int desk_keep(void) { return keys_desk_keep(desk, words, sizeof words); }
EXPORT("desk_load") int desk_load(int many) { return keys_desk_load(desk, words, many); }
EXPORT("desk_end") double desk_end(void) { return keys_desk_end(desk); }
EXPORT("words") uint8_t *words_(void) { return words; }

/* What is seen and touched. */
EXPORT("start") void start(void) {
    clay.Points = points;
    clay.Order = order;
    clay.Field = field;
    clay.Cells = cells;
    scene.Cells = boxes;
    scene.Batch = batch;
    scene.BatchRoom = 4000;
    scene.Solids = solids;
    scene.SolidRoom = 2000;
    paper.Items = items;
    game = keys_start(&scene, &stage, &clay);
}
EXPORT("ready") int ready(void) { return keys_ready(&scene, &clay); }
EXPORT("fit") void fit(int w, int h, double share) { keys_fit(&stage, w, h, share); }
EXPORT("size") void size(double wide, double high, int compact, int calm) { keys_size(game, wide, high, compact, calm); }
EXPORT("frame") void frame(double seconds, int w, int h) { keys_frame(game, &scene, &stage, &paper, seconds, w, h); }
EXPORT("find") int find(double x, double y) { return keys_find(game, x, y); }
EXPORT("hard") double hard(void) { return keys_hard(game); }
EXPORT("hold") void hold(int mark) { keys_hold(game, mark); }
EXPORT("lean") void lean(double x, double y) { keys_lean(game, x, y); }
EXPORT("slide") void slide(double by, int there) { keys_slide(game, by, there); }
EXPORT("hand") int hand(int kind, double x, double y) { return keys_hand(game, kind, x, y); }
EXPORT("letter") void letter(int code) { keys_letter(game, code); }
EXPORT("take") int take_(int kind) { return keys_take(game, kind); }
EXPORT("name") void name(int key) { keys_name(game, key); }
EXPORT("focus") int focus(void) { return keys_focus(game); }
EXPORT("spell") int spell(int at) { return keys_spell(game, at); }
EXPORT("facts") float *facts_(void) { return facts; }
EXPORT("heed") void heed(int whole) { keys_heed(game, facts, whole); }
EXPORT("song") int song(int many) { return keys_song(game, words, many); }
EXPORT("set") void set(int kind, double value) { keys_set(game, kind, value); }
