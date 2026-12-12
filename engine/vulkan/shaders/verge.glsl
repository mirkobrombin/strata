float laneDistance(vec2 point) {
    float row=clamp(gridZ(point.y),0.,1023.999);
    return abs(point.x-mix(roadCenter(int(row)),roadCenter(int(row)+1),fract(row)));
}

float meadow(vec2 xz) {
    return smoothstep(.34,.79,.64*noise(xz*.24)+.36*noise(xz*.87));
}

float vergeHeight(vec2 p,float clump) {
    vec2 drift=.17*vec2(sin(p.y*1.14+view.time*1.9),sin(p.x+view.time*1.4));
    float leaf=noise(p*vec2(12.,8.)+drift);
    float scrub=noise(p*4.7);
    return .026+.18*leaf+clump*(.23*scrub+.2*leaf);
}

vec3 verge(vec3 p,float lane,float grain,inout vec3 normal) {
    float depth=length(p.xz-vec2(view.x,view.z));
    float crisp=1.-smoothstep(17.,62.,depth);
    float clump=meadow(p.xz);
    float grass=smoothstep(.525,.86,normal.y+clump*.19+grain*.16-.198);
    vec3 color=vec3(0);
    if(grass<1.) {
        vec2 st=vec2(dot(p.xz,vec2(.55,.74)),p.y+.164*p.x-.096*p.z);
        vec2 warp=st+vec2(noise(st*.31),noise(st*.73))*.53;
        float strata=fbm(warp*vec2(.42,1.39));
        float rift=abs(fract(warp.y*.72+.34*strata+noise(st*.43))-.5);
        float fissure=abs(noise(warp*vec2(.91,.42))-.47);
        float crack=mix(.69,1.,smoothstep(.0,.045,min(rift,fissure)));
        float shelf=smoothstep(.32,.68,strata);
        color=mix(vec3(.069,.063,.059),vec3(.314,.258,.202),shelf)*crack;
        color*=.67+noise(st*8.)*.61+crisp*.34*(noise(st*21.)-.5);
        normal=normalize(normal+vec3(.27*(shelf-.5),.44*(strata-.51),.21*(crack-.67))*(1.-grass));
    }
    if(grass>0.) {
        float dry=smoothstep(.31,.77,noise(p.xz*.074)+.23*(grain-.5));
        vec3 moss=mix(vec3(.058,.096,.025),vec3(.297,.215,.072),dry);
        moss=mix(moss,vec3(.023,.055,.018),clump*.83);
        float leaves=vergeHeight(p.xz,clump);
        float tips=smoothstep(.065,.24,p.y-ground(p.xz)+.28*leaves);
        moss*=.65+grain*.54+crisp*.79*(tips-.36);
        float flowers=smoothstep(.76,.87,noise(p.xz*4.7))*smoothstep(.59,.82,noise(p.xz*21.));
        moss=mix(moss,vec3(.89,.59,.133),flowers*crisp*.48);
        color=mix(color,moss,grass);
    }
    float scree=1.-smoothstep(4.16,4.87+.34*grain,lane);
    vec3 gravel=vec3(.19,.146,.095)*(.36+.92*noise(p.xz*11.)+.51*noise(p.xz*31.));
    return mix(color,gravel,scree);
}

float traceGrass(vec3 eye,vec3 ray,float distanceToSoil) {
    if(distanceToSoil<=0. || distanceToSoil>47. || ray.y>-.025) return distanceToSoil;
    vec3 base=eye+distanceToSoil*ray;
    if(base.y<water+.16 || laneDistance(base.xz)<4.03) return distanceToSoil;
    vec2 d=vec2(.45,0);
    vec2 slope=vec2(ground(base.xz+d)-ground(base.xz-d),ground(base.xz+d.yx)-ground(base.xz-d.yx))/.9;
    float cover=(1.-smoothstep(.21,.89,dot(slope,slope)))*(1.-smoothstep(24.,47.,distanceToSoil));
    if(cover<.015) return distanceToSoil;
    float clump=meadow(base.xz);
    float span=min(2.6,cover*(.22+.43*clump)/max(.09,-ray.y+dot(ray.xz,slope)));
    float stepSize=span/14.;
    for(int j=14;j>=1;j--) {
        float t=distanceToSoil-float(j)*stepSize;
        vec3 samplePoint=eye+t*ray;
        float elevation=samplePoint.y-ground(samplePoint.xz);
        float grass=vergeHeight(samplePoint.xz,clump)*cover;
        if(elevation>0. && elevation<grass) {
            float lane=laneDistance(samplePoint.xz);
            if(elevation<grass*smoothstep(4.44,4.93,lane)) return t;
        }
    }
    return distanceToSoil;
}
