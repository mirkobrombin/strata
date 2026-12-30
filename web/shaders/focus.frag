#include "common.glsl"
/* The lens. pushP holds the distance that is sharp, how strong the blur is and its largest radius as a share of the height. The first
   way gathers the blur in half the size, the second lays it over the sharp picture. */
in vec2 spot;
out vec4 result;

float distanceAt(vec2 uv) {
    float z = textureLod(depthMap, uv, 0.0).r;
    return z == 0.0 ? 4000.0 : frame.clip[3].z / z;
}

float blurAt(float d) { return clamp(pushP.y * (d - pushP.x) / d, -1.0, 1.0); }

void main() {
    vec2 uv = gl_FragCoord.xy * pushQ.xy;
    float here = distanceAt(uv), own = abs(blurAt(here));
    if (modes.x == 1) {
        vec4 sharp = texelFetch(firstMap, ivec2(gl_FragCoord.xy), 0), soft = texture(secondMap, uv);
        result = clean(vec4(mix(sharp.rgb, soft.rgb, smoothstep(0.06, 0.24, max(own, soft.a))), sharp.a));
        return;
    }
    vec2 step_ = vec2(frame.target.y * frame.target.z, 1.0) * pushP.z;
    vec3 sum = texture(firstMap, uv).rgb;
    float total = 1.0, before = 0.0, turn = dither(gl_FragCoord.xy, 0.0) * 0.9;
    for (int i = 0; i < 44; ++i) {
        float r = sqrt((float(i) + 0.6) / 44.0), a = float(i) * 2.399963 + turn;
        vec2 at = uv + vec2(cos(a), sin(a)) * r * step_;
        float d = distanceAt(at), wide = blurAt(d);
        /* What is sharp keeps its color for itself. What is close spreads over what lies behind it. */
        float reach = d > here ? min(abs(wide), own * 1.6) : abs(wide);
        float weight = smoothstep(r - 0.12, r + 0.06, reach);
        sum += mix(sum / total, texture(firstMap, at).rgb, weight);
        total += 1.0;
        if (d < here - 0.05) before = max(before, weight * abs(wide));
    }
    result = clean(vec4(sum / total, before));
}
