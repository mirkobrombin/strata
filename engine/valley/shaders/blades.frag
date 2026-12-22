#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
layout(location = 0) in vec4 tint;
layout(location = 1) in vec3 normal;
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec2 outNormal;
layout(location = 2) out vec4 outSurface;

void main() {
    outAlbedo = vec4(sqrt(sat(tint.rgb)), tint.a);
    outNormal = packNormal(normalize(normal));
    outSurface = vec4(0.55, 0, 0.75, 0);
}
