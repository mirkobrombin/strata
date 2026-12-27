#include "common.glsl"
/* Kinds: 0 blood that hit, 1 blood that runs down, 2 a pool that grows, 3 a boot in snow, 4 snow that stuck, 5 soot, 6 blood that was
   dragged and 7 a boot in blood. */
flat in vec3 middle, right, front, upright;
flat in vec4 about;
flat in vec2 size;
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec4 outNormal;
layout(location = 2) out vec4 outSurface;

vec4 cloudy(vec2 p) { return textureLod(noiseMap, p, 0.0); }
float chip(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7)) + about.x * 17.0) * 43758.5453); }

/* Round drops of many sizes, fewer towards the rim. */
float drops(vec2 s, float cells, float many) {
    vec2 q = s * cells, i = floor(q), f = fract(q);
    float h = 0.0;
    for (int y = -1; y <= 1; ++y) for (int x = -1; x <= 1; ++x) {
        vec2 g = vec2(x, y), c = i + g, at = g + 0.2 + 0.6 * vec2(chip(c), chip(c + 9.0)) - f;
        float r = 0.10 + 0.32 * chip(c + 21.0) * chip(c + 4.0), away = length((c + 0.5) / cells);
        /* Drops that flew far are drawn out along their way. */
        vec2 way = normalize(c + 0.5);
        at = vec2(dot(at, way) / (1.0 + away * 1.3), dot(at, vec2(-way.y, way.x)));
        if (chip(c + 33.0) < many * (1.0 - away * 0.9)) h = max(h, smoothstep(r, r * 0.45, length(at)));
    }
    return h;
}

/* How thick the stain is. */
float thick(vec2 s) {
    float r = length(s), age = about.z, seed = about.x;
    int kind = int(about.y + 0.5);
    vec4 n = cloudy(s * 0.23 + seed * 0.37), m = cloudy(s * 0.9 + seed * 0.71);
    if (kind == 0) {
        vec2 way = s / max(r, 1e-3);
        float rays = cloudy(way * 0.31 + seed).r, reach = 0.17 + 0.20 * n.r + 0.42 * pow(rays, 4.0) * 1.8;
        float h = smoothstep(reach, reach * 0.55, r + (m.g - 0.5) * 0.10);
        return max(h, max(drops(s, 5.0, 0.55), drops(s + 3.1, 11.0, 0.55) * 0.8)) * smoothstep(1.0, 0.8, r);
    }
    if (kind == 1) {
        float x = (s.x + (m.r - 0.5) * 0.05) * 7.0, i = floor(x), f = fract(x) - 0.5, tall = (0.15 + 0.85 * chip(vec2(i, 3.0))) * sat(age * 0.22 + 0.15);
        float top = -0.62 + 0.25 * chip(vec2(i, 5.0)), at = (s.y - top) / max(tall * 1.5, 0.05), wide = (0.10 + 0.16 * chip(vec2(i, 8.0))) * (1.0 - 0.5 * sat(at));
        float run = chip(vec2(i, 13.0)) < 0.75 && at > 0.0 && at < 1.0 ? smoothstep(wide, wide * 0.4, abs(f)) : 0.0;
        /* A drop hangs at the end of every line. */
        run = max(run, smoothstep(0.20, 0.10, length(vec2(f, (at - 1.0) * tall * 4.0))) * step(chip(vec2(i, 13.0)), 0.75));
        vec2 q = vec2(s.x, (s.y + 0.55) * 1.4);
        return max(run * 0.85, smoothstep(0.42 + 0.25 * (n.g - 0.5), 0.22, length(q) + (m.g - 0.5) * 0.2)) * smoothstep(1.0, 0.85, max(abs(s.x), abs(s.y)));
    }
    if (kind == 2) {
        float reach = 0.92 * sqrt(sat(0.05 + age * 0.16));
        return smoothstep(reach, reach - 0.10, r + (n.r - 0.5) * 0.75 * reach + (m.g - 0.5) * 0.07) * smoothstep(1.0, 0.94, r);
    }
    if (kind == 3 || kind == 7) {
        vec2 a = (s - vec2(0.0, 0.28)) / vec2(0.36, 0.50), b = (s + vec2(0.0, 0.52)) / vec2(0.29, 0.30);
        float boot = max(smoothstep(1.0, 0.82, length(a)), smoothstep(1.0, 0.78, length(b)));
        float tread = 0.62 + 0.38 * smoothstep(0.25, 0.45, abs(fract(s.y * 6.0 + abs(s.x) * 1.5) - 0.5) * 2.0);
        return kind == 3 ? boot * tread : boot * tread * smoothstep(0.30, 0.62, m.r + n.g * 0.35);
    }
    if (kind == 6) {
        /* Two heels and a coat: thin lines that break, wander, and end softly. */
        float x = s.x + (cloudy(vec2(seed, s.y * 0.12)).r - 0.5) * 0.5, lines = cloudy(vec2(x * 1.9 + seed, s.y * 0.07)).g;
        float heels = max(smoothstep(0.11, 0.02, abs(x - 0.17 + (m.r - 0.5) * 0.06)), smoothstep(0.10, 0.02, abs(x + 0.20 + (m.g - 0.5) * 0.06)));
        float coat = smoothstep(0.50, 0.78, lines + 0.10 * (n.r - 0.5)) * smoothstep(0.52, 0.18, abs(x)) * 0.75;
        return max(heels * smoothstep(0.30, 0.55, m.b * 0.5 + n.g * 0.6), coat) * smoothstep(1.0, 0.35, abs(s.y + (n.g - 0.5) * 0.5));
    }
    float h = smoothstep(0.62, 0.16, r + (n.r - 0.5) * 0.55 + (m.g - 0.5) * 0.25);
    return kind == 4 ? max(h, drops(s, 7.0, 0.35) * 0.7) : h;
}

void main() {
    /* The far side of the box is drawn, so that it also works with the eye inside. */
    float z = texelFetch(depthMap, ivec2(gl_FragCoord.xy), 0).r;
    if (z == 0.0) discard;
    vec3 p = pointFrom(gl_FragCoord.xy * frame.size.zw, z), q = p - middle, face = normalize(cross(dFdx(p), dFdy(p)));
    vec2 s = vec2(dot(q, right), dot(q, front)) / size.x;
    float up = dot(q, upright);
    if (abs(up) > size.y || max(abs(s.x), abs(s.y)) > 1.0 || abs(dot(face, upright)) < 0.45) discard;
    int kind = int(about.y + 0.5);
    float h = thick(s), e = 0.012;
    if (h < 0.02) discard;
    vec2 slope = (vec2(thick(s + vec2(e, 0)), thick(s + vec2(0, e))) - h) / (e * size.x);
    float dry = sat(about.z / 90.0), a = smoothstep(0.02, 0.30, h) * about.w, rough = mix(0.09, 0.38, dry), deep = 0.0045;
    /* Thin blood is red, thick blood is nearly black, and a dry rim is brown. */
    vec3 color = mix(vec3(0.21, 0.010, 0.007), vec3(0.030, 0.0012, 0.0010), smoothstep(0.15, 0.95, h));
    color = mix(color, vec3(0.055, 0.012, 0.007), dry * 0.6);
    if (kind == 3) { color = vec3(0.30, 0.36, 0.46); rough = 0.75; deep = -0.020; a *= 0.72; }
    if (kind == 4) { color = vec3(0.70, 0.76, 0.86); rough = 0.65; deep = 0.012; }
    if (kind == 5) { color = vec3(0.008, 0.007, 0.006); rough = 0.95; deep = 0.0; a *= 0.88 * h; }
    if (kind == 6 || kind == 7) { a *= 0.80; rough = 0.22; }
    vec3 n = normalize(upright - (right * slope.x + front * slope.y) * deep);
    outAlbedo = vec4(sqrt(color), 1) * a;
    outNormal = vec4(packNormal(n), 0, 1) * a * (kind == 5 ? 0.0 : 1.0);
    outSurface = vec4(rough, 0, 0, 1) * a;
}
