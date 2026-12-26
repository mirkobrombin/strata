struct Lamp { vec4 place, color, aim; };
layout(std140) uniform Lamps { vec4 count; Lamp v[95]; } lampList;
