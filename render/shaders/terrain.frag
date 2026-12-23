#version 460
#extension GL_GOOGLE_include_directive : require
#include "common.glsl"
layout(location = 0) in vec3 world;
layout(location = 0) out vec4 outAlbedo;
layout(location = 1) out vec2 outNormal;
layout(location = 2) out vec4 outSurface;

const int GRASS = 0, FOREST = 1, ROCK = 2, SCREE = 3, SNOW = 4, ASPHALT = 5, MOSS = 6, CLIFF = 7;

struct Layer { vec3 color; float height; vec3 normal; float rough, ao; };

Layer unpackLayer(vec4 a, vec4 b) {
    Layer l;
    l.color = a.rgb;
    l.height = a.a;
    vec2 n = b.xy * 2.0 - 1.0;
    l.normal = vec3(n, sqrt(sat(1.0 - dot(n, n))));
    l.rough = b.z;
    l.ao = b.w;
    return l;
}

Layer layerGrad(int id, vec2 uv, vec2 dx, vec2 dy) {
    return unpackLayer(textureGrad(sampler2DArray(arrays[LAYERS], WRAP), vec3(uv, id), dx, dy),
                       textureGrad(sampler2DArray(arrays[RELIEFS], WRAP), vec3(uv, id), dx, dy));
}

/* Two rotated copies chosen by low frequency noise hide the repeat. */
Layer layerAt(int id, vec2 p, float size) {
    vec2 uv = p / size, dx = dFdx(uv), dy = dFdy(uv);
    float pick = noiseAt(p / (size * 9.0)).r * 6.0;
    float t = smoothstep(0.35, 0.65, fract(pick));
    float a = floor(pick);
    vec2 oa = fract(sin(vec2(3, 7) * a) * 43.17), ob = fract(sin(vec2(3, 7) * (a + 1.0)) * 43.17);
    Layer x = layerGrad(id, uv + oa, dx, dy);
    if (t < 0.01) return x;
    Layer y = layerGrad(id, uv + ob, dx, dy);
    if (t > 0.99) return y;
    float k = smoothstep(-0.15, 0.15, t - 0.5 + 0.35 * (y.height - x.height));
    return Layer(mix(x.color, y.color, k), mix(x.height, y.height, k), mix(x.normal, y.normal, k),
                 mix(x.rough, y.rough, k), mix(x.ao, y.ao, k));
}

/* Side projection for steep faces. Returns the normal in world space. */
Layer cliffAt(int id, vec3 p, vec3 n, float size) {
    vec3 w = pow(abs(n), vec3(6));
    w /= w.x + w.y + w.z;
    w *= step(0.12, w);
    w /= w.x + w.y + w.z;
    Layer r = Layer(vec3(0), 0.0, vec3(0), 0.0, 0.0);
    vec3 dx = dFdx(p) / size, dy = dFdy(p) / size;
    p /= size;
    for (int axis = 0; axis < 3; ++axis) {
        if (w[axis] < 0.12) continue;
        Layer l;
        vec3 q;
        if (axis == 0) { l = layerGrad(id, vec2(p.z, -p.y), vec2(dx.z, -dx.y), vec2(dy.z, -dy.y)); q = vec3(0, l.normal.y, l.normal.x); }
        if (axis == 1) { l = layerGrad(id, p.xz, dx.xz, dy.xz); q = vec3(l.normal.x, 0, -l.normal.y); }
        if (axis == 2) { l = layerGrad(id, vec2(p.x, -p.y), vec2(dx.x, -dx.y), vec2(dy.x, -dy.y)); q = vec3(l.normal.x, l.normal.y, 0); }
        r.color += l.color * w[axis]; r.height += l.height * w[axis]; r.normal += q * w[axis];
        r.rough += l.rough * w[axis]; r.ao += l.ao * w[axis];
    }
    r.normal = normalize(n + r.normal);
    return r;
}

Layer flatLayer(int id, vec2 p, vec3 n, float size) {
    Layer l = layerAt(id, p, size);
    l.normal = normalize(n * l.normal.z + vec3(l.normal.x, 0, -l.normal.y));
    return l;
}

void over(inout Layer base, inout float top, Layer l, float weight) {
    float h = l.height * 0.6 + weight * 2.2 - 1.1;
    float k = weight <= 0.0 ? 0.0 : weight >= 1.0 ? 1.0 : smoothstep(-0.22, 0.22, h - top);
    base = Layer(mix(base.color, l.color, k), mix(base.height, l.height, k), normalize(mix(base.normal, l.normal, k)),
                 mix(base.rough, l.rough, k), mix(base.ao, l.ao, k));
    top = mix(top, h, k);
}

void main() {
    vec2 p = world.xz;
    float distance = length(world - frame.eye.xyz);
    vec3 n = groundNormal(p);
    vec4 wide = noiseAt(p / 410.0), broad = noiseAt(p / 67.0), fine = noiseAt(p / 11.0);
    float steep = 1.0 - n.y;
    float lateral = p.x - roadCenter(p.y);
    float across = lateral / sqrt(1.0 + square(roadSlope(p.y)));
    float offRoad = abs(across);

    Cover c = coverAt(p, world.y, steep, wide, broad, fine);
    float rockiness = c.rock, snowy = c.snow, alpine = c.high, forest = c.forest;
    float scree = max(c.scree * 0.8, smoothstep(4.0, 5.2, offRoad) * (1.0 - smoothstep(5.2, 6.8, offRoad + (fine.r - 0.5) * 3.0)));
    float bank = 1.0 - smoothstep(20.0, 60.0, abs(p.x - 65.0 * sin(p.y / 118.0)));
    rockiness *= 1.0 - 0.8 * bank * (1.0 - smoothstep(0.2, 0.34, steep));
    float shore = 1.0 - smoothstep(12.2, 13.6, world.y + (fine.r - 0.5) * 1.6);
    scree = max(scree, shore) * (1.0 - smoothstep(0.24, 0.4, steep));

    Layer ground = Layer(vec3(0), 0.0, n, 1.0, 1.0);
    float top = 0.0;
    if (rockiness < 0.99 && snowy < 0.99) {
        ground = flatLayer(GRASS, p, n, 2.6);
        ground.color *= meadowTint(wide, broad, alpine) * 0.8;
        top = ground.height * 0.6;
        if (forest > 0.0) {
            Layer litter = flatLayer(FOREST, p, n, 3.2), moss = flatLayer(GRASS, p.yx, n, 3.4);
            float green = smoothstep(0.35, 0.65, fine.a * 0.6 + broad.r * 0.4);
            litter.color = mix(litter.color * vec3(0.62, 0.60, 0.52), moss.color * vec3(0.42, 0.55, 0.28), green * 0.8);
            litter.normal = normalize(mix(litter.normal, moss.normal, green * 0.6));
            over(ground, top, litter, forest);
        }
        if (scree > 0.0) over(ground, top, flatLayer(SCREE, p, n, 2.2), scree);
    }
    if (rockiness > 0.0) {
        Layer rock = Layer(vec3(0), 0.5, n, 0.8, 1.0);
        if (distance < 260.0) rock = cliffAt(ROCK, world, n, 5.5);
        if (distance > 30.0) {
            Layer large = cliffAt(CLIFF, world, n, 48.0);
            float k = smoothstep(30.0, 260.0, distance);
            Layer huge = cliffAt(CLIFF, world.zyx + 71.0, n.zyx, 173.0);
            huge.normal = huge.normal.zyx;
            float swap = smoothstep(0.35, 0.65, broad.b * 0.5 + wide.a * 0.5);
            large.color = mix(large.color, huge.color, 0.35 + 0.45 * swap);
            large.normal = normalize(mix(large.normal, huge.normal, 0.35 + 0.45 * swap));
            rock.color = mix(rock.color, large.color, distance < 260.0 ? k * 0.8 : 1.0);
            rock.normal = normalize(mix(rock.normal, large.normal, distance < 260.0 ? k * 0.8 : 1.0));
        }
        float bands = noiseAt(vec2(world.y / 46.0 + broad.r * 0.35, wide.r * 0.5)).b;
        float grey = luma(rock.color);
        rock.color = mix(rock.color, vec3(1.02, 1.0, 0.97) * grey, 0.72) * mix(0.62, 1.12, bands) * mix(0.75, 1.15, wide.b);
        float lichen = smoothstep(0.55, 0.8, broad.a * 0.6 + fine.b * 0.4) * (1.0 - alpine);
        rock.color = mix(rock.color, vec3(0.062, 0.075, 0.032), lichen * 0.45);
        over(ground, top, rock, rockiness);
    }
    if (snowy > 0.0) over(ground, top, flatLayer(SNOW, p, n, 4.0), snowy);

    float wet = frame.weather.y, soaked = 0.0;
    if (offRoad < 5.6) {
        float dirt = fine.r * 0.35 + broad.r * 0.25;
        Layer road = flatLayer(ASPHALT, vec2(across, p.y), n, 3.0);
        road.normal = normalize(mix(n, road.normal, 0.8));
        float worn = smoothstep(0.75, 0.0, abs(offRoad - 1.72)) * 0.5;
        road.color = vec3(luma(road.color)) * vec3(1.0, 0.985, 0.96) * mix(0.36, 0.5, broad.b) * (1.0 + 0.22 * worn);
        road.rough = mix(road.rough, road.rough * 0.8, worn);
        float chipped = smoothstep(0.28, 0.5, road.height + 0.35 * fine.g);
        float edge = 1.0 - smoothstep(0.055, 0.075, abs(offRoad - 3.45));
        float dash = step(fract(p.y / 9.0), 0.4);
        float middle = (1.0 - smoothstep(0.05, 0.07, offRoad)) * dash;
        float paint = max(edge, middle) * chipped;
        road.color = mix(road.color, vec3(0.62, 0.61, 0.57), paint * 0.88);
        road.rough = mix(road.rough, 0.55, paint);
        float cover = 1.0 - smoothstep(3.7, 4.15, offRoad + (fine.r - 0.5) * 0.9 + (ground.height - 0.5) * 0.35);
        ground.color = mix(ground.color, road.color, cover);
        ground.normal = normalize(mix(ground.normal, road.normal, cover));
        ground.rough = mix(ground.rough, road.rough, cover);
        ground.ao = mix(ground.ao, road.ao, cover);
        float puddle = smoothstep(0.35, 0.6, broad.r + 0.3 * fine.b - 0.5 * road.height) * cover * wet;
        ground.normal = normalize(mix(ground.normal, n, puddle * 0.9));
        if (frame.weather.x > 0.0 && puddle > 0.0 && distance < 40.0) {
            vec2 ring = ripples(p, frame.eye.w) * 0.22 * puddle * frame.weather.x * (1.0 - smoothstep(20.0, 40.0, distance));
            ground.normal = normalize(ground.normal + vec3(ring.x, 0, ring.y));
        }
        ground.rough = mix(ground.rough, 0.04, puddle);
        soaked = cover;
    }
    /* Asphalt turns glossy; soil and grass drink the water and only darken. */
    wet *= 1.0 - snowy;
    ground.color *= mix(1.0, mix(0.68, 0.55, soaked), wet);
    ground.rough *= mix(1.0, mix(0.92, 0.45, soaked), wet);

    outAlbedo = vec4(sqrt(sat(ground.color)), ground.ao);
    outNormal = packNormal(ground.normal);
    outSurface = vec4(max(ground.rough, 0.04), 0, 0, 0);
}
