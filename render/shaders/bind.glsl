#extension GL_EXT_nonuniform_qualifier : require
#extension GL_EXT_samplerless_texture_functions : require
#extension GL_EXT_shader_image_load_formatted : enable

struct Frame {
    mat4 clip, previous, inverse;
    mat4 shadows[4];
    vec4 splits;
    vec4 eye;
    vec4 before;
    vec4 sun;
    vec4 size;
    vec4 target;
    vec4 jitter;
    vec4 weather;
    uvec4 maps[28]; /* pads one slot to the 256 words the renderer writes */
};

layout(set = 0, binding = 0) uniform texture2D images[];
layout(set = 0, binding = 0) uniform texture2DArray arrays[];
layout(set = 0, binding = 0) uniform textureCube cubes[];
layout(set = 0, binding = 1) uniform writeonly image2D stores[];
layout(set = 0, binding = 2) readonly buffer Frames { Frame frames[]; } frameBuffers[];
layout(set = 0, binding = 2) readonly buffer Reals { vec4 v[]; } reals[];
layout(set = 0, binding = 3) uniform sampler samplers[4];
layout(push_constant) uniform Push { uint slot, a, b, c, d, e, f, g; vec4 p, q; } push;

#define frame frameBuffers[0].frames[push.slot]
#define HEIGHTS frame.maps[0][0]
/* Heights of a game's own ground, or zero for the valley, and the level of the water */
#define RELIEF frame.maps[0][1]
#define WATER uintBitsToFloat(frame.maps[8][0])
#define WOODS uintBitsToFloat(frame.maps[8][1])
#define DEPTH frame.maps[1][0]
#define ALBEDO frame.maps[1][1]
#define NORMAL frame.maps[1][2]
#define SURFACE frame.maps[1][3]
#define VELOCITY frame.maps[2][0]
#define SHADOWS frame.maps[2][1]
#define SKY frame.maps[2][2]
#define TRANSMIT frame.maps[2][3]
#define LAYERS frame.maps[3][0]
#define RELIEFS frame.maps[3][1]
#define NOISE frame.maps[3][2]
#define OCCLUSION frame.maps[3][3]
#define PROBE frame.maps[4][0]

#define VERTICES frame.maps[4][1]
#define PLANTS frame.maps[4][2]
#define COMMANDS frame.maps[4][3]
#define LEAVES frame.maps[5][0]
#define LEAFRELIEF frame.maps[5][1]
#define CARDS frame.maps[5][2]
#define CARDRELIEF frame.maps[5][3]

#define WRAP samplers[0]
#define CLAMP samplers[1]
#define NEAREST samplers[2]
#define COMPARE samplers[3]
#define map(id, s, uv) texture(sampler2D(images[id], s), uv)
#define mapLod(id, s, uv, l) textureLod(sampler2D(images[id], s), uv, l)
