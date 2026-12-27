#include "bind.glsl"
/* Smoke, sparks, drops, snow and dust: small pictures that turn to the eye. pushP and pushQ hold the right and the up of the view. */
layout(location = 0) in vec3 place;
layout(location = 4) in vec4 copyPlace;
layout(location = 5) in vec4 copyLook;
layout(location = 6) in vec4 copyGlow;
uniform mat4 torchView;
uniform vec4 around, torchColor;
out vec2 spot;
out vec4 look;
flat out float kind;
out float away;

void main() {
    vec3 middle = copyPlace.xyz - frame.eye.xyz, at;
    kind = copyGlow.x;
    if (kind > 7.5) {
        /* Drawn out along its way. */
        kind -= 8.0;
        vec3 way = copyGlow.yzw, side = normalize(cross(way, middle) + vec3(1e-5, 0, 0));
        at = middle + side * place.x * copyPlace.w + (way + normalize(way) * copyPlace.w) * place.y;
    } else {
        float s = sin(copyGlow.y), c = cos(copyGlow.y);
        vec2 q = mat2(c, s, -s, c) * place.xy;
        at = middle + (pushP.xyz * q.x + pushQ.xyz * q.y) * copyPlace.w;
    }
    spot = place.xy;
    look = copyLook;
    if (kind != 1.0 && kind != 4.0) {
        vec4 p = torchView * vec4(middle, 1);
        float r = dot(p.xy, p.xy) / max(p.w * p.w, 0.01), beam = p.w > 0.05 ? exp(-r * 11.0) + 0.2 * exp(-r * 2.6) * smoothstep(1.0, 0.55, r) : 0.0;
        look.rgb *= around.rgb + torchColor.rgb * beam / ((p.w + 1.1) * (p.w + 1.1)) * 0.32;
    }
    vec4 now = frame.clip * vec4(at, 1);
    away = now.w;
    gl_Position = vec4(now.x, -now.y, 2.0 * now.z - now.w, now.w);
}
