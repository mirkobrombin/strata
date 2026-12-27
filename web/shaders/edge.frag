#include "bind.glsl"
/* A line around what is marked. */
out vec4 result;

void main() {
    ivec2 at = ivec2(gl_FragCoord.xy), last = textureSize(firstMap, 0) - 1;
    float here = texelFetch(firstMap, at, 0).r, near = 0.0;
    int wide = int(pushQ.x);
    for (int y = -wide; y <= wide; ++y) for (int x = -wide; x <= wide; ++x) {
        if (x * x + y * y > wide * wide + 1) continue;
        near = max(near, texelFetch(firstMap, clamp(at + ivec2(x, y), ivec2(0), last), 0).r);
    }
    float line = near * (1.0 - here);
    if (line == 0.0) discard;
    result = vec4(pushP.rgb * line, line);
}
