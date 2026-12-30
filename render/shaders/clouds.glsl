/* Fair weather clouds in a slab above the peaks. Altitudes are in meters. */
#ifdef PLAIN
/* A scene in a browser that shows no sky and has no torch leaves both out, and its page loads sooner. */
vec4 clouds(vec3 d, int steps, float noise) { return vec4(0, 0, 0, 1); }
float cloudShade(vec3 point) { return 1.0; }
#else
const float CLOUDBASE = 1650.0, CLOUDTOP = 2650.0;

/* The noise image without its small octaves, which would smear into vertical curtains. */
vec4 smoothNoise(vec2 p) { return textureLod(sampler2D(images[NOISE], WRAP), p, 4.0); }

float cloudCover(vec2 p) {
    p += frame.eye.w * vec2(7.0, 3.0);
    float wide = smoothNoise(p / 17000.0).r, broad = smoothNoise(p / 7300.0 + 0.37).g;
    float limit = mix(0.56, 0.12, frame.weather.x);
    return smoothstep(limit, limit + 0.26, wide * 0.5 + broad * 0.5);
}

/* Blends unrelated slices of the noise image, which gives it a third dimension. */
vec4 solidNoise(vec3 p, float slices) {
    float y = p.y * slices, i = floor(y), f = y - i;
    return mix(smoothNoise(p.xz + i * vec2(0.3719, 0.6173)), smoothNoise(p.xz + (i + 1.0) * vec2(0.3719, 0.6173)), f * f * (3.0 - 2.0 * f));
}

#ifdef WEB
/* A hole in the clouds: its middle over the ground and its radius in meters, how far it is open, its light, and how far it has turned. */
uniform vec4 riftIs, riftGlow;

/* Distance from the middle of the hole, where one is its rim. */
float riftFrom(vec2 p) { return length(p - riftIs.xy) / riftIs.z; }

/* The arms of clouds that wind around the hole: three of them, thinner towards the middle. */
float riftArms(vec2 q, float r) {
    vec2 a = q / max(length(q), 1e-3);
    float c = a.x * (4.0 * a.x * a.x - 3.0), s = a.y * (3.0 - 4.0 * a.y * a.y), w = 5.2 * log(max(r, 0.05)) + riftGlow.w * 3.0;
    return 0.5 + 0.5 * (s * cos(w) + c * sin(w));
}
#endif

float cloudDensity(vec3 p, bool fine) {
    float h = (p.y - CLOUDBASE) / (CLOUDTOP - CLOUDBASE);
    if (h <= 0.0 || h >= 1.0) return 0.0;
    float cover = cloudCover(p.xz);
#ifdef WEB
    float r = riftIs.w > 0.0 ? riftFrom(p.xz) : 9.0;
    if (r < 6.0) {
        vec2 way = p.xz - riftIs.xy;
        float torn = smoothNoise(p.xz / 2100.0 + riftGlow.w * 0.02).g - 0.5, arms = sat(riftArms(way, r) + 0.75 * torn), storm = smoothstep(6.0, 2.2, r) * riftIs.w, turn = riftIs.w * 1.9 / (r + 0.6) + riftGlow.w * smoothstep(6.0, 1.0, r);
        cover = mix(cover, mix(0.04, 1.0, smoothstep(0.30, 0.72, arms)), storm) * (1.0 - riftIs.w * smoothstep(1.12, 0.80, r + 0.34 * (0.5 - arms)));
        p.xz = riftIs.xy + mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * way;
    }
#endif
    if (cover <= 0.0) return 0.0;
    float top = 0.25 + 0.75 * cover, body = cover * smoothstep(0.0, 0.07, h) * (1.0 - smoothstep(top * 0.45, top, h));
    vec3 q = p + frame.eye.w * vec3(7.0, 0.0, 3.0);
    float billow = solidNoise(q / 3400.0, 14.0).b;
    /* Most of the slab is empty: what no wisp can fill needs no fine noise. */
    float room = body * 1.85 - (1.0 - billow) * 0.95;
    if (room <= 0.0) return 0.0;
    float wisps = 0.5;
    if (fine) wisps = solidNoise(q / 1050.0, 14.0).a * 0.62 + solidNoise(q / 390.0, 14.0).r * 0.38;
    return sat(room - (1.0 - wisps) * 0.72 * (0.5 + 0.5 * h)) * 1.6;
}

float lobe(float c, float g) { return (1.0 - g * g) / (4.0 * PI * pow(1.0 + g * g - 2.0 * g * c, 1.5)); }

/* Light added by the clouds along a ray from the eye, and the part of the sky that stays visible. */
vec4 clouds(vec3 d, int steps, float noise) {
    if (d.y < 0.015) return vec4(0, 0, 0, 1);
    float near = (CLOUDBASE - frame.eye.y) / d.y, far = min((CLOUDTOP - frame.eye.y) / d.y, near + 9000.0);
    if (near > 60000.0) return vec4(0, 0, 0, 1);
    float c = dot(d, frame.sun.xyz), size = (far - near) / float(steps), kept = 1.0, reach = 0.0, weight = 0.0;
    vec3 light = vec3(0), sun = sunLight(), above = irradiance(vec3(0, 1, 0)) / PI, below = irradiance(vec3(0, -1, 0)) / PI + sun * 0.018;
    float phase = mix(lobe(c, 0.75), lobe(c, -0.15), 0.55), wide = mix(lobe(c, 0.35), lobe(c, -0.1), 0.5);
    for (int i = 0; i < steps && kept > 0.03; ++i) {
        float t = near + (float(i) + noise) * size;
        vec3 p = frame.eye.xyz + d * t;
        float density = cloudDensity(p, true);
        if (density <= 0.0) continue;
        float shade = 0.0, ahead = 60.0;
        for (int k = 0; k < 3; ++k) {
            shade += cloudDensity(p + frame.sun.xyz * ahead, false) * ahead;
            ahead *= 2.1;
        }
        /* The second term stands for light that scattered several times. */
        float h = sat((p.y - CLOUDBASE) / (CLOUDTOP - CLOUDBASE));
        vec3 source = sun * (exp(-shade * 0.016) * phase + (0.9 * exp(-shade * 0.004) + 0.7 * exp(-shade * 0.0012)) * wide) + mix(below, above, 0.3 + 0.7 * h);
#ifdef WEB
        /* Storm clouds are dark, and the light of the hole runs along their edges. */
        if (riftIs.w > 0.0) {
            float r = riftFrom(p.xz);
            source = source * mix(1.0, 0.16, riftIs.w * smoothstep(9.0, 3.0, r)) + riftGlow.rgb * riftIs.w * (3.4 * exp(-3.2 * max(r - 0.75, 0.0)) * (1.10 - 0.85 * h) + 0.035 * exp(-0.30 * r));
        }
#endif
        float through = exp(-density * 0.016 * size);
        light += kept * (1.0 - through) * source;
        reach += t * kept * (1.0 - through); weight += kept * (1.0 - through);
        kept *= through;
    }
    if (weight <= 0.0) return vec4(0, 0, 0, 1);
    float clear = exp(-reach / weight / 26000.0) * smoothstep(0.015, 0.06, d.y);
    return vec4(light * clear, mix(1.0, kept, clear));
}

#ifdef WEB
/* What shines through the hole. */
vec3 riftBeyond(vec3 d) {
    if (riftIs.w <= 0.0 || d.y < 0.02) return vec3(0);
    float r = riftFrom((frame.eye.xyz + d * (1900.0 - frame.eye.y) / d.y).xz);
    return riftGlow.rgb * riftIs.w * (1.5 * smoothstep(1.7, 0.1, r) + 5.0 * exp(-r * r * 9.0));
}

/* The storm around the hole keeps the light of the sky away. */
float riftShade(vec3 d) {
    if (riftIs.w <= 0.0) return 1.0;
    float r = riftFrom((frame.eye.xyz + d * (1900.0 - frame.eye.y) / max(d.y, 0.05)).xz);
    return 1.0 - 0.88 * riftIs.w * smoothstep(16.0, 2.5, r);
}
#endif

/* Part of the sun that passes the clouds on its way to a point relative to the eye. */
float cloudShade(vec3 point) {
    float rise = (CLOUDBASE + 200.0 - frame.eye.y - point.y) / max(frame.sun.y, 0.08);
    return 1.0 - 0.82 * smoothstep(0.25, 0.85, cloudCover((frame.eye.xyz + point + frame.sun.xyz * rise).xz));
}
#endif
