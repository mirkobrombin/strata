vec4 body(int i) {
    uint a=v.aux+4*uint(i);
    return uintBitsToFloat(uvec4(words[a],words[a+1],words[a+2],words[a+3]));
}

vec3 stripLight(vec3 d) {
    vec3 c=mix(vec3(.009,.014,.026),vec3(.16,.23,.33),smoothstep(-.35,.9,d.y));
    vec3 q=abs(d);
    float s=smoothstep(.93,.98,max(q.z,q.x));
    c+=vec3(.14,.28,.44)*s;
    vec2 uv=d.xy/max(q.z,.01);
    float left=abs(uv.x+.86);
    float right=abs(uv.x-1.6);
    c+=vec3(3.2,5.1,7.9)*(1.-smoothstep(.09,.15,left))*smoothstep(-.45,.04,uv.y);
    c+=vec3(9.,6.1,3.8)*(1.-smoothstep(.14,.19,right))*smoothstep(-.5,.4,uv.y);
    c+=vec3(5.2,4.1,3.1)*smoothstep(.965,.985,d.y);
    return c;
}

vec3 towerRay(vec3 o,vec3 d) {
    vec3 result=vec3(0),weight=vec3(1);
    vec3 key=normalize(vec3(-.84,1.,-.38));
    vec3 rim=normalize(vec3(.54,.42,1.));
    for(int bounce=0;bounce<3;bounce++) {
        float t=1e5;
        int id=-1;
        vec4 b=vec4(0);
        for(int i=0;i<12;i++) {
            vec4 r=body(i);
            vec3 q=o-r.xyz;
            float a=dot(q,d);
            vec3 perp=q-d*a;
            float disc=r.w*r.w-dot(perp,perp);
            if(disc<=0.) continue;
            float hit=-a-sqrt(disc);
            if(hit>.0003 && hit<t) { t=hit; id=i; b=r; }
        }
        if(id<0) {
            vec3 c=stripLight(d);
            if(bounce==0) c=mix(vec3(.13,.21,.29),vec3(.006,.011,.021),smoothstep(-.22,.19,d.y));
            result+=weight*c;
            break;
        }
        vec3 p=o+t*d;
        vec3 n=normalize(p-b.xyz);
        float shadow=1.,ao=1.;
        for(int i=1;i<12;i++) {
            if(i==id) continue;
            vec4 r=body(i);
            vec3 delta=r.xyz-p;
            float a=dot(delta,key);
            float dist=length(delta);
            float occ=max(0.,dot(n,delta)/dist)*r.w*r.w/(dist*dist);
            ao*=1.-min(.95,occ);
            if(a>0.) {
                float blur=.008+.14*a;
                shadow=min(shadow,smoothstep(-blur,blur,length(delta-key*a)-r.w));
            }
        }
        Material m=Material(vec3(.015,.205,.208),.32,.19);
        if(id%3==1) m=Material(vec3(.93,.52,.163),.94,.26);
        if(id%3==0) m=Material(vec3(.65,.61,.53),.08,.24);
        if(id==0) {
            vec2 uv=p.xz*vec2(.7,1.6);
            float veining=fbm(uv+.57*noise(uv*.38));
            float vein=1.-smoothstep(.004,.036,abs(veining-.62));
            m=Material(vec3(.04,.053,.069)*(.48+veining+.15*noise(uv*16.))+vec3(.021)*vein,.06,.36);
        }
        vec3 f0=mix(vec3(.04),m.base,m.metal);
        vec3 c=m.base*(1.-m.metal)*vec3(.22,.31,.44)*(.75+.25*n.y)*ao;
        if(dot(n,key)>0.) c+=microfacet(m,n,-d,key,f0,vec3(5.6,4.9,4.08))*shadow;
        if(dot(n,rim)>0.) c+=microfacet(m,n,-d,rim,f0,vec3(3.8,2.1,1.16))*ao;
        result+=weight*c;
        weight*=fresnel(f0,dot(n,-d))*(1.-m.rough*.76)*ao;
        if(max(weight.r,max(weight.g,weight.b))<.012) break;
        o=p+.001*n;
        d=reflect(d,n);
    }
    return result;
}

vec3 towerSample(vec2 px) {
    float fall=smoothstep(1.48,3.8,v.frame);
    float angle=.48-.15*v.frame;
    float track=-3.6*max(0.,v.frame-2.55);
    vec3 o=vec3(track+sin(angle)*16.,7.4-fall*3.,-cos(angle)*16.);
    vec3 look=normalize(vec3(track,5.35-4.45*fall,0)-o);
    vec3 side=normalize(cross(vec3(0,1,0),look));
    vec3 up=cross(look,side);
    vec2 uv=(px-.5*vec2(v.size))/float(v.size.y);
    return towerRay(o,normalize(look*(1.22+.25*fall)+uv.x*side-uv.y*up));
}
