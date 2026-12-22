void lensRay(vec3 center,vec3 forward,vec2 sensor,float focal,float focus,float radius,vec2 disk,
             out vec3 origin,out vec3 direction) {
    vec3 right=normalize(cross(vec3(0,1,0),forward));
    vec3 up=cross(forward,right);
    vec3 target=forward*focus+(right*sensor.x+up*sensor.y)*(focus/focal);
    float angle=disk.y*(2.*pi);
    vec3 offset=radius*sqrt(disk.x)*(right*cos(angle)+up*sin(angle));
    origin=center+offset;
    direction=normalize(target-offset);
}

void portrait(vec2 uv,vec2 pixel,out vec3 origin,out vec3 direction) {
    vec3 forward=normalize(vec3(.48,.146,1.));
    vec2 sensor=vec2(uv.x,-uv.y)*.02025;
    vec2 disk=fract(vec2(hash(pixel+11.7),hash(pixel.yx-2.6))+v.frame*vec2(.41421356,.73205081));
    lensRay(vec3(-2.11,1.5,-3.3),forward,sensor,.085,v.focus,v.aperture,disk,origin,direction);
}
