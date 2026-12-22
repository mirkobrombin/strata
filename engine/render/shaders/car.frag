#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
#include "car.glsl"
layout(location = 0) in vec3 seen;
layout(location = 1) in vec3 normal;
layout(location = 2) in vec4 uv;
layout(location = 3) flat in int kind;
layout(location = 4) in vec3 local;
layout(location = 5) in vec3 earlier;
layout(location = 6) in vec3 now;
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec2 outNormal;
layout(location = 2) out vec4 outSurface;

struct Finish { vec3 color; float rough, metal, coat; };

Finish finishOf(int id) {
    switch (id) {
    case 0: return Finish(vec3(0.051), 0.6, 0.8, 0.0);
    case 1: return Finish(vec3(0.006, 0.008, 0.009), 0.05, 0.0, 1.0);
    case 3: case 7: case 28: return Finish(vec3(0.012), 0.45, 0.0, 0.0);
    case 4: return Finish(vec3(0.008), 0.8, 0.0, 0.0);
    case 5: return Finish(vec3(0.272), 0.5, 1.0, 0.0);
    case 6: return Finish(vec3(0.216, 0.02, 0.012), 0.45, 0.0, 0.0);
    case 8: return Finish(vec3(0.006), 0.4, 0.0, 0.0);
    case 10: return Finish(vec3(0.020), 0.35, 0.3, 1.0);
    case 11: return Finish(vec3(0.46, 0.010, 0.012), 0.38, 0.75, 1.0);
    case 12: return Finish(vec3(0.9, 0.32, 0.02), 0.3, 0.0, 0.5);
    case 13: return Finish(vec3(0.9, 0.015, 0.01), 0.3, 0.0, 0.5);
    case 14: return Finish(vec3(0.75, 0.86, 1.0), 0.2, 0.0, 0.5);
    case 15: return Finish(vec3(0.9), 0.04, 1.0, 0.0);
    case 16: return Finish(vec3(0.5, 0.01, 0.01), 0.35, 0.0, 1.0);
    case 17: return Finish(vec3(0.45), 0.4, 1.0, 0.0);
    case 18: return Finish(vec3(0.018), 0.75, 0.0, 0.0);
    case 19: return Finish(vec3(0.022), 0.85, 0.0, 0.0);
    case 20: return Finish(vec3(0.62), 0.16, 1.0, 0.0);
    case 21: return Finish(vec3(0.02), 0.3, 0.0, 0.0);
    }
    return Finish(vec3(0.010), 0.55, 0.0, 0.0);
}

void main() {
    Finish f = finishOf(kind);
    vec3 n = normalize(normal);
    if (dot(n, seen) > 0.0) n = -n;
    float open = uv.x < 0.0 ? 1.0 : texture(sampler2DArray(arrays[CARLAYERS], WRAP), vec3(uv.xy, 0)).r;
    if (kind == 18 || kind == 19 || kind == 0) {
        vec4 r = texture(sampler2DArray(arrays[CARLAYERS], WRAP), vec3(uv.zw, kind == 18 ? 1 : kind == 19 ? 2 : 3));
        vec2 ux = dFdx(uv.zw), uy = dFdy(uv.zw), bump = r.xy * 2.0 - 1.0;
        vec3 dx = dFdx(seen), dy = dFdy(seen), t = dx * uy.y - dy * ux.y, b = dy * ux.x - dx * uy.x;
        float size = max(dot(t, t), dot(b, b));
        if (size > 0.0) n = normalize(n + (t * bump.x + b * bump.y) * inversesqrt(size) * sign(ux.x * uy.y - ux.y * uy.x));
        if (kind == 18) f.color += r.a * 0.05;
        /* Road dust collects on rubber. */
        f.color = mix(f.color, vec3(0.10, 0.085, 0.065), 0.16);
    }
    if (kind == 11) {
        f.color = stateAt(21u).rgb;
        /* Metal flakes and a darker edge give the layered look of candy paint. */
        float flake = hash(uvec3(ivec3(floor(local * 900.0)) + 8192));
        f.color *= mix(0.86, 1.18, flake * exp(-length(seen) * 0.12));
        f.color *= mix(0.42, 1.0, pow(sat(dot(n, -normalize(seen))), 0.7));
    }
    if (kind <= 11 && kind >= 10) {
        float low = smoothstep(0.55, 0.12, local.y);
        f.color = mix(f.color, vec3(0.12, 0.10, 0.075), low * 0.10);
    }
    vec4 lamps = stateAt(20u);
    float lamp = max(lamps.x, lamps.y * 0.35);
    if (kind == 13) f.color *= mix(0.12, 1.0, lamp);
    if (kind == 12) f.color *= 0.1;
    outAlbedo = vec4(sqrt(sat(f.color)), sat(open));
    outNormal = packNormal(n);
    outSurface = vec4(f.rough, f.metal, 0, f.coat);
    if (kind == 14 && lamps.y == 0.0) outSurface.w = 0.0;
}
