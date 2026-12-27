/* The editor with the car chase in it. The chase uses the tables of the editor to make its blocks. */
#define REEL
#include "../../../studio/host.c"
#include "blocks.h"

static blocks_Model model;
static blocks_Block blocks[4840];

void studio_reel_play(studio_Scene *s, double time) { blocks_play((blocks_Scene *)s, (blocks_Stage *)&stage, &model, time); }
double studio_reel_shot(int32_t which) { return blocks_shot(which); }
double studio_reel_reach(int32_t which) { return blocks_reach(which); }
int32_t studio_reel_letter(int32_t kind, int32_t which, int32_t at) {
    const char *name = kind == 3 ? "The Chase" : (const char *)blocks_name(kind, which);
    for (int32_t i = 0; i < at; i++) if (!name[i]) return 0;
    return name[at];
}

EXPORT("make") void make(void) {
    clay.Points = points;
    clay.Order = order;
    clay.Field = field;
    clay.Cells = cells;
    clay.Room = sizeof order / sizeof *order;
    scene.Cells = boxes;
    scene.Batch = batch;
    scene.Solids = solids;
    scene.SolidRoom = sizeof solids / sizeof *solids;
    model.Blocks = blocks;
    model.Film.Rate = model.Film.RateGoal = model.Film.Zoom = model.Film.ZoomGoal = 1;
    studio.Reel = 1;
    blocks_make((blocks_Scene *)&scene, (blocks_Stage *)&stage, (blocks_Clay *)&clay, &model);
}
