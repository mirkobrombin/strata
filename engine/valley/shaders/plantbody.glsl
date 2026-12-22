layout(location = 0) in vec3 seen;
layout(location = 1) in vec3 normal;
layout(location = 2) in vec4 leaf;
layout(location = 3) flat in vec2 kind;
#ifdef BAKE
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outRelief;
#elif !defined(CUT)
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec2 outNormal;
layout(location = 2) out vec4 outSurface;
#endif

const float BARK = 12.0;

void main() {
    vec3 at = vec3(leaf.xy, leaf.z);
    vec4 color = texture(sampler2DArray(arrays[LEAVES], WRAP), at);
    if (leaf.z < BARK) {
        float level = textureQueryLod(sampler2DArray(arrays[LEAVES], WRAP), leaf.xy).x;
        /* Between the needles the threshold varies in time, and the resolve pass averages it. */
#ifdef BAKE
        if (color.a < 0.35) discard;
#else
        float soft = smoothstep(0.0, 1.5, level) * 0.85;
        if (color.a < mix(0.5, 0.08 + 0.84 * dither(gl_FragCoord.xy + leaf.z * 7.0, frame.weather.w), soft)) discard;
#endif
    }
#ifndef CUT
    vec4 relief = texture(sampler2DArray(arrays[LEAFRELIEF], WRAP), at);
    vec3 n = normalize(normal);
    bool needle = leaf.z < BARK;
    vec3 dx = dFdx(seen), dy = dFdy(seen);
    if (kind.x > 2.5 && dot(n, seen) > 0.0) n = normalize(n - 0.6 * dot(n, normalize(seen)) * normalize(seen));
    vec2 ux = dFdx(leaf.xy), uy = dFdy(leaf.xy);
    vec3 t = dx * uy.y - dy * ux.y, b = dy * ux.x - dx * uy.x;
    float size = max(dot(t, t), dot(b, b));
    vec2 bump = relief.xy * 2.0 - 1.0;
    if (size > 0.0) {
        float k = inversesqrt(size) * sign(ux.x * uy.y - ux.y * uy.x);
        n = normalize(n + (t * bump.x + b * bump.y) * k * (needle ? 0.45 : 0.9));
    }
    vec3 tint = needle ? vec3(0.44, 0.52, 0.44) * mix(0.7, 1.15, fract(kind.y)) * mix(vec3(0.62, 0.66, 0.78), vec3(1.25, 1.2, 0.95), leaf.w * leaf.w) : vec3(1);
    if (kind.x > 2.5) tint = vec3(0.92, 1.0, 0.72);
    if (kind.x == 2.0) tint = vec3(0.85);
    vec3 albedo = color.rgb * tint;
#ifdef BAKE
    outColor = vec4(sqrt(albedo * mix(0.55, 1.0, leaf.w)), 1);
    outRelief = vec4(n * 0.5 + 0.5, leaf.w);
#else
    outAlbedo = vec4(sqrt(albedo), relief.a * leaf.w);
    outNormal = packNormal(n);
    outSurface = vec4(needle ? 0.62 : relief.z, 0, needle ? 0.55 : kind.x > 2.5 ? 0.7 : 0.0, 0);
#endif
#endif
}
