/* The shape of the sea: long waves that carry short ones. Returns the height, and how fast it changes along both ways. A wave that is
   shorter than what a dot shows fades out, and `lost` gathers how steep it was. */
uniform vec4 seaIs;

vec3 waves(vec2 at, float time, float dot_, out float lost) {
    vec3 sum = vec3(0);
    float long_ = 23.0, high = 0.34 * seaIs.y, turn = 0.55;
    lost = 0.0;
    for (int i = 0; i < 9; ++i) {
        vec2 way = vec2(cos(turn), sin(turn));
        float often = 6.2831853 / long_, at_ = dot(at, way) * often - sqrt(9.81 * often) * time + float(i) * 1.7;
        /* Crests are narrow and the valleys between them wide. */
        float top = exp(sin(at_) - 1.0), seen = clamp(long_ / max(dot_, 0.001) * 0.25 - 0.5, 0.0, 1.0);
        float slope = top * cos(at_) * often * high;
        sum += vec3((top - 0.45) * high, way * slope) * seen;
        lost += (1.0 - seen) * often * often * high * high * 0.12;
        at += way * slope * 0.25;
        long_ *= 0.62; high *= 0.60; turn += 1.9 + 0.4 * float(i & 1);
    }
    return sum;
}
