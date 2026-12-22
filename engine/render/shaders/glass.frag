#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
#include "sky.glsl"
#include "surround.glsl"
layout(location = 0) in vec3 seen;
layout(location = 1) in vec3 normal;
layout(location = 0) out vec4 outColor;

/* Tinted glass over the lit image: reflections are added, the inside is dimmed. */
void main() {
    vec3 v = -normalize(seen), n = normalize(normal);
    if (dot(n, v) < 0.0) n = -n;
    float nv = max(dot(n, v), 1e-3), f = 0.04 + 0.96 * pow(1.0 - nv, 5.0);
    vec3 r = reflect(-v, n), h = normalize(v + frame.sun.xyz);
    float nl = dot(n, frame.sun.xyz);
    vec3 color = around(r) * f;
    if (nl > 0.0) color += sunLight() * shadow(seen, n, length(seen), dither(gl_FragCoord.xy, frame.weather.w)) * f * min(ggx(sat(dot(n, h)), 0.004) * 0.25 / max(nv, 0.05), 400.0);
    outColor = vec4(color, 1.0 - 0.42 * (1.0 - f));
}
