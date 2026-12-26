#include "bind.glsl"
/* Four layers of noise that repeat, in place of the noise file of the renderer. */
out vec4 result;

float hash2(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

float cloud(vec2 p, float cells) {
    vec2 i = floor(p), f = fract(p), a = mod(i, cells), b = mod(i + 1.0, cells);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash2(a), hash2(vec2(b.x, a.y)), f.x), mix(hash2(vec2(a.x, b.y)), hash2(b), f.x), f.y);
}

void main() {
    vec2 uv = gl_FragCoord.xy / 512.0;
    vec4 sum = vec4(0);
    float weight = 0.5, cells = 6.0;
    for (int i = 0; i < 6; ++i) {
        for (int k = 0; k < 4; ++k) sum[k] += weight * cloud(uv * cells + float(k * 31 + i * 7), cells);
        weight *= 0.5;
        cells *= 2.0;
    }
    result = smoothstep(0.15, 0.85, sum);
}
