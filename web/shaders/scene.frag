#include "common.glsl"
in vec3 seen, local, normal, light, glow;
in vec4 now, past;
in vec3 tint;
in float wet;
flat in float stuff;
flat in vec3 bright;
in float open;
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec4 outNormal;
layout(location = 2) out vec4 outSurface;
layout(location = 3) out vec4 outBaked;

/* Colors with roughness, and slopes with openness and height, one layer for each material. */
uniform highp sampler2DArray layerMaps, reliefMaps;
uniform vec4 sizes[24];

void side(vec2 uv, vec3 u, vec3 v, float layer, float weight, bool turned, inout vec4 color, inout vec4 relief, inout vec3 bump) {
    if (turned) { uv = uv.yx; vec3 t = u; u = v; v = t; }
    uv *= sizes[int(layer)].x;
    vec4 c = texture(layerMaps, vec3(uv, layer)), r = texture(reliefMaps, vec3(uv, layer));
    vec2 slope = r.xy * 2.0 - 1.0;
    /* Up close the same material comes back smaller, so that a wall never turns into a smear. */
    float close = smoothstep(4.0, 0.8, length(seen));
    if (close > 0.0) {
        vec2 fine = uv * 5.37 + 0.31;
        vec3 middle = textureLod(layerMaps, vec3(uv, layer), 7.0).rgb + 0.05, grain = (texture(layerMaps, vec3(fine, layer)).rgb + 0.05) / middle;
        c.rgb *= mix(vec3(1), clamp(vec3(dot(grain, vec3(0.3333))), 0.6, 1.4), close * 0.45);
        slope += (texture(reliefMaps, vec3(fine, layer)).xy * 2.0 - 1.0) * close * 0.55;
    }
    color += c * weight;
    relief += r * weight;
    bump += (u * slope.x + v * slope.y) * weight;
}

void main() {
#if defined(COPIES) || defined(BONES)
    const bool body = true;
#else
    const bool body = false;
#endif
    vec4 paint = vec4(tint, stuff);
    /* Material 32 is light itself: its color is how bright it is. From 33 on come the materials after the sixteenth. */
    bool lit = stuff > 31.5 && stuff < 32.5, more = stuff > 32.5;
    if (lit) paint.rgb = bright;
    bool turned = stuff > 15.5 && stuff < 31.5;
    float kind = lit ? 14.0 : more ? stuff - 17.0 : turned ? stuff - 16.0 : stuff;
    turned = turned && !lit;
    vec3 n = normalize(normal), at = body ? local : seen + frame.eye.xyz;
    vec3 flat_ = body ? n : normalize(cross(dFdx(seen), dFdy(seen)));
    vec3 w = pow(abs(n), vec3(6.0));
    w /= w.x + w.y + w.z;
    vec4 color = vec4(0), relief = vec4(0);
    vec3 bump = vec3(0);
    if (w.x > 0.03) side(at.zy, vec3(0, 0, 1), vec3(0, 1, 0), kind, w.x, turned, color, relief, bump);
    if (w.y > 0.03) side(at.xz, vec3(1, 0, 0), vec3(0, 0, 1), kind, w.y, turned, color, relief, bump);
    if (w.z > 0.03) side(at.xy, vec3(1, 0, 0), vec3(0, 1, 0), kind, w.z, turned, color, relief, bump);
    float total = max(color.a, 0.01), depth = length(seen);
    vec3 albedo = square3(color.rgb) * paint.rgb;
    float strength = sizes[int(kind)].y * (1.0 - smoothstep(12.0, 45.0, depth));
    vec3 m = normalize(n + (bump - n * dot(bump, n)) * strength);
    if (dot(m, seen) > 0.0) m = normalize(m - seen * dot(m, seen) / dot(seen, seen) * 1.01);
    float rough = clamp(relief.w, 0.05, 1.0), shut = relief.z, metal = sizes[int(kind)].z * smoothstep(0.75, 0.35, rough);
    /* What is wet is darker, and it mirrors. */
    albedo *= 1.0 - 0.45 * wet;
    rough = mix(rough, 0.13 + 0.25 * rough, wet);
    /* Slopes too small to see make a surface rougher instead of making it sparkle. */
    vec3 spread = fwidth(m);
    rough = sqrt(clamp(rough * rough + min(dot(spread, spread) * 0.5, 0.18), 0.0025, 1.0));
    vec3 fire = lit ? paint.rgb * (body ? 1.0 : pushP.x) : vec3(0);
    float shine = max(fire.r, max(fire.g, fire.b));
    outAlbedo = vec4(sqrt(sat(shine > 0.0 ? fire / max(shine, 1.0) : albedo)), sat(open) * shut);
    vec2 a = now.xy / now.w, b = past.xy / past.w, moved = body ? vec2(a.x - b.x, b.y - a.y) * 0.5 : vec2(0);
    outNormal = clean(vec4(packNormal(m), moved));
    outSurface = shine > 0.0 ? vec4(0.5, 0, 1.0 - sat(shine), 0.5) : vec4(rough, metal, 0, sizes[int(kind)].w);
    /* A glow is light that a thing gives to its own color: it still takes the light of the lamps. */
    outBaked = clean(vec4(light * mix(1.0, shut, 0.5) + glow * 2.5, 1));
}
