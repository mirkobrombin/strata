#include "bind.glsl"
uniform sampler2D paperMap, pictureMap, coastMap;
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

vec3 spin(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }

/* How much of a pixel a thin line covers that lies where the value is zero. */
float thin(float value, float wide) { return clamp(wide * 0.5 + 0.5 - abs(value) / max(length(vec2(dFdx(value), dFdy(value))), 1e-6), 0.0, 1.0); }

/* The Earth from far away, on the ellipsoid WGS 84. The coast is where coastMap, a distance to the coast, is zero. */
vec4 earth(vec2 p, float r) {
    const float STRETCH = 1.0033640898;
    vec3 from = spin(extra_, vec3(p, 0)), way = spin(extra_, vec3(0, 0, 1));
    vec3 o = from * vec3(1, 1, STRETCH), d = way * vec3(1, 1, STRETCH);
    float a = dot(d, d), b = dot(o, d), root = b * b - a * (dot(o, o) - 1.0);
    vec3 ball = normalize(o + d * (sqrt(max(root, 0.0)) - b) / a), up = normalize(ball * vec3(1, 1, STRETCH));
    float north = asin(clamp(up.z, -1.0, 1.0)), east = atan(up.y, up.x), facing = max(dot(up, way), 0.05), step_ = 6378.137 / r;
    float level = max(log2(step_ / 9.78) + 0.5 * log2(1.0 / max(cos(north), 0.05)) + 0.5 * log2(1.0 / facing), 0.0);
    float far = (textureLod(coastMap, vec2(east / 6.2831853 + 0.5, 0.5 - north / 3.14159265), level).r * 255.0 - 128.0) * 0.5;
    float wide = clamp(length(vec2(dFdx(far), dFdy(far))), step_ * 0.25, min(step_ / facing, 120.0));
    float land = clamp(0.5 + far / wide, 0.0, 1.0), coast = clamp(1.0 - abs(far) / wide, 0.0, 1.0) * smoothstep(40.0, 10.0, step_);
    float many = r < 260.0 ? 6.0 : r < 1500.0 ? 12.0 : 36.0;
    float net = max(thin(sin(north * many), 1.0), thin(sin(east * many), 1.0) * smoothstep(1.50, 1.36, abs(north))) * smoothstep(0.08, 0.3, facing);
    float height = dot(up, kind_.yzw), day = smoothstep(-0.10453, 0.0, height);
    vec3 c = mix(under_.rgb, ink_.rgb, land);
    c = mix(c, ink_.rgb * 1.25, coast * 0.8);
    c = mix(c, vec3(1), net * under_.a);
    c *= mix(0.34, 0.82 + 0.18 * max(height, 0.0), day);
    return vec4(c, clamp(root * r * 0.5 / a + 0.5, 0.0, 1.0));
}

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
    if (k == 11) {
        vec2 p = (at - middle) / (box_.z * 0.5);
        c = earth(vec2(p.x, -p.y), box_.z * 0.5);
        cover = ink_.a;
    }
    float alpha = c.a * cover;
    result = vec4(c.rgb * alpha, alpha);
}
