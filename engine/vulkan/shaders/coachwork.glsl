#include "fastback.glsl"

vec3 bodywork(vec3 p,vec3 n,vec3 ray,vec3 reflection) {
    float x=abs(p.x);
    vec3 paint=vec3(.46,.057,.018);
    vec3 black=vec3(.009,.012,.016);
    vec3 trim=vec3(.28,.295,.316);
    Material mat=Material(paint,.52,.21);
    int id=int(coach(p).y);
    float tail=-p.z+.126*x*x;
    float glass=glazing(p);
    bool tire=id>=1 && id<=7;
    bool lip=id==9;
    float ao=1.;
    vec3 lamp=vec3(0);
    if(tire) {
        float groove=lineAt(fract((x-.006)*24.)-.5,.094);
        mat=Material(black*(1.-.6*groove),.0,.62);
        ao=.43;
        if(id==3 || id==4 || id==5) mat=Material(trim,.82,.24);
        if(id==6) mat=Material(paint,.36,.33);
    } else if(glass<.024) {
        mat=Material(vec3(.006,.013,.017),.07,.116);
        if(glass>-.025) mat=Material(black,.18,.214);
    } else if(lip || x>.933 && p.y>.285) {
        mat=Material(black,.44,.22);
    } else if(p.y<-.331 || p.y<-.205 && x<.495+.55*abs(p.y)) {
        mat=Material(black,.21,.41);
        ao=.54+.25*smoothstep(-.4,-.23,p.y);
        if(x<.525 && p.y<-.284 && abs(fract(x*6.)-.5)<.065) mat=Material(trim*.35,.7,.38);
    }
    if(!tire && tail>1.83 && p.y<.303) {
        float led=p.y-.142-.063*x*x;
        if(id>=15) {
            mat=Material(vec3(.021,.005,.006),.44,.19);
            if(id==16) lamp=vec3(4.25,.017,.004);
            if(id==17) lamp=vec3(2.42,.011,.002);
        }
        float crease=abs(p.y+.017+.062*x*x);
        if(crease<.008 || abs(x-.629+.20*p.y)<.005 && p.y>-.11) ao=.29;
        if(p.y<-.092 && p.y>-.262 && x>.66 && x<.854) {
            mat=Material(black,.32,.5);
            ao=.2+.6*lineAt(fract(p.y*26.)-.5,.086);
            if(p.y>-.128) lamp=vec3(.49,.014,.004);
        }
        float exhaust=length(vec2(x-.672,(p.y+.354)*1.28));
        if(exhaust<.097) {
            mat=Material(trim,.81,.28);
            if(id!=18) { mat=Material(black,.02,.8); ao=.08; }
        }
        if(x<.271 && abs(p.y+.113)<.079) {
            mat=Material(black,.23,.49);
            if(x<.251 && abs(p.y+.113)<.059) {
                mat=Material(vec3(.57,.61,.66),.16,.33);
                if(x>.213) mat=Material(vec3(.02,.052,.19),.0,.6);
                vec2 plate=vec2((p.x+.18)/.06,(p.y+.113)/.067);
                if(plate.x>=0. && plate.x<6. && abs(plate.y)<.56) {
                    const int code[6]=int[](109,7,91,63,102,111);
                    int bits=code[int(plate.x)];
                    vec2 uv=vec2(fract(plate.x)-.5,plate.y);
                    int sideBit=uv.x>0. ? (uv.y>0.?2:4) : (uv.y>0.?32:16);
                    int barBit=abs(uv.y)<.22 ? 64 : (uv.y>0.?1:8);
                    float v=abs(abs(uv.x)-.238);
                    float h=abs(uv.y-.44*round(uv.y/.44));
                    if((bits&sideBit)!=0 && v<.065 && abs(uv.y)<.45 ||
                       (bits&barBit)!=0 && h<.065 && abs(uv.x)<.255) mat.base=black;
                }
            }
        }
        ao*=.52+.48*smoothstep(.18,.28,p.y);
        lamp+=vec3(.36,.005,.001)*exp(-25.*abs(led))*smoothstep(.11,.7,x);
    }
    if(!lip && p.y>.285 && p.z<-.65) {
        float seam=abs(x-.64+.022*p.z);
        ao*=.39+.61*smoothstep(.001,.009,seam);
    }
    float nv=clamp(dot(n,-ray),0.,1.);
    vec3 f0=mix(vec3(.04),mat.base,mat.metal);
    vec3 reflected=reflect(ray,n);
    vec3 env=mix(vec3(.041,.045,.04)*(.09+.91*daylight),atmosphere(reflected),smoothstep(-.05,.29,reflected.y));
    float coat=1.-smoothstep(.27,.64,mat.rough);
    vec3 diffuse=mat.base*(.018+daylight*(.225+.21*n.y));
    vec3 directLight=microfacet(mat,n,-ray,light,f0,direct*2.35);
    vec3 spec=env*fresnel(f0,nv)*(.20+.49*coat);
    if(glass<-.025) {
        float heater=lineAt(fract(p.z*18.)-.5,.034);
        float seat=1.-smoothstep(.062,.117,length(vec2(x-.318,(p.z+1.03)*.74)));
        diffuse=vec3(.012,.026,.034)*(.18+.82*daylight)*(1.-.72*seat);
        spec=mix(reflection,env,.12)*(.095+.86*pow(1.-nv,3.))*(1.-.26*heater);
    } else if(!tire) {
        vec3 clear=microfacet(Material(vec3(0),0.,.135),n,-ray,light,vec3(.042),direct);
        directLight+=coat*clear;
    }
    return ao*(diffuse+spec+directLight)+lamp;
}
