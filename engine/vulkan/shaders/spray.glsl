vec3 spray(vec3 color,vec3 origin,vec3 ray,float limit) {
    int wheels=(view.gates>>4)&3;
    float speed=float(view.gates>>6)/64.;
    float flow=view.wet*smoothstep(2.,15.,speed);
    if(wheels==0 || flow<=0. || ray.z<=.01) return color;
    float first=max(0.,(-5.4-origin.z)/ray.z);
    float last=min(limit,(-1.54-origin.z)/ray.z);
    if(last<=first) return color;
    float stepSize=(last-first)/12.;
    float optical=0.,red=0.;
    for(int i=0;i<12;i++) {
        vec3 p=origin+ray*(first+(float(i)+.5)*stepSize);
        if((wheels&(p.x<0.?1:2))==0 || p.y<-.78) continue;
        float z=-p.z-1.54;
        float age=z/max(1.,speed*.82);
        float lift=age*(min(4.4,.285*speed)-4.905*age);
        vec2 delta=vec2(abs(p.x)-.875-.13*z,p.y+.68-lift);
        vec2 q=delta/(vec2(.165,.157)+vec2(.194,.257)*z);
        float r=dot(q,q);
        if(r>5.) continue;
        vec2 field=vec2(p.x*3.+p.y*1.6,(z-view.time*speed*.82)*1.8);
        float turbulence=.27+.95*smoothNoise(field)+.46*smoothNoise(field*3.1);
        float density=exp(-r-3.1*age)*turbulence;
        optical+=density;
        red+=density*exp(-abs(z-.52)*2.8);
    }
    vec3 fog=vec3(.39,.46,.53)*(.43+.82*daylight);
    fog+=vec3(.43,.012,.004)*red/max(.001,optical);
    return mix(color,fog,1.-exp(-optical*stepSize*flow*1.24));
}
