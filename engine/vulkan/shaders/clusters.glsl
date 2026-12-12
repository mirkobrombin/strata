const uint directory=1920u*1080u;
void selectCluster(uint id) {
    if(id>=words[directory]) return;
    uint node=root+words[directory+1+id];
    vec3 lo=corner(root),hi=corner(root+1);
    float scale=max(length(hi-lo),.001);
    vec3 forward=normalize(vec3(-.62,-.42,1));
    vec3 right=normalize(cross(vec3(0,1,0),forward));
    vec3 up=cross(forward,right);
    vec3 eye=.5*(lo+hi)-forward*scale*1.52;
    vec3 a=corner(node),b=corner(node+1);
    vec3 delta=.5*(a+b)-eye;
    float radius=.5*length(b-a);
    float depth=dot(forward,delta);
    vec2 spread=abs(vec2(dot(right,delta),dot(up,delta)));
    vec2 slope=vec2(1920.,1080.)/(2.*1080.*1.88*view.second);
    bool outside=depth+radius<=0. || any(greaterThan(spread,depth*slope+radius*sqrt(1.+slope*slope)));
    float displacement=float(words[node+8])/4096.;
    float z=max(.00001,depth-radius-displacement);
    float error=displacement*(1080.*1.88*view.second)/z*sqrt(1.+pow((length(spread)+radius)/z,2.));
    uint offset=words[node+9];
    bool request=offset==0u && error>view.first;
    uint flags=offset==0u || (error<=view.first && offset>12u) ? 2u : 1u;
    uint rank=outside || error<=view.first || offset==12u ? 0u : (uint(min(4095.,error*32.))<<15)|(32767u-id);
    words[node+7]=(rank<<4)|flags|(outside?4u:0u)|(request?8u:0u);
}

void clusterStats() {
    uint count=words[directory];
    uint misses=0,resident=0;
    uint total=0,activeTriangles=0,fine=0,coarse=0,culled=0;
    for(uint j=0;j<count;j++) {
        uint node=root+words[directory+1+j];
        uint flags=words[node+7];
        total+=words[node+10];
        if(words[node+9]>12u) resident++;
        if((flags&4u)!=0u) { culled++; continue; }
        if((flags&8u)!=0u) misses++;
        if((flags&2u)!=0u) {
            coarse++;
            activeTriangles+=words[node+11];
        } else {
            fine++;
            activeTriangles+=words[node+10];
        }
    }
    words[0]=count;
    words[1]=total;
    words[2]=activeTriangles;
    words[3]=fine;
    words[4]=coarse;
    words[5]=culled;
    words[6]=misses;
    words[7]=resident;
    words[8]=uint(view.z);
    words[9]=uint(view.yaw);
}

float traceClusters(vec3 origin,vec3 ray,float nearest,out SurfaceHit hit,bool shadow,bool primary) {
    vec3 inv=1./mix(ray,vec3(1e-12),lessThan(abs(ray),vec3(1e-12)));
    uint end=root+words[root+6];
    uint i=root;
    hit=SurfaceHit(vec3(0),vec3(0),vec2(0),0u,0u,vec2(0),0u);
    while(i<end) {
        vec3 a=(corner(i)-origin)*inv,b=(corner(i+1)-origin)*inv;
        vec3 lo=min(a,b),hi=max(a,b);
        float enter=max(max(lo.x,lo.y),max(lo.z,0.));
        float leave=min(min(hi.x,hi.y),min(hi.z,nearest));
        uint flags=words[i+7],next=i+words[i+6];
        if(enter>leave || (primary && (flags&4u)!=0u)) { i=next; continue; }
        if(flags==0u) { i+=8; continue; }
        uint offset=(flags&2u)!=0u?12u:words[i+9];
        SurfaceHit candidate;
        float t=traceMesh(i+offset,view.pitch>=1.,mat3(1),origin,ray,nearest,candidate,shadow);
        if(t<nearest) {
            if(shadow) return t;
            nearest=t;
            hit=candidate;
        }
        i=next;
    }
    return nearest;
}
