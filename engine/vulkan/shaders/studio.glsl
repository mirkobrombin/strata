Material decodeMaterial(uint code) {
    if((code&0x80000000u)==0u) return Material(vec3(.77,.43,.21),0.,.45);
    vec3 base=vec3(uvec3(code,code>>7,code>>14)&127u)/127.;
    return Material(base,float((code>>21)&31u)/31.,max(.055,float((code>>26)&31u)/31.));
}

Material surfaceMaterial(SurfaceHit hit) {
    Material m=decodeMaterial(hit.material);
    if(hit.image!=0u) m.base*=sampleBase(hit.image,hit.uv,hit.footprint);
    return m;
}

vec3 stripLight(vec3 d,float rough) {
    vec3 env=mix(vec3(.08,.064,.057),vec3(.39,.48,.64),smoothstep(-.4,.75,d.y));
    vec3 strip=abs(d-vec3(.15,.55,0));
    float blur=.04+.45*rough*rough;
    env+=vec3(7.,4.7,2.4)*(1.-smoothstep(.085,.085+blur,strip.x))*smoothstep(-.2,.35,d.y);
    env+=vec3(5.,6.4,8.)*(1.-smoothstep(.14,.14+blur,strip.z))*smoothstep(.18,.75,d.y);
    return env;
}

float secondary(vec3 origin,vec3 ray,float limit,out SurfaceHit hit,bool shadow) {
    if(view.mode==7) return trace(origin,ray,limit,hit,shadow);
    return traceClusters(origin,ray,limit,hit,shadow,false);
}

vec3 studioBounce(vec3 origin,vec3 n,vec3 face,vec3 eye,vec3 f0,float rough,float scale,float angle) {
    vec3 sum=vec3(0);
    float alpha=rough*rough;
    int stride=preview()?4:1;
    for(int i=preview()?sampleIndex:0;i<8;i+=stride) {
        vec2 xi=vec2((float(i)+.5)/8.,fract(float(i)*.618034+angle/(2.*pi)));
        vec3 h=microNormal(n,eye,alpha,xi);
        vec3 d=reflect(-eye,h);
        if(dot(n,d)<=0. || dot(face,d)<=0.) continue;
        vec3 light=stripLight(d,0.);
        if(view.op!=5u) {
            SurfaceHit hit;
            float limit=2.*scale;
            float t=secondary(origin,d,limit,hit,false);
            if(t<limit) {
                if(view.op==6u) { sum+=vec3(1); continue; }
                Material m=surfaceMaterial(hit);
                vec3 normal=hit.normal;
                vec3 F=mix(vec3(.04),m.base,m.metal);
                light=m.base*(1.-m.metal)*mix(vec3(.14,.095,.07),vec3(.25,.35,.46),normal.y*.5+.5);
                light+=stripLight(reflect(d,normal),m.rough)*fresnel(F,dot(normal,-d))*(1.-.84*m.rough);
                if(dot(normal,keyLight)>0.) {
                    vec3 p=origin+t*d+hit.face*scale*.00005;
                    SurfaceHit blocker;
                    if(secondary(p,keyLight,limit,blocker,true)>=limit)
                        light+=microfacet(m,normal,-d,keyLight,F,vec3(4.2,3.8,3.4));
                }
            }
        }
        if(view.op!=6u) sum+=light*weightGGX(f0,n,eye,d,h,alpha);
    }
    return sum*(float(stride)/8.);
}
