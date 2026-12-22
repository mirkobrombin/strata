/* The Strata GT. Meters, nose along positive z, floor at -0.752. Each part returns its distance and an id. */
const float FLOOR = -0.752;

float blendShell(float a, float b, float radius) {
    float x = clamp(0.5 + 0.5 * (b - a) / radius, 0.0, 1.0);
    return mix(b, a, x) - radius * x * (1.0 - x);
}

float box(vec3 p, vec3 b) {
    vec3 d = abs(p) - b;
    return length(max(d, 0.0)) + min(max(d.x, max(d.y, d.z)), 0.0);
}

void part(inout vec2 hit, float d, float id) { if (d < hit.x) hit = vec2(d, id); }

const float TIRE = 1.0, HUB = 2.0, ALLOY = 3.0, BOLT = 4.0, ROTOR = 5.0, CALIPER = 6.0, WELL = 7.0, TRIM = 9.0;
const float LID = 8.0, LINK = 14.0, LAMPBED = 10.0, OPTIC = 11.0, LAMP = 12.0, DARK = 13.0, TAILBED = 15.0, TAIL = 16.0, PIPE = 18.0;

/* A wheel in its own plane. The spokes turn, the caliper stays. */
vec2 roller(float x, vec2 uv, float r) {
    vec2 h = vec2(max(abs(x - 0.846) - 0.112, abs(r - 0.369) - 0.012) - 0.032, TIRE);
    part(h, max(abs(x - 0.862) - 0.106, abs(r - 0.331) - 0.007) - 0.005, HUB);
    part(h, length(vec2(x - 0.970, r - 0.332)) - 0.007, ALLOY);
    if (r > 0.36) return h;
    float a = atan(uv.y, uv.x) + spinAngle;
    float twist = a + 0.75 * (r - 0.08);
    float sector = (fract(twist * 10.0 / 6.2831853 + 0.5) - 0.5) * 0.62831853;
    float lateral = abs(sin(sector) * r);
    float front = 0.930 - 0.030 * smoothstep(0.07, 0.17, r) + 0.052 * smoothstep(0.17, 0.33, r);
    float width = mix(0.0125, 0.0075, smoothstep(0.08, 0.20, r)) + 0.012 * smoothstep(0.26, 0.335, r);
    float spoke = max(abs(x - front) - 0.015, lateral - width) - 0.0045;
    part(h, max(spoke, r - 0.329) * 0.72, ALLOY);
    part(h, max(r - 0.066, abs(x - 0.908) - 0.034) - 0.008, HUB);
    part(h, max(r - 0.030, abs(x - 0.950) - 0.006) - 0.004, ALLOY);
    float five = (fract(a * 5.0 / 6.2831853 + 0.5) - 0.5) * 1.2566371;
    part(h, max(length(vec2(r * cos(five) - 0.051, r * sin(five))) - 0.007, abs(x - 0.946) - 0.006) - 0.002, BOLT);
    float rotor = max(r - 0.276, abs(x - 0.805) - 0.014);
    float hole = length(vec2(abs(r - 0.226) - 0.016, (fract((a + r * 2.0) * 5.093) - 0.5) * 0.043)) - 0.0046;
    part(h, max(rotor, -hole), ROTOR);
    vec3 c = vec3(x - 0.806, uv.y, uv.x + 0.192 - 0.93 * uv.y * uv.y);
    part(h, box(c, vec3(0.036, 0.112, 0.022)) - 0.027, CALIPER);
    return h;
}

float noseDepth(float x, float y) { return 2.170 - 0.250 * x * x - 0.17 * x * x * x * x - 0.16 * y - 0.95 * (y + 0.27) * (y + 0.27); }

float waistWidth(float z, float y) {
    float f = smoothstep(0.31, 1.29, abs(z)) * (1.0 - smoothstep(1.47, 2.38, abs(z)));
    /* A crisp shoulder line, a hollow door below it and a sill that flares out again. */
    float line = 0.050 - 0.040 * z;
    float below = smoothstep(line + 0.012, line - 0.20, y);
    float hollow = below * (1.0 - smoothstep(-0.10, -0.52, y) * 0.55) * smoothstep(1.05, -0.62, z);
    float above = max(0.0, y - line);
    return 0.900 + 0.128 * f + 0.034 * smoothstep(0.67, 1.32, -z) - 0.074 * hollow * (1.0 - 0.80 * f * step(z, 0.0)) - 0.016 * below * (1.0 - f) - 0.55 * above * above - 0.20 * above - 0.03 * max(0.0, -y - 0.40);
}

float lampLine(float x, float y) { return y + 0.118 - 0.185 * x * x; }
/* Way to the tail surface: a sharp upper lip, a recessed visor, a bumper edge and a rising diffuser. */
float tailDepth(float x, float y, float z) {
    float cut = 0.075 * smoothstep(0.275, 0.200, y) - 0.085 * smoothstep(0.030, -0.075, y) + 0.030 * smoothstep(-0.085, -0.20, y) + 0.25 * smoothstep(-0.22, -0.56, y);
    return -z + 0.105 * x * x + 0.115 * x * x * x * x - 2.130 + cut;
}

float segment(vec2 p, vec2 a, vec2 b) {
    p -= a; b -= a;
    return length(p - b * clamp(dot(p, b) / dot(b, b), 0.0, 1.0));
}

/* The tail lamp: one line across the car with a hook at each end. */
float tailGraph(float x, float y) {
    y -= 0.035 * x * x;
    return min(segment(vec2(x, y), vec2(0, 0.158), vec2(0.775, 0.158)),
               min(segment(vec2(x, y), vec2(0.775, 0.158), vec2(0.700, 0.082)), segment(vec2(x, y), vec2(0.700, 0.082), vec2(0.520, 0.082))));
}

float hexagon(vec2 p, float r) {
    p = abs(p);
    return max(p.y, p.x * 0.866 + p.y * 0.5) - r;
}

/* Height of the bonnet and of the rear deck. */
float hoodHeight(float x, float z) {
    float hood = 0.262 - 0.047 * z - 0.172 * smoothstep(0.62, 2.29, z) - 0.068 * x * x;
    float crest = 0.128 * exp(-42.0 * (x - 0.767) * (x - 0.767)) *
        (0.84 * smoothstep(0.45, 1.12, z) * (1.0 - smoothstep(1.34, 2.05, z)) + 0.62 * smoothstep(0.35, 1.32, -z) * (1.0 - smoothstep(1.55, 2.02, -z)));
    float dome = 0.014 * smoothstep(0.022, -0.012, x - 0.40 + 0.10 * z) * smoothstep(0.35, 0.9, z) * (1.0 - smoothstep(1.75, 2.08, z));
    return hood + crest + dome + 0.052 * smoothstep(1.72, 2.12, -z) - 0.050 * smoothstep(1.2, 1.8, -z);
}

/* Bonnet outlets: middle and half size in the plane of the bonnet. */
vec2 outlet(float x, float z) { return vec2(x - 0.400 + 0.16 * (z - 1.02), z - 1.02); }

vec2 coach(vec3 p) {
    float x = abs(p.x), y = p.y, z = p.z;
    vec3 q = vec3(x, y, z);
    float arch = length(vec2(y + 0.337, abs(z) - 1.35));
    float rear = tailDepth(x, y, z);
    float nose = z - noseDepth(x, y);
    float side = x - waistWidth(z, y);
    float hood = hoodHeight(x, z);
    float rearCut = smoothstep(1.54, 2.13, -z) * smoothstep(0.0, 0.48, -y);
    float wall = -blendShell(-side - 0.087 * rearCut, -max(nose, rear + 0.030 * rearCut), mix(0.092, 0.050, smoothstep(0.5, -0.5, z)));
    float body = -blendShell(-wall, hood - y, 0.030 + 0.020 * smoothstep(-1.9, -1.2, z) + 0.075 * (1.0 - smoothstep(1.33, 1.94, abs(z))));
    body = -blendShell(-body, y + 0.565, 0.091);
    float roof = 0.560 - (z > -0.268 ? 0.196 : 0.098) * pow(abs(z + 0.268), z > -0.268 ? 1.72 : 1.80) - 0.160 * x * x;
    float pillar = x - 0.84 + 0.62 * max(0.0, y - 0.187) + 0.102 * (z + 0.14) * (z + 0.14);
    float cabin = max(max(-blendShell(roof - y, -pillar, 0.135), 0.076 - y), rear + 0.110);
    body = blendShell(body, cabin, mix(0.085, 0.045, smoothstep(-0.2, -0.9, z)));
    float door = side + 0.050 + 0.26 * abs(y + 0.235);
    float scoop = box(vec3(door, y + 0.200, z + 0.700 - 0.42 * y), vec3(0.075, 0.120, 0.030)) - 0.026;
    vec2 vent = outlet(x, z);
    float louver = box(vec3(vent.x, y - hood, vent.y), vec3(0.045, 0.024, 0.135)) - 0.010;
    float curtain = box(vec3(nose, y + 0.340, x - 0.800 - 0.10 * (y + 0.34)), vec3(0.10, 0.105, 0.016)) - 0.018;
    body = max(body, -min(min(scoop, louver), curtain));
    float lamp = lampLine(x, y);
    float optic = box(vec3(nose, lamp, x - 0.600), vec3(0.075, 0.010, 0.255)) - 0.016;
    float mouth = box(vec3(nose, y + 0.405 - 0.05 * x * x, x), vec3(0.10, 0.036, 0.56)) - 0.030;
    float shelf = y - 0.120 - 0.035 * x * x;
    float channel = box(vec3(rear, shelf + 0.10 * max(0.0, x - 0.70), x), vec3(0.055, 0.050, 0.805)) - 0.013;
    float gill = box(vec3(rear, y + 0.195, x - 0.800 + 0.45 * (y + 0.195)), vec3(0.070, 0.085, 0.012)) - 0.012;
    channel = min(channel, gill);
    body = max(body, -min(min(optic, channel), mouth));
    float pipe = hexagon(vec2(x - 0.120, y + 0.300), 0.0);
    body = max(body, -max(pipe - 0.076, abs(rear) - 0.206));
    body = max(body, min(0.438 - arch, x - 0.674));
    vec2 h = vec2(body, 0);
    if (arch < 0.62 && x > 0.52) {
        vec2 wheel = roller(x, vec2(z - sign(z) * 1.35, y + 0.337), arch);
        part(h, wheel.x, wheel.y);
    }
    part(h, max(arch - 0.24, x - 0.679), WELL);
    if (louver < 0.02) {
        float slat = abs(vent.y - 0.058 * clamp(round(vent.y / 0.058), -2.0, 2.0) + 0.45 * (y - hood + 0.012));
        part(h, max(box(vec3(vent.x, y - hood + 0.014, slat), vec3(0.050, 0.010, 0.004)) - 0.002, 0.0) * 0.8, TRIM);
    }
    if (scoop < 0.03) part(h, box(vec3(door - 0.030, y + 0.200, abs(z + 0.700 - 0.42 * y) - 0.001), vec3(0.030, 0.14, 0.002)) - 0.002, TRIM);
    float mirror = box(q - vec3(1.015, 0.262 + 0.10 * (x - 0.91), 0.452 - 0.19 * x * x), vec3(0.075, 0.002, 0.040)) - 0.030;
    float stem = box(q - vec3(0.842, 0.222 + 0.30 * (x - 0.865), 0.302), vec3(0.150, 0.002, 0.014)) - 0.012;
    part(h, min(mirror, stem), TRIM);
    float sill = box(q - vec3(0.871, -0.551, 0), vec3(0.052, 0.004, 0.862)) - 0.013;
    float splitter = box(vec3(x, y + 0.546, nose + 0.080), vec3(0.830, 0.004, 0.120)) - 0.012;
    float wing = box(vec3(x, y + 0.530, z + 1.86 - 0.05 * x * x), vec3(0.66, 0.004, 0.09)) - 0.010;
    float fin = box(vec3(x - 0.140 * clamp(round(x / 0.140), 1.0, 4.0), y + 0.470, z + 1.85 + 0.5 * (y + 0.47)), vec3(0.003, 0.060, 0.12)) - 0.004;
    part(h, min(min(sill, splitter), min(wing, fin)), TRIM);
    if (nose > -0.185 && z > 1.5) {
        part(h, box(vec3(nose + 0.062, lamp, x - 0.600), vec3(0.008, 0.012, 0.250)) - 0.012, LAMPBED);
        /* A lid in two halves that slides open along the lamp. */
        float lid = mix(0.0, 0.026, lidOpen);
        part(h, max(box(vec3(nose + 0.012, abs(lamp) - 0.014 - lid, x - 0.600), vec3(0.003, 0.0135, 0.262)) - 0.002, abs(lamp) - 0.0255), LID);
        part(h, max(max(abs(lamp + 0.090 - 0.118 + 0.028) - 0.0016, x - 0.315), abs(nose + 0.002) - 0.004), LINK);
        part(h, max(max(abs(lamp - 0.004) - 0.0035, abs(x - 0.600) - 0.238), abs(nose + 0.026) - 0.006) - 0.003, LAMP);
        float cell = abs(x - 0.600 - 0.058 * clamp(round((x - 0.600) / 0.058), -2.0, 2.0));
        part(h, box(vec3(nose + 0.036, lamp + 0.015, cell), vec3(0.008, 0.003, 0.017)) - 0.003, OPTIC);
        if (min(mouth, curtain) < 0.01) part(h, nose + 0.078, DARK);
        if (mouth < 0.02) part(h, box(vec3(nose + 0.030, y + 0.408 - 0.05 * x * x, x), vec3(0.010, 0.0025, 0.585)) - 0.003, ALLOY);
        part(h, max(abs(abs(y + 0.075) + 0.62 * x - 0.019) - 0.0022, abs(nose + 0.001) - 0.004), BOLT);
    }
    part(h, max(abs(pipe - 0.064) - 0.004, abs(rear - 0.010) - 0.120) - 0.003, PIPE);
    part(h, max(pipe - 0.07, abs(rear + 0.085) - 0.01), DARK);
    if (rear > -0.18) {
        part(h, box(vec3(rear + 0.046, shelf + 0.10 * max(0.0, x - 0.70), x), vec3(0.006, 0.054, 0.808)) - 0.006, TAILBED);
        part(h, length(vec2(tailGraph(x, y), rear + 0.030)) - 0.0068, TAIL);
        if (gill < 0.01) part(h, rear + 0.055, DARK);
    }
    return h;
}

/* Seats, dashboard and steering wheel, seen through the glass. */
vec2 cockpit(vec3 p) {
    float x = abs(p.x);
    vec3 q = vec3(x - 0.33, p.y, p.z);
    vec3 s = q - vec3(0, 0.12, -0.50 - 0.28 * (p.y - 0.10));
    float shell = box(s, vec3(0.17 - 0.10 * max(0.0, p.y - 0.12), 0.24, 0.030)) - 0.045;
    shell = max(shell, -(box(s - vec3(0, 0.02, 0.085), vec3(0.085, 0.20, 0.02)) - 0.035));
    vec2 h = vec2(shell, 1);
    part(h, box(q - vec3(0, 0.365, -0.565), vec3(0.075, 0.035, 0.018)) - 0.030, 1.0);
    part(h, box(q - vec3(0, -0.06, -0.24), vec3(0.17, 0.03, 0.22)) - 0.05, 1.0);
    part(h, box(vec3(x - 0.33, p.y - 0.30, p.z + 0.545 + 0.28 * (p.y - 0.10)), vec3(0.014, 0.10, 0.048)) - 0.002, 3.0);
    part(h, box(p - vec3(0, 0.10, 0.62), vec3(0.72, 0.085, 0.16)) - 0.05, 2.0);
    part(h, box(p - vec3(0, -0.06, 0.0), vec3(0.10, 0.10, 0.60)) - 0.03, 2.0);
    vec3 w = p - vec3(0.33, 0.185, 0.335);
    w.yz = mat2(0.92, 0.39, -0.39, 0.92) * w.yz;
    float ring = length(vec2(length(w.xy) - 0.165, w.z)) - 0.015;
    part(h, min(ring, box(w, vec3(0.150, 0.016, 0.006)) - 0.008), 2.0);
    part(h, box(p - vec3(0.33, 0.232, 0.500), vec3(0.150, 0.040, 0.004)) - 0.004, 4.0);
    part(h, box(p - vec3(0, 0.185, 0.500), vec3(0.105, 0.060, 0.004)) - 0.004, 4.0);
    return h;
}

/* Wheels as closed drums, for the coarse field that must not depend on their angle. */
float bulk(vec3 p) {
    float x = abs(p.x);
    float r = length(vec2(p.y + 0.337, abs(p.z) - 1.35));
    float drum = max(r - 0.413, abs(x - 0.846) - 0.146);
    return min(coach(p).x, drum);
}
