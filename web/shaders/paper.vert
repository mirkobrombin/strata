#include "bind.glsl"
/* Flat things over the picture. Every row of the batch is a quad: a box, a letter, a line, a shadow, a face of a block, a triangle,
   four corners in turn or a plate. */
layout(location = 0) in vec4 box;
layout(location = 1) in vec4 ink;
layout(location = 2) in vec4 under;
layout(location = 3) in vec4 kind;
layout(location = 4) in vec4 extra;
layout(location = 5) in vec4 clip;
/* Where a sheet that lies in the picture is on the screen. */
uniform vec4 planeX, planeY, planeW;
out vec2 at;
flat out vec4 box_, ink_, under_, kind_, extra_, clip_;

void main() {
    vec2 corner = vec2(gl_VertexID & 1, gl_VertexID >> 1), low = box.xy, high = box.xy + box.zw;
    int k = int(kind.x);
    if (k == 2) { low = min(box.xy, box.zw) - kind.y - 1.0; high = max(box.xy, box.zw) + kind.y + 1.0; }
    else if (k == 9) { low = min(min(box.xy, box.zw), extra.xy) - 1.0; high = max(max(box.xy, box.zw), extra.xy) + 1.0; }
    else if (k == 13) { low = min(min(box.xy, box.zw), min(extra.xy, extra.zw)); high = max(max(box.xy, box.zw), max(extra.xy, extra.zw)); }
    else if (k > 13) { float out_ = abs(kind.w) * box.w * 0.5; low.x -= out_; high.x += out_; }
    else if (k == 3) { low -= kind.z; high += kind.z; }
    else if (k == 5) high.x += kind.y;
    else if (k == 6) low.y -= kind.y;
    if (k != 1 && k != 4) { low -= 1.0; high += 1.0; }
    at = mix(low, high, corner);
    box_ = box; ink_ = ink; under_ = under; kind_ = kind; extra_ = extra; clip_ = clip;
    gl_Position = vec4(at * pushP.xy * 2.0 - 1.0, 0, 1);
    gl_Position.y = -gl_Position.y;
    if (pushP.z > 0.5) { vec3 p = vec3(at, 1); gl_Position = vec4(dot(planeX.xyz, p), dot(planeY.xyz, p), 0, dot(planeW.xyz, p)); }
}
