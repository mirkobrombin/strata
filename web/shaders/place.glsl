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
#elif defined(SOLIDS)
/* Three rows for the place of each copy now, three for where it was, then its color with its material, its glow with its share of metal, and
   how rough it is with its clear layer. */
layout(location = 4) in vec4 now0;
layout(location = 5) in vec4 now1;
layout(location = 6) in vec4 now2;
layout(location = 7) in vec4 old0;
layout(location = 8) in vec4 old1;
layout(location = 9) in vec4 old2;
layout(location = 10) in vec4 solidLook;
layout(location = 11) in vec4 solidGlow;
layout(location = 12) in vec4 solidFinish;

/* The wind: its way and strength along the ground, the time, and the time of the frame before. The fourth value of rig is how far a point
   swings: nothing at the root of a blade of grass, most at its tip. */
uniform vec4 windIs;

vec3 swung(vec3 at, float time) {
    float loose = rig.w / 255.0;
    if (loose == 0.0) return at;
    float strong = length(windIs.xy), front = dot(at.xz, vec2(0.31, 0.23));
    float gust = 0.55 + 0.45 * sin(time * 1.25 - front) * sin(time * 0.53 - front * 0.37 + 1.0);
    vec2 push_ = windIs.xy * gust + vec2(sin(time * 3.1 + at.x * 2.3 + at.z * 1.1), cos(time * 2.7 + at.z * 2.1)) * (0.05 + 0.16 * strong)
        + vec2(sin(time * 9.0 + at.x * 11.0), cos(time * 8.0 + at.z * 13.0)) * 0.07 * strong;
    push_ *= loose;
    float far = length(push_);
    return at + vec3(push_.x, -0.55 * far * min(far * 2.0, 1.0), push_.y);
}

vec3 placed(vec4 p) { vec3 at = vec3(dot(now0, p), dot(now1, p), dot(now2, p)); return p.w == 0.0 ? at : swung(at, windIs.z); }
vec3 placedBefore(vec4 p) { return swung(vec3(dot(old0, p), dot(old1, p), dot(old2, p)), windIs.w); }
#elif defined(BONES)
/* Three rows for each of thirty-two bones. A point follows two of them, and two more when its shape has them: their numbers, then how much. */
layout(location = 13) in vec4 more;
uniform vec4 bones[96];

#define ROW(list, k) (list[int(rig.y) * 3 + k] * (1.0 - (rig.z + more.z + more.w) / 255.0) + list[int(rig.x) * 3 + k] * (rig.z / 255.0) \
    + list[int(more.x) * 3 + k] * (more.z / 255.0) + list[int(more.y) * 3 + k] * (more.w / 255.0))
#define BENT(list, p) vec3(dot(ROW(list, 0), p), dot(ROW(list, 1), p), dot(ROW(list, 2), p))
vec3 placed(vec4 p) { return BENT(bones, p); }
#ifndef SHADE
uniform vec4 bonesBefore[96];

vec3 placedBefore(vec4 p) { return BENT(bonesBefore, p); }
#endif
#else
vec3 placed(vec4 p) { return p.xyz; }
#endif
