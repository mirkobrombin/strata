float randomUnit(inout uint state) {
    state=state*747796405u+2891336453u;
    uint word=((state>>((state>>28u)+4u))^state)*277803737u;
    return float(((word>>22u)^word)>>8u)/16777216.;
}

vec2 randomPair(inout uint state) {
    float x=randomUnit(state);
    return vec2(x,randomUnit(state));
}

vec3 pathRadiance(vec3 o,vec3 d,inout uint state) {
    vec3 sum=vec3(0),weight=vec3(1);
    vec3 east=normalize(cross(sun,vec3(0,1,0)));
    vec3 north=cross(east,sun);
    for(int depth=0;depth<8;depth++) {
        Hit h=trace(o,d);
        if(h.id==0) {
            sum+=weight*environment(d,depth==0);
            break;
        }
        vec3 n=h.n,p=o+d*h.t;
        Material m=surface(h,p,n);
        vec3 eye=-d;
        float nv=dot(n,eye);
        if(nv<=0.) break;
        o=p+.0006*h.n;
        vec3 f0=mix(vec3(h.id==1?.0204:.04),m.base,m.metal);
        vec2 disk=randomPair(state);
        float angle=disk.x*2.*pi;
        vec3 l=normalize(sun+.014*sqrt(disk.y)*(east*cos(angle)+north*sin(angle)));
        if(dot(n,l)>0. && dot(h.n,l)>0. && trace(o,l).id==0)
            sum+=weight*microfacet(m,n,eye,l,f0,power);

        vec3 F=fresnel(f0,nv);
        float spec=dot(F,vec3(.2126,.7152,.0722));
        float diffuse=dot(m.base,vec3(.2126,.7152,.0722))*(1.-m.metal);
        float chance=m.metal==1.?1.:clamp(spec/(spec+diffuse),.12,.94);
        if(randomUnit(state)<chance) {
            float alpha=m.rough*m.rough;
            vec3 micro=microNormal(n,eye,alpha,randomPair(state));
            d=reflect(-eye,micro);
            if(dot(d,n)<=0.) break;
            weight*=weightGGX(f0,n,eye,d,micro,alpha)/chance;
        } else {
            d=hemisphere(randomPair(state),n);
            weight*=m.base*(1.-m.metal)*transmission(f0,nv,dot(n,d))/(1.-chance);
        }
        if(dot(h.n,d)<=0.) break;
        if(depth>=2) {
            float survival=clamp(max(weight.x,max(weight.y,weight.z)),.05,.95);
            if(randomUnit(state)>=survival) break;
            weight/=survival;
        }
    }
    return sum;
}

float luminance(vec3 c) { return dot(c,vec3(.2126,.7152,.0722)); }

uint guideIndex(uint index) {
    return v.aux+v.size.x*v.size.y*3+index*3;
}

vec3 pathSample(ivec2 p) {
    uint index=uint(p.y)*v.size.x+uint(p.x);
    uint state=index+uint(v.frame)*v.size.x*v.size.y;
    vec2 uv=(vec2(p)+randomPair(state)-.5*vec2(v.size))/float(v.size.y);
    vec3 d=normalize(vec3(uv.x+.098,.012-uv.y,1.07));
    vec3 c=pathRadiance(vec3(-.72,1.47,-5.75),d,state);
    if(v.op==9) {
        uint guide=guideIndex(index);
        float y=luminance(c);
        float y2=y*y;
        if(v.frame==0.) {
            Hit h=trace(vec3(-.72,1.47,-5.75),d);
            words[guide]=packSnorm4x8(vec4(h.n,0))|uint(h.id)<<24;
            words[guide+1]=floatBitsToUint(h.t);
        } else {
            y2=mix(uintBitsToFloat(words[guide+2]),y2,1./(v.frame+1.));
        }
        words[guide+2]=floatBitsToUint(y2);
    }
    uint base=v.aux+index*3;
    for(uint i=0;i<3;i++) {
        if(v.frame>0.) {
            float mean=uintBitsToFloat(words[base+i]);
            c[i]=mean+(c[i]-mean)/(v.frame+1.);
        }
        words[base+i]=floatBitsToUint(c[i]);
    }
    return c;
}

vec3 meanRadiance(uint index) {
    uint i=v.aux+index*3;
    return uintBitsToFloat(uvec3(words[i],words[i+1],words[i+2]));
}

vec3 filterPaths(ivec2 p) {
    uint index=uint(p.y)*v.size.x+uint(p.x);
    uint guide=guideIndex(index);
    uint material=words[guide]>>24;
    vec3 center=meanRadiance(index);
    if(material==0) return center;
    vec3 tone=display(v.exposure*center);
    float contrast=0.;
    for(int k=0;k<4;k++) {
        ivec2 offset=ivec2(k==0?1:k==1?-1:0,k==2?1:k==3?-1:0);
        ivec2 q=clamp(p+offset,ivec2(0),ivec2(v.size)-1);
        vec3 neighbor=meanRadiance(uint(q.y)*v.size.x+uint(q.x));
        vec3 delta=abs(tone-display(v.exposure*neighbor));
        contrast=max(contrast,max(delta.x,max(delta.y,delta.z)));
    }
    float strength=1.-smoothstep(.078,.158,contrast);
    if(strength==0.) return center;
    vec3 normal=unpackSnorm4x8(words[guide]).xyz;
    float depth=uintBitsToFloat(words[guide+1]);
    float y=luminance(center);
    float variance=max(0.,uintBitsToFloat(words[guide+2])-y*y);
    float sigma=.004+.045*y+1.9*sqrt(variance/v.frame);
    vec3 sum=vec3(0);
    float weight=0.;
    for(int j=-3;j<=3;j++) for(int i=-3;i<=3;i++) {
        ivec2 q=p+ivec2(i,j);
        if(any(lessThan(q,ivec2(0))) || any(greaterThanEqual(q,ivec2(v.size)))) continue;
        uint other=uint(q.y)*v.size.x+uint(q.x);
        uint k=guideIndex(other);
        if(words[k]>>24!=material) continue;
        vec3 n=unpackSnorm4x8(words[k]).xyz;
        if(dot(normal,n)<.97) continue;
        float z=uintBitsToFloat(words[k+1]);
        float dz=(z-depth)/(.006+.012*depth);
        vec3 c=meanRadiance(other);
        float dy=(luminance(c)-y)/sigma;
        float w=exp(-.5*(dy*dy+dz*dz)-.16*float(i*i+j*j));
        sum+=c*w;
        weight+=w;
    }
    return weight>0.?mix(center,sum/weight,strength):center;
}
