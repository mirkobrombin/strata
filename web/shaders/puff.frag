#include "common.glsl"
in vec2 spot;
in vec4 look;
flat in float kind;
in float away;
out vec4 result;

void main() {
    float r = dot(spot, spot);
    if (r > 1.0) discard;
    float z = texelFetch(depthMap, ivec2(gl_FragCoord.xy), 0).r, behind = z == 0.0 ? 1e4 : frame.clip[3].z / z;
    float soft = sat((behind - away) / (kind == 0.0 ? 0.35 : 0.03)) * sat((away - 0.12) * 4.0);
    if (kind == 1.0) { float k = (1.0 - r) * (1.0 - r); result = vec4(clean(vec4(look.rgb * look.a * k * k * soft, 0)).rgb, 0); return; }
    float shape = kind == 2.0 ? sat((1.0 - r) * 2.0) : (1.0 - r) * (1.0 - r) * (0.35 + 1.1 * textureLod(noiseMap, spot * 0.21 + look.a * 0.3 + 0.5, 0.0).g);
    float a = sat(look.a * shape * soft);
    result = clean(vec4(look.rgb * a, a));
}
