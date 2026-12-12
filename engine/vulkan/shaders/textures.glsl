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

bool tiled(ivec2 size) {
    return view.mode==6 && view.pitch==2. && min(size.x,size.y)>=64 && size.x*size.y>4096;
}

uint levelWords(ivec2 size) {
    uint count=uint(size.x*size.y);
    return tiled(size) ? count/4096*7 : count;
}

uint lookupPage(uint offset, ivec2 size, ivec2 p, bool feedback) {
    p &= size-1;
    uint tile=offset+7*uint((p.y/64)*(size.x/64)+p.x/64);
    if(feedback) atomicAdd(words[tile+1],1u);
    return words[tile];
}

vec3 mappedLevel(uint offset, ivec2 size, vec2 uv) {
    bool feedback=true;
    while(tiled(size)) {
        vec2 p=fract(uv)*vec2(size)-.5;
        ivec2 i=ivec2(floor(p));
        ivec2 j=i+ivec2(1,0), k=i+ivec2(0,1);
        uint a=lookupPage(offset,size,i,feedback);
        uint b=lookupPage(offset,size,j,feedback);
        uint c=lookupPage(offset,size,k,feedback);
        uint d=lookupPage(offset,size,i+1,feedback);
        if(min(min(a,b),min(c,d))!=0) {
            uint base=1920u*1080u;
            vec2 f=fract(p);
            vec3 x=mix(linearTexel(base+a,ivec2(64),i),linearTexel(base+b,ivec2(64),j),f.x);
            vec3 y=mix(linearTexel(base+c,ivec2(64),k),linearTexel(base+d,ivec2(64),i+1),f.x);
            return mix(x,y,f.y);
        }
        feedback=false;
        offset+=levelWords(size);
        size/=2;
    }
    return bilinear(offset,size,uv);
}

vec3 sampleBase(uint image, vec2 uv, vec2 footprint) {
    ivec2 size = ivec2(words[image],words[image+1]);
    float level = log2(max(1.,length(footprint*vec2(size))));
    uint offset = image+2;
    while(level>=1. && max(size.x,size.y)>1) {
        offset += levelWords(size);
        size = max(size/2,ivec2(1));
        level -= 1.;
    }
    vec3 a = mappedLevel(offset,size,uv);
    if(level<=0. || max(size.x,size.y)==1) return a;
    return mix(a,mappedLevel(offset+levelWords(size),max(size/2,ivec2(1)),uv),level);
}
