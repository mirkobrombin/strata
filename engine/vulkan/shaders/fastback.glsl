float blendShell(float a,float b,float radius) {
    float x=clamp(.5+.5*(b-a)/radius,0.,1.);
    return mix(b,a,x)-radius*x*(1.-x);
}

float vehicle(vec3 p) {
    float x=abs(p.x);
    vec3 q=vec3(x,p.y,p.z);
    float arch=length(vec2(p.y+.38,abs(p.z)-1.35));
    float waist=smoothstep(.22,1.56,abs(p.z));
    float taper=.18*x*x+.06*smoothstep(.68,.98,x);
    float tail=-p.z+taper*.49;
    vec3 shell=vec3(x,p.y+.065+.07*x*x,p.z+sign(p.z)*taper*.61);
    float chassis=box(shell,vec3(.69+.078*waist,.221,1.93))-.191;
    float shoulder=box(q-vec3(.732,.127,-1.27),vec3(.095,.037,.459))-.196;
    chassis=blendShell(chassis,shoulder,.14);
    float recess=box(vec3(p.x,p.y-.101,tail-2.147),vec3(.777,.048,.045))-.075;
    chassis=max(chassis,-recess);
    chassis=max(chassis,min(.423-arch,x-.677));
    float tire=max(abs(x-.846)-.101,arch-.334)-.036;
    float roof=.683-.212*pow(abs(p.z+.075),2.1)-.173*x*x;
    float side=x-.846+.475*max(.0,p.y-.29)+.056*p.z*p.z;
    float cabin=(length(max(vec2(p.y-roof,side)+.098,vec2(0)))-.098)*.77;
    cabin=max(cabin,.175-p.y);
    float body=blendShell(chassis,cabin,.08);
    float lip=box(vec3(x,p.y-.341-.026*x*x,tail-2.077),vec3(.844,.008,.072))-.021;
    float mirror=box(q-vec3(1.013,.337,.573),vec3(.083,.012,.05))-.053;
    float stem=box(q-vec3(.833,.343+.12*(x-.91),.573),vec3(.172,.017,.041))-.031;
    float sill=box(vec3(x,p.y+.421,tail-1.942),vec3(.805,.009,.155))-.034;
    return min(min(body,tire),min(min(mirror,stem),min(sill,lip)));
}

float glazing(vec3 p) {
    float x=abs(p.x);
    return max(max(max(.382-p.y,p.z+.49),-1.153-p.z+.16*x*x),x-.613+.09*abs(p.z)-.15*(.67-p.y));
}

float lineAt(float d,float width) {
    return 1.-smoothstep(width-.004,width+.004,abs(d));
}
