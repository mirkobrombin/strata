#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
#include "prop.glsl"
#include "material.glsl"
layout(location = 0) in vec3 seen;
layout(location = 1) in vec3 normal;
layout(location = 2) in vec3 local;
layout(location = 3) flat in uint id;
layout(location = 4) in vec3 face;
layout(location = 5) flat in vec4 tint;
layout(location = 6) flat in vec2 coat;
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec2 outNormal;
layout(location = 2) out vec4 outSurface;

/* Finish holds roughness, metal, light and the pattern: 1 slanted warning stripes, 2 weathered concrete, from 100 on a material. */
void main() {
    Prop p = props[PROPS].v[id];
    vec3 c = p.color.rgb * tint.rgb;
    int pattern = int(p.finish.w + 0.5);
    if (pattern == 1) c = mix(c, vec3(0.75), smoothstep(-0.02, 0.02, abs(fract((local.x + local.z + local.y) * 0.9) - 0.5) - 0.25));
    if (pattern == 2) {
        vec4 a = textureLod(sampler2D(images[NOISE], WRAP), (local.xz + local.yy) * 0.31, 0.0);
        c *= 0.75 + 0.5 * a.r;
    }
    vec4 surface = max(p.finish.z, tint.w) > 0.0 ? vec4(0.5, 0, 0, 0.5) : vec4(max(p.finish.x * coat.x, 0.04), p.finish.y * coat.y, 0, 0);
    if (pattern >= 100) {
        Look look = lookOf(pattern - 100, local, normalize(face), seen + frame.eye.xyz, c, p.color.w);
        c = look.color;
        surface = look.glow > 0.5 ? vec4(0.5, 0, 0, 0.5) : vec4(clamp(look.rough, 0.04, 1.0), sat(look.metal), 0, 0);
    }
    outAlbedo = vec4(sqrt(sat(c)), 1);
    outNormal = packNormal(normalize(normal));
    outSurface = surface;
}
