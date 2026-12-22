#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
#include "plant.glsl"
layout(location = 0) out vec4 tint;    /* color, occlusion */
layout(location = 1) out vec3 normal;

/* One tuft: eight vertices per blade, two along each of three joints and the tip. */
void main() {
    Plant plant = plants[PLANTS].v[gl_InstanceIndex];
    uint blade = gl_VertexIndex / 8u, part = gl_VertexIndex % 8u, seed = floatBitsToUint(plant.turn.w) ^ blade * 977u;
    float r1 = hash(uvec3(seed, 1, blade)), r2 = hash(uvec3(seed, 2, blade)), r3 = hash(uvec3(seed, 3, blade)), r4 = hash(uvec3(seed, 4, blade));
    float up = part == 6u ? 1.0 : float(part / 2u) / 3.0, side = part == 6u ? 0.0 : float(part % 2u) - 0.5;
    float spread = push.a == 0u ? 0.34 : 0.75;
    float a = r1 * 2.0 * PI, face = r2 * 2.0 * PI;
    vec3 root_ = vec3(cos(a), 0, sin(a)) * sqrt(r3) * spread, along = vec3(cos(face), 0, sin(face)), across = vec3(-along.z, 0, along.x);
    float tall = plant.place.w * mix(0.16, 0.36, r4), bend = tall * mix(0.15, 0.75, fract(r3 * 7.7));
    float gust = 0.0;
    vec3 seen = plant.place.xyz + root_ - frame.eye.xyz;
    seen.y += -dot(groundNormal(plant.place.xz).xz, root_.xz) ;
    float far = length(seen), wide = max(0.0055, far * 0.00085) * (1.0 - up * up * 0.75);
    seen += across * side * wide * 2.0 + vec3(0, tall * (up - 0.18 * up * up), 0) + along * (bend + gust) * up * up;
    vec4 broad = noiseAt(plant.place.xz / 67.0), meadow = noiseAt(plant.place.xz / 410.0);
    vec3 color = mix(vec3(0.040, 0.072, 0.016), vec3(0.17, 0.21, 0.062), up * up * 0.8 + 0.2 * r4) * meadowTint(meadow, broad, 0.0);
    if (r2 > 0.86) color = mix(color, vec3(0.30, 0.24, 0.11), 0.55 * up);
    tint = vec4(color * mix(0.8, 1.2, r1), mix(0.4, 1.0, up));
    normal = normalize(vec3(0, 1.0, 0) + along * 0.35 * (1.0 - up) + across * side * 0.9);
    gl_Position = frame.clip * vec4(seen, 1);
}
