vec3 microNormal(vec3 n,vec3 eye,float alpha,vec2 xi) {
    vec3 x=normalize(cross(n,abs(n.y)>.9?vec3(1,0,0):vec3(0,1,0)));
    mat3 basis=mat3(x,cross(n,x),n);
    vec3 vLocal=transpose(basis)*eye;
    vec3 vh=normalize(vec3(vLocal.xy*alpha,max(.0001,vLocal.z)));
    vec3 t=vh.z>.999999?vec3(1,0,0):normalize(vec3(-vh.y,vh.x,0));
    vec2 disk=sqrt(xi.x)*vec2(cos(2.*pi*xi.y),sin(2.*pi*xi.y));
    disk.y=mix(sqrt(max(0.,1.-disk.x*disk.x)),disk.y,.5+.5*vh.z);
    vec3 h=t*disk.x+cross(vh,t)*disk.y+vh*sqrt(max(0.,1.-dot(disk,disk)));
    return basis*normalize(vec3(h.xy*alpha,max(.00001,h.z)));
}
vec3 weightGGX(vec3 f0,vec3 n,vec3 eye,vec3 l,vec3 h,float alpha) {
    float nv=max(.00001,dot(n,eye)),nl=max(0.,dot(n,l));
    float a2=alpha*alpha;
    float gv=nl*sqrt(nv*nv*(1.-a2)+a2);
    float gl=nv*sqrt(nl*nl*(1.-a2)+a2);
    return fresnel(f0,dot(eye,h))*(nl*nv+gv)/max(.000001,gl+gv);
}
