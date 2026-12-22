#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
#include "plant.glsl"
layout(location = 0) out vec3 leaf;   /* position on the card, direction in eighths */
layout(location = 1) flat out vec4 kind;

/* A distant tree: one quad with the picture taken from the nearest directions. */
void main() {
    Plant plant = plants[PLANTS].v[gl_InstanceIndex];
    vec3 at = plant.place.xyz - frame.eye.xyz;
    vec3 to = push.c == 0u ? -at : frame.sun.xyz * 100.0;
    float a = atan(to.x, to.z);
    vec2 corner = vec2((0x6 >> (gl_VertexIndex & 3)) & 1, (0xc >> (gl_VertexIndex & 3)) & 1);
    vec2 size = CARD_SIZE[int(plant.turn.y)] * plant.place.w;
    vec3 p = at + vec3(cos(a), 0, -sin(a)) * (corner.x - 0.5) * size.x + vec3(0, corner.y * size.y - 0.6 * plant.place.w, 0);
    leaf = vec3(corner.x, 1.0 - corner.y, mod((a - plant.turn.x) / (2.0 * PI) * 8.0, 8.0));
    kind = plant.turn;
    gl_Position = project(p);
}
