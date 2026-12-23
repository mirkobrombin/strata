#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
#include "prop.glsl"
layout(location = 0) out vec3 seen;
layout(location = 1) out vec3 normal;
layout(location = 2) out vec3 local;
layout(location = 3) flat out uint id;
layout(location = 4) out vec3 side;
layout(location = 5) flat out vec4 tint;
layout(location = 6) flat out vec2 coat;

vec3 levels(float packed) {
    /* Whole numbers up to 24 bits are exact. Adding a half would turn white into blue. */
    uint bits = uint(packed);
    vec3 v = vec3(bits & 255u, (bits >> 8) & 255u, bits >> 16) / 255.0;
    return v * v;
}

/* Boxes and cylinders. Place is the center and the heading, size holds half extents and the shape. */
void main() {
    id = push.b + gl_InstanceIndex;
    Prop p = props[PROPS].v[id];
    int face = gl_VertexIndex / 6;
    vec2 c = vec2[6](vec2(-1, -1), vec2(1, -1), vec2(-1, 1), vec2(-1, 1), vec2(1, -1), vec2(1, 1))[gl_VertexIndex % 6];
    vec3 n, q;
    tint = vec4(1, 1, 1, 0);
    coat = vec2(1);
    if (push.e > 0u) {
        /* A model: its triangles lie in the box from -1 to 1. */
        uint at = (push.e - 1u + gl_VertexIndex) * 2u;
        vec4 a = reals[MODELS].v[at], b = reals[MODELS].v[at + 1u];
        q = a.xyz;
        n = normalize(b.xyz / p.size.xyz);
        tint.rgb = levels(a.w);
        vec3 f = levels(b.w);
        coat = f.xy;
        tint.w = f.z > 0.0 ? 1.0 : 0.0;
    } else if (p.size.w < 0.5) {
        if (face >= 6) { gl_Position = vec4(0); return; }
        float s = (face & 1) == 0 ? 1.0 : -1.0;
        int axis = face / 2;
        n = axis == 0 ? vec3(s, 0, 0) : axis == 1 ? vec3(0, s, 0) : vec3(0, 0, s);
        q = axis == 0 ? vec3(s, c.y, -c.x * s) : axis == 1 ? vec3(c.x, s, -c.y * s) : vec3(c.x * s, c.y, s);
    } else {
        /* Sixteen sides and two caps. */
        if (face < 16) {
            float a = (float(face) + c.x * 0.5) * PI / 8.0;
            n = vec3(sin(a), 0, cos(a));
            q = vec3(n.x, c.y, n.z);
        } else {
            float s = (face & 1) == 0 ? 1.0 : -1.0, a = (float((face - 16) / 2) * 2.0 + c.x) * PI / 16.0;
            n = vec3(0, s, 0);
            q = c.y < 0.0 ? vec3(0, s, 0) : vec3(sin(a), s, cos(a));
        }
    }
    local = q * p.size.xyz;
    side = n;
    float s = sin(p.place.w), k = cos(p.place.w);
    vec3 r = vec3(k * local.x + s * local.z, local.y, k * local.z - s * local.x);
    normal = vec3(k * n.x + s * n.z, n.y, k * n.z - s * n.x);
    seen = r + p.place.xyz - frame.eye.xyz;
    gl_Position = (push.c == 0u ? frame.clip : frame.shadows[push.d]) * vec4(seen, 1);
}
