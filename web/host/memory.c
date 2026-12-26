/* What a WebAssembly program with strata.web needs from C. A game includes it in its own host file, next to its tables. */
#include "foundation/freestanding.h"

static fdn_context context = FDN_CONTEXT_INIT;
static _Alignas(16) unsigned char heap[4096];

fdn_context *fdn_hook_context(void) { return &context; }
void *fdn_hook_alloc(size_t size) { return size <= sizeof heap ? heap : 0; }
void fdn_hook_free(void *value) { (void)value; }
_Noreturn void fdn_hook_panic(fdn_string message, const fdn_panic_location *location) {
    (void)message;
    (void)location;
    __builtin_trap();
}

double sqrt(double v) { return __builtin_sqrt(v); }
double floor(double v) { return __builtin_floor(v); }

#include "numbers.c"
