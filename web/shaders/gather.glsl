/* The four pixels around a corner, in the order of textureGather. */
vec4 textureGather(sampler2D image, vec2 uv, int channel) {
    ivec2 last = textureSize(image, 0) - 1, p = ivec2(floor(uv * vec2(last + 1) - 0.5));
    ivec2 low = clamp(p, ivec2(0), last), high = clamp(p + 1, ivec2(0), last);
    return vec4(texelFetch(image, ivec2(low.x, high.y), 0)[channel], texelFetch(image, high, 0)[channel],
                texelFetch(image, ivec2(high.x, low.y), 0)[channel], texelFetch(image, low, 0)[channel]);
}
