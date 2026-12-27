/* The tables of the blocks and the functions that the page calls. */
#include "memory.c"
#include "blocks.h"

static blocks_Scene scene;
static blocks_Stage stage;
static blocks_Clay clay;
static blocks_Model model;
static blocks_Block blocks[4840];
static blocks_Point points[4000];
static blocks_Solid solids[900];
static uint32_t order[12000], cells[8];
static float field[8], batch[2400];
static int32_t boxes[131072];

#define EXPORT(name) __attribute__((export_name(name)))

EXPORT("start") void start(void) {
    clay.Points = points;
    clay.Order = order;
    clay.Field = field;
    clay.Cells = cells;
    scene.Cells = boxes;
    scene.Batch = batch;
    scene.Solids = solids;
    scene.SolidRoom = 900;
    model.Blocks = blocks;
    model.Film.Rate = model.Film.RateGoal = model.Film.Zoom = model.Film.ZoomGoal = 1;
    blocks_start(&scene, &stage, &clay, &model);
}
/* Chooses the page: 0 is about Strata, 1 is the gallery. */
EXPORT("page") void page(int which) { model.Page = which; }
EXPORT("fit") void fit(int w, int h, double share) { blocks_fit(&stage, w, h, share); }
EXPORT("frame") void frame(double seconds, double wanted, double x, double y, int held, double aside, double raise) {
    blocks_frame(&scene, &stage, &model, seconds, wanted, x, y, held, aside, raise);
}
EXPORT("direct") double direct(double seek, double rate, double zoom, double x, double y) {
    return blocks_direct(&model, seek, rate, zoom, x, y);
}
