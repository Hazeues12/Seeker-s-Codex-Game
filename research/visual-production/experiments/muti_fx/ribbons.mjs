// Original implementation; reusable fixed-capacity dynamic mesh.
export function createRibbonPool(T,scene,capacity=2048){
 const geo=new T.BufferGeometry(),pos=new Float32Array(capacity*3),uv=new Float32Array(capacity*2);
 geo.setAttribute('position',new T.BufferAttribute(pos,3).setUsage(T.DynamicDrawUsage));
 geo.setAttribute('uv',new T.BufferAttribute(uv,2).setUsage(T.DynamicDrawUsage));geo.setDrawRange(0,0);
 const mat=new T.ShaderMaterial({uniforms:{tint:{value:new T.Color(0xffffff)},gain:{value:1}},transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,
 vertexShader:'varying vec2 vUv; void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
 fragmentShader:'uniform vec3 tint;uniform float gain;varying vec2 vUv;void main(){float d=abs(vUv.y*2.0-1.0);float edge=1.0-smoothstep(0.08,1.0,d);float core=1.0-smoothstep(0.0,0.24,d);float taper=smoothstep(0.0,0.14,vUv.x)*(1.0-smoothstep(0.84,1.0,vUv.x));gl_FragColor=vec4(mix(tint,vec3(1.0),core*0.75),edge*taper*gain); #include <colorspace_fragment>\n}'.replace('; #include',';\n#include')});
 const mesh=new T.Mesh(geo,mat);mesh.frustumCulled=false;scene.add(mesh);
 const p=new T.Vector3(),tangent=new T.Vector3(),view=new T.Vector3(),side=new T.Vector3(),prev=new T.Vector3(),next=new T.Vector3();
 function update(paths,camera,color,width=.055){
  let n=0;mat.uniforms.tint.value.setHex(color);
  for(const path of paths){
   if(path.length<2)continue;
   const pairs=[];
   for(let i=0;i<path.length;i++){
    p.fromArray(path[i]);prev.fromArray(path[Math.max(0,i-1)]);next.fromArray(path[Math.min(path.length-1,i+1)]);
    tangent.subVectors(next,prev);if(tangent.lengthSq()<1e-10)tangent.set(1,0,0);tangent.normalize();
    view.subVectors(camera.position,p).normalize();side.crossVectors(tangent,view);
    if(side.lengthSq()<1e-8)side.crossVectors(tangent,new T.Vector3(0,1,0));
    if(side.lengthSq()<1e-8)side.crossVectors(tangent,new T.Vector3(0,0,1));
    const u=i/(path.length-1);side.normalize().multiplyScalar(width*(.18+.82*Math.sin(Math.PI*u)**.45));
    pairs.push([p.clone().add(side),p.clone().sub(side),u]);
   }
   for(let i=1;i<pairs.length&&n+6<=capacity;i++){
    const a=pairs[i-1],b=pairs[i];for(const [pair,j] of [[a,0],[a,1],[b,0],[a,1],[b,1],[b,0]]){
     pair[j].toArray(pos,n*3);uv[n*2]=pair[2];uv[n*2+1]=j;n++;
    }
   }
  }
  geo.attributes.position.needsUpdate=true;geo.attributes.uv.needsUpdate=true;geo.setDrawRange(0,n);mesh.visible=n>0;
  return n;
 }
 return {mesh,update,dispose(){scene.remove(mesh);geo.dispose();mat.dispose();}};
}
