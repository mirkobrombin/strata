#extension GL_EXT_nonuniform_qualifier : require
#extension GL_EXT_samplerless_texture_functions : require
#extension GL_EXT_shader_image_load_formatted : enable

struct Lamp { vec4 from, to, u, v, color; }; /* from.w is one when the camera sees the lamp */
struct Shot {
    vec4 eye, eyeTo, aim, aimTo;
    vec4 lens;    /* focal length, focal length at the end, roll, roll at the end */
    vec4 focus;   /* distance, aperture radius, wheel angle, wheel angle at the end */
    vec4 mood;    /* room brightness, exposure, front lamps, tail lamps */
    vec4 paint;   /* color, metal share */
    vec4 wall;    /* room color, haze */
    vec4 info;    /* lamp count, frame, floor polish, fade */
    Lamp lamps[24];
};

layout(set = 0, binding = 0) uniform texture2D images[];
layout(set = 0, binding = 1) uniform writeonly image2D stores[];
layout(set = 0, binding = 2) readonly buffer Shots { Shot shots[]; } shotBuffers[];
layout(set = 0, binding = 2) buffer Reals { float v[]; } reals[];
layout(set = 0, binding = 2) buffer Colors { vec4 v[]; } colors[];
layout(set = 0, binding = 3) uniform sampler samplers[4];
layout(push_constant) uniform Push { uint slot, shotBuffer, field, sum, width, height, first, count; uint a, b, c, d; vec4 p; } push;
#define shot shotBuffers[push.shotBuffer].shots[push.slot]

const ivec3 CELLS = ivec3(48, 64, 176);
const vec3 LOW = vec3(0.0, -0.80, -2.40);
const float CELL = 0.0275;

float sat(float x) { return clamp(x, 0.0, 1.0); }
float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
float hash(uvec3 v) {
    v = v * 1664525u + 1013904223u;
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    v ^= v >> 16u;
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    return float(v.x >> 8) / 16777216.0;
}
