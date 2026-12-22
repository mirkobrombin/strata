#extension GL_EXT_nonuniform_qualifier : require

struct Shape { vec4 area, color, edge, extra, clip, more; };

layout(set = 0, binding = 0) uniform texture2D images[];
layout(set = 0, binding = 2) readonly buffer Shapes { Shape shapes[]; } lists[];
layout(set = 0, binding = 3) uniform sampler samplers[4];
layout(push_constant) uniform Push { uint list, first, atlas, spare; vec2 size; } push;
