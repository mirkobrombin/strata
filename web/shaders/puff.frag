#include "common.glsl"
in vec2 spot;
in vec4 look;
flat in float kind;
in float away;
out vec4 result;

void main() {
    float r = dot(spot, spot);
    if (r > 1.0 && kind != 4.0) discard;
    float z = texelFetch(depthMap, ivec2(gl_FragCoord.xy), 0).r, behind = z == 0.0 ? 1e4 : frame.clip[3].z / z;
    float soft = sat((behind - away) / (kind == 0.0 ? 0.35 : 0.03)) * sat((away - 0.12) * 4.0);
    if (kind == 1.0) { float k = (1.0 - r) * (1.0 - r); result = vec4(clean(vec4(look.rgb * look.a * k * k * soft, 0)).rgb, 0); return; }
    if (kind == 4.0) {
        /* A shaft of light in dusty air: soft at the sides, weaker at its end. */
        float side = 1.0 - spot.x * spot.x, along = sat(0.5 - 0.5 * spot.y), dust = 0.75 + 0.5 * textureLod(noiseMap, vec2(spot.x * 0.15 + frame.eye.w * 0.004, spot.y * 0.3), 0.0).r;
        result = vec4(clean(vec4(look.rgb * look.a * side * side * along * dust * soft, 0)).rgb, 0);
        return;
    }
    if (kind == 3.0) {
        /* A drop is a small dark lens with a bright spot on its shoulder. */
        float a = sat((1.0 - r) * 3.0) * look.a, spark = smoothstep(0.30, 0.0, length(spot - vec2(-0.30, 0.35)));
        result = clean(vec4((look.rgb * (0.5 + 0.7 * r) + spark * dot(look.rgb, vec3(0.9))) * a, a));
        return;
    }
    float shape = kind == 2.0 ? sat((1.0 - r) * 2.0) : (1.0 - r) * (1.0 - r) * (0.35 + 1.1 * textureLod(noiseMap, spot * 0.21 + look.a * 0.3 + 0.5, 0.0).g);
    float a = sat(look.a * shape * soft);
    result = clean(vec4(look.rgb * a, a));
}
