/* A host without a browser for the tests: shapes, light and collisions work, and nothing is drawn. */
#include "../host/numbers.c"
#include <stdlib.h>

static int32_t made;

int32_t js_program(const uint8_t *vertex, const uint8_t *fragment) { (void)vertex; (void)fragment; return ++made; }
void js_source(const uint8_t *name, const uint8_t *text) { (void)name; (void)text; }
void js_use(int32_t program) { (void)program; }
void js_block(int32_t which, const float *from, int32_t floats) { (void)which; (void)from; (void)floats; }
void js_list(const uint8_t *name, const float *from, int32_t vectors) { (void)name; (void)from; (void)vectors; }
void js_matrix(const uint8_t *name, const float *from) { (void)name; (void)from; }
void js_modes(int32_t x, int32_t y, int32_t z, int32_t w) { (void)x; (void)y; (void)z; (void)w; }
void js_give(const uint8_t *name, int32_t image) { (void)name; (void)image; }
int32_t js_image(int32_t old, int32_t kind, int32_t w, int32_t h, int32_t layers) { (void)kind; (void)w; (void)h; (void)layers; return old ? old : ++made; }
int32_t js_target(int32_t old, int32_t a, int32_t b, int32_t c, int32_t d, int32_t depth, int32_t layer) {
    (void)a; (void)b; (void)c; (void)d; (void)depth; (void)layer;
    return old ? old : ++made;
}
void js_bind(int32_t target, int32_t w, int32_t h, int32_t clear) { (void)target; (void)w; (void)h; (void)clear; }
void js_state(int32_t depth, int32_t write, int32_t blend, int32_t cull) { (void)depth; (void)write; (void)blend; (void)cull; }
int32_t js_photo(int32_t old, int32_t material, int32_t part) { (void)old; (void)material; (void)part; return 0; }
void js_mips(int32_t image) { (void)image; }
int32_t js_mesh(const void *points, size_t count, const uint32_t *order, size_t used) { (void)points; (void)count; (void)order; (void)used; return ++made; }
void js_drop(int32_t mesh) { (void)mesh; }
void js_draw(int32_t mesh, int32_t copies) { (void)mesh; (void)copies; }
void js_copies(const float *from, int32_t floats) { (void)from; (void)floats; }
void js_triangle(void) {}
void js_show(int32_t target, int32_t x, int32_t y, int32_t w, int32_t h) { (void)target; (void)x; (void)y; (void)w; (void)h; }
void js_keep(int32_t target, int32_t w, int32_t h) { (void)target; (void)w; (void)h; }
void js_melt(int32_t x, int32_t y, int32_t w, int32_t h, float much) { (void)x; (void)y; (void)w; (void)h; (void)much; }
void js_solids(int32_t mesh, const float *from, int32_t copies) { (void)mesh; (void)from; (void)copies; }
/* Every letter is half as wide as it is high. */
int32_t js_letter(int32_t font, int32_t size, int32_t code, float *out) {
    (void)font;
    float all[] = {0, 0, code == 32 ? 0 : size * 0.5f, size, 0, -size, size * 0.5f};
    for (int i = 0; i < 7; i++) out[i] = all[i];
    return 1;
}
int32_t js_sign(const uint8_t *path, int32_t size, float *out) {
    (void)path;
    float all[] = {0, 0, size, size, 0, 0, size};
    for (int i = 0; i < 7; i++) out[i] = all[i];
    return 1;
}
/* Shapes stay whole: nothing asks for a coarser one. */
void js_levels(int32_t mesh, const float *slim, int32_t full) { (void)mesh; (void)slim; (void)full; }
void js_slim(int32_t mesh, float *to) { (void)mesh; (void)to; }
void js_wipe(void) {}
void js_net(int32_t which, const void *at, int32_t w, int32_t h) { (void)which; (void)at; (void)w; (void)h; }
void js_paper(const float *from, int32_t count, int32_t w, int32_t h) { (void)from; (void)count; (void)w; (void)h; }

/* Room for the tables, empty at first. */
void *still_scene(size_t count, size_t size) { return calloc(count, size); }
void *still_stage(size_t count, size_t size) { return calloc(count, size); }
void *still_clay(size_t count, size_t size) { return calloc(count, size); }
void *still_points(size_t count, size_t size) { return calloc(count, size); }
void *still_words(size_t count, size_t size) { return calloc(count, size); }
void *still_reals(size_t count, size_t size) { return calloc(count, size); }
void *still_cells(size_t count, size_t size) { return calloc(count, size); }
void *still_paper(size_t count, size_t size) { return calloc(count, size); }
void *still_items(size_t count, size_t size) { return calloc(count, size); }
