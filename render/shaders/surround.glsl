/* Sun shadows, sky irradiance and the reflection model shared by the lighting passes. */
const vec2 DISK[12] = vec2[12](
    vec2(-0.326, -0.406), vec2(-0.840, -0.074), vec2(-0.696, 0.457), vec2(-0.203, 0.621),
    vec2(0.962, -0.195), vec2(0.473, -0.480), vec2(0.519, 0.767), vec2(0.185, -0.893),
    vec2(0.507, 0.064), vec2(0.896, 0.412), vec2(-0.322, -0.933), vec2(-0.792, -0.598));

float shadow(vec3 point, vec3 n, float depth, float noise) {
    int c = depth < frame.splits.x ? 0 : depth < frame.splits.y ? 1 : depth < frame.splits.z ? 2 : 3;
    if (depth > frame.splits.w) return 1.0;
    float texel = 2.0 / length(vec3(frame.shadows[c][0][0], frame.shadows[c][1][0], frame.shadows[c][2][0])) / 2048.0;
    vec4 p = frame.shadows[c] * vec4(point + n * texel * 2.0, 1);
    vec2 uv = vec2(p.x, -p.y) * 0.5 + 0.5;
    float radius = max(1.6 / 2048.0, 0.045 / (texel * 2048.0));
    float a = noise * 2.0 * PI, s = sin(a), t = cos(a), sum = 0.0;
    /* Four probes settle most points. Only the edge of a shadow takes all twelve. */
    int taps = 4;
    for (int i = 0; i < taps; ++i) {
        vec2 o = mat2(t, s, -s, t) * DISK[i] * radius;
        sum += texture(sampler2DArrayShadow(arrays[SHADOWS], COMPARE), vec4(uv + o, c, p.z));
        if (i == 3 && sum > 0.01 && sum < 3.99) taps = 12;
    }
    float lit = sum / float(taps);
    return mix(lit, 1.0, smoothstep(0.85, 1.0, depth / frame.splits.w));
}


vec3 irradiance(vec3 n) {
    vec4 c[9];
    for (int i = 0; i < 9; ++i) c[i] = reals[PROBE].v[i];
    return max(vec3(0), c[0].rgb + c[1].rgb * n.y + c[2].rgb * n.z + c[3].rgb * n.x + c[4].rgb * n.x * n.y +
        c[5].rgb * n.y * n.z + c[6].rgb * (3.0 * n.z * n.z - 1.0) + c[7].rgb * n.x * n.z + c[8].rgb * (n.x * n.x - n.y * n.y));
}

float ggx(float nh, float a) { float d = nh * nh * (a * a - 1.0) + 1.0; return a * a / (PI * d * d); }
float smith(float nv, float nl, float a) {
    return 0.5 / max(1e-5, nl * sqrt(nv * nv * (1.0 - a * a) + a * a) + nv * sqrt(nl * nl * (1.0 - a * a) + a * a));
}

vec2 environment(float nv, float rough) {
    vec4 r = rough * vec4(-1, -0.0275, -0.572, 0.022) + vec4(1, 0.0425, 1.04, -0.04);
    float a004 = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y;
    return vec2(-1.04, 1.04) * a004 + r.zw;
}

/* Surroundings for rays that leave the screen: sky, a line of trees and the ground. */
vec3 around(vec3 r) {
    vec3 up = irradiance(vec3(0, 1, 0)) + sunLight() * max(frame.sun.y, 0.0) / PI;
    float trees = noiseAt(vec2(atan(r.x, r.z) * 0.55, 0.31)).r * 0.2 + 0.05;
    vec3 color = mix(up * vec3(0.022, 0.032, 0.014), skyColor(vec3(r.x, max(r.y, 0.01), r.z)), smoothstep(trees - 0.07, trees + 0.1, r.y));
    return mix(up * vec3(0.055, 0.058, 0.045), color, smoothstep(-0.06, 0.0, r.y));
}
