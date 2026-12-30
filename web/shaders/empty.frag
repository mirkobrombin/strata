#include "bind.glsl"
/* Takes the sky away, where no surface stands. */
out vec4 result;

void main() {
    if (texelFetch(depthMap, ivec2(gl_FragCoord.xy), 0).r != 0.0) discard;
    result = vec4(0);
}
