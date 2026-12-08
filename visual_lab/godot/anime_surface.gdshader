shader_type spatial;
render_mode unshaded, cull_back;
uniform vec4 base_color : source_color = vec4(0.62,0.38,0.25,1.0);
uniform vec4 shadow_color : source_color = vec4(0.34,0.15,0.11,1.0);
uniform vec3 world_light = vec3(0.4,0.65,0.8);
uniform float threshold : hint_range(-1.0,1.0) = 0.15;
uniform float softness : hint_range(0.001,0.2) = 0.015;
void fragment(){
 vec3 n = normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
 float d = dot(n,normalize(world_light));
 ALBEDO = mix(shadow_color.rgb,base_color.rgb,smoothstep(threshold-softness,threshold+softness,d));
}
