import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {clone} from 'three/addons/utils/SkeletonUtils.js';
import {init,NavMeshQuery,Crowd} from 'recast-navigation';
import {generateSoloNavMesh} from 'recast-navigation/generators';
const $=id=>document.getElementById(id);window.recastLab={ready:false};
async function boot(){try{
 await init();
 const renderer=new T.WebGLRenderer({antialias:true});renderer.setPixelRatio(1);$('stage').appendChild(renderer.domElement);
 const scene=new T.Scene();scene.background=new T.Color(0x899dad);scene.fog=new T.Fog(0x899dad,45,100);const cam=new T.PerspectiveCamera(45,1,.1,180);cam.position.set(28,17,27);const controls=new OrbitControls(cam,renderer.domElement);controls.target.set(0,1,0);controls.enableDamping=true;controls.update();
 scene.add(new T.HemisphereLight(0xe3edff,0x746858,2));const sun=new T.DirectionalLight(0xffe0b2,2.6);sun.position.set(-15,25,12);scene.add(sun);
 const floor=new T.Mesh(new T.PlaneGeometry(44,28),new T.MeshStandardMaterial({color:0x7c8381,roughness:.94}));floor.rotation.x=-Math.PI/2;floor.position.y=-.025;scene.add(floor);
 const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 const [shop,home,work,walk]=await Promise.all(['shop-meshopt.glb','residence-meshopt.glb','workshop-meshopt.glb','locomotion.glb'].map(n=>loader.loadAsync('./assets/'+n)));
 const footprints=[];const buildings=[{g:shop,x:0,z:0,yaw:0},{g:home,x:0,z:-8,yaw:Math.PI},{g:work,x:0,z:8,yaw:0},{g:home,x:-12,z:-10,yaw:0},{g:shop,x:12,z:10,yaw:Math.PI}];
 for(const b of buildings){const obj=b.g.scene.clone(true);obj.position.set(b.x,0,b.z);obj.rotation.y=b.yaw;scene.add(obj);obj.updateMatrixWorld(true);const bound=new T.Box3().setFromObject(obj);footprints.push({x0:bound.min.x-.15,x1:bound.max.x+.15,z0:bound.min.z-.15,z1:bound.max.z+.15});}
 // Conservative static walkable source geometry: omit grid cells intersecting facade bounds.
 const step=.5,positions=[],indices=[];for(let x=-22;x<22;x+=step)for(let z=-14;z<14;z+=step){if(footprints.some(b=>x<b.x1&&x+step>b.x0&&z<b.z1&&z+step>b.z0))continue;const k=positions.length/3;positions.push(x,0,z,x,0,z+step,x+step,0,z+step,x+step,0,z);indices.push(k,k+1,k+2,k,k+2,k+3);}
 const result=generateSoloNavMesh(positions,indices,{cs:.2,ch:.1,walkableSlopeAngle:45,walkableHeight:18,walkableClimb:2,walkableRadius:2,minRegionArea:4,mergeRegionArea:8,maxEdgeLen:24,maxSimplificationError:1.3,detailSampleDist:6,detailSampleMaxError:1});
 if(!result.success)throw Error('Navmesh generation failed: '+String(result.error));
 const nav=result.navMesh,query=new NavMeshQuery(nav),crowd=new Crowd(nav,{maxAgents:6,maxAgentRadius:.4});
 const geom=new T.BufferGeometry();geom.setAttribute('position',new T.Float32BufferAttribute(positions,3));geom.setIndex(indices);geom.computeVertexNormals();const surface=new T.Mesh(geom,new T.MeshBasicMaterial({color:0x74e6ae,transparent:true,opacity:.22,depthWrite:false,side:T.DoubleSide}));surface.position.y=.015;surface.visible=false;scene.add(surface);
 // Visible source mesh is deliberately labeled input, not the final Detour polygons.
 const ramp=new T.DataTexture(new Uint8Array([82,166,255]),3,1,T.RedFormat);ramp.minFilter=ramp.magFilter=T.NearestFilter;ramp.generateMipmaps=false;ramp.needsUpdate=true;
 const walkClip=walk.animations.find(a=>a.name==='Walk');if(!walkClip)throw Error('Missing walk animation');
 const agents=[];const routeLines=new T.Group();scene.add(routeLines);
 const colors=[0x334c69,0x596754,0x674e4e,0x6a5678,0xf6c976,0x94d5c0];
 function snap(p){const q=query.findClosestPoint(p);if(!q.success||!q.point)throw Error('Cannot project target');return q.point;}
 for(let i=0;i<6;i++){const dir=i%2===0?1:-1,z=-8+Math.floor(i/2)*8,offset=i%2===0?-1:1;
 const start=snap({x:-dir*18,y:0,z:z+offset}),goal=snap({x:dir*18,y:0,z:z+offset});
 const path=query.computePath(start,goal);if(!path.success||path.path.length<2)throw Error('Path not found '+i);
 const agent=crowd.addAgent(start,{radius:.32,height:1.75,maxAcceleration:3,maxSpeed:2.0,collisionQueryRange:2.5,pathOptimizationRange:6,separationWeight:2});agent.requestMoveTarget(goal);
 let root,mixer=null,action=null;
 if(i<4){root=clone(walk.scene);root.traverse(o=>{if(!o.isMesh)return;if(o.isSkinnedMesh)o.frustumCulled=false;const originals=Array.isArray(o.material)?o.material:[o.material];const mats=originals.map(m=>new T.MeshToonMaterial({color:(m.color??new T.Color(0xffffff)).clone().lerp(new T.Color(colors[i]),.14),map:m.map??null,side:m.side,gradientMap:ramp}));o.material=Array.isArray(o.material)?mats:mats[0];});mixer=new T.AnimationMixer(root);action=mixer.clipAction(walkClip);action.play();}
 else{root=new T.Group();const marker=new T.Mesh(new T.CapsuleGeometry(.27,1.05,4,8),new T.MeshToonMaterial({color:colors[i]}));marker.position.y=.8;root.add(marker);}
 scene.add(root);const line=new T.Line(new T.BufferGeometry().setFromPoints(path.path.map(p=>new T.Vector3(p.x,p.y+.035,p.z))),new T.LineBasicMaterial({color:colors[i]}));routeLines.add(line);
 agents.push({agent,root,mixer,action,start,goal,dir,arrived:false,pathLength:path.path.length,travel:0,last:new T.Vector3(start.x,start.y,start.z)});}
 let running=true,steps=0,acc=0,prev=performance.now(),violations=0,minClearance=Infinity;
 function distanceToFootprint(p,b){const dx=Math.max(b.x0-p.x,0,p.x-b.x1),dz=Math.max(b.z0-p.z,0,p.z-b.z1);return Math.hypot(dx,dz);}
 function advance(n){for(let j=0;j<n;j++){crowd.update(1/60);steps++;for(const a of agents){const p=a.agent.position(),v=a.agent.velocity();if(![p.x,p.y,p.z,v.x,v.y,v.z].every(Number.isFinite))throw Error('Nonfinite agent');const pos=new T.Vector3(p.x,p.y,p.z);a.travel+=a.last.distanceTo(pos);a.last.copy(pos);const clearance=Math.min(...footprints.map(b=>distanceToFootprint(p,b)));minClearance=Math.min(minClearance,clearance);if(clearance<.08)violations++;if(Math.hypot(p.x-a.goal.x,p.z-a.goal.z)<.65)a.arrived=true;
 a.root.position.copy(pos);const speed=Math.hypot(v.x,v.z);if(speed>.05)a.root.rotation.y=Math.atan2(v.x,v.z)+Math.PI;if(a.mixer)a.mixer.update(speed>.05?1/60*speed/1.6:0);}}}
 function metrics(){return {ready:true,running,steps,agents:agents.length,animated:agents.filter(a=>a.mixer).length,arrived:agents.filter(a=>a.arrived).length,travel:agents.map(a=>a.travel),remaining:agents.map(a=>{const p=a.agent.position();return Math.hypot(p.x-a.goal.x,p.z-a.goal.z)}),pathLengths:agents.map(a=>a.pathLength),violations,minClearance:Number.isFinite(minClearance)?minClearance:null,buildings:buildings.length,sourceTriangles:indices.length/3,drawCalls:renderer.info.render.calls,triangles:renderer.info.render.triangles};}
 window.advanceRecast=n=>{running=false;$('play').textContent='Play';advance(n);return metrics();};
 $('play').disabled=$('reset').disabled=false;$('play').onclick=()=>{running=!running;$('play').textContent=running?'Pause':'Play';};$('reset').onclick=()=>location.reload();
 $('camera').onchange=()=>{if($('camera').value==='overview')cam.position.set(0,45,.01);else cam.position.set(28,17,27);controls.target.set(0,1,0);controls.update();};
 advance(1);
 renderer.setAnimationLoop(now=>{const dt=Math.min(.1,Math.max(0,(now-prev)/1000));prev=now;if(running){acc+=dt;let n=0;while(acc>=1/60&&n<6){acc-=1/60;n++;}advance(n);}else acc=0;
 routeLines.visible=$('paths').checked;surface.visible=$('surface').checked;controls.update();
 const w=$('stage').clientWidth,h=$('stage').clientHeight,d=Math.min(devicePixelRatio||1,1.5,Math.sqrt(1100000/(w*h)));if(renderer.domElement.width!==Math.round(w*d)||renderer.domElement.height!==Math.round(h*d)){renderer.setSize(Math.round(w*d),Math.round(h*d),false);cam.aspect=w/h;cam.updateProjectionMatrix();}renderer.render(scene,cam);window.recastLab=metrics();$('status').textContent='Recast WASM · '+window.recastLab.arrived+'/6 arrived · '+window.recastLab.steps+' fixed steps · '+renderer.info.render.calls+' draw calls';});
}catch(e){window.recastLab={ready:false,error:String(e)};$('status').textContent=String(e);console.error(e);}
}
boot();
