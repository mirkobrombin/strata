#include "common.glsl"
/* Shows what one part of the renderer knows in place of the finished picture. A wave of blocks carries the change over the scene:
   what it has passed shows the way modes.x, and the rest still shows the way modes.y. Way 0 is the finished picture. */
out vec4 result;

vec3 normalOf(ivec2 at) { return unpackNormal(texelFetch(normalMap, at, 0).xy); }

/* Lines where the direction or the distance changes. */
float outline(ivec2 at, float z) {
    ivec2 last = textureSize(depthMap, 0) - 1;
    vec3 n = normalOf(at);
    float line = 0.0;
    for (int i = 0; i < 4; ++i) {
        ivec2 q = clamp(at + ivec2(i == 0 ? 1 : i == 1 ? -1 : 0, i == 2 ? 1 : i == 3 ? -1 : 0), ivec2(0), last);
        float w = texelFetch(depthMap, q, 0).r;
        if (w == 0.0 && z == 0.0) continue;
        if (w > 0.0 && z > 0.0) line = max(line, smoothstep(0.08, 0.4, 1.0 - dot(n, normalOf(q))));
        line = max(line, smoothstep(0.04, 0.12, abs(w - z) / max(w, z)));
    }
    return line;
}

void main() {
    ivec2 at = ivec2(gl_FragCoord.xy);
    float z = texelFetch(depthMap, at, 0).r;
    vec3 point = pointFrom((vec2(at) + 0.5) * frame.size.zw, z);
    bool sky = z == 0.0;
    float far = 240.0;
    if (!sky) {
        vec3 place = point + frame.eye.xyz;
        float cell = length(place - pushP.xyz) < 14.0 ? 0.5 : 2.0;
        far = min(length((floor(place / cell) + 0.5) * cell - pushP.xyz), 239.0);
    }
    float gap = pushP.w - far;
    int way = gap > 0.0 ? modes.x : modes.y;
    float edge = sky ? 0.0 : exp(-abs(gap) * 14.0 / (1.0 + 0.25 * far)) * step(0.0, gap);
    if (way == 0 && edge < 0.02) discard;
    vec3 c = vec3(0);
    vec3 n = sky ? vec3(0) : normalOf(at);
    if (way == 1) c = sky ? vec3(0.42, 0.15, 0.04) : square3(texelFetch(albedoMap, at, 0).rgb) * 0.62;
    if (way == 2) c = sky ? vec3(0.30) : vec3(0.02 + 0.42 * square(0.5 + 0.5 * dot(n, normalize(vec3(0.5, 0.8, 0.3))))) * texture(occlusionMap, (vec2(at) + 0.5) * frame.size.zw).r;
    if (way == 3) c = sky ? vec3(0.006) : square3(n * 0.5 + 0.5) * 0.42;
    if (way == 4) c = mix(vec3(0.0025, 0.0027, 0.0035), vec3(1.0, 0.24, 0.02) * (sky ? 1.0 : exp(-length(point) * 0.012)), outline(at, z));
    vec3 glow = vec3(3.0, 0.8, 0.08) * edge;
    result = way == 0 ? vec4(glow, edge) : vec4(c * (1.0 - edge) + glow, 1.0);
}
