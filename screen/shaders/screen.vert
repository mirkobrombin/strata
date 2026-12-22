#version 460
#extension GL_GOOGLE_include_directive : require
#include "screen.glsl"
layout(location = 0) flat out uint id;
layout(location = 1) out vec2 at;

void main() {
    id = push.first + gl_InstanceIndex;
    vec2 corner = vec2[6](vec2(0, 0), vec2(1, 0), vec2(0, 1), vec2(0, 1), vec2(1, 0), vec2(1, 1))[gl_VertexIndex];
    vec4 area = lists[push.list].shapes[id].area;
    at = area.xy + corner * area.zw;
    vec2 p = at / push.size * 2.0 - 1.0;
    gl_Position = vec4(p.x, -p.y, 0, 1);
}
