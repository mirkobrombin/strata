#include "bind.glsl"
/* Stains and prints on what stands still: each is a box, and what lies inside takes its color. */
layout(location = 0) in vec3 place;
layout(location = 4) in vec4 copyPlace;
layout(location = 5) in vec4 copyLook;
layout(location = 6) in vec4 copyGlow;
flat out vec3 middle, right, front, upright;
flat out vec4 about;
flat out vec2 size;

void main() {
    upright = normalize(copyLook.xyz);
    /* On a wall the second axis points down, so that drops run the right way. */
    vec3 guide = abs(upright.y) > 0.8 ? vec3(sin(copyGlow.x), 0, cos(copyGlow.x)) : vec3(0, -1, 0);
    front = normalize(guide - upright * dot(guide, upright));
    right = cross(upright, front);
    middle = copyPlace.xyz - frame.eye.xyz;
    about = vec4(copyLook.w, copyGlow.yzw);
    size = vec2(copyPlace.w, min(copyPlace.w * 0.6, 0.16));
    vec3 at = middle + (right * place.x + front * place.y) * size.x + upright * place.z * size.y;
    vec4 now = frame.clip * vec4(at, 1);
    gl_Position = vec4(now.x, -now.y, 2.0 * now.z - now.w, now.w);
}
