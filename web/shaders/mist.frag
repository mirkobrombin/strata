#include "common.glsl"
#include "lamplist.glsl"
#include "torch.glsl"
/* Air that is not clear: it hides what is far and shows the beam of the torch with the shadows in it. */
out vec4 result;

void main() {
    ivec2 pixel = ivec2(gl_FragCoord.xy);
    float z = texelFetch(depthMap, pixel, 0).r;
    vec3 point = pointFrom((vec2(pixel) + 0.5) * frame.size.zw, z), way = normalize(point);
    float far = z == 0.0 ? 200.0 : length(point), hidden = 1.0 - exp(-pushP.w * far), sum = 0.0;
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
    result = clean(vec4(pushP.rgb * hidden + l.color.rgb * sum * pushQ.x * 0.05, hidden));
}
