#version 460
#extension GL_GOOGLE_include_directive : require
#include "screen.glsl"
layout(location = 0) flat in uint id;
layout(location = 1) in vec2 at;
layout(location = 0) out vec4 result;

float rounded(vec2 p, vec4 box, float radius) {
    vec2 h = box.zw * 0.5;
    radius = min(radius, min(h.x, h.y));
    vec2 q = abs(p - box.xy - h) - h + radius;
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - radius;
}

/* A box that leans by edge.w, with its upper right corner cut by edge.z or round by edge.y. The others are round by edge.x. */
float plate(vec2 p, vec4 box, vec4 edge) {
    vec2 middle = box.xy + box.zw * 0.5, q = vec2(p.x + edge.w * (p.y - middle.y), p.y), off = abs(q - middle) - box.zw * 0.5;
    float gap = max(off.x / sqrt(1.0 + edge.w * edge.w), off.y), r = q.x > middle.x && q.y < middle.y ? edge.y : edge.x;
    if (r > 0.0) { vec2 v = off + r; gap = max(gap, min(max(v.x, v.y), 0.0) + length(max(v, 0.0)) - r); }
    if (edge.z > 0.0) gap = max(gap, (q.x - (box.x + box.z - edge.z) - (q.y - box.y)) * 0.70710678);
    return gap;
}

void main() {
    Shape s = lists[push.list].shapes[id];
    if (at.x < s.clip.x || at.y < s.clip.y || at.x > s.clip.z || at.y > s.clip.w) discard;
    int kind = int(s.more.x + 0.5);
    vec4 c = s.color;
    float cover = 0.0;
    if (kind == 0) {
        float d = rounded(at, s.extra, s.more.y), blur = s.more.w;
        cover = blur > 0.0 ? 1.0 - smoothstep(-blur, blur, d) : clamp(0.5 - d, 0.0, 1.0);
        if (s.more.z > 0.0) c = mix(c, s.edge, clamp(d + s.more.z + 0.5, 0.0, 1.0));
    } else if (kind == 1) {
        vec2 p = at - s.extra.xy, v = s.extra.zw - s.extra.xy;
        float d = length(p - v * clamp(dot(p, v) / max(dot(v, v), 1e-6), 0.0, 1.0));
        cover = clamp(s.more.y * 0.5 + 0.5 - d, 0.0, 1.0);
    } else if (kind == 2) {
        vec2 uv = s.extra.xy + (at - s.area.xy) / s.area.zw * s.extra.zw;
        float d = textureLod(sampler2D(images[push.atlas], samplers[1]), uv, 0.0).r - 0.5;
        cover = clamp(d * s.more.y + 0.5, 0.0, 1.0);
    } else if (kind == 3) {
        vec2 p = at - s.extra.xy;
        float turn = fract(atan(p.x, -p.y) / 6.2831853 + 1.0), size = length(p);
        cover = clamp(s.more.y * 0.5 + 0.5 - abs(size - s.more.z), 0.0, 1.0);
        float lead = (turn - s.extra.z) * 6.2831853 * size, tail = (s.extra.w - turn) * 6.2831853 * size;
        cover *= clamp(lead + 0.5, 0.0, 1.0) * clamp(tail + 0.5, 0.0, 1.0);
    } else if (kind == 5) {
        /* Four corners in turn. The shape grows by the given width, so that neighbors leave no seam. */
        vec2 p[4] = vec2[4](s.extra.xy, s.extra.zw, s.edge.xy, s.edge.zw);
        vec2 a = p[2] - p[0], b = p[3] - p[1];
        float way = a.x * b.y - a.y * b.x < 0.0 ? -1.0 : 1.0, d = -1e6;
        for (int i = 0; i < 4; ++i) {
            vec2 v = p[(i + 1) & 3] - p[i], q = at - p[i];
            d = max(d, way * (v.y * q.x - v.x * q.y) / max(length(v), 1e-6));
        }
        cover = clamp(0.5 + s.more.y - d, 0.0, 1.0);
    } else if (kind > 5) {
        /* A plate, its line, what lies behind a line through it, a light around a point and a wave from a point. */
        vec2 middle = s.extra.xy + s.extra.zw * 0.5;
        float d = plate(at, s.extra, s.edge);
        cover = clamp(0.5 - d, 0.0, 1.0);
        if (kind == 7) cover -= clamp(0.5 - d - s.more.y, 0.0, 1.0);
        else if (kind == 8) cover *= clamp(dot(vec2(at.x + s.edge.w * (at.y - middle.y), at.y) - middle, vec2(cos(s.more.y), sin(s.more.y))) - s.more.z + 0.5, 0.0, 1.0);
        else if (kind == 9) cover *= clamp(1.0 - distance(at, s.more.yz) / s.more.w, 0.0, 1.0);
        else if (kind == 10) cover *= clamp(0.5 - distance(at, s.more.yz) + s.more.w, 0.0, 1.0);
    } else {
        vec2 uv = (at - s.area.xy) / s.area.zw;
        c *= vec4(textureLod(sampler2D(images[nonuniformEXT(uint(s.more.z + 0.5))], samplers[1]), uv, 0.0).rgb, 1);
        cover = clamp(0.5 - rounded(at, s.extra, s.more.y), 0.0, 1.0);
    }
    float a = c.a * cover;
    if (a <= 0.0) discard;
    result = vec4(c.rgb * a, a);
}
