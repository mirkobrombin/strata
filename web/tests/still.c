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
void js_mips(int32_t image) { (void)image; }
int32_t js_mesh(const void *points, size_t count, const uint32_t *order, size_t used) { (void)points; (void)count; (void)order; (void)used; return ++made; }
void js_drop(int32_t mesh) { (void)mesh; }
void js_draw(int32_t mesh, int32_t copies) { (void)mesh; (void)copies; }
void js_copies(const float *from, int32_t floats) { (void)from; (void)floats; }
void js_triangle(void) {}
void js_show(int32_t target, int32_t w, int32_t h) { (void)target; (void)w; (void)h; }

/* Room for the tables, empty at first. */
void *still_scene(size_t count, size_t size) { return calloc(count, size); }
void *still_stage(size_t count, size_t size) { return calloc(count, size); }
void *still_clay(size_t count, size_t size) { return calloc(count, size); }
void *still_points(size_t count, size_t size) { return calloc(count, size); }
void *still_words(size_t count, size_t size) { return calloc(count, size); }
void *still_reals(size_t count, size_t size) { return calloc(count, size); }
void *still_cells(size_t count, size_t size) { return calloc(count, size); }
