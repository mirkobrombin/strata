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
void *malloc(size_t size) { return fdn_hook_alloc(size); }
void free(void *value) { fdn_hook_free(value); }
/* The compiler calls these for large values. */
__attribute__((used)) void *memcpy(void *restrict to, const void *restrict from, size_t size) {
    __asm__ volatile("local.get %0\nlocal.get %1\nlocal.get %2\nmemory.copy 0, 0" : : "r"(to), "r"(from), "r"(size) : "memory");
    return to;
}
__attribute__((used)) void *memmove(void *to, const void *from, size_t size) { return memcpy(to, from, size); }
__attribute__((used)) void *memset(void *to, int value, size_t size) {
    __asm__ volatile("local.get %0\nlocal.get %1\nlocal.get %2\nmemory.fill 0" : : "r"(to), "r"(value), "r"(size) : "memory");
    return to;
}
__attribute__((used)) int memcmp(const void *left, const void *right, size_t size) {
    const unsigned char *a = left, *b = right;
    for (size_t i = 0; i < size; i++)
        if (a[i] != b[i]) return a[i] - b[i];
    return 0;
}
/* The product of two 128-bit numbers. The check that a product of two u64 fits in a u64 needs it. */
__attribute__((used)) __int128 __multi3(__int128 left, __int128 right) {
    uint64_t a = (uint64_t)left, b = (uint64_t)right;
    uint64_t high = (uint64_t)((unsigned __int128)left >> 64) * b + a * (uint64_t)((unsigned __int128)right >> 64);
    uint64_t low = (a & 0xffffffff) * (b & 0xffffffff), one = (a >> 32) * (b & 0xffffffff), two = (a & 0xffffffff) * (b >> 32);
    uint64_t middle = (low >> 32) + (one & 0xffffffff) + (two & 0xffffffff);
    high += (a >> 32) * (b >> 32) + (one >> 32) + (two >> 32) + (middle >> 32);
    return (__int128)((unsigned __int128)high << 64 | (middle << 32 | (low & 0xffffffff)));
}
_Noreturn void fdn_hook_panic(fdn_string message, const fdn_panic_location *location) {
    (void)message;
    (void)location;
    __builtin_trap();
}

double sqrt(double v) { return __builtin_sqrt(v); }
double floor(double v) { return __builtin_floor(v); }

#include "numbers.c"
