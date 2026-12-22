float blendShell(float a,float b,float radius) {
    float x=clamp(.5+.5*(b-a)/radius,0.,1.);
    return mix(b,a,x)-radius*x*(1.-x);
}

void part(inout vec2 hit,float d,float id) {
    if(d<hit.x) hit=vec2(d,id);
}

vec2 roller(float x,vec2 uv,float r) {
    float rubber=max(abs(x-.846)-.101,abs(r-.364)-.022)-.027;
    vec2 h=vec2(rubber,1);
    part(h,max(abs(x-.855)-.105,abs(r-.317)-.009)-.006,2.);
    part(h,length(vec2(x-.967,r-.317))-.009,3.);
    if(r>.344) return h;
    float a=atan(uv.y,uv.x);
    float sector=(fract(a*5./6.2831853+.5)-.5)*1.256637;
    float lateral=abs(sin(sector)*r)-.236*max(0.,r-.079);
    float front=.951-.042*smoothstep(.103,.227,r)+.049*smoothstep(.23,.323,r);
    float spoke=max(abs(x-front)-.016,abs(lateral)-.006-.012*(1.-smoothstep(.07,.24,r)))-.005;
    part(h,max(spoke,r-.315)*.75,3.);
    part(h,max(r-.076,abs(x-.928)-.042)-.008,2.);
    part(h,max(r-.04,abs(x-.979)-.004)-.003,3.);
    float bolt=length(vec2(r*cos(sector)-.061,r*sin(sector)));
    part(h,max(bolt-.008,abs(x-.978)-.008)-.002,4.);
    float rotor=max(r-.262,abs(x-.805)-.014);
    float hole=length(vec2(abs(r-.221)-.013,(fract((a+r*2.)*5.093)-.5)*.043))-.0046;
    part(h,max(rotor,-hole),5.);
    vec3 cal=vec3(x-.806,uv.y,uv.x+.181-.93*uv.y*uv.y);
    part(h,box(cal,vec3(.039,.099,.022))-.029,6.);
    part(h,box(cal-vec3(.066,0,0),vec3(.003,.051,.022))-.006,6.);
    part(h,max(length(vec2(abs(cal.y)-.084,cal.z))-.012,abs(cal.x-.064)-.008),4.);
    return h;
}

float noseDepth(float x,float y) {
    return 2.137-.306*x*x-.16*y;
}

float waistWidth(float z,float y) {
    float f=smoothstep(.31,1.29,abs(z))*(1.-smoothstep(1.47,2.38,abs(z)));
    float scallop=exp(-19.*(y+.244)*(y+.244));
    return .889+.13*f+.025*smoothstep(.67,1.32,-z)-.036*scallop*(1.-f)-.104*y*y;
}

vec2 coach(vec3 p) {
    float x=abs(p.x),y=p.y,z=p.z;
    vec3 q=vec3(x,y,z);
    float arch=length(vec2(y+.337,abs(z)-1.35));
    float tail=-z+.126*x*x;
    float nose=z-noseDepth(x,y);
    float side=x-waistWidth(z,y);
    float hood=.267-.047*z-.153*smoothstep(.69,2.29,z)-.068*x*x;
    float crest=.133*exp(-49.*(x-.767)*(x-.767))*
        (.84*smoothstep(.51,1.12,z)*(1.-smoothstep(1.34,2.,z))+.52*smoothstep(.42,1.32,-z));
    hood+=crest-.045*smoothstep(1.43,2.1,-z);
    float rearCut=smoothstep(1.54,2.13,-z)*smoothstep(.0,.48,-y);
    float wall=-blendShell(-side-.087*rearCut,-max(nose,tail-2.117+.081*rearCut),.092);
    float body=-blendShell(-wall,hood-y,.062+.068*(1.-smoothstep(1.33,1.94,z)));
    body=-blendShell(-body,y+.565,.091);
    float roof=.572-.206*pow(abs(z+.248),1.68)-.155*x*x;
    float pillar=x-.84+.62*max(0.,y-.187)+.102*(z+.14)*(z+.14);
    float cabin=max(-blendShell(roof-y,-pillar,.128),.076-y);
    body=blendShell(body,cabin,.091);
    float cutout=box(vec3(side,y-.104+.056*z,z+.481),vec3(.014,.007,.091))-.028;
    body=max(body,-cutout);
    float door=side+.055+.26*abs(y+.235);
    float scoop=box(vec3(door,y+.235,z+.84-.52*y),vec3(.065,.14,.118))-.034;
    body=max(body,-scoop);
    float lamp=y+.125-.159*x*x;
    float optic=box(vec3(nose,lamp,x-.639),vec3(.092,.034,.188))-.023;
    float grille=box(vec3(nose,y+.351,x+.47*(y+.35)),vec3(.099,.088,.352))-.032;
    float inlet=box(vec3(nose,y+.34,x-.635-.31*(y+.35)),vec3(.11,.097,.124))-.029;
    float rear=tail-2.117;
    float line=y-.142-.063*x*x;
    float channel=box(vec3(rear,line,x),vec3(.093,.029,.847))-.021;
    body=max(body,-min(min(optic,channel),min(grille,inlet)));
    float exhaust=length(vec2(x-.672,(y+.354)*1.28));
    body=max(body,-max(exhaust-.097,abs(rear)-.206));
    body=max(body,min(.442-arch,x-.674));
    vec2 h=vec2(body,0);
    if(arch<.62 && x>.52) {
        vec2 wheel=roller(x,vec2(z-sign(z)*1.35,y+.337),arch);
        part(h,wheel.x,wheel.y);
    }
    part(h,max(arch-.24,x-.679),7.);
    float handle=box(vec3(side-.012,y-.111+.056*z,z+.481),vec3(.007,.003,.085))-.011;
    float pivot=box(vec3(side+.018,y-.109+.056*z,abs(z+.481)-.086),vec3(.032,.004,.006))-.008;
    part(h,min(handle,pivot),8.);
    float lip=box(vec3(x,y-.294-.028*x*x,tail-2.065),vec3(.871,.007,.057))-.016;
    float mirror=box(q-vec3(1.013,.248+.11*(x-.91),.474-.19*x*x),vec3(.073,.008,.046))-.045;
    float stem=box(q-vec3(.831,.217+.25*(x-.865),.306),vec3(.157,.006,.02))-.024;
    part(h,min(lip,min(mirror,stem)),9.);
    float sill=box(q-vec3(.871,-.547,0),vec3(.046,.008,.862))-.018;
    float splitter=box(vec3(x,y+.537,nose+.091),vec3(.819,.007,.114))-.017;
    part(h,min(sill,splitter),9.);
    if(nose>-.185 && z>1.5) {
        part(h,box(vec3(nose+.064,lamp,x-.639),vec3(.008,.028,.18))-.016,10.);
        float lens=length(vec2(lamp+.008,abs(x-.625)-.076));
        part(h,max(lens-.029,abs(nose+.044)-.022),11.);
        part(h,length(vec2(lens-.027,nose+.022))-.004,3.);
        float blade=abs(lamp-.025+.043*smoothstep(.72,.812,x));
        part(h,max(max(blade-.004,abs(x-.637)-.176),abs(nose+.031)-.007)-.003,12.);
        part(h,max(max(abs(lamp+.033)-.002,abs(x-.622)-.132),abs(nose+.027)-.005)-.002,12.);
        if(min(grille,inlet)<.01) {
            part(h,nose+.084,13.);
            float fin=abs(y+.342-.048*round((y+.342)/.048));
            part(h,max(fin-.004,abs(nose+.059)-.023),14.);
        }
    }
    part(h,max(abs(exhaust-.081)-.006,abs(rear+.095)-.098)-.003,18.);
    if(rear>-.18) {
        part(h,box(vec3(rear+.061,line,x),vec3(.008,.028,.843))-.014,15.);
        part(h,max(abs(x)-.849,length(vec2(rear+.027,line-.017))-.009),16.);
        float rib=abs(x+line*.46-.032*round((x+line*.46)/.032));
        part(h,box(vec3(rear+.038,line+.014,rib),vec3(.015,.011,.006))-.002+max(0.,abs(x-.676)-.161),17.);
    }
    return h;
}

float vehicle(vec3 p) {
    return coach(p).x;
}

float glazing(vec3 p) {
    float x=abs(p.x);
    return max(max(.356-p.y,p.z+.59),x-.64+.09*abs(p.z));
}

float lineAt(float d,float width) {
    return 1.-smoothstep(width-.004,width+.004,abs(d));
}
