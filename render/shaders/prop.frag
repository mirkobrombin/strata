#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
#include "prop.glsl"
layout(location = 0) in vec3 seen;
layout(location = 1) in vec3 normal;
layout(location = 2) in vec3 local;
layout(location = 3) flat in uint id;
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec2 outNormal;
layout(location = 2) out vec4 outSurface;

/* Finish holds roughness, metal, light and the pattern: 1 slanted warning stripes, 2 weathered concrete. */
void main() {
    Prop p = props[PROPS].v[id];
    vec3 c = p.color.rgb;
    int pattern = int(p.finish.w + 0.5);
    if (pattern == 1) c = mix(c, vec3(0.75), smoothstep(-0.02, 0.02, abs(fract((local.x + local.z + local.y) * 0.9) - 0.5) - 0.25));
    if (pattern == 2) {
        vec4 a = textureLod(sampler2D(images[NOISE], WRAP), (local.xz + local.yy) * 0.31, 0.0);
        c *= 0.75 + 0.5 * a.r;
    }
    outAlbedo = vec4(sqrt(sat(c)), 1);
    outNormal = packNormal(normalize(normal));
    outSurface = p.finish.z > 0.0 ? vec4(0.5, 0, 0, 0.5) : vec4(p.finish.xy, 0, 0);
}
