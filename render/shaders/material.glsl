/* Materials made of steps. Step i leaves its result in value i, so later steps name earlier ones.
   The first record holds the number of steps and the values for color, roughness, metal and light. */
struct Step { vec4 a, b; };
layout(set = 0, binding = 2) readonly buffer Steps { Step v[]; } steps[];
#define MATERIALS frame.maps[7][3]
const int STEPS = 64;

struct Look { vec3 color; float rough, metal, glow; };

Look lookOf(int material, vec3 local, vec3 face, vec3 world, vec3 tint, float seed) {
    uint base = uint(clamp(material, 0, 63) * STEPS);
    Step head = steps[MATERIALS].v[base];
    int count = clamp(int(head.a.x), 0, STEPS - 1);
    vec3 r[STEPS];
    r[0] = vec3(0);
    for (int i = 1; i <= count; ++i) {
        Step s = steps[MATERIALS].v[base + uint(i)];
        ivec3 in_ = clamp(ivec3(s.a.yzw), ivec3(0), ivec3(i - 1));
        vec3 x = r[in_.x], y = r[in_.y], z = r[in_.z], v = vec3(0);
        switch (int(s.a.x)) {
        case 0: v = s.b.xyz; break;
        case 1: v = local; break;
        case 2: v = world; break;
        case 3: v = face; break;
        case 4: v = vec3(frame.eye.w); break;
        case 5: v = tint; break;
        case 6: v = vec3(seed); break;
        case 7: v = abs(face.y) > 0.5 ? vec3(local.xz, 0) : abs(face.x) > 0.5 ? vec3(local.zy, 0) : vec3(local.xy, 0); break;
        case 10: v = x + y; break;
        case 11: v = x - y; break;
        case 12: v = x * y; break;
        case 13: v = x / mix(y, vec3(1e-6), equal(y, vec3(0))); break;
        case 14: v = mod(x, max(abs(y), vec3(1e-6))); break;
        case 15: v = min(x, y); break;
        case 16: v = max(x, y); break;
        case 17: v = abs(x); break;
        case 18: v = floor(x); break;
        case 19: v = sin(x); break;
        case 20: v = cos(x); break;
        case 21: v = sqrt(max(x, vec3(0))); break;
        case 22: v = mix(x, y, z); break;
        case 23: v = fract(x); break;
        case 24: v = vec3(smoothstep(x.x, max(y.x, x.x + 1e-5), z.x)); break;
        case 40: v = vec3(x.x, y.x, z.x); break;
        case 41: v = x.xxx; break;
        case 42: v = x.yyy; break;
        case 43: v = x.zzz; break;
        case 44: v = vec3(length(x)); break;
        case 45: v = vec3(distance(x, y)); break;
        case 46: v = vec3(dot(x, y)); break;
        case 60: v = textureLod(sampler2D(images[NOISE], WRAP), x.xy * y.x, clamp(log2(length(world - frame.eye.xyz) * y.x * 0.6), 0.0, 8.0)).rgb; break;
        }
        r[i] = v;
    }
    ivec4 pick = clamp(ivec4(head.a.yzw, head.b.x), ivec4(0), ivec4(count));
    return Look(r[pick.x], r[pick.y].x, r[pick.z].x, r[pick.w].x);
}
