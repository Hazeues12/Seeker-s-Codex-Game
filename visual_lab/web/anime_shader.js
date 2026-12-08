// WebGL2: normals and lighting in world space; caller supplies inverse-transpose normal matrix.
export const vertex = `#version 300 es
precision highp float;
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
uniform mat4 model, viewProjection;
uniform mat3 normalMatrix;
uniform float outlineWidth;
out vec3 worldNormal;
void main(){
 worldNormal=normalize(normalMatrix*normal);
 vec4 p=model*vec4(position,1.0);
 p.xyz+=worldNormal*outlineWidth;
 gl_Position=viewProjection*p;
}`;
export const fragment = `#version 300 es
precision highp float;
in vec3 worldNormal;
uniform vec3 baseColor, shadowColor, worldLight, inkColor;
uniform float threshold, softness;
uniform bool outlinePass;
out vec4 color;
void main(){
 float d=dot(normalize(worldNormal),normalize(worldLight));
 float t=smoothstep(threshold-max(softness,0.001),threshold+max(softness,0.001),d);
 color=vec4(outlinePass?inkColor:mix(shadowColor,baseColor,t),1.0);
}`;
export function compileAnimeProgram(gl){
 const shaders=[];
 try{
 for(const [type,source] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
 const s=gl.createShader(type);shaders.push(s);gl.shaderSource(s,source);gl.compileShader(s);
 if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
 }
 const p=gl.createProgram();for(const s of shaders)gl.attachShader(p,s);gl.linkProgram(p);
 if(!gl.getProgramParameter(p,gl.LINK_STATUS)){const e=gl.getProgramInfoLog(p);gl.deleteProgram(p);throw Error(e);}
 return p;
 }finally{for(const s of shaders)gl.deleteShader(s);}
}
// Outline pass: cull FRONT, positive outlineWidth. Surface: cull BACK, zero width.
export const studyPreset={threshold:-0.45,softness:0.015,outlineWidth:0.008,worldLight:[-0.087,0.65,0.996]};
