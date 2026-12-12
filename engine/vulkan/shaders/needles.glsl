float crownDistance(vec3 q,float h,float radius,float seed,out float density) {
    float v=q.y/h;
    vec2 lean=vec2(.082,-.064)*(seed-.5)*q.y;
    q.xz-=lean*v;
    float angle=atan(q.x,q.z);
    float r=length(q.xz);
    float u=clamp(1.03-v,0.,1.);
    float shape=mix(u,sqrt(u),seed*.71)*smoothstep(.069,.27,v);
    float envelope=radius*(.07+.93*shape);
    if(r>envelope*1.22 || v<.062 || v>1.) return max(.06,r-envelope*1.18);
    float turn=angle+v*1.36+6.28*seed;
    float whorl=(q.y+r*(.29-.28*v+.22*cos(turn*4.)))/h*(16.+7.*seed);
    whorl+=.21*sin(turn*3.)+.171*sin(turn*7.+seed*4.);
    float index=floor(whorl);
    float phase=detail(vec2(index,seed));
    float spoke=cos(angle*(6.+floor(phase*6.))+phase*41.);
    float tuft=noise(vec2(7.*r+q.y*2.,turn*4.+index));
    float fray=detail(floor(q.xz*32.+q.y*vec2(13.,29.)));
    float cover=.24+.39*tuft+.25*spoke+.29*phase+.20*fray;
    float reach=envelope*cover*(1.-smoothstep(.93,1.,v));
    float gap=abs(fract(whorl)-.5)-(.08+.17*tuft+.144*fray-.05*r);
    density=.19+.42*tuft+.2*spoke+.22*fray+.18*phase;
    return max(r-reach,gap*.6);
}
