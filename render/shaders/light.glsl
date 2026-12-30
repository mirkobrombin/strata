/* Lights the scene. POLISH selects coated surfaces, metal and water, which trace rays. */
#include "common.glsl"
#include "sky.glsl"
#include "surround.glsl"
#include "clouds.glsl"
layout(local_size_x = 8, local_size_y = 8) in;

#include "lamps.glsl"

#ifdef WEB
#include "rooms.glsl"
#else
#define ambient(n, pixel) irradiance(n)
#define beyond(r, pixel) around(r)
#endif

vec3 sunDisk(vec3 d) {
    float c = dot(d, frame.sun.xyz), edge = cos(0.0065);
    return c > edge ? sunLight() * (frame.sun.w < 1.0 ? 30.0 : 220.0) * smoothstep(edge, cos(0.0045), c) : vec3(0);
}

/* Stars appear only under a faint sky. */
vec3 stars(vec3 d) {
    if (frame.sun.w > 1.0 || d.y < 0.0) return vec3(0);
    vec3 q = d * 210.0, cell = floor(q), o = fract(q) - 0.5;
    vec3 h = fract(sin(vec3(dot(cell, vec3(127.1, 311.7, 74.7)), dot(cell, vec3(269.5, 183.3, 246.1)), dot(cell, vec3(113.5, 271.9, 124.6)))) * 43758.5453);
    float bright = pow(max(h.x - 0.965, 0.0) / 0.035, 3.0);
    float shape = smoothstep(0.32, 0.0, length(o - (h.yzx - 0.5) * 0.5));
    return mix(vec3(1.0, 0.82, 0.62), vec3(0.65, 0.8, 1.0), h.z) * bright * shape * 0.05 * smoothstep(0.0, 0.25, d.y);
}

#ifdef POLISH
/* What a ray leaving a visible surface meets: rgb light, a found. */
vec4 trace(vec3 at, vec3 r, float reach, float blur) {
    vec4 start = frame.clip * vec4(at, 1), slope = frame.clip * vec4(r, 0);
    for (int i = 0; i < 13; ++i) {
        float far = reach * (0.8 + 0.4 * blur);
        vec4 c = start + slope * far;
        vec2 uv = vec2(c.x, -c.y) / c.w * 0.5 + 0.5;
        if (c.w <= 0.0 || any(lessThan(uv, vec2(0))) || any(greaterThan(uv, vec2(1)))) break;
        float z = mapLod(DEPTH, NEAREST, uv, 0.0).r, mine = c.z / c.w;
        if (z > mine && (z - mine) / z < 0.35) {
            vec3 q = at + r * far;
            ivec2 k = ivec2(uv * frame.size.xy);
            vec3 albedo = square3(texelFetch(images[ALBEDO], k, 0).rgb), m = unpackNormal(texelFetch(images[NORMAL], k, 0).xy);
            float lit = shadow(q, m, length(q), blur);
            vec3 light = albedo * (ambient(m, k) + sunLight() * lit * max(dot(m, frame.sun.xyz), 0.0) / PI);
            vec4 air = haze(q);
            return vec4(light * air.a + air.rgb, 1);
        }
        reach *= 1.56;
    }
    return vec4(0);
}

#ifndef WEB
vec3 ripple(vec2 p, float far) {
    float t = frame.eye.w;
    vec2 flow = normalize(vec2(roadSlope(p.y), 1));
    vec2 a = noiseAt((p - flow * t * 1.3) / 9.0).rg, b = noiseAt((p.yx + flow.yx * t * 0.7) / 3.7).gb, c = noiseAt((p - flow * t * 1.9) / 1.3).ba;
    vec2 s = (a - 0.5) * 0.10 + (b - 0.5) * 0.09 + (c - 0.5) * 0.10 / (1.0 + far * 0.03);
    return normalize(vec3(s.x, 1.0, s.y));
}

/* Everything the eye sees below the water level is seen through the surface. */
vec3 river(vec3 below, vec3 point, vec3 d, vec2 pixel) {
    float t = (WATER - frame.eye.y) / d.y;
    vec3 at = d * t;
    vec3 n = ripple(at.xz + frame.eye.xz, t), v = -d;
    float path = max(length(point) - t, 0.0), deep = path * max(-d.y, 0.05);
    vec3 clear = below * exp(-vec3(0.62, 0.24, 0.20) * path * 0.8);
    vec3 ambient = irradiance(vec3(0, 1, 0)) + sunLight() * max(frame.sun.y, 0.0) / PI * shadow(at, vec3(0, 1, 0), t, dither(pixel, frame.weather.w));
    clear += ambient * vec3(0.012, 0.045, 0.040) * (1.0 - exp(-path * 0.55));
    vec3 r = reflect(d, n);
    r.y = abs(r.y);
    vec3 mirror = skyColor(normalize(r + vec3(0, 0.02, 0)));
    float blur = dither(pixel + 31.0, frame.weather.w);
    vec4 met = trace(at, r, 0.6, blur);
    mirror = mix(mirror, met.rgb, met.a);
    float fresnel = 0.02 + 0.98 * pow(1.0 - sat(dot(v, n)), 5.0);
    vec3 h = normalize(v + frame.sun.xyz);
    float sunny = shadow(at, vec3(0, 1, 0), t, blur);
    vec3 glint = sunLight() * sunny * min(ggx(sat(dot(n, h)), 0.022) * 0.25, 60.0) * fresnel;
    float foam = smoothstep(0.5, 0.85, noiseAt((at.xz + frame.eye.xz - vec2(0, frame.eye.w * 1.6)) / vec2(2.3, 5.1)).r) * (1.0 - smoothstep(0.0, 0.45, deep));
    vec3 color = mix(clear, mirror, fresnel) + glint;
    color = mix(color, ambient * 0.75, foam * 0.3);
    vec4 air = haze(at);
    return color * air.a + air.rgb;
}
#endif

#endif

void main() {
    ivec2 pixel = ivec2(gl_GlobalInvocationID.xy);
    gather(pixel);
    if (any(greaterThanEqual(pixel, ivec2(frame.size.xy)))) return;
    vec2 uv = (vec2(pixel) + 0.5) * frame.size.zw;
    float z = texelFetch(images[DEPTH], pixel, 0).r;
    vec3 point = pointFrom(uv, z);
    vec3 d = normalize(point);
    vec3 color;
    if (z == 0.0) {
#ifdef POLISH
        return;
#endif
#ifdef PLAIN
        color = vec3(0);
#else
        vec4 cloud = clouds(d, 18, dither(vec2(pixel), frame.weather.w));
        color = skyColor(d) + stars(d) + sunDisk(d) * smoothstep(-0.01, 0.01, d.y);
#ifdef WEB
        color = color * riftShade(d) + riftBeyond(d);
#endif
        color = color * cloud.a + cloud.rgb;
#endif
    } else {
        vec4 s = texelFetch(images[SURFACE], pixel, 0);
#ifdef WEB
        /* Scenes in a browser have no lake. */
        const bool wet = false;
#else
        bool wet = point.y + frame.eye.y < WATER && frame.eye.y > WATER;
#endif
#ifdef POLISH
        if (!(wet || s.y > 0.5 || s.w > 0.6)) return;
#else
        if (wet || s.y > 0.5 || s.w > 0.6) return;
#endif
        vec4 a = texelFetch(images[ALBEDO], pixel, 0);
        vec3 n = unpackNormal(texelFetch(images[NORMAL], pixel, 0).xy);
        vec3 albedo = a.rgb * a.rgb;
        float rough = s.x, metal = s.y, coat = s.w;
        /* Surfaces with their own light keep the share that is missing to full strength in the third value. */
        bool lamp = coat > 0.4 && coat < 0.6;
        float thin = lamp ? 0.0 : s.z, layer = coat > 0.6 ? sat((coat - 0.6) / 0.4) : 0.0;
        vec3 v = -d, l = frame.sun.xyz, h = normalize(v + l);
        float nl = dot(n, l), nv = max(abs(dot(n, v)), 1e-3), nh = sat(dot(n, h)), vh = sat(dot(v, h));
        float depth = length(point);
        float lit = nl > 0.0 || thin > 0.0 ? shadow(point, n, depth, dither(vec2(pixel), frame.weather.w)) : 0.0;
        vec3 f0 = mix(vec3(0.04), albedo, metal), diffuse = albedo * (1.0 - metal);
        vec3 fresnel = f0 + (max(vec3(square(1.0 - rough)), f0) - f0) * pow(1.0 - vh, 5.0);
        float alpha = max(rough * rough, 0.002);
        vec3 sun = sunLight() * lit * cloudShade(point);
#ifdef WEB
        sun *= directIs.x;
        /* What lies deep between two stones sees less of the sun when it stands low. */
        sun *= mix(1.0, sat(max(nl, 0.0) + 2.0 * a.a * a.a - 0.9), directIs.y);
#endif
        color = sun * max(nl, 0.0) * (diffuse / PI * (1.0 - fresnel) + fresnel * (1.0 - 0.85 * thin) * ggx(nh, alpha) * smith(nv, max(nl, 1e-3), alpha));
        if (thin > 0.0) {
            float through = sat(-nl * 0.6 + 0.4) * (0.3 + 0.7 * pow(sat(dot(d, l)), 3.0));
            vec3 leaf = vec3(1.1, 1.3, 0.35);
#ifdef WEB
            /* Fur and skin keep their own color. */
            if (coat > 0.1 && coat < 0.4) leaf = vec3(1.25, 1.05, 0.85);
#endif
            color += sun * diffuse * leaf * through * thin / PI;
        }
        vec2 step_ = 2.0 * frame.size.zw;
        float room = 0.25 * (mapLod(OCCLUSION, CLAMP, uv + step_ * vec2(-1, -1), 0.0).r + mapLod(OCCLUSION, CLAMP, uv + step_ * vec2(1, -1), 0.0).r +
            mapLod(OCCLUSION, CLAMP, uv + step_ * vec2(-1, 1), 0.0).r + mapLod(OCCLUSION, CLAMP, uv + step_, 0.0).r);
        float open = min(a.a, room);
#ifdef WEB
        lookAround(point + frame.eye.xyz, n);
        open = pow(open, 1.0 + directIs.y);
        flesh = coat > 0.1 && coat < 0.4 ? coat * 2.5 : 0.0;
#endif
        color += lamplight(point, n, v, diffuse, f0, alpha, layer);
        color += diffuse * ambient(n, pixel) * (open + albedo * (1.0 - open) * 0.4);
        vec3 r = reflect(d, n);
        vec2 e = environment(nv, rough);
        vec3 mirror = mix(skyColor(normalize(vec3(r.x, max(r.y, 0.02), r.z))), irradiance(r), sat(rough * 1.4 - 0.2));
        mirror *= mix(1.0, sat(0.35 + r.y * 3.0), 0.8);
#ifdef WEB
        mirror = mirrored(mirror, r, rough, pixel);
#endif
        color += (1.0 - 0.8 * thin) * mirror * (f0 * e.x + e.y) * sat(pow(nv + open, exp2(-16.0 * rough - 1.0)) - 1.0 + open);
#ifdef POLISH
        if (metal > 0.5 || coat > 0.6) {
            /* Replaces the rough sky estimate for metal, then adds the clear layer. */
            float blur = dither(vec2(pixel) + 31.0, frame.weather.w);
            float f = coat > 0.6 ? (0.04 + 0.96 * pow(1.0 - nv, 5.0)) * layer : 0.0;
            vec4 met = trace(point + n * 0.02, r, 0.12, blur);
            vec3 sharp = met.rgb;
            if (met.a == 0.0) {
                sharp = beyond(r, pixel);
                /* Clouds show only in mirrors that are strong enough. */
                if (r.y > 0.05 && max(f, metal) > 0.10) {
                    vec4 cloud = clouds(r, 6, blur);
                    sharp = sharp * cloud.a + cloud.rgb;
                }
            }
            if (metal > 0.0) {
                vec3 soft = mix(sharp, beyond(normalize(r + n * 0.4), pixel), sat(rough * 1.5));
                color += (soft - mirror) * (f0 * e.x + e.y) * open * metal;
            }
            if (coat > 0.6) {
                color = color * (1.0 - f) + sharp * f * mix(0.45, 1.0, open);
                color += sun * max(nl, 0.0) * f * min(ggx(nh, 0.0035) * 0.25 / max(nl * nv, 0.05), 400.0);
            }
        }
#endif
        if (lamp) color += albedo * 9.0 * (1.0 - s.z);
        vec4 air = haze(point);
#if defined(POLISH) && !defined(WEB)
        if (wet) color = river(color, point, d, vec2(pixel));
        else
#endif
        color = color * air.a + air.rgb;
    }
    imageStore(stores[push.a], pixel, vec4(min(color, vec3(6e4)), 1));
}
