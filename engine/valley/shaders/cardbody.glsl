layout(location = 0) in vec3 leaf;
layout(location = 1) flat in vec4 kind;
#ifndef CUT
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec2 outNormal;
layout(location = 2) out vec4 outSurface;
#endif

void main() {
    float turn = floor(leaf.z);
#ifndef CUT
    if (fract(leaf.z) > dither(gl_FragCoord.xy, frame.weather.w)) turn += 1.0;
#else
    turn = floor(leaf.z + 0.5);
#endif
    vec2 uv = vec2((mod(turn, 8.0) + clamp(leaf.x, 0.004, 0.996)) / 8.0, (kind.y + clamp(leaf.y, 0.004, 0.996)) / 2.0);
    vec2 dx = dFdx(leaf.xy) / vec2(8, 2), dy = dFdy(leaf.xy) / vec2(8, 2);
    vec4 color = textureGrad(sampler2D(images[CARDS], CLAMP), uv, dx, dy);
    float level = 0.5 * log2(max(max(dot(dx, dx), dot(dy, dy)) * 4194304.0, 1.0));
#ifndef CUT
    if (color.a * (1.0 + 0.05 * level) < 0.12 + 0.7 * dither(gl_FragCoord.xy + 5.0, frame.weather.w)) discard;
#else
    if (color.a < 0.4) discard;
#endif
#ifndef CUT
    vec4 relief = textureGrad(sampler2D(images[CARDRELIEF], CLAMP), uv, dx, dy);
    vec3 n = normalize(relief.xyz / max(color.a, 0.05) * 2.0 - 1.0);
    float s = sin(kind.x), c = cos(kind.x);
    n = vec3(c * n.x + s * n.z, n.y, c * n.z - s * n.x);
    vec3 albedo = color.rgb / max(color.a, 0.05) * mix(0.88, 1.06, fract(kind.w * 3.7));
    outAlbedo = vec4(sat(albedo), sat(relief.a / max(color.a, 0.05)));
    outNormal = packNormal(n);
    outSurface = vec4(0.7, 0, 0.5, 0);
#endif
}
