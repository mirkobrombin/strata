#include "common.glsl"
/* Lines on the ground, one for every meter and stronger ones for every ten. What stands in front hides them. */
in vec2 spot;
out vec4 result;

float lines(vec2 at, float step_, float wide) {
    vec2 p = at / step_, size_ = max(fwidth(p), vec2(1e-6)), d = abs(fract(p - 0.5) - 0.5) / size_;
    return (1.0 - clamp(min(d.x, d.y) - wide, 0.0, 1.0)) * clamp(1.0 - max(size_.x, size_.y) * 2.0, 0.0, 1.0);
}

void main() {
    vec2 at = gl_FragCoord.xy * frame.target.zw;
    vec3 way = normalize(pointFrom(at, 0.01));
    float far = -frame.eye.y / (abs(way.y) < 1e-5 ? 1e-5 : way.y);
    vec3 ground = frame.eye.xyz + way * far;
    float one = lines(ground.xz, 1.0, 0.0), ten = lines(ground.xz, 10.0, 0.4);
    if (far <= 0.0 || far > 400.0) discard;
    float z = texelFetch(depthMap, ivec2(at * vec2(textureSize(depthMap, 0))), 0).r;
    float reach = z == 0.0 ? 1e6 : length(pointFrom(at, z));
    if (reach < far * 0.997 - 0.004) discard;
    float fade = exp(-far * 0.018), size_x = max(fwidth(ground.z), 1e-6), size_z = max(fwidth(ground.x), 1e-6);
    vec4 c = vec4(vec3(1), max(one * 0.16, ten * 0.34) * fade);
    float x = (1.0 - clamp(abs(ground.z) / size_x - 0.6, 0.0, 1.0)) * fade, y = (1.0 - clamp(abs(ground.x) / size_z - 0.6, 0.0, 1.0)) * fade;
    c = mix(c, vec4(0.95, 0.25, 0.20, 0.8 * fade), x);
    c = mix(c, vec4(0.25, 0.50, 1.00, 0.8 * fade), y);
    result = vec4(c.rgb * c.a, c.a) * pushP.x;
}
