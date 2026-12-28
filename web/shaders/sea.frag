#include "common.glsl"
#include "waves.glsl"
in vec3 seen;
in vec2 spot;
in vec4 now, past;
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec4 outNormal;
layout(location = 2) out vec4 outSurface;
layout(location = 3) out vec4 outBaked;
uniform vec4 seaColor;

void main() {
    float far = length(seen), wide = max(length(dFdx(spot)), length(dFdy(spot))), lost;
    vec3 wave = waves(spot, seaIs.z, wide * 2.0, lost);
    /* Ripples that the wind draws on top, in two layers that pass each other. */
    vec2 drift = vec2(0.021, 0.013) * seaIs.z;
    vec4 a = texture(noiseMap, spot * 0.115 + drift), b = texture(noiseMap, spot.yx * 0.27 - drift * 1.7);
    vec2 slope = wave.yz + (vec2(a.r + b.g, a.g + b.r) - 1.0) * 0.30 * seaIs.y * exp(-wide * 5.0);
    vec3 n = normalize(vec3(-slope.x, 1.0, -slope.y));
    if (dot(n, seen) > 0.0) n = normalize(n - seen * dot(n, seen) / dot(seen, seen) * 1.02);
    float crest = sat(wave.x / max(0.75 * seaIs.y, 0.01) + 0.35);
    /* The sun shines through the top of a wave, and foam stays where waves broke. */
    vec3 color = seaColor.rgb * (0.55 + 1.6 * crest * crest);
    float foam = smoothstep(0.86, 1.10, crest + 0.45 * (a.b + b.b - 1.0)) * smoothstep(0.35, 0.65, texture(noiseMap, spot * 0.9 + drift * 2.0).r) * exp(-far * 0.006);
    color = mix(color, vec3(0.75, 0.80, 0.82), foam * 0.8);
    float rough = sqrt(clamp(0.0035 + lost + min(dot(fwidth(n), fwidth(n)) * 0.35, 0.05), 0.0036, 0.16));
    vec2 p = now.xy / now.w, q = past.xy / past.w;
    outAlbedo = vec4(sqrt(sat(color)), 1);
    outNormal = clean(vec4(packNormal(n), vec2(p.x - q.x, q.y - p.y) * 0.5));
    /* The surface is a clear layer over the color of the deep, so that ships and clouds show in it. */
    outSurface = vec4(mix(max(rough, 0.35), 0.8, foam), 0, 0, mix(1.0, 0.62, foam));
    outBaked = vec4(0, 0, 0, 1);
}
