/* Lamps near the eye. The first row of each slot holds their number. */
struct Lamp { vec4 place, color, aim; };
layout(set = 0, binding = 2) readonly buffer Lamps { vec4 count; Lamp v[]; } lampLists[];
#define LAMPS frame.maps[6][3]

/* Sum of direct light from the lamps, for one surface. */
vec3 lamplight(vec3 point, vec3 n, vec3 v, vec3 diffuse, vec3 f0, float alpha, float clear) {
    vec3 sum = vec3(0);
    float nv = max(abs(dot(n, v)), 1e-3);
    uint first = push.slot * 96u, count = uint(lampLists[LAMPS].v[first].place.x);
    for (uint i = 1u; i <= count; ++i) {
        Lamp l = lampLists[LAMPS].v[first + i];
        vec3 to = l.place.xyz - frame.eye.xyz - point;
        float far = dot(to, to), range = l.place.w * l.place.w;
        if (far > range) continue;
        float d = sqrt(far);
        vec3 w = to / max(d, 1e-3);
        float nl = dot(n, w);
        if (nl <= 0.0) continue;
        float spot = l.aim.w > -1.0 ? smoothstep(l.aim.w, mix(l.aim.w, 1.0, 0.55), dot(-w, l.aim.xyz)) : 1.0;
        if (spot <= 0.0) continue;
        float fade = square(sat(1.0 - square(far / range))) / (far + 0.12);
        vec3 h = normalize(v + w);
        float nh = sat(dot(n, h)), f = pow(1.0 - sat(dot(v, h)), 5.0), wide = min(alpha + l.color.w / max(d, 0.2) * 0.5, 1.0);
        vec3 fresnel = f0 + (1.0 - f0) * f * (1.0 - alpha);
        vec3 light = diffuse / PI + fresnel * ggx(nh, wide) * smith(nv, nl, wide) * square(alpha / wide);
        if (clear > 0.0) light += vec3(min((0.04 + 0.96 * f) * ggx(nh, 0.02) * 0.25 * clear, 30.0)) * 0.2;
        sum += light * l.color.rgb * (nl * fade * spot);
    }
    return sum;
}
