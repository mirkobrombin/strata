#include "bind.glsl"
#define SHADE
#include "place.glsl"
uniform mat4 through;

void main() { gl_Position = through * vec4(placed(vec4(place, 1)) - frame.eye.xyz, 1); }
