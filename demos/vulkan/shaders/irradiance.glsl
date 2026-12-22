uint probeAddress(ivec2 cell) {
    uvec2 slot=uvec2(cell)&63u;
    return standIndex(firstStand(),0)-20480u+5u*(slot.y*64u+slot.x);
}

vec4 probeSample(uint index) {
    return vec4(unpackHalf2x16(words[index+3]),unpackHalf2x16(words[index+4]));
}

vec3 bounceNormal(vec2 point) {
    vec2 d=vec2(1.,0.);
    return normalize(vec3(ground(point-d)-ground(point+d),2.,ground(point-d.yx)-ground(point+d.yx)));
}

float horizonHit(vec3 origin,vec3 ray,float limit) {
    float t=.31;
    for(int i=0;i<24 && t<limit;i++) {
        vec3 p=origin+ray*t;
        float gap=p.y-ground(p.xz);
        if(gap<=0.) return t;
        t+=clamp(.65*gap,.34,4.);
    }
    return limit;
}

float foliageVisibility(vec3 o,vec3 ray) {
    int first=int(floor((o.z-12.)/16.));
    float visibility=1.;
    for(int cell=first;cell<=first+1;cell++) {
        for(int side=0;side<8;side++) {
            vec3 delta=stand(cell,side)-o;
            if(dot(delta.xz,delta.xz)>144.) continue;
            vec2 shape=species(cell,side);
            delta.y+=shape.x*.46;
            float radius=shape.x*shape.y*.71;
            vec3 scale=vec3(1./radius,2.7/shape.x,1./radius);
            vec3 d=ray*scale;
            vec3 q=delta*scale;
            float t=clamp(dot(q,d)/dot(d,d),0.,12.);
            vec3 miss=q-d*t;
            visibility*=mix(.24,1.,smoothstep(.42,1.3,dot(miss,miss)));
        }
    }
    return visibility;
}

void updateProbe(ivec2 id) {
    ivec2 cell=ivec2(floor(vec2(view.x,view.z)*.5))+id-32;
    uint index=probeAddress(cell);
    vec2 point=vec2(cell)*2.;
    float y=ground(point);
    vec3 n=bounceNormal(point);
    vec3 o=vec3(point.x,y,point.y)+.41*n;
    vec3 x=normalize(cross(n,vec3(0,0,1)));
    vec3 z=cross(n,x);
    uint frame=view.sequence&65535u;
    bool warm=frame!=0u && words[index]==uint(cell.x) && words[index+1]==uint(cell.y);
    int count=(view.sequence>>16)==1u && warm ? 4 : 16;
    float phase=fract(detail(vec2(cell))+.754877666*float(frame%256u));
    vec4 result=vec4(0);
    for(int i=0;i<count;i++) {
        float a=(float(i)*.618034+phase)*2.*pi;
        float r=(float(i)+.5)/float(count);
        vec3 ray=n*sqrt(1.-r)+(x*cos(a)+z*sin(a))*sqrt(r);
        float distanceToHit=horizonHit(o,ray,36.);
        float openSky=foliageVisibility(o,ray);
        if(distanceToHit>=36.) {
            result.a+=openSky;
        } else {
            vec3 hitPoint=o+ray*distanceToHit;
            vec3 normal=bounceNormal(hitPoint.xz);
            float nl=max(0.,dot(normal,light));
            if(nl>0. && horizonHit(hitPoint+.24*normal,light,48.)>=48.) {
                vec3 albedo=mix(vec3(.21,.166,.134),vec3(.118,.133,.042),smoothstep(.51,.89,normal.y));
                if(laneDistance(hitPoint.xz)<4.2) albedo=vec3(.07);
                result.rgb+=albedo*direct*nl*openSky;
            }
        }
        result.rgb+=vec3(.027,.054,.018)*(1.-openSky)*direct;
    }
    result/=float(count);
    if(warm) {
        vec4 old=probeSample(index);
        float weight=clamp(.87-3.*length(old.rgb-result.rgb),.14,.87);
        result=mix(result,old,vec4(vec3(weight),.87));
    }
    words[index]=uint(cell.x);
    words[index+1]=uint(cell.y);
    words[index+2]=floatBitsToUint(y);
    words[index+3]=packHalf2x16(result.rg);
    words[index+4]=packHalf2x16(result.ba);
}

vec4 indirectLight(vec3 p) {
    vec2 pos=.5*p.xz;
    float range=max(abs(p.x-view.x),abs(p.z-view.z));
    if(range>=60.) return vec4(0,0,0,1);
    ivec2 cell=ivec2(floor(pos));
    vec2 f=fract(pos);
    vec4 sum=vec4(0);
    float weights=0.;
    for(int i=0;i<4;i++) {
        ivec2 offset=ivec2(i%2,i/2);
        uint index=probeAddress(cell+offset);
        vec2 w=mix(1.-f,f,vec2(offset));
        float delta=p.y-uintBitsToFloat(words[index+2]);
        float weight=w.x*w.y/(1.+.55*delta*delta);
        weights+=weight;
        sum+=probeSample(index)*weight;
    }
    return mix(sum/max(.00001,weights),vec4(0,0,0,1),smoothstep(42.,60.,range));
}
