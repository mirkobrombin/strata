#include "common.glsl"
#include "lamplist.glsl"
#include "torch.glsl"
#include "sky.glsl"
/* Air that is not clear: it hides what is far and shows the beam of the torch with the shadows in it. */
out vec4 result;
vec3 air;

/* Whether the sun reaches a place in the air. One probe is enough, because each pixel looks at other places. */
float sunny(vec3 p) {
    float far = length(p);
    int c = far < frame.splits.x ? 0 : far < frame.splits.y ? 1 : far < frame.splits.z ? 2 : 3;
    if (far > frame.splits.w) return 1.0;
    vec4 q = frame.shadows[c] * vec4(p, 1);
    return texture(shadowMaps, vec4(vec2(q.x, -q.y) * 0.5 + 0.5, c, q.z));
}

void main() {
    ivec2 pixel = ivec2(gl_FragCoord.xy);
    float z = texelFetch(depthMap, pixel, 0).r;
    vec3 point = pointFrom((vec2(pixel) + 0.5) * frame.size.zw, z), way = normalize(point);
    float far = z == 0.0 ? 200.0 : length(point), deep = far, sum = 0.0;
    /* Mist that lies on the ground gets thinner upwards, so the sky stays clear above it. */
    if (pushQ.w > 0.0) {
        float rise = way.y * far / pushQ.w;
        deep = far * exp(-max(frame.eye.y, 0.0) / pushQ.w) * (abs(rise) > 1e-3 ? (1.0 - exp(-max(rise, -6.0))) / rise : 1.0);
    }
    float hidden = 1.0 - exp(-pushP.w * deep);
    Lamp l = lampList.v[0];
    if (pushQ.x > 0.0) {
        float reach = min(far, 13.0), start = dither(vec2(pixel) + 7.0, frame.weather.w);
        for (int i = 0; i < 7; ++i) {
            float t = (float(i) + start) / 7.0;
            t *= t * reach;
            vec3 p = way * t, to = l.place.xyz - frame.eye.xyz - p;
            float d = dot(to, to);
            sum += torchlight(p, vec3(0)) / (d + 0.12) * 2.0 * sqrt(max(t, 0.0) * reach) / 7.0;
        }
    }
    /* What each lamp leaves in the air between the eye and the surface, as if the air were even. */
    vec3 halo = vec3(0);
    if (pushQ.y > 0.0) {
        int many = int(lampList.count.x);
        for (int i = 1; i < many; ++i) {
            vec3 to = lampList.v[i].place.xyz - frame.eye.xyz;
            float along = dot(to, way), gap = sqrt(max(dot(to, to) - along * along, 0.0) + 0.05), reach = lampList.v[i].place.w;
            if (gap > reach) continue;
            float sum_ = (atan((min(far, along + reach) - along) / gap) + atan(min(along, reach) / gap)) / gap;
            halo += lampList.v[i].color.rgb * max(sum_, 0.0) * square(1.0 - gap / reach);
        }
    }
    air = halo * pushQ.y;
    if (pushQ.z > 0.0) {
        /* The shafts that the sun draws between the leaves. */
        float reach = min(far, min(70.0, frame.splits.w)), start = dither(vec2(pixel) + 3.0, frame.weather.w), lit = 0.0;
        for (int i = 0; i < 12; ++i) {
            float t = (float(i) + start) / 12.0;
            lit += sunny(way * t * t * reach) * t * 2.0 / 12.0;
        }
        float c = max(dot(way, frame.sun.xyz), 0.0);
        air += sunLight() * directIs.x * lit * (1.0 - exp(-0.022 * reach)) * (0.05 + 0.10 * c * c + 0.42 * pow(c, 9.0)) * pushQ.z;
    }
    result = clean(vec4(pushP.rgb * hidden + l.color.rgb * sum * pushQ.x * 0.05 + air, hidden));
}
