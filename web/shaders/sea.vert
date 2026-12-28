#include "bind.glsl"
#include "place.glsl"
#include "waves.glsl"
/* The sea goes with the eye. Its points stay on a grid of the world where it is fine, so that no wave trembles. */
out vec3 seen;
out vec2 spot;
out vec4 now, past;

void main() {
    vec2 middle = floor(frame.eye.xz * 2.0 + 0.5) * 0.5;
    spot = place.xz + middle;
    float far = length(place.xz), lost;
    vec3 wave = waves(spot, seaIs.z, 0.4 + far * 0.05, lost), before = waves(spot, seaIs.w, 0.4 + far * 0.05, lost);
    seen = vec3(spot.x, seaIs.x + wave.x, spot.y) - frame.eye.xyz;
    now = frame.clip * vec4(seen, 1);
    past = frame.previous * vec4(vec3(spot.x, seaIs.x + before.x, spot.y) - frame.eye.xyz, 1);
    gl_Position = vec4(now.x, -now.y, 2.0 * now.z - now.w, now.w);
}
