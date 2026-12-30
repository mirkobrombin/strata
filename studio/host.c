/* The tables of the studio and the functions that the page calls. */
#include "memory.c"
#include "studio.h"

static studio_Studio studio;
static studio_Project past[40];
static studio_Scene scene;
static studio_Stage stage;
static studio_Clay clay;
/* A film in code may need more room than the editor does. */
#ifndef POINTS
#define POINTS 400000
#endif
#ifndef SOLIDS
#define SOLIDS 4000
#endif
static studio_Point points[POINTS];
static studio_Solid solids[SOLIDS];
static studio_Line line;
#ifndef ORDER
#define ORDER 1200000
#endif
static uint32_t order[ORDER], cells[1 << 22], corners[400000];
static double places[360000];
static float field[1 << 22], batch[2400], paper[480000];
static int32_t boxes[131072];
static char text[1 << 20];
static int32_t end, at;

/* A film in code can take the place of these, see demos/holdon/edit. A game in code defines GAME too. */
#ifndef GAME
double studio_reel_spot(int32_t which, int32_t what) { return 0; }
void studio_reel_put(int32_t which, double x, double y, double z, double turn, int32_t hidden) {}
#endif
#ifndef REEL
void studio_reel_play(studio_Scene *s, double time) {}
double studio_reel_shot(int32_t which) { return 0; }
double studio_reel_reach(int32_t which) { return 0; }
int32_t studio_reel_letter(int32_t kind, int32_t which, int32_t at) { return 0; }
#endif

#define EXPORT(name) __attribute__((export_name(name)))

void studio_copy(studio_Project *to, const studio_Project *from) { __builtin_memmove(to, from, sizeof *to); }

static void put(int c) { if (end < (int32_t)sizeof text) text[end++] = (char)c; }
void studio_put_code(int32_t c) {
    if (c < 128) { put(c); return; }
    if (c < 2048) { put(192 | c >> 6); put(128 | (c & 63)); return; }
    if (c < 65536) { put(224 | c >> 12); put(128 | (c >> 6 & 63)); put(128 | (c & 63)); return; }
    put(240 | c >> 18); put(128 | (c >> 12 & 63)); put(128 | (c >> 6 & 63)); put(128 | (c & 63));
}
static int more(void) { return at < end ? (unsigned char)text[at++] & 63 : 0; }
int32_t studio_next_code(void) {
    if (at >= end) return 0;
    int c = (unsigned char)text[at++];
    if (c == 0) return 32;
    if (c < 128) return c;
    if (c < 224) return (c & 31) << 6 | more();
    if (c < 240) { int a = more(), b = more(); return (c & 15) << 12 | a << 6 | b; }
    int a = more(), b = more(), d = more();
    return (c & 7) << 18 | a << 12 | b << 6 | d;
}

EXPORT("start") void start(int size) {
    clay.Points = points;
    clay.Order = order;
    clay.Room = sizeof order / sizeof *order;
    clay.Field = field;
    clay.Cells = cells;
    scene.Cells = boxes;
    scene.Batch = batch;
    scene.Solids = solids;
    scene.SolidRoom = SOLIDS;
    studio.Past = past;
    studio.Moulds.Points = places;
    studio.Moulds.Order = corners;
    studio.Kit.Paper.Items = paper;
    studio_start(&studio, &scene, &stage, &clay, size);
}
EXPORT("size") void size(double w, double h, double scale, double share) { studio_size(&studio, w, h, scale, share); }
EXPORT("frame") void frame(double seconds) { studio_frame(&studio, &scene, &stage, seconds); }
EXPORT("hand") void hand(double x, double y) { studio_hand(&studio, x, y); }
EXPORT("land") void land(double x, double y, int touch) { studio_land(&studio, x, y, touch); }
EXPORT("press") void press(int which, int down, int twice) { studio_press(&studio, which, down, twice); }
EXPORT("wheel") void wheel(double by) { studio_wheel(&studio, by); }
EXPORT("pinch") void pinch(double x, double y, double closer) { studio_pinch(&studio, &scene, x, y, closer); }
EXPORT("letter") void letter(int code) { studio_letter(&studio, code); }
EXPORT("strike") int strike(int kind) { return studio_strike(&studio, kind); }
EXPORT("held") void held(int shift, int command, int alt) { studio_held(&studio, shift, command, alt); }
EXPORT("fly") void fly(int which, int down) { studio_fly(&studio, which, down); }
EXPORT("key") void key(int which) { studio_key(&studio, which); }
EXPORT("move") void move(double x, double y, double turn, double lift, int jump) { studio_move(&studio, x, y, turn, lift, jump); }
EXPORT("shoot") void shoot(void) { studio_shoot(&studio, &scene); }
EXPORT("film") void film(void) { studio_film(&studio); }
EXPORT("alone") void alone(void) { studio_alone(&studio); }
EXPORT("wish") int wish(void) { return studio_wish(&studio); }
#ifdef GAME
/* What a game in code reads of a thing: 26 numbers, see studio_row. Returns nothing after the last thing. */
static double numbers[32];
EXPORT("row") double *row(int which) { return studio_row(&studio, which, numbers) ? numbers : 0; }
#endif
EXPORT("tell") double tell(int what) { return studio_tell(&studio, what); }
EXPORT("told") void told(int which) { studio_told(&studio, which); }
/* The text of a project lies at `text`. Saving returns how long it is, and loading takes that length. */
EXPORT("text") char *whole(void) { return text; }
EXPORT("save") int save(void) { end = 0; studio_save(&studio); return end; }
EXPORT("load") int load(int length) { end = length < (int)sizeof text ? length : (int)sizeof text; at = 0; return studio_load(&studio, &line); }
