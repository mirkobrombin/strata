const float pi=3.14159265;
const vec3 sun=normalize(vec3(.414,.196,1.));
const vec3 power=vec3(8.9,5.35,2.85);
const vec3 bronze=vec3(.69,.31,.095);
const vec3 sky=vec3(.26,.39,.62);

float hash(vec2 p) {
    vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float noise(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float fbm(vec2 p) {
    float a=0.;
    float w=.52;
    for(int i=0;i<5;i++) {
        a+=noise(p)*w;
        p=mat2(1.71,1.1,-1.1,1.71)*p+4.57;
        w*=.5;
    }
    return a;
}
vec3 environment(vec3 d,bool disc) {
    float h=max(d.y,0.);
    float a=atan(d.x,d.z);
    float mu=length(d-sun);
    vec3 haze=vec3(1.06,.73,.49);
    vec3 c=mix(haze,sky,1.-exp(-h*4.8));
    if(h>.005) {
        float cloud=fbm(d.xz/(h+.12)*vec2(1.6,4.6));
        c=mix(c,vec3(1.85,1.18,.75),smoothstep(.48,.81,cloud)*.48);
    }
    c+=power*(.003/(mu*mu+.013)+(disc?2.4:0.)*(1.-smoothstep(.012,.015,mu)));
    for(int j=0;j<4;j++) {
        float k=float(j);
        float ridge=.028+.195*fbm(vec2(a*(4.+k*1.6),k*8.3+2.7))-.036*k;
        ridge+=.018*fbm(vec2(a*48.,k*2.7))+.002*noise(vec2(a*810.,k));
        float drop=ridge-d.y;
        if(drop>0.) {
            vec2 slope=vec2(a*16.+d.y*9.,d.y*19.+k*13.);
            float strata=fbm(slope+vec2(fbm(slope*.5)*2.,.0));
            float rock=fbm(slope*vec2(4.,1.5));
            vec3 base=mix(vec3(.48,.344,.284),vec3(.029,.059,.095),k*.32);
            float valley=smoothstep(.0,.225,drop+.028*(rock-.5));
            vec3 mist=vec3(.45,.378,.327)*valley*.51;
            mist+=vec3(.14,.125,.11)*fbm(slope*vec2(.55,3.8))*valley;
            float relief=.55+.94*strata+.33*(rock-.5)+.07*noise(slope*52.);
            c=base*relief+mist+vec3(.55,.28,.085)*exp(-mu*3.1);
        }
    }
    return c;
}

struct Material {vec3 base;float metal;float rough;};
vec3 fresnel(vec3 f0,float cosTheta) {
    return f0+(1.-f0)*pow(clamp(1.-cosTheta,0.,1.),5.);
}
vec3 transmission(vec3 f0,float nv,float nl) {
    return (1.-fresnel(f0,nv))*(1.-fresnel(f0,nl));
}
vec3 microfacet(Material m,vec3 n,vec3 eye,vec3 l,vec3 f0,vec3 sourcePower) {
    vec3 h=normalize(eye+l);
    float nv=max(.0001,dot(n,eye)),nl=max(0.,dot(n,l)),nh=max(0.,dot(n,h));
    float a=m.rough*m.rough, a2=a*a;
    float den=nh*nh*(a2-1.)+1.;
    float D=a2/(pi*den*den);
    float V=.5/max(.00001,nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2));
    vec3 F=fresnel(f0,dot(eye,h));
    return nl*sourcePower*(transmission(f0,nv,nl)*(1.-m.metal)*m.base/pi+D*V*F);
}
vec3 display(vec3 x) {
    x=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);
    return mix(x*12.92,1.055*pow(x,vec3(1./2.4))-.055,greaterThan(x,vec3(.0031308)));
}
