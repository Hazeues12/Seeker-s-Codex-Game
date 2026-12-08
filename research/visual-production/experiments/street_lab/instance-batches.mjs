// Original R&D utility for static, opaque glTF meshes. Not for skinned meshes.
// Each batch retains shared geometry/material; instance transforms are world-space.
export function buildInstanceBatches(T,assets,placements,{cellSize=Infinity}={}){
 if(!(cellSize>0))throw Error('Invalid cell size');
 const root=new T.Group(),stats={meshes:0,instances:0,cells:0},cells=new Set(),combined=new T.Matrix4();
 for(const [i,asset] of assets.entries()){
  const buckets=new Map();
  for(const m of placements[i]){
   const key=Number.isFinite(cellSize)?Math.floor(m.elements[12]/cellSize)+':'+Math.floor(m.elements[14]/cellSize):'global';
   if(!buckets.has(key))buckets.set(key,[]);buckets.get(key).push(m);cells.add(key);
  }
  asset.scene.updateMatrixWorld(true);
  asset.scene.traverse(o=>{
   if(!o.isMesh)return;
   if(o.isSkinnedMesh||o.morphTargetInfluences?.length)throw Error('Static meshes only');
   for(const matrices of buckets.values()){
    const mesh=new T.InstancedMesh(o.geometry,o.material,matrices.length);
    for(let j=0;j<matrices.length;j++)mesh.setMatrixAt(j,combined.multiplyMatrices(matrices[j],o.matrixWorld));
    mesh.instanceMatrix.needsUpdate=true;
    mesh.computeBoundingBox();mesh.computeBoundingSphere();
    mesh.frustumCulled=true;root.add(mesh);stats.meshes++;stats.instances+=matrices.length;
   }
  });
 }
 stats.cells=cells.size;
 return {root,stats,dispose(){for(const m of root.children)m.dispose();root.clear();}};
}

// Per-building conservative frustum culling, then compact visible matrices.
// Shared meshes retain one draw group per original submesh, not per spatial cell.
export function buildVisibleInstanceBatches(T,assets,placements){
 const root=new T.Group(),groups=[],frustum=new T.Frustum(),vp=new T.Matrix4(),combined=new T.Matrix4();let total=0;
 for(const [i,a] of assets.entries()){
  if(!placements[i].length)continue;
  a.scene.updateMatrixWorld(true);
  const bounds=new T.Box3().setFromObject(a.scene).getBoundingSphere(new T.Sphere());
  const spheres=placements[i].map(m=>bounds.clone().applyMatrix4(m)),parts=[];
  a.scene.traverse(o=>{if(!o.isMesh)return;if(o.isSkinnedMesh||o.morphTargetInfluences?.length)throw Error('Static meshes only');
   const mesh=new T.InstancedMesh(o.geometry,o.material,placements[i].length);mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);mesh.frustumCulled=false;mesh.count=0;root.add(mesh);parts.push({mesh,local:o.matrixWorld.clone()});});
  groups.push({matrices:placements[i],spheres,parts,last:null});total+=placements[i].length;
 }
 let visible=0,updates=0;
 function update(camera){camera.updateMatrixWorld(true);vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);frustum.setFromProjectionMatrix(vp);visible=0;
  for(const g of groups){const ids=[];for(let j=0;j<g.spheres.length;j++)if(frustum.intersectsSphere(g.spheres[j]))ids.push(j);visible+=ids.length;
   const same=g.last&&g.last.length===ids.length&&ids.every((id,j)=>id===g.last[j]);if(same)continue;
   for(const {mesh,local} of g.parts){for(let j=0;j<ids.length;j++)mesh.setMatrixAt(j,combined.multiplyMatrices(g.matrices[ids[j]],local));mesh.count=ids.length;mesh.visible=ids.length>0;mesh.instanceMatrix.needsUpdate=true;}
   g.last=ids;updates++;
  }
  return {visible,total,updates};
 }
 return {root,update,dispose(){for(const m of root.children)m.dispose();root.clear();}};
}
