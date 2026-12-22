#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
layout(location = 5) in vec3 earlier;
layout(location = 6) in vec3 now;
layout(location = 0) out vec2 outMove;

/* Screen motion since the previous frame. An exact zero means that only the camera moved. */
void main() {
    vec2 a = now.xy / now.z, b = earlier.xy / earlier.z;
    a -= vec2(frame.jitter.z, frame.jitter.w);
    vec2 moved = (a - b) * vec2(0.5, -0.5);
    if (abs(moved.x) < 1e-6) moved.x = 1e-6;
    outMove = moved;
}
