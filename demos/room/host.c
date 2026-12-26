/* The tables of the room and the functions that the page calls. */
#include "memory.c"
#include "room.h"

static room_Scene scene;
static room_Stage stage;
static room_Clay clay;
static room_Visit visit;
static room_Point points[200000];
static uint32_t order[1200000], cells[4194304];
static float field[4194304], batch[2400];
static int32_t boxes[131072];

#define EXPORT(name) __attribute__((export_name(name)))

EXPORT("start") void start(void) {
    clay.Points = points;
    clay.Order = order;
    clay.Field = field;
    clay.Cells = cells;
    scene.Cells = boxes;
    scene.Batch = batch;
    room_start(&scene, &stage, &clay, &visit);
}
EXPORT("ready") int ready(void) { return room_ready(&scene, &clay); }
EXPORT("fit") void fit(int w, int h, double share) { room_fit(&stage, w, h, share); }
EXPORT("walk") void walk(double seconds, double side, double ahead, double turn, double look) {
    room_walk(&scene, &stage, &visit, seconds, side, ahead, turn, look);
}
