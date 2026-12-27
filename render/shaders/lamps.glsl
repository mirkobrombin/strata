/* Lamps near the eye. The first row of each slot holds their number. */
#ifdef WEB
#include "lamplist.glsl"
#else
struct Lamp { vec4 place, color, aim; };
layout(set = 0, binding = 2) readonly buffer Lamps { vec4 count; Lamp v[]; } lampLists[];
#define LAMPS frame.maps[6][3]
#endif

/* Share of the light from direction w that a surface sends to the eye. Size is the radius of the source. */
vec3 reflected(vec3 n, vec3 v, vec3 w, float d, float nl, vec3 diffuse, vec3 f0, float alpha, float clear, float size) {
    vec3 h = normalize(v + w);
    float nv = max(abs(dot(n, v)), 1e-3), nh = sat(dot(n, h)), f = pow(1.0 - sat(dot(v, h)), 5.0), wide = min(alpha + size / max(d, 0.2) * 0.5, 1.0);
    vec3 fresnel = f0 + (1.0 - f0) * f * (1.0 - alpha);
    vec3 light = diffuse / PI + fresnel * ggx(nh, wide) * smith(nv, nl, wide) * square(alpha / wide);
    if (clear > 0.0) light += vec3(min((0.04 + 0.96 * f) * ggx(nh, 0.02) * 0.25 * clear, 30.0)) * 0.2;
    return light;
}

#ifdef WEB
void gather(ivec2 pixel) {}
#define TILE uint(lampList.count.x)
#define FIRST 0u
#define NEARBY(i) lampList.v[i]
#include "torch.glsl"
#else
shared uint tileNear, tileFar, tileCount, tileLamps[96];

/* Lists the lamps that reach the surfaces of a group of pixels. Every invocation of the group calls it. */
void gather(ivec2 pixel) {
    if (gl_LocalInvocationIndex == 0u) { tileNear = 0u; tileFar = 0xffffffffu; tileCount = 0u; }
    barrier();
    if (all(lessThan(pixel, ivec2(frame.size.xy)))) {
        /* Depth falls with distance, and the bits of positive numbers keep their order. */
        float z = texelFetch(images[DEPTH], pixel, 0).r;
        if (z > 0.0) { atomicMax(tileNear, floatBitsToUint(z)); atomicMin(tileFar, floatBitsToUint(z)); }
    }
    barrier();
    if (tileNear == 0u) return;
    float z0 = uintBitsToFloat(tileNear), z1 = uintBitsToFloat(tileFar);
    vec2 corner = vec2(gl_WorkGroupID.xy * gl_WorkGroupSize.xy) * frame.size.zw, wide = vec2(gl_WorkGroupSize.xy) * frame.size.zw;
    vec3 low = vec3(1e9), high = vec3(-1e9);
    for (int i = 0; i < 8; ++i) {
        vec3 p = pointFrom(corner + wide * vec2(i & 1, (i >> 1) & 1), i < 4 ? z0 : z1);
        low = min(low, p); high = max(high, p);
    }
    vec3 middle = 0.5 * (low + high);
    float radius = 0.5 * length(high - low);
    uint first = push.slot * 96u, count = uint(lampLists[LAMPS].v[first].place.x);
    for (uint i = gl_LocalInvocationIndex + 1u; i <= count; i += 64u) {
        Lamp l = lampLists[LAMPS].v[first + i];
        vec3 at = l.place.xyz - frame.eye.xyz, gap = at - clamp(at, low, high);
        if (dot(gap, gap) > l.place.w * l.place.w) continue;
        if (l.aim.w > 0.0) {
            vec3 to = middle - at;
            float along = dot(to, l.aim.xyz), away = sqrt(max(dot(to, to) - along * along, 0.0));
            if (l.aim.w * away - sqrt(1.0 - l.aim.w * l.aim.w) * along > radius) continue;
        }
        tileLamps[atomicAdd(tileCount, 1u)] = i;
    }
    barrier();
}
#define TILE tileCount
#define FIRST push.slot * 96u
#define NEARBY(i) lampLists[LAMPS].v[first + tileLamps[i]]
#endif

#ifdef WEB
/* How much of the light goes into a surface and comes out next to where it fell, as in skin. */
float flesh = 0.0;
#endif

/* Sum of direct light from the lamps, for one surface. Call gather first. */
vec3 lamplight(vec3 point, vec3 n, vec3 v, vec3 diffuse, vec3 f0, float alpha, float clear) {
    vec3 sum = vec3(0);
    uint first = FIRST;
    for (uint i = 0u; i < TILE; ++i) {
        Lamp l = NEARBY(i);
        vec3 to = l.place.xyz - frame.eye.xyz - point;
        float far = dot(to, to), range = l.place.w * l.place.w;
        if (far > range) continue;
        float d = sqrt(far);
        vec3 w = to / max(d, 1e-3);
        float nl = dot(n, w);
#ifdef WEB
        if (nl <= -0.35 * flesh) continue;
#else
        if (nl <= 0.0) continue;
#endif
        float spot = l.aim.w > -1.0 ? smoothstep(l.aim.w, mix(l.aim.w, 1.0, 0.55), dot(-w, l.aim.xyz)) : 1.0;
        if (spot <= 0.0) continue;
#ifdef WEB
        if (i == 0u) spot *= torchlight(point, n);
#endif
        float fade = square(sat(1.0 - square(far / range))) / (far + 0.12);
#ifdef WEB
        /* A lamp of negative size stands still: its soft light was computed before, so only its mirror image is missing. */
        bool still = l.color.w < 0.0;
        vec3 soft = still ? vec3(0) : diffuse;
        if (nl > 0.0) sum += reflected(n, v, w, d, nl, soft, f0, alpha, clear, abs(l.color.w)) * l.color.rgb * (nl * fade * spot);
        if (flesh > 0.0) {
            /* Red goes further under the skin than green and blue, so it reaches past the edge of the shadow. */
            vec3 wide = vec3(0.35, 0.14, 0.09), round = clamp((nl + wide) / (1.0 + wide), 0.0, 1.0);
            sum += soft / PI * max(round * round - max(nl, 0.0), 0.0) * vec3(1.0, 0.45, 0.32) * l.color.rgb * (flesh * fade * spot);
        }
#else
        sum += reflected(n, v, w, d, nl, diffuse, f0, alpha, clear, l.color.w) * l.color.rgb * (nl * fade * spot);
#endif
    }
    return sum;
}
