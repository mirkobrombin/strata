/* Distances in kilometers. */
const float GROUND = 6360.0, TOP = 6460.0;
const vec3 RAYLEIGH = vec3(5.802, 13.558, 33.1) * 1e-3;
const vec3 OZONE = vec3(0.65, 1.881, 0.085) * 1e-3;

struct Air { vec3 rayleigh, mie, extinction; };

Air airAt(float altitude) {
    float r = exp(-altitude / 8.0), m = exp(-altitude / 1.2);
    float o = max(0.0, 1.0 - abs(altitude - 25.0) / 15.0);
    Air a;
    a.rayleigh = RAYLEIGH * r;
    a.mie = vec3(3.996e-3) * m * (1.0 + 2.0 * frame.weather.x);
    a.extinction = a.rayleigh + a.mie * 1.11 + OZONE * o;
    return a;
}

float sphere(vec3 o, vec3 d, float radius) {
    float b = dot(o, d), c = dot(o, o) - radius * radius, h = b * b - c;
    if (h < 0.0) return -1.0;
    h = sqrt(h);
    return -b - h > 0.0 ? -b - h : -b + h;
}

vec2 transmitUv(float altitude, float cosine) {
    return vec2(0.5 + 0.5 * sign(cosine) * sqrt(abs(cosine)), sqrt(sat(altitude / 100.0)));
}

vec3 transmit(float altitude, float cosine) {
    return mapLod(TRANSMIT, CLAMP, transmitUv(altitude, cosine), 0.0).rgb;
}

float phaseMie(float c) {
    const float g = 0.8;
    return 3.0 / (8.0 * PI) * (1.0 - g * g) * (1.0 + c * c) / ((2.0 + g * g) * pow(1.0 + g * g - 2.0 * g * c, 1.5));
}

float phaseRayleigh(float c) { return 3.0 / (16.0 * PI) * (1.0 + c * c); }

vec2 skyUv(vec3 d) {
    float azimuth = atan(d.z, d.x) / (2.0 * PI) + 0.5;
    float e = asin(clamp(d.y, -1.0, 1.0)) / (0.5 * PI);
    return vec2(azimuth, 0.5 + 0.5 * sign(e) * sqrt(abs(e)));
}

vec3 skyDirection(vec2 uv) {
    float azimuth = (uv.x - 0.5) * 2.0 * PI, v = uv.y * 2.0 - 1.0;
    float e = sign(v) * v * v * 0.5 * PI;
    return vec3(cos(e) * cos(azimuth), sin(e), cos(e) * sin(azimuth));
}

vec3 skyColor(vec3 d) { return mapLod(SKY, WRAP, skyUv(d), 0.0).rgb; }

/* A faint light is the moon, which the eye sees as blue. */
/* Rain clouds let almost none of it through. */
vec3 sunLight() { return (1.0 - 0.97 * frame.weather.x) * frame.sun.w * transmit(frame.eye.y * 1e-3, frame.sun.y) * (frame.sun.w < 1.0 ? vec3(0.62, 0.78, 1.12) : vec3(1)); }

/* Air between the eye and a point: rgb light added, a light kept. */
vec4 haze(vec3 toPoint) {
    float distance = length(toPoint);
    vec3 d = toPoint / max(distance, 1e-3);
    float base = 8.0e-5 * (1.0 + 14.0 * frame.weather.x);
    float falloff = 1.0 / 420.0;
    float rise = d.y * falloff;
    float depth = base * exp(-(frame.eye.y - 20.0) * falloff) *
        (abs(rise * distance) > 1e-3 ? (1.0 - exp(-rise * distance)) / rise : distance);
    float kept = exp(-depth);
    vec3 level = normalize(vec3(d.x, max(d.y, 0.0) * 0.5 + 0.06, d.z));
    vec3 light = skyColor(level);
    return vec4(light * (1.0 - kept), kept);
}
