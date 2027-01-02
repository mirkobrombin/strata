#include "bind.glsl"
uniform sampler2D paperMap, pictureMap, coastMap, fieldMap, heightMap;
uniform vec4 fieldAt, fieldHow, heightAt, heightHow, sunAt, moonAt;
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

/* How much of the sheet one pixel of the screen shows. It is one unless the sheet lies in the picture. */
float pixel = 1.0;

float covers(float gap) { return clamp(0.5 - gap / pixel, 0.0, 1.0); }

/* A letter between its pixels. */
float letter(vec2 p) {
    vec2 low = floor(p), f = p - low, last = box_.zw - 1.0;
    float s[4];
    for (int i = 0; i < 4; i++) {
        vec2 q = low + vec2(i & 1, i >> 1);
        s[i] = q == clamp(q, vec2(0), last) ? texelFetch(paperMap, ivec2(extra_.xy + q), 0).r : 0.0;
    }
    return mix(mix(s[0], s[1], f.x), mix(s[2], s[3], f.x), f.y);
}

float edge(vec2 p, vec2 a, vec2 b) { vec2 d = normalize(b - a), q = p - a; return q.x * d.y - q.y * d.x; }

vec3 spin(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }

/* How much of a pixel a thin line covers that lies where the value is zero. */
float thin(float value, float wide) { return clamp(wide * 0.5 + 0.5 - abs(value) / max(length(vec2(dFdx(value), dFdy(value))), 1e-6), 0.0, 1.0); }

/* The colors of a scale at a part of its limit, from -1 to 1. One: blue below zero, orange above. Two: from 0 up, purple, orange, yellow. Every
   scale goes steadily from dark to bright, or from bright to dark on a light page, so that it can be read without telling colors apart. */
vec4 scale(float v, float which, float light) {
    float t = clamp(abs(v), 0.0, 1.0);
    vec3 a, b, d;
    if (which < 1.5) {
        if (v < 0.0) { a = vec3(0.10, 0.33, 0.62); b = vec3(0.23, 0.60, 0.92); d = vec3(0.82, 0.94, 1.0); }
        else { a = vec3(0.60, 0.23, 0.05); b = vec3(0.95, 0.49, 0.13); d = vec3(1.0, 0.93, 0.72); }
    } else { a = vec3(0.24, 0.10, 0.42); b = vec3(0.86, 0.31, 0.27); d = vec3(0.99, 0.95, 0.62); }
    if (light > 0.5) { vec3 e = a; a = d; d = e * 0.75; }
    return vec4(t < 0.5 ? mix(a, b, t * 2.0) : mix(b, d, t * 2.0 - 1.0), which < 1.5 ? smoothstep(0.0, 0.12, t) : which < 2.5 ? smoothstep(0.0, 0.04, t) : 1.0);
}

/* Where a place lies on a net of numbers, in cells. The net starts at the west and at the south, all in radians. */
vec2 cells(vec4 net, vec2 size, float north, float east) { return vec2(mod(east - net.x, 6.2831853) / net.z, (north - net.y) / net.w) * size - 0.5; }

/* The value between the four nearest cells of a net that may go around the Earth, and how much of them has a value. */
vec2 value(vec2 at_, ivec2 size, bool round_) {
    ivec2 low = ivec2(floor(at_));
    vec2 part = at_ - floor(at_);
    float sum = 0.0, all = 0.0;
    for (int i = 0; i < 4; i++) {
        ivec2 q = low + ivec2(i & 1, i >> 1);
        if (round_) q.x = (q.x + size.x) % size.x;
        if (q.x < 0 || q.y < 0 || q.x >= size.x || q.y >= size.y) continue;
        float v = texelFetch(fieldMap, q, 0).r, w = ((i & 1) == 1 ? part.x : 1.0 - part.x) * ((i >> 1) == 1 ? part.y : 1.0 - part.y);
        if (v > -1e30) { sum += v * w; all += w; }
    }
    return vec2(sum / max(all, 1e-6), all);
}

/* The part of the light of the Sun that reaches a place, when the Moon stands before it. Everything in radii of the equator. */
float sunlight(vec3 place) {
    vec3 star = sunAt.xyz - place, moon = moonAt.xyz - place;
    float a = sunAt.w / length(star), m = moonAt.w / length(moon), s = length(normalize(star) - normalize(moon));
    if (s >= a + m) return 1.0;
    if (s <= m - a) return 0.0;
    if (s <= a - m) return 1.0 - m * m / (a * a);
    float x = (s * s + a * a - m * m) / (2.0 * s * a), y = (s * s + m * m - a * a) / (2.0 * s * m);
    float both = a * a * acos(clamp(x, -1.0, 1.0)) + m * m * acos(clamp(y, -1.0, 1.0)) - 0.5 * sqrt(max((a + m - s) * (s + a - m) * (s - a + m) * (s + a + m), 0.0));
    return clamp(1.0 - both / (3.14159265 * a * a), 0.0, 1.0);
}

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
    if (heightHow.x > 0.0) {
        vec2 size = vec2(textureSize(heightMap, 0)), q = (cells(heightAt, size, north, east) + 0.5) / size, one = 1.0 / size;
        if (q.y > one.y && q.y < 1.0 - one.y && (heightAt.z > 6.283 || (q.x > one.x && q.x < 1.0 - one.x))) {
            float tall = textureLod(heightMap, q, 0.0).r;
            vec2 slope = vec2(textureLod(heightMap, q + vec2(one.x, 0), 0.0).r - textureLod(heightMap, q - vec2(one.x, 0), 0.0).r, textureLod(heightMap, q + vec2(0, one.y), 0.0).r - textureLod(heightMap, q - vec2(0, one.y), 0.0).r)
                / (2.0 * 6371000.0 * vec2(heightAt.z / size.x * max(cos(north), 0.1), heightAt.w / size.y));
            float shade = dot(normalize(vec3(-slope * mix(12.0, 25.0, land), 1.0)), vec3(-0.5, 0.5, 0.7071)) / 0.7071;
            c *= mix(1.0, clamp(shade, 0.45, 1.5), heightHow.x * mix(0.45, 0.8, land));
            c *= mix(1.0, 1.15 - 0.5 * clamp(-tall / 7000.0, 0.0, 1.0), heightHow.x * (1.0 - land));
        }
    }
    if (fieldHow.x > 0.0) {
        ivec2 size = textureSize(fieldMap, 0);
        vec2 found = value(cells(fieldAt, vec2(size), north, east), size, fieldAt.z > 6.283);
        vec4 paint = scale(found.x / fieldHow.y, fieldHow.x, fieldHow.z);
        float shown = heightHow.z > 0.5 ? smoothstep(0.0, 0.1, found.y) * (1.0 - land) : smoothstep(0.4, 0.6, found.y);
        c = mix(c, paint.rgb, paint.a * shown);
        if (heightHow.y > 0.0) {
            float part = found.x / heightHow.y, gap = abs(part - round(part)), slant = length(vec2(dFdx(part), dFdy(part)));
            c = mix(c, fieldHow.z > 0.5 ? vec3(0.1) : vec3(1), 0.6 * shown * clamp(1.1 - gap / max(slant, 1e-6), 0.0, 1.0) * smoothstep(0.4, 0.15, slant));
        }
    }
    c = mix(c, ink_.rgb * 1.25, coast * 0.8);
    c = mix(c, vec3(1), net * under_.a);
    if (dot(kind_.yzw, kind_.yzw) > 0.1) c *= mix(0.34, 0.82 + 0.18 * max(height, 0.0), day);
    /* The eye sees half of the light as three quarters of it. */
    if (moonAt.w > 0.0 && height > -0.02) c *= mix(0.12, 1.0, pow(sunlight(ball / vec3(1, 1, STRETCH)), 0.4));
    return vec4(c, clamp(root * r * 0.5 / a + 0.5, 0.0, 1.0));
}

/* A box that leans by kind_.w, with its upper right corner cut or round. The others are round by kind_.y. */
float plateGap(vec2 p, vec2 middle, float corner) {
    vec2 q = vec2(p.x + kind_.w * (p.y - middle.y), p.y), out_ = abs(q - middle) - box_.zw * 0.5;
    float gap = max(out_.x / sqrt(1.0 + kind_.w * kind_.w), out_.y), r = q.x > middle.x && q.y < middle.y ? corner : kind_.y;
    if (r > 0.0) { vec2 v = out_ + r; gap = max(gap, min(max(v.x, v.y), 0.0) + length(max(v, vec2(0))) - r); }
    if (kind_.z > 0.0) gap = max(gap, (q.x - (box_.x + box_.z - kind_.z) - (q.y - box_.y)) * 0.70710678);
    return gap;
}

void main() {
    if (pushP.z > 0.5) pixel = max(length(dFdx(at)), length(dFdy(at)));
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
        cover = pushP.z > 0.5 ? letter(at - box_.xy - 0.5) : texelFetch(paperMap, ivec2(extra_.xy + clamp(floor(at - box_.xy), vec2(0), box_.zw - 1.0)), 0).r;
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
    if (k == 12) {
        float v = extra_.x < 1.5 ? part.x * 2.0 - 1.0 : part.x;
        vec4 paint = scale(v, extra_.x, extra_.y);
        c = vec4(mix(under_.rgb, paint.rgb, paint.a), 1);
        cover = covers(boxGap(at, middle, box_.zw * 0.5, kind_.y));
    }
    if (k == 13) {
        c = ink_;
        vec2 p[4] = vec2[4](box_.xy, box_.zw, extra_.xy, extra_.zw), a = p[2] - p[0], b = p[3] - p[1];
        float way = a.x * b.y - a.y * b.x < 0.0 ? -1.0 : 1.0, d = -1e6;
        for (int i = 0; i < 4; i++) {
            vec2 v = p[(i + 1) & 3] - p[i], q = at - p[i];
            d = max(d, way * (v.y * q.x - v.x * q.y) / max(length(v), 1e-4));
        }
        cover = covers(d);
    } else if (k > 13) {
        c = ink_;
        float d = plateGap(at, middle, under_.x);
        cover = covers(d);
        /* Its line, what lies behind a line through it, a light around a point and a wave from a point. */
        if (k == 15) cover -= covers(d + extra_.x);
        else if (k == 16) cover *= clamp(dot(vec2(at.x + kind_.w * (at.y - middle.y), at.y) - middle, extra_.xy) - extra_.z + 0.5, 0.0, 1.0);
        else if (k == 17) cover *= clamp(1.0 - distance(at, extra_.xy) / extra_.z, 0.0, 1.0);
        else if (k == 18) cover *= covers(distance(at, extra_.xy) - extra_.z);
    }
    float alpha = c.a * cover;
    result = vec4(c.rgb * alpha, alpha);
}
