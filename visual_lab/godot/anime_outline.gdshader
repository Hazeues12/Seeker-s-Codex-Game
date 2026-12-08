shader_type spatial;
render_mode unshaded, cull_front;
uniform vec4 ink : source_color = vec4(0.025,0.018,0.035,1.0);
uniform float width : hint_range(0.0,0.05) = 0.008;
void vertex(){ VERTEX += normalize(NORMAL)*width; }
void fragment(){ ALBEDO = ink.rgb; }
