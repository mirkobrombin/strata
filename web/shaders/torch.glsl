/* The first lamp is the torch in the hand, the only one with a shadow that moves. */
uniform highp sampler2DShadow torchMap;
uniform mat4 torchView;

#ifdef PLAIN
float torchlight(vec3 point, vec3 n) { return 0.0; }
#else
float torchlight(vec3 point, vec3 n) {
    vec4 p = torchView * vec4(point + n * 0.012, 1);
    if (p.w <= 0.05) return 0.0;
    vec3 q = p.xyz / p.w;
    vec2 uv = q.xy * 0.5 + 0.5;
    float radius = 1.3 / 1024.0, turn = dither(gl_FragCoord.xy, frame.weather.w) * 6.2831853, s = sin(turn), c = cos(turn), sum = 0.0;
    for (int i = 0; i < 6; ++i) {
        float a = float(i) * 2.399963, r = sqrt((float(i) + 0.5) / 6.0) * radius * 2.0;
        vec2 o = vec2(cos(a), sin(a)) * r;
        sum += texture(torchMap, vec3(uv + mat2(c, s, -s, c) * o, q.z * 0.5 + 0.5 + 0.00002));
    }
    /* A mirror gathers the light in a warm middle and leaves a wide, weak ring. It seems to come from behind the lamp, so near surfaces
       do not burn. */
    float away = dot(q.xy, q.xy), beam = exp(-away * 11.0) + 0.20 * exp(-away * 2.6) * smoothstep(1.0, 0.55, away);
    return sum / 6.0 * beam * p.w * p.w / square(p.w + 1.7);
}
#endif
