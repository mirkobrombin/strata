/* What a WebAssembly program with strata.web needs from C. A game includes it in its own host file, next to its tables. */
#include "foundation/freestanding.h"

/* Texts and lists take their room here. A block holds a power of two and goes back to the blocks of its size. */
static fdn_context context = FDN_CONTEXT_INIT;
static struct block { struct block *next; size_t kind; } *spare[32];
extern unsigned char __heap_base;
static size_t top;

fdn_context *fdn_hook_context(void) { return &context; }
void *fdn_hook_alloc(size_t size) {
    size_t kind = 5;
    while (((size_t)1 << kind) < size + 16) kind++;
    if (kind > 27) return 0;
    struct block *found = spare[kind];
    if (found) {
        spare[kind] = found->next;
    } else {
        if (!top) top = ((size_t)&__heap_base + 15) & ~(size_t)15;
        size_t end = top + ((size_t)1 << kind), room = __builtin_wasm_memory_size(0) * 65536;
        if (end > room && __builtin_wasm_memory_grow(0, (end - room + 65535) / 65536) == (size_t)-1) return 0;
        found = (struct block *)top;
        top = end;
    }
    found->kind = kind;
    return (char *)found + 16;
}
void fdn_hook_free(void *value) {
    if (!value) return;
    struct block *found = (struct block *)((char *)value - 16);
    found->next = spare[found->kind];
    spare[found->kind] = found;
}
_Noreturn void fdn_hook_panic(fdn_string message, const fdn_panic_location *location) {
    (void)message;
    (void)location;
    __builtin_trap();
}

double sqrt(double v) { return __builtin_sqrt(v); }
double floor(double v) { return __builtin_floor(v); }

#include "numbers.c"
