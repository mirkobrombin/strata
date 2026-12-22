struct Plant { vec4 place, turn; };
layout(set = 0, binding = 2) readonly buffer Plants { Plant v[]; } plants[];

const vec2 CARD_SIZE[2] = vec2[2](vec2(10.5, 21.0), vec2(7.0, 14.0));

vec3 spin(vec3 p, float yaw) {
    float s = sin(yaw), c = cos(yaw);
    return vec3(c * p.x + s * p.z, p.y, c * p.z - s * p.x);
}

vec3 unfold(vec2 e) {
    vec3 n = vec3(e, 1.0 - abs(e.x) - abs(e.y));
    if (n.z < 0.0) n.xy = (1.0 - abs(n.yx)) * vec2(n.x >= 0.0 ? 1.0 : -1.0, n.y >= 0.0 ? 1.0 : -1.0);
    return normalize(n);
}

vec4 project(vec3 seen) { return (push.c == 0u ? frame.clip : frame.shadows[push.d]) * vec4(seen, 1); }
