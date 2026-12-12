vec3 linearTexel(uint offset, ivec2 size, ivec2 p) {
    p &= size-1;
    uint rgb = words[offset+uint(p.y*size.x+p.x)];
    return vec3(uvec3(rgb,rgb>>10,rgb>>20)&1023u)/1023.;
}

vec3 bilinear(uint offset, ivec2 size, vec2 uv) {
    vec2 p = fract(uv)*vec2(size)-.5;
    ivec2 i = ivec2(floor(p));
    vec2 f = fract(p);
    vec3 a = mix(linearTexel(offset,size,i),linearTexel(offset,size,i+ivec2(1,0)),f.x);
    vec3 b = mix(linearTexel(offset,size,i+ivec2(0,1)),linearTexel(offset,size,i+1),f.x);
    return mix(a,b,f.y);
}

vec3 sampleBase(uint image, vec2 uv, vec2 footprint) {
    ivec2 size = ivec2(words[image],words[image+1]);
    float level = log2(max(1.,length(footprint*vec2(size))));
    uint offset = image+2;
    while(level>=1. && max(size.x,size.y)>1) {
        offset += uint(size.x*size.y);
        size = max(size/2,ivec2(1));
        level -= 1.;
    }
    vec3 a = bilinear(offset,size,uv);
    if(level<=0. || max(size.x,size.y)==1) return a;
    return mix(a,bilinear(offset+uint(size.x*size.y),max(size/2,ivec2(1)),uv),level);
}
