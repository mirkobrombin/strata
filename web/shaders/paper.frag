#include "bind.glsl"
uniform sampler2D paperMap, pictureMap;
uniform sampler2DArray layerMaps;
in vec2 at;
flat in vec4 box_, ink_, under_, kind_, extra_, clip_;
out vec4 result;

float boxGap(vec2 p, vec2 middle, vec2 half_, float r) {
    vec2 q = abs(p - middle) - half_ + r;
    return min(max(q.x, q.y), 0.0) + length(max(q, vec2(0))) - r;
}

float lineGap(vec2 p, vec2 a, vec2 b) {
    vec2 d = b - a, q = p - a;
    return length(q - d * clamp(dot(q, d) / max(dot(d, d), 1e-6), 0.0, 1.0));
}

vec3 hue(float h) { return clamp(abs(fract(h + vec3(0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0) - 1.0, 0.0, 1.0); }

vec3 square3(vec3 v) { return v * v; }

float covers(float gap) { return clamp(0.5 - gap, 0.0, 1.0); }

float edge(vec2 p, vec2 a, vec2 b) { vec2 d = normalize(b - a), q = p - a; return q.x * d.y - q.y * d.x; }

void main() {
    if (at.x < clip_.x || at.y < clip_.y || at.x > clip_.z || at.y > clip_.w) discard;
    int k = int(kind_.x);
    vec2 middle = box_.xy + box_.zw * 0.5, part = (at - box_.xy) / max(box_.zw, vec2(1e-3));
    vec4 c = mix(ink_, under_, clamp(part.y, 0.0, 1.0));
    float cover = 1.0;
    if (k == 0) {
        float d = boxGap(at, middle, box_.zw * 0.5, kind_.y);
        cover = covers(d);
        if (kind_.z > 0.0) cover -= covers(d + kind_.z);
    } else if (k == 1) {
        c = ink_;
        cover = texelFetch(paperMap, ivec2(extra_.xy + clamp(floor(at - box_.xy), vec2(0), box_.zw - 1.0)), 0).r;
    } else if (k == 2) {
        c = ink_;
        cover = covers(lineGap(at, box_.xy, box_.zw) - kind_.y);
    } else if (k == 3) {
        float d = boxGap(at, middle, box_.zw * 0.5, kind_.y);
        cover = 1.0 - smoothstep(-kind_.z, kind_.z, d);
    } else if (k == 4) {
        c = vec4(texture(pictureMap, extra_.xy + part * extra_.zw).rgb, 1) * ink_;
        cover = covers(boxGap(at, middle, box_.zw * 0.5, kind_.y));
    } else if (k == 5 || k == 6) {
        /* The top of a block leans to the right, its side leans up. */
        vec2 p = at;
        if (k == 5) p.x -= (1.0 - part.y) * kind_.y; else p.y += part.x * kind_.y;
        vec2 q = abs(p - middle) - box_.zw * 0.5;
        cover = covers(q.x) * covers(q.y);
    } else if (k == 7) {
        c = vec4(mix(vec3(1), hue(extra_.x), clamp(part.x, 0.0, 1.0)) * (1.0 - clamp(part.y, 0.0, 1.0)), 1);
        cover = covers(boxGap(at, middle, box_.zw * 0.5, kind_.y));
    } else if (k == 8) {
        c = vec4(hue(part.x), 1);
        cover = covers(boxGap(at, middle, box_.zw * 0.5, kind_.y));
    } else if (k == 9) {
        c = ink_;
        vec2 a = box_.xy, b = box_.zw, d = extra_.xy;
        float turn = sign(edge(d, a, b));
        cover = covers(-min(min(edge(at, a, b) * turn, edge(at, b, d) * turn), edge(at, d, a) * turn));
    } else if (k == 10) {
        c = ink_;
        c.rgb *= square3(texture(layerMaps, vec3(part * extra_.y, extra_.x)).rgb);
        c.rgb = pow(clamp(c.rgb, 0.0, 1.0), vec3(1.0 / 2.2));
        cover = covers(boxGap(at, middle, box_.zw * 0.5, kind_.y));
    }
    float alpha = c.a * cover;
    result = vec4(c.rgb * alpha, alpha);
}
