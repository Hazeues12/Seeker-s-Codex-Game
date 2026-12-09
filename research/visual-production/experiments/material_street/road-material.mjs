// Independent material integration. Pinned Three.js r180 WebGL shader chunks.
// Only base-color maps are sRGB; normals, roughness and mask are numerical data.
export async function createRoadMaterials(T,renderer,base='./textures/'){
 const loader=new T.TextureLoader(),keys=['base','normal','roughness','wet'];
 const maps=Object.fromEntries(await Promise.all(keys.map(async k=>{
  const texture=await loader.loadAsync(base+'stone-'+k+'.png');
  texture.colorSpace=k==='base'?T.SRGBColorSpace:T.NoColorSpace;
  texture.wrapS=texture.wrapT=T.RepeatWrapping;
  texture.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
  return [k,texture];
 })));
 const wetness={value:0};
 function make(tint,scale){
  const mat=new T.MeshStandardMaterial({color:tint,map:maps.base,normalMap:maps.normal,roughnessMap:maps.roughness,roughness:1,metalness:0,normalScale:new T.Vector2(scale,scale),side:T.DoubleSide});
  mat.onBeforeCompile=shader=>{
   shader.uniforms.roadWetness=wetness;shader.uniforms.roadWetMask={value:maps.wet};
   shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nuniform float roadWetness;uniform sampler2D roadWetMask;');
   shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\nfloat localWet=roadWetness*texture2D(roadWetMask,vMapUv).r;diffuseColor.rgb*=1.0-.42*localWet;');
   shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.18,localWet);');
  };
  mat.customProgramCacheKey=()=> 'metric-road-wetmask-r180';
  return mat;
 }
 const road=make(0xa5acb6,.65),walk=make(0xd6d0bf,.45);
 return {road,walk,wetness,maps,dispose(){road.dispose();walk.dispose();Object.values(maps).forEach(t=>t.dispose());}};
}
// Integer repeat count closes the loop without a texture-coordinate seam.
// Physical repeat length stays close to 2m even when route length is not divisible by 2.
export function metricUV(side,distance,length,meters=2){return [side/meters,distance/length*Math.max(1,Math.round(length/meters))];}
