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

vec3 pathSample(ivec2 p) {
    uint index=uint(p.y)*v.size.x+uint(p.x);
    uint state=index+uint(v.frame)*v.size.x*v.size.y;
    vec2 uv=(vec2(p)+randomPair(state)-.5*vec2(v.size))/float(v.size.y);
    vec3 d=normalize(vec3(uv.x+.098,.012-uv.y,1.07));
    vec3 c=pathRadiance(vec3(-.72,1.47,-5.75),d,state);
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
