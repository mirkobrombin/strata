/* Light that was computed before for everything that stands still, as light over pi. It replaces the sky inside rooms. */
uniform sampler2D bakedMap;

bool indoors() { return modes.z == 1; }

vec3 ambient(vec3 n, ivec2 pixel) { return texelFetch(bakedMap, pixel, 0).rgb + (indoors() ? vec3(0) : irradiance(n)); }

/* A rough guess of what a surface mirrors: the light that arrives there. */
vec3 mirrored(vec3 sky, vec3 r, float rough, ivec2 pixel) { return texelFetch(bakedMap, pixel, 0).rgb * 0.6 + (indoors() ? vec3(0) : sky); }

vec3 beyond(vec3 r, ivec2 pixel) { return indoors() ? texelFetch(bakedMap, pixel, 0).rgb * (0.45 + 0.25 * r.y) : around(r); }
