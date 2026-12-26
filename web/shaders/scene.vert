#include "bind.glsl"
#include "place.glsl"
/* COPIES draws many of one shape, BONES a body. Without them it is the world that stands still. */
out vec3 seen, local, normal, light, glow;
out vec4 now, past;
flat out vec4 paint;
out float open;

void main() {
    vec3 at = placed(vec4(place, 1)), old = at, n = slope.xyz;
    paint = vec4(ink.rgb * ink.rgb * 4.0, floor(ink.a * 255.0 + 0.5));
    glow = vec3(0);
    open = slope.w;
    local = place;
#if defined(COPIES)
    n = turned(n);
    paint.rgb *= copyLook.rgb;
    light = pushP.yzw;
    glow = copyGlow.rgb;
    local *= copyPlace.w;
#elif defined(BONES)
    n = placed(vec4(n, 0));
    old = placedBefore(vec4(place, 1));
    light = pushP.yzw;
    glow = pushQ.rgb;
#else
    vec3 baked = rig.rgb / 255.0;
    light = baked * baked * 8.0 * pushP.x;
#endif
    normal = n;
    seen = at - frame.eye.xyz;
    now = frame.clip * vec4(seen, 1);
    past = frame.previous * vec4(old - frame.eye.xyz, 1);
    /* The renderer keeps the first row at the top and depth from zero to one. */
    gl_Position = vec4(now.x, -now.y, 2.0 * now.z - now.w, now.w);
}
