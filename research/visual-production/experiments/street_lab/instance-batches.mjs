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
