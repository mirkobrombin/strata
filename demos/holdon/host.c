/* The tables of the film and the functions that the page calls. */
#include "memory.c"
#include "holdon.h"

static holdon_Scene scene;
static holdon_Stage stage;
static holdon_Clay clay;
static holdon_Model model;
static holdon_Point points[420000];
static holdon_Solid solids[6000];
static holdon_Thing things[2400];
static uint32_t order[2400000], cells[4194304];
static float field[4194304], batch[2400];
static int32_t boxes[131072];

#define EXPORT(name) __attribute__((export_name(name)))

/* Makes one more shape and returns how many are left. */
EXPORT("make") int make(int episode) {
    clay.Points = points;
    clay.Order = order;
    clay.Room = 2400000;
    clay.Field = field;
    clay.Cells = cells;
    scene.Cells = boxes;
    scene.Batch = batch;
    scene.Solids = solids;
    scene.SolidRoom = 6000;
    model.Things = things;
    return holdon_make(&scene, &stage, &clay, &model, episode);
}
/* Makes one more sound and returns how many are left. The sculptor has not used its field yet. */
EXPORT("sound") int sound(int which) { return holdon_sound(field, which); }
EXPORT("score") void score(int episode) { holdon_score(episode); }
EXPORT("fit") void fit(int w, int h, double share) { holdon_fit(&stage, w, h, share); }
EXPORT("frame") void frame(double time) { holdon_frame(&scene, &stage, &model, time); }
/* Where an episode starts on the clock, and how long it is. */
EXPORT("opens") double opens(int episode) { return holdon_opens(episode); }
EXPORT("length") double length(int episode) { return holdon_long(episode); }
