/* Where a point of a shape is in the world. The scene and its shadows share it. */
layout(location = 0) in vec3 place;
layout(location = 1) in vec4 slope;
layout(location = 2) in vec4 ink;
layout(location = 3) in vec4 rig;

#if defined(COPIES)
layout(location = 4) in vec4 copyPlace;
layout(location = 5) in vec4 copyLook;
layout(location = 6) in vec4 copyGlow;

vec3 turned(vec3 v) {
    float s = sin(copyLook.w), c = cos(copyLook.w);
    return vec3(c * v.x + s * v.z, v.y, c * v.z - s * v.x);
}

vec3 placed(vec4 p) { return turned(p.xyz) * copyPlace.w + copyPlace.xyz; }
#elif defined(BONES)
/* Three rows for each of twenty bones. A point follows two of them. */
uniform vec4 bones[60];

#define ROW(list, k) (list[int(rig.y) * 3 + k] * (1.0 - rig.z / 255.0) + list[int(rig.x) * 3 + k] * (rig.z / 255.0))
#define BENT(list, p) vec3(dot(ROW(list, 0), p), dot(ROW(list, 1), p), dot(ROW(list, 2), p))
vec3 placed(vec4 p) { return BENT(bones, p); }
#ifndef SHADE
uniform vec4 bonesBefore[60];

vec3 placedBefore(vec4 p) { return BENT(bonesBefore, p); }
#endif
#else
vec3 placed(vec4 p) { return p.xyz; }
#endif
