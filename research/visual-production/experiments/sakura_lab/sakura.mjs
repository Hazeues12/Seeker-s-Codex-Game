// Original geometry and motion. No external asset or shader code imported.
export function createSakura(T, {seed=49,capacity=128}={}){
 let state=seed>>>0;const rand=()=>((state=Math.imul(state,1664525)+1013904223>>>0)/4294967296);
 const root=new T.Group(),anchors=[],limbs=[],groups=[],palette=[0xa74578,0xd9639b,0xf38db6,0xffb8d0,0xffdbe8];
 const bark=new T.MeshStandardMaterial({color:0x65404c,roughness:.95,flatShading:true});
 function branch(a,b,r0,r1,parent){const v=b.clone().sub(a),m=new T.Mesh(new T.CylinderGeometry(r1,r0,v.length(),7,1),bark);m.position.copy(a).add(b).multiplyScalar(.5);m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v.normalize());parent.add(m);limbs.push(m);return m;}
 const base=new T.Vector3(0,0,0),fork=new T.Vector3(.13,2.05,.03);
 branch(base,new T.Vector3(-.09,1.05,.03),.35,.25,root);branch(new T.Vector3(-.09,1.05,.03),fork,.25,.17,root);
 const canopyGeo=new T.IcosahedronGeometry(1,1),flowerGeo=new T.BufferGeometry();
 // Small five-lobed flower fan, vertex colors create a light edge and warm center.
 const pos=[0,0,0],colors=[1,.48,.66],idx=[];const n=25;
 for(let i=0;i<n;i++){const a=i/n*Math.PI*2,r=.78+.22*Math.cos(a*5);pos.push(Math.cos(a)*r,Math.sin(a)*r,.035);colors.push(1,.86,.92);idx.push(0,1+i,1+(i+1)%n);}
 flowerGeo.setAttribute('position',new T.Float32BufferAttribute(pos,3));flowerGeo.setAttribute('color',new T.Float32BufferAttribute(colors,3));flowerGeo.setIndex(idx);flowerGeo.computeVertexNormals();
 const leafMat=new T.MeshStandardMaterial({color:0xffffff,roughness:1,flatShading:true}),flowerMat=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide});
 const tmp=new T.Object3D(),color=new T.Color();
 for(let k=0;k<7;k++){
  const angle=k*2.399+.35,reach=1.2+rand()*.65;
  const group=new T.Group();group.position.copy(fork);root.add(group);groups.push({group,phase:rand()*6,angle});
  const elbow=new T.Vector3(Math.cos(angle)*reach*.58,.72+rand()*.5,Math.sin(angle)*reach*.58);
  const tip=new T.Vector3(Math.cos(angle)*reach,1.15+rand()*.62,Math.sin(angle)*reach);
  branch(new T.Vector3(),elbow,.14,.085,group);branch(elbow,tip,.085,.032,group);
  const nodes=[];
  for(let j=0;j<5;j++){const a=angle+(j-2)*.6,r=.35+rand()*.55;const p=tip.clone().add(new T.Vector3(Math.cos(a)*r,(rand()-.4)*.7,Math.sin(a)*r));nodes.push(p);branch(tip,p,.025,.009,group);}
  const crown=new T.InstancedMesh(canopyGeo,leafMat,nodes.length*5),flowers=new T.InstancedMesh(flowerGeo,flowerMat,nodes.length*14);let ci=0,fi=0;
  for(const p of nodes){
   for(let j=0;j<5;j++){const a=rand()*6.283,r=rand()*.42;tmp.position.copy(p).add(new T.Vector3(Math.cos(a)*r,(rand()-.5)*.37,Math.sin(a)*r));tmp.rotation.set(rand(),rand()*6,rand());tmp.scale.set(.5+rand()*.27,.37+rand()*.18,.48+rand()*.27);tmp.updateMatrix();crown.setMatrixAt(ci,tmp.matrix);crown.setColorAt(ci++,color.setHex(palette[Math.floor(rand()*palette.length)]));}
   for(let j=0;j<14;j++){const a=rand()*6.283,y=rand()*2-1,r=Math.sqrt(1-y*y);tmp.position.copy(p).add(new T.Vector3(.68*r*Math.cos(a),.48*y,.68*r*Math.sin(a)));tmp.rotation.set(rand()*6,rand()*6,rand()*6);tmp.scale.setScalar(.045+rand()*.06);tmp.updateMatrix();flowers.setMatrixAt(fi++,tmp.matrix);}
   anchors.push({group,point:p.clone().add(new T.Vector3(0,-.12,0))});
  }
  crown.computeBoundingSphere();flowers.computeBoundingSphere();group.add(crown,flowers);
 }
 const petalGeo=new T.BufferGeometry();petalGeo.setAttribute('position',new T.Float32BufferAttribute([0,0,.02,-.045,.035,0,-.055,.085,0,-.025,.12,0,0,.103,.007,.025,.12,0,.055,.085,0,.045,.035,0],3));petalGeo.setIndex([0,1,2,0,2,3,0,3,4,0,4,5,0,5,6,0,6,7]);petalGeo.computeVertexNormals();
 const petalMat=new T.MeshBasicMaterial({color:0xffbbd7,side:T.DoubleSide}),petals=new T.InstancedMesh(petalGeo,petalMat,capacity);petals.instanceMatrix.setUsage(T.DynamicDrawUsage);petals.frustumCulled=false;root.add(petals);
 const particles=Array.from({length:capacity},()=>({p:new T.Vector3(),v:new T.Vector3(),phase:0,spin:0,age:0,scale:1,source:0}));let count=64,time=0,emissions=0,settled=0,maxSpawnError=0;
 function spawn(p){p.source=Math.floor(rand()*anchors.length);const a=anchors[p.source];a.group.updateWorldMatrix(true,false);const world=a.group.localToWorld(a.point.clone());root.updateWorldMatrix(true,false);p.p.copy(root.worldToLocal(world));const check=root.localToWorld(p.p.clone());const expected=a.group.localToWorld(a.point.clone());maxSpawnError=Math.max(maxSpawnError,check.distanceTo(expected));p.v.set(.12+rand()*.22,-.22-rand()*.28,(rand()-.5)*.22);p.phase=rand()*6.283;p.spin=.7+rand()*2;p.age=0;p.scale=.6+rand()*.9;emissions++;}
 function move(p,dt,wind){p.age+=dt;p.p.x+=(p.v.x*wind+Math.sin(p.age*1.6+p.phase)*.19)*dt;p.p.y+=p.v.y*dt;p.p.z+=(p.v.z+Math.cos(p.age*1.2+p.phase)*.18)*dt;if(p.p.y<.04||p.age>18){settled++;spawn(p);}}
 function write(){for(let i=0;i<count;i++){const p=particles[i];tmp.position.copy(p.p);tmp.rotation.set(p.phase+p.age*p.spin,p.age*.8,p.phase+p.age*.6);tmp.scale.setScalar(p.scale);tmp.updateMatrix();petals.setMatrixAt(i,tmp.matrix);}petals.count=count;petals.instanceMatrix.needsUpdate=true;}
 function reset(n=64){count=Math.max(0,Math.min(capacity,Math.floor(n)));time=0;emissions=settled=maxSpawnError=0;for(let i=0;i<count;i++){spawn(particles[i]);const offset=rand()*7;for(let t=0;t<offset;t+=.05)move(particles[i],.05,1);}write();}
 function step(dt,wind=1){dt=Math.min(.05,Math.max(0,dt));time+=dt;for(const {group,phase,angle} of groups){group.rotation.z=Math.sin(time*1.2+phase)*.018*wind;group.rotation.x=Math.cos(time*.8+phase+angle)*.012*wind;}root.updateMatrixWorld(true);for(let i=0;i<count;i++)move(particles[i],dt,wind);write();}
 function diagnostics(){return{count,capacity,anchors:anchors.length,branches:limbs.length,emissions,settled,maxSpawnError,time,finite:particles.slice(0,count).every(p=>[p.p.x,p.p.y,p.p.z].every(Number.isFinite)),minY:count?Math.min(...particles.slice(0,count).map(p=>p.p.y)):0};}
 reset();
 return {root,reset,step,diagnostics,dispose(){const geometries=new Set(),materials=new Set();root.traverse(o=>{if(o.geometry)geometries.add(o.geometry);if(o.material)materials.add(o.material);if(o.isInstancedMesh)o.dispose();});for(const g of geometries)g.dispose();for(const m of materials)m.dispose();root.clear();}};
}
