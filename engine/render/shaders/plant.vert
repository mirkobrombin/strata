#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
#include "plant.glsl"
layout(location = 0) out vec3 seen;
layout(location = 1) out vec3 normal;
layout(location = 2) out vec4 leaf;   /* texture position, layer, occlusion */
layout(location = 3) flat out vec2 kind;

/* c: 0 camera, 1 shadow, 2 bake of tree a seen from direction b */
void main() {
    vec4 a = reals[VERTICES].v[gl_VertexIndex * 2], b = reals[VERTICES].v[gl_VertexIndex * 2 + 1];
    vec3 n = unfold(b.xy);
    leaf = vec4(a.w, b.z, b.w, 1);
    if (push.c == 2u) {
        vec2 size = CARD_SIZE[push.a];
        float yaw = float(push.b) * PI * 0.25;
        vec3 p = spin(a.xyz, -yaw);
        float tall = push.a == 0u ? 19.0 : 10.8;
        leaf.w = mix(0.3, 1.0, sat(length(a.xz) / max(0.23 * (tall - a.y), 0.4)));
        seen = p; normal = n; kind = vec2(0);
        vec2 tile = vec2((float(push.b) + 0.5 + clamp(p.x / size.x, -0.495, 0.495)) / 8.0, (float(push.a) + 1.0 - clamp((p.y + 0.6) / size.y, 0.0, 0.995)) / 2.0);
        gl_Position = vec4(tile.x * 2.0 - 1.0, 1.0 - tile.y * 2.0, 0.5 + p.z / 60.0, 1);
        return;
    }
    Plant plant = plants[PLANTS].v[gl_InstanceIndex];
    vec3 p = spin(a.xyz, plant.turn.x) * plant.place.w;
    kind = plant.turn.yw;
    if (kind.x < 1.5) {
        float tall = kind.x < 0.5 ? 19.0 : 10.8;
        leaf.w = mix(0.3, 1.0, sat(length(a.xz) / max(0.23 * (tall - a.y), 0.4)));
    } else if (kind.x > 2.5) leaf.w = sat(0.35 + a.y * 5.0);
    seen = p + plant.place.xyz - frame.eye.xyz;
    normal = spin(n, plant.turn.x);
    gl_Position = project(seen);
}
