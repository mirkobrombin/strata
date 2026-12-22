/* Per slot and car: body rows, previous body rows, wheels, previous wheels, pivots, lamps, paint. */
#define CARSTATE frame.maps[6][0]
#define CARVERTICES frame.maps[6][1]
#define CARLAYERS frame.maps[6][2]
vec4 stateAt(uint i) { return reals[CARSTATE].v[(push.slot * 8u + push.e) * 24u + i]; }

/* Wheels one to four turn and steer; five to eight are the calipers, which only steer. */
vec3 wheelTurn(vec3 v, int wheel, uint first) {
    vec4 w = stateAt(first + uint((wheel - 1) & 3));
    float a = wheel > 4 ? 0.0 : w.x, s = sin(a), c = cos(a);
    v = vec3(v.x, c * v.y - s * v.z, s * v.y + c * v.z);
    s = sin(w.y); c = cos(w.y);
    return vec3(c * v.x + s * v.z, v.y, c * v.z - s * v.x);
}

vec3 wheelMove(vec3 p, int wheel, uint first) {
    if (wheel == 0) return p;
    vec3 pivot = stateAt(16u + uint((wheel - 1) & 3)).xyz;
    return wheelTurn(p - pivot, wheel, first) + pivot + vec3(0, stateAt(first + uint((wheel - 1) & 3)).z, 0);
}

vec3 bodyPoint(vec3 p, uint first) {
    return vec3(dot(stateAt(first), vec4(p, 1)), dot(stateAt(first + 1u), vec4(p, 1)), dot(stateAt(first + 2u), vec4(p, 1)));
}
