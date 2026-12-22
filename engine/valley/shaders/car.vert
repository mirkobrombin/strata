#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
#include "car.glsl"
layout(location = 0) out vec3 seen;
layout(location = 1) out vec3 normal;
layout(location = 2) out vec4 surface;
layout(location = 3) flat out int kind;
layout(location = 4) out vec3 local;
layout(location = 5) out vec3 earlier;
layout(location = 6) out vec3 now;
invariant gl_Position;

vec3 unfold(vec2 e) {
    vec3 n = vec3(e, 1.0 - abs(e.x) - abs(e.y));
    if (n.z < 0.0) n.xy = (1.0 - abs(n.yx)) * vec2(n.x >= 0.0 ? 1.0 : -1.0, n.y >= 0.0 ? 1.0 : -1.0);
    return normalize(n);
}

void main() {
    vec4 a = reals[CARVERTICES].v[gl_VertexIndex * 3], b = reals[CARVERTICES].v[gl_VertexIndex * 3 + 1], c = reals[CARVERTICES].v[gl_VertexIndex * 3 + 2];
    int id = int(a.w + 0.5), wheel = id / 64;
    kind = id % 64;
    vec3 n = unfold(b.xy);
    if (wheel > 0) n = wheelTurn(n, wheel, 8u);
    normal = vec3(dot(stateAt(0u).xyz, n), dot(stateAt(1u).xyz, n), dot(stateAt(2u).xyz, n));
    seen = bodyPoint(wheelMove(a.xyz, wheel, 8u), 0u);
    surface = vec4(b.zw, c.xy);
    local = a.xyz;
    gl_Position = (push.c == 0u ? frame.clip : frame.shadows[push.d]) * vec4(seen, 1);
    vec4 q = frame.previous * vec4(bodyPoint(wheelMove(a.xyz, wheel, 12u), 4u), 1);
    earlier = q.xyw;
    q = frame.inverse * vec4(0);
    vec4 r = frame.clip * vec4(seen, 1);
    now = vec3(r.xy, r.w);
}
