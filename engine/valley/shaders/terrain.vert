#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
layout(location = 0) out vec3 world;

void main() {
    vec4 tile = reals[push.a].v[push.b + gl_InstanceIndex];
    vec2 grid = vec2(gl_VertexIndex % 33, gl_VertexIndex / 33);
    float cell = tile.z / 32.0;
    vec2 p = tile.xy + grid * cell;
    float far = length(p - frame.eye.xz);
    float morph = sat((far / tile.w - 0.62) / 0.33);
    p -= fract(grid * 0.5) * 2.0 * cell * morph;
    world = vec3(p.x, ground(p), p.y);
    mat4 clip = push.c == 0 ? frame.clip : frame.shadows[push.d];
    gl_Position = clip * vec4(world - frame.eye.xyz, 1);
}
