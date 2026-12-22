/* Mirrors alpine.fn. Both versions must change together. */
uint scramble(vec2 p, uint seed) {
    uvec2 q = uvec2(p + 1048576.0);
    uint h = (q.x * 73856093u) ^ (q.y * 19349663u) ^ (seed * 83492791u);
    h = (h ^ (h >> 15)) * 44485709u;
    h = (h ^ (h >> 13)) * 27644437u;
    return h ^ (h >> 16);
}

vec2 fraction2(uint h) { return vec2(h & 0xffffu, h >> 16) / 32767.5 - 1.0; }

float relief(vec2 p, uint seed) {
    vec2 i = floor(p), f = p - i;
    float a = dot(fraction2(scramble(i, seed)), f);
    float b = dot(fraction2(scramble(i + vec2(1, 0), seed)), f - vec2(1, 0));
    float c = dot(fraction2(scramble(i + vec2(0, 1), seed)), f - vec2(0, 1));
    float d = dot(fraction2(scramble(i + vec2(1, 1), seed)), f - vec2(1, 1));
    vec2 s = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    return mix(mix(a, b, s.x), mix(c, d, s.x), s.y);
}

vec3 gullies(vec2 p, vec2 along, uint seed) {
    vec2 i = floor(p), f = p - i;
    vec3 sum = vec3(0);
    float total = 0.0;
    for (int y = -1; y <= 2; ++y) for (int x = -1; x <= 2; ++x) {
        vec2 o = vec2(x, y), q = f - o + 0.42 * fraction2(scramble(i + o, seed));
        float far = dot(q, q);
        if (far >= 3.2) continue;
        float weight = exp(-2.0 * far), phase = dot(q, along) * 6.2831853;
        sum += vec3(cos(phase), -sin(phase) * along) * weight;
        total += weight;
    }
    return sum / total;
}

float ramp(float a, float b, float v) { float t = clamp((v - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }

/* Glacial trough, side valleys and the masses above them, before erosion. */
vec2 massif(vec2 p) {
    float bend = relief(vec2(p.y / 1700.0, 3.5), 61) * 260.0;
    float wide = 270.0 + 260.0 * relief(vec2(p.y / 900.0, p.x / 2600.0 + 7.5), 62);
    float away = abs(p.x - 45.0 - bend);
    float wall = ramp(wide * 0.7, wide * 0.7 + 1150.0, away);
    vec2 q = p + 210.0 * vec2(relief(p / 830.0, 66), relief(p / 830.0 + 5.0, 67));
    float a = relief(q / 2300.0, 63), b = abs(relief(q / 1250.0 + vec2(4, 0), 64)), c = abs(relief(q / 560.0 + vec2(0, 9), 65));
    float crest = 640.0 + 1000.0 * a + 1050.0 * (0.36 - b) + 330.0 * (0.25 - c);
    float side = abs(relief(vec2(q.y / 1500.0, p.x < 0.0 ? 11.3 : 27.7), 68));
    crest *= 0.32 + 0.68 * ramp(0.02, 0.2, side);
    float steep = wall * (0.5 + 0.5 * wall), near = min(away, 500.0);
    return vec2(19.0 + 0.00016 * near * near + steep * max(crest, 170.0), wall);
}

float alpine(vec2 p) {
    vec2 base = massif(p);
    float height = base.x;
    if (base.y > 0.0) {
        const float reach = 14.0;
        vec2 g = (vec2(massif(p + vec2(reach, 0)).x, massif(p + vec2(0, reach)).x) - height) / reach;
        float grade = length(g), pull = min(1.05, grade * 1.5) / max(grade, 0.0001);
        vec2 cut = vec2(0);
        float force = 0.65 + 1.3 * relief(p / 620.0, 74);
        float weight = 78.0 * clamp(force, 0.12, 1.3) * min(1.0, grade * 1.7) * ramp(0.0, 0.12, base.y), size = 430.0;
        for (uint seed = 80u; seed < 86u; ++seed) {
            vec3 k = gullies(p / size, vec2(-(g.y * pull + cut.y), g.x * pull + cut.x), seed);
            height += (k.x - 0.3) * weight;
            cut += k.yz * 0.2;
            weight *= 0.5;
            size *= 0.52;
        }
        /* Resistant beds leave cliffs with gentler ledges between them. */
        float bed = height / 74.0 + 1.6 * relief(p / 760.0, 75) + 0.35 * relief(p / 90.0, 76), t = bed - floor(bed);
        float hard = ramp(-0.12, 0.3, relief(p / 340.0 + 3.0, 77)) * ramp(0.35, 0.8, grade);
        height += (ramp(0.32, 0.68, t) - t) * 46.0 * hard;
        height += (relief(p / 23.0, 81) * 5.5 + relief(p / 9.0, 82) * 2.2 + relief(p / 3.7, 83) * 0.8) * ramp(0.35, 0.9, grade);
    }
    float meadow = relief(p / 105.0, 91) * 6.5 + relief(p / 38.0, 92) * 2.0 + relief(p / 11.0, 93) * 0.35;
    return height + meadow * (1.0 - ramp(0.1, 0.5, base.y));
}

float valleyHeight(vec2 p) {
    float bend = 65.0 * sin(p.y / 118.0);
    float lateral = abs(p.x - bend - 60.0 - 5.0 * sin(p.y / 42.0));
    float road = 21.0 + 5.0 * sin(p.y / 92.0) + 1.5 * sin(p.y / 39.0);
    if (lateral <= 5.0) return road;
    float height = alpine(p);
    float river = abs(p.x - bend - 9.0 * relief(vec2(p.y / 70.0, 1.5), 95));
    float wet = 8.0 + 5.0 * relief(vec2(p.y / 60.0, 5.5), 96);
    if (river < 60.0) {
        float bed = 9.6 + 0.035 * river * river * min(1.0, 8.0 / wet);
        height += (min(height, bed) - height) * (1.0 - ramp(wet, 56.0, river));
    }
    return road + (height - road) * ramp(5.0, 26.0, lateral);
}
