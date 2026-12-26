/* Conversions between the numbers of Foundation and the ones that a graphics card reads. */
#include <stddef.h>
#include <stdint.h>

float strata_narrow(double v) { return (float)v; }
double strata_widen(float v) { return v; }
double strata_count(size_t v) { return (double)v; }
size_t strata_place(double v) { return v > 0 ? (size_t)v : 0; }
uint32_t strata_small(size_t v) { return (uint32_t)v; }
size_t strata_wide(uint32_t v) { return v; }
static uint32_t part(double v) { return (uint32_t)(int32_t)__builtin_floor(v * 127 + 0.5) & 255; }
static uint32_t share(double v) { return (uint32_t)((v < 0 ? 0 : v > 1 ? 1 : v) * 255 + 0.5); }
uint32_t strata_pack_signed(double x, double y, double z, double w) { return part(x) | part(y) << 8 | part(z) << 16 | part(w) << 24; }
uint32_t strata_pack_bytes(double x, double y, double z, double w) { return share(x) | share(y) << 8 | share(z) << 16 | share(w) << 24; }
double strata_byte(uint32_t v, int32_t which) { return (double)(int8_t)(v >> (8 * which)) / 127; }
