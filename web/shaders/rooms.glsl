/* Light that was computed before for everything that stands still, as light over pi. It replaces the sky inside rooms. */
uniform sampler2D bakedMap;

/* How open the air is around a place and what the sunny walls give back, see Around in strata.web. */
uniform highp sampler3D aroundMap;
uniform vec4 aroundLow, aroundSize;
vec3 givenBack = vec3(0);
float openAt = 1.0;

void lookAround(vec3 at, vec3 n) {
    if (aroundLow.w < 0.5) return;
    vec3 p = (at + n * aroundSize.w * 0.6 - aroundLow.xyz) / aroundSize.w, end = aroundSize.xyz - 1.0, q = clamp(p, vec3(0), end);
    float gone = sat(length(p - q) / 3.0);
    vec3 uv = (q + 0.5) / vec3(aroundSize.x, aroundSize.y * 2.0, aroundSize.z);
    vec4 sky = textureLod(aroundMap, uv, 0.0);
    openAt = mix(sat((sky.x + 2.0 * dot(sky.yzw, n)) / max(0.5 + 0.5 * n.y, 0.2)), 1.0, gone);
    givenBack = textureLod(aroundMap, uv + vec3(0, 0.5, 0), 0.0).rgb * (1.0 - gone) * 1.8 * sunLight() * directIs.x / PI;
}

bool indoors() { return modes.z == 1; }

vec3 ambient(vec3 n, ivec2 pixel) { return texelFetch(bakedMap, pixel, 0).rgb + (indoors() ? vec3(0) : irradiance(n) * mix(0.12, 1.0, openAt)) + givenBack; }

/* A rough guess of what a surface mirrors: the light that arrives there. */
vec3 mirrored(vec3 sky, vec3 r, float rough, ivec2 pixel) { return texelFetch(bakedMap, pixel, 0).rgb * 0.6 + (indoors() ? vec3(0) : sky * mix(0.15, 1.0, openAt)) + givenBack * 0.6; }

/* Over the open sea nothing stands between the water and the sky. */
bool atSea() { return modes.y == 1; }

vec3 beyond(vec3 r, ivec2 pixel) { return atSea() ? skyColor(normalize(vec3(r.x, abs(r.y) + 0.015, r.z))) : indoors() ? texelFetch(bakedMap, pixel, 0).rgb * (0.45 + 0.25 * r.y) : around(r); }
