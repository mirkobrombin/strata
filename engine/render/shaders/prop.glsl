struct Prop { vec4 place, size, color, finish; };
layout(set = 0, binding = 2) readonly buffer Props { Prop v[]; } props[];
#define PROPS frame.maps[7][0]
