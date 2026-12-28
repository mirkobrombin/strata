/* The names of bind.glsl of the renderer for WebGL, where every image has a sampler of its own. */
precision highp float;
precision highp int;
precision highp sampler2D;
precision highp sampler2DArray;
precision highp sampler2DArrayShadow;

layout(std140) uniform Frame {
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
} frame;

uniform sampler2D depthMap, albedoMap, normalMap, surfaceMap, skyMap, transmitMap, noiseMap, occlusionMap, probeMap, exposureMap;
uniform sampler2D firstMap, secondMap;
uniform sampler2DArray heightMaps;
uniform sampler2DArrayShadow shadowMaps;
uniform ivec4 modes;
uniform vec4 pushP, pushQ;
/* How many times stronger the sun or the moon shines on things than the sky shows. */
uniform vec4 directIs;

#define DEPTH depthMap
#define ALBEDO albedoMap
#define NORMAL normalMap
#define SURFACE surfaceMap
/* Motion shares an image with the normals. */
#define VELOCITY normalMap
#define SHADOWS shadowMaps
#define SKY skyMap
#define TRANSMIT transmitMap
#define NOISE noiseMap
#define OCCLUSION occlusionMap
#define PROBE probeMap
#define HEIGHTS heightMaps
#define map(id, s, uv) texture(id, uv)
#define mapLod(id, s, uv, l) textureLod(id, uv, l)

/* One pixel that is not a number would stay in the history and the glow would spread it over the picture, so none leaves a pass.
   The bits tell, because drivers of phones may take isnan for false. */
vec4 clean(vec4 c) {
    bvec4 lost = equal(floatBitsToUint(c) & uvec4(0x7f800000u), uvec4(0x7f800000u));
    return clamp(vec4(lost.x ? 0.0 : c.x, lost.y ? 0.0 : c.y, lost.z ? 0.0 : c.z, lost.w ? 0.0 : c.w), -60000.0, 60000.0);
}
