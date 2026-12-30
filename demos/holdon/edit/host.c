/* The editor with an episode in it. The film uses the tables of the editor to make its shapes. */
#define REEL
#define POINTS 420000
#define SOLIDS 6000
#define ORDER 2400000
#include "../../../studio/host.c"
#include "holdon.h"

static holdon_Model model;
static holdon_Thing things[2400];
static int shown = 1;

void studio_reel_play(studio_Scene *s, double time) { holdon_play((holdon_Scene *)s, (holdon_Stage *)&stage, &model, holdon_opens(shown) + time); }
double studio_reel_shot(int32_t which) { return holdon_shot(shown, which); }
/* How far a click finds the two friends, the shadow and the flower. The other parts have no body. */
double studio_reel_reach(int32_t which) { return which == 2 ? 1.6 : which == 3 ? 0.2 : which < 2 ? 0.5 : 0; }
int32_t studio_reel_letter(int32_t kind, int32_t which, int32_t at) {
    if (kind == 3) return at < 17 ? "Hold On, episode "[at] : at == 17 ? '0' + shown : 0;
    const char *name = (const char *)holdon_name(shown, kind, which);
    if (kind == 0 && *name) {
        /* The number of the shot stands before its name. */
        char digits[12]; int count = 0;
        for (int number = which + 1; number > 0; number /= 10) digits[count++] = '0' + number % 10;
        if (at < count) return digits[count - 1 - at];
        if (at == count) return ' ';
        at -= count + 1;
    }
    for (int32_t i = 0; i < at; i++) if (!name[i]) return 0;
    return name[at];
}

/* Makes one more shape of the film and returns how many are left. The editor starts after the last one. */
EXPORT("make") int make(int episode) {
    clay.Points = points;
    clay.Order = order;
    clay.Field = field;
    clay.Cells = cells;
    clay.Room = sizeof order / sizeof *order;
    scene.Cells = boxes;
    scene.Batch = batch;
    scene.Solids = solids;
    scene.SolidRoom = sizeof solids / sizeof *solids;
    model.Things = things;
    shown = episode;
    studio.Reel = 1;
    return holdon_make((holdon_Scene *)&scene, (holdon_Stage *)&stage, (holdon_Clay *)&clay, &model, episode);
}
EXPORT("sound") int sound(int which) { return holdon_sound(field, which); }
EXPORT("score") void score(int episode) { holdon_score(episode); }
EXPORT("opens") double opens(int episode) { return holdon_opens(episode); }
EXPORT("length") double length(int episode) { return holdon_long(episode); }
