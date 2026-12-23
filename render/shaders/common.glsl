#extension GL_EXT_nonuniform_qualifier : require
#extension GL_EXT_samplerless_texture_functions : require
#extension GL_EXT_shader_image_load_formatted : enable

struct Frame {
    mat4 clip, previous, inverse;
    mat4 shadows[4];
    vec4 splits;
    vec4 eye;
    vec4 before;
    vec4 sun;
    vec4 size;
    vec4 target;
    vec4 jitter;
    vec4 weather;
    uvec4 maps[28]; /* pads one slot to the 256 words the renderer writes */
};

layout(set = 0, binding = 0) uniform texture2D images[];
layout(set = 0, binding = 0) uniform texture2DArray arrays[];
layout(set = 0, binding = 0) uniform textureCube cubes[];
layout(set = 0, binding = 1) uniform writeonly image2D stores[];
layout(set = 0, binding = 2) readonly buffer Frames { Frame frames[]; } frameBuffers[];
layout(set = 0, binding = 2) readonly buffer Reals { vec4 v[]; } reals[];
layout(set = 0, binding = 3) uniform sampler samplers[4];
layout(push_constant) uniform Push { uint slot, a, b, c, d, e, f, g; vec4 p, q; } push;

#define frame frameBuffers[0].frames[push.slot]
#define HEIGHTS frame.maps[0][0]
#define DEPTH frame.maps[1][0]
#define ALBEDO frame.maps[1][1]
#define NORMAL frame.maps[1][2]
#define SURFACE frame.maps[1][3]
#define VELOCITY frame.maps[2][0]
#define SHADOWS frame.maps[2][1]
#define SKY frame.maps[2][2]
#define TRANSMIT frame.maps[2][3]
#define LAYERS frame.maps[3][0]
#define RELIEFS frame.maps[3][1]
#define NOISE frame.maps[3][2]
#define OCCLUSION frame.maps[3][3]
#define PROBE frame.maps[4][0]

#define VERTICES frame.maps[4][1]
#define PLANTS frame.maps[4][2]
#define COMMANDS frame.maps[4][3]
#define LEAVES frame.maps[5][0]
#define LEAFRELIEF frame.maps[5][1]
#define CARDS frame.maps[5][2]
#define CARDRELIEF frame.maps[5][3]

#define WRAP samplers[0]
#define CLAMP samplers[1]
#define NEAREST samplers[2]
#define COMPARE samplers[3]
#define map(id, s, uv) texture(sampler2D(images[id], s), uv)
#define mapLod(id, s, uv, l) textureLod(sampler2D(images[id], s), uv, l)

const float PI = 3.14159265;

float sat(float x) { return clamp(x, 0.0, 1.0); }
vec3 sat(vec3 x) { return clamp(x, 0.0, 1.0); }
float square(float x) { return x * x; }
vec3 square3(vec3 x) { return x * x; }
float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

vec2 packNormal(vec3 n) {
    n /= abs(n.x) + abs(n.y) + abs(n.z);
    vec2 s = vec2(n.x >= 0.0 ? 1.0 : -1.0, n.y >= 0.0 ? 1.0 : -1.0);
    return n.z >= 0.0 ? n.xy : (1.0 - abs(n.yx)) * s;
}

vec3 unpackNormal(vec2 e) {
    vec3 n = vec3(e, 1.0 - abs(e.x) - abs(e.y));
    float t = max(-n.z, 0.0);
    n.xy += vec2(n.x >= 0.0 ? -t : t, n.y >= 0.0 ? -t : t);
    return normalize(n);
}

float roadCenter(float z) { return 65.0 * sin(z / 118.0) + 60.0 + 5.0 * sin(z / 42.0); }
float roadSlope(float z) { return 65.0 / 118.0 * cos(z / 118.0) + 5.0 / 42.0 * cos(z / 42.0); }

/* Position relative to the eye from a screen position and its depth. */
vec3 pointFrom(vec2 uv, float z) {
    vec3 ray = frame.inverse[0].xyz * (uv.x * 2.0 - 1.0) + frame.inverse[1].xyz * (1.0 - uv.y * 2.0) + frame.inverse[3].xyz;
    return ray / (max(z, 1e-7) * frame.inverse[2].w);
}

const float SPACING[4] = float[4](0.5, 2.0, 8.0, 32.0);

float heightAt(int level, vec2 p) {
    return textureLod(sampler2DArray(arrays[HEIGHTS], WRAP), vec3((p / SPACING[level] + 0.5) / 1024.0, level), 0.0).r;
}

/* Finest level that contains the point, plus the blend toward the next one. */
void levelAt(vec2 p, out int level, out float blend) {
    vec2 d = abs(p - frame.eye.xz);
    float far = max(d.x, d.y);
    level = far < 246.0 ? 0 : far < 984.0 ? 1 : far < 3936.0 ? 2 : 3;
    float edge = 492.0 * SPACING[level];
    blend = level == 3 ? 0.0 : smoothstep(0.75, 0.98, far / edge);
}

float ground(vec2 p) {
    int level;
    float blend;
    levelAt(p, level, blend);
    float h = heightAt(level, p);
    return blend > 0.0 ? mix(h, heightAt(level + 1, p), blend) : h;
}

vec3 slopeAt(int level, vec2 p) {
    float s = SPACING[level];
    return vec3(heightAt(level, p - vec2(s, 0)) - heightAt(level, p + vec2(s, 0)), 2.0 * s,
                heightAt(level, p - vec2(0, s)) - heightAt(level, p + vec2(0, s)));
}

vec3 groundNormal(vec2 p) {
    int level;
    float blend;
    levelAt(p, level, blend);
    vec3 n = normalize(slopeAt(level, p));
    return blend > 0.0 ? normalize(mix(n, normalize(slopeAt(level + 1, p)), blend)) : n;
}

vec4 noiseAt(vec2 p) { return textureLod(sampler2D(images[NOISE], WRAP), p, 0.0); }

/* What grows or lies at a point. Plants and ground materials share it. */
struct Cover { float rock, snow, high, forest, scree; };

Cover coverAt(vec2 p, float height, float steep, vec4 wide, vec4 broad, vec4 fine) {
    Cover c;
    float line = height + (wide.g - 0.5) * 220.0 + (broad.g - 0.5) * 60.0;
    c.rock = smoothstep(0.17, 0.34, steep + (broad.r - 0.5) * 0.14 + (fine.g - 0.5) * 0.08);
    c.snow = smoothstep(560.0, 700.0, line) * (1.0 - smoothstep(0.22, 0.46, steep));
    c.high = smoothstep(260.0, 480.0, line);
    float slope = smoothstep(32.0, 75.0, height);
    c.forest = smoothstep(0.42, 0.66, wide.r + (broad.b - 0.5) * 0.45 + slope * 0.2 - 0.06) * (1.0 - c.high) * (1.0 - smoothstep(0.24, 0.42, steep));
    c.scree = smoothstep(0.1, 0.2, steep) * smoothstep(0.5, 0.7, broad.r);
    return c;
}

vec3 meadowTint(vec4 wide, vec4 broad, float high) {
    return mix(vec3(0.80, 1.0, 0.58), vec3(1.30, 1.10, 0.60), clamp(wide.b * 1.1 + broad.a * 0.5 - 0.5 + high * 0.6, 0.0, 1.0));
}

float hash(uvec3 v) {
    v = v * 1664525u + 1013904223u;
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    v ^= v >> 16u;
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    return float(v.x >> 8) / 16777216.0;
}

/* Slope of the rings that drops leave on standing water. */
vec2 ripples(vec2 p, float seconds) {
    vec2 slope = vec2(0);
    for (int i = 0; i < 3; ++i) {
        vec2 q = p / 0.32 + float(i) * vec2(0.37, 0.71), cell = floor(q);
        float shift = hash(uvec3(ivec3(cell, i)));
        float beat = seconds * 1.6 + shift, age = fract(beat);
        uint turn = uint(int(floor(beat)));
        vec2 at = 0.3 + 0.4 * vec2(hash(uvec3(ivec2(cell), turn)), hash(uvec3(ivec2(cell).yx, turn + 7u)));
        vec2 o = fract(q) - at;
        float away = length(o), ring = away - age * 0.3;
        slope += o / max(away, 1e-3) * sin(ring * 90.0) * exp(-square(ring * 26.0)) * (1.0 - age);
    }
    return slope;
}

float dither(vec2 pixel, float time) {
    return fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))) + time * 0.61803399);
}
