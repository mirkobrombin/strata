#version 460
#extension GL_GOOGLE_include_directive : require
#include "screen.glsl"
layout(location = 0) flat out uint id;
layout(location = 1) out vec2 at;

void main() {
    id = push.first + gl_InstanceIndex;
    vec2 corner = vec2[6](vec2(0, 0), vec2(1, 0), vec2(0, 1), vec2(0, 1), vec2(1, 0), vec2(1, 1))[gl_VertexIndex];
    vec4 area = lists[push.list].shapes[id].area, tilt = lists[push.list].shapes[id].tilt;
    at = area.xy + corner * area.zw;
    vec2 on = at;
    float away = 1.0;
    if (tilt.w > 0.0) {
        vec2 from = at - tilt.xy;
        away = max(1.0 + from.x * sin(tilt.z) / tilt.w, 0.05);
        on = tilt.xy + vec2(from.x * cos(tilt.z), from.y) / away;
    }
    vec2 p = on / push.size * 2.0 - 1.0;
    gl_Position = vec4(vec2(p.x, -p.y) * away, 0, away);
}
