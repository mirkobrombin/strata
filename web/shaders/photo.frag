#include "bind.glsl"
/* Turns the pictures of a material into its color, or with RELIEF into slope, openness and roughness. */
uniform sampler2D thirdMap;
in vec2 spot;
out vec4 result;

void main() {
#ifdef RELIEF
    /* The second picture has the normal with green towards its top, and the roughness in blue. The third is how open the surface is. */
    vec4 seen = texture(secondMap, spot);
    vec2 n = (seen.xy * 255.0 - 128.0) / 127.0;
    vec2 slope = vec2(n.x, -n.y) / sqrt(max(1.0 - dot(n, n), 0.05));
    slope /= max(1.0, length(slope));
    result = vec4(slope * 0.5 + 0.5, clamp(texture(thirdMap, spot).r, 0.15, 1.0), seen.b);
#else
    vec3 c = texture(firstMap, spot).rgb;
    c = mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
    result = vec4(sqrt(c), 1.0);
#endif
}
