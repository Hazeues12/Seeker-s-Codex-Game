// Experimental grid solver, original Young Blood research.
// Positive-face velocities, approximate packed-field interpolation; closed box.
import {N,C,projectCpu,divergence,rms,divCode,jacCode,projCode} from '../pressure_fx/projection.mjs';
export {N,C};
export const DT=1/30,ITERATIONS=20;
const idx=(x,y,z)=>x+N*y+N*N*z, clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function each(fn){for(let z=0;z<N;z++)for(let y=0;y<N;y++)for(let x=0;x<N;x++)fn(idx(x,y,z),x,y,z);}
function sample(a,k,x,y,z,c){
 x=clamp(x,0,N-1);y=clamp(y,0,N-1);z=clamp(z,0,N-1);
 const i=Math.floor(x),j=Math.floor(y),l=Math.floor(z),u=x-i,v=y-j,w=z-l;let sum=0;
 for(let dz=0;dz<2;dz++)for(let dy=0;dy<2;dy++)for(let dx=0;dx<2;dx++)sum+=a[k*idx(Math.min(i+dx,N-1),Math.min(j+dy,N-1),Math.min(l+dz,N-1))+c]*(dx?u:1-u)*(dy?v:1-v)*(dz?w:1-w);
 return sum;
}
export function empty(){return {vel:new Float32Array(C*4),field:new Float32Array(C*2),step:0};}
export function cpuStep(state,iterations=ITERATIONS){
 const {vel,field,step}=state,t=step*DT,adv=new Float32Array(C*4),next=new Float32Array(C*2);
 each((i,x,y,z)=>{
 const px=x-15.5,pz=z-15.5,dy=y-4,source=step<100?Math.max(0,1-(px*px+pz*pz+dy*dy)/22):0;
 const bx=x-vel[4*i]*DT,by=y-vel[4*i+1]*DT,bz=z-vel[4*i+2]*DT;
 const h=field[2*i+1],d=field[2*i];
 adv[4*i]=x<N-1?sample(vel,4,bx,by,bz,0)*.997+DT*source*(-pz*.75+Math.sin(t*3)*1.2):0;
 adv[4*i+1]=y<N-1?sample(vel,4,bx,by,bz,1)*.997+DT*(h*12-d*1.3+source*7):0;
 adv[4*i+2]=z<N-1?sample(vel,4,bx,by,bz,2)*.997+DT*source*(px*.75+Math.cos(t*3)*1.2):0;
 });
 const projected=projectCpu(adv,iterations);
 each((i,x,y,z)=>{
 const bx=x-projected[4*i]*DT,by=y-projected[4*i+1]*DT,bz=z-projected[4*i+2]*DT,px=x-15.5,pz=z-15.5,dy=y-4;
 const s=step<100?Math.max(0,1-(px*px+pz*pz+dy*dy)/22):0;
 next[2*i]=Math.min(1,sample(field,2,bx,by,bz,0)*.986+s*.09);
 next[2*i+1]=Math.min(1,sample(field,2,bx,by,bz,1)*.963+s*.16);
 });
 return {vel:projected,field:next,step:step+1};
}
const common=`
struct Params {step:u32,pad0:u32,pad1:u32,pad2:u32}
fn coords(i:u32)->vec3<f32>{return vec3<f32>(f32(i%32u),f32((i/32u)%32u),f32(i/1024u));}
fn index(p:vec3<i32>)->u32{let q=vec3<u32>(clamp(p,vec3<i32>(0),vec3<i32>(31)));return q.x+q.y*32u+q.z*1024u;}
fn source(p:vec3<f32>,s:u32)->f32{let d=p-vec3<f32>(15.5,4.,15.5);return select(0.,max(0.,1.-dot(d,d)/22.),s<100u);}
`;
const velCode=common+`
@group(0) @binding(0) var<storage,read> vel:array<vec4<f32>>;
@group(0) @binding(1) var<storage,read> field:array<vec2<f32>>;
@group(0) @binding(2) var<storage,read_write> adv:array<vec4<f32>>;
@group(0) @binding(3) var<uniform> params:Params;
fn interp(p:vec3<f32>)->vec3<f32>{let q=clamp(p,vec3<f32>(0),vec3<f32>(31));let b=vec3<i32>(floor(q));let f=fract(q);var v=vec3<f32>(0);for(var z=0;z<2;z++){for(var y=0;y<2;y++){for(var x=0;x<2;x++){let d=vec3<i32>(x,y,z);let w=mix(vec3<f32>(1)-f,f,vec3<f32>(d));v+=vel[index(b+d)].xyz*w.x*w.y*w.z;}}}return v;}
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3<u32>){
let i=id.x;if(i>=32768u){return;}let p=coords(i);let t=f32(params.step)/30.;let s=source(p,params.step);
var v=interp(p-vel[i].xyz/30.)*.997+vec3<f32>(s*(-(p.z-15.5)*.75+sin(t*3.)*1.2),field[i].y*12.-field[i].x*1.3+s*7.,s*((p.x-15.5)*.75+cos(t*3.)*1.2))/30.;
if(p.x>=31.){v.x=0.;}if(p.y>=31.){v.y=0.;}if(p.z>=31.){v.z=0.;}adv[i]=vec4<f32>(v,0.);
}`;
const fieldCode=common+`
@group(0) @binding(0) var<storage,read> vel:array<vec4<f32>>;
@group(0) @binding(1) var<storage,read> field:array<vec2<f32>>;
@group(0) @binding(2) var<storage,read_write> next:array<vec2<f32>>;
@group(0) @binding(3) var<uniform> params:Params;
fn interp(p:vec3<f32>)->vec2<f32>{let q=clamp(p,vec3<f32>(0),vec3<f32>(31));let b=vec3<i32>(floor(q));let f=fract(q);var v=vec2<f32>(0);for(var z=0;z<2;z++){for(var y=0;y<2;y++){for(var x=0;x<2;x++){let d=vec3<i32>(x,y,z);let w=mix(vec3<f32>(1)-f,f,vec3<f32>(d));v+=field[index(b+d)]*w.x*w.y*w.z;}}}return v;}
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3<u32>){
let i=id.x;if(i>=32768u){return;}let p=coords(i);next[i]=min(vec2<f32>(1),interp(p-vel[i].xyz/30.)*vec2<f32>(.986,.963)+source(p,params.step)*vec2<f32>(.09,.16));
}`;
export async function makeGpu(iterations=ITERATIONS){
 if(!navigator.gpu)throw Error('WebGPU unavailable');const adapter=await navigator.gpu.requestAdapter();if(!adapter)throw Error('No adapter');const device=await adapter.requestDevice(),all=[];
 const buf=(size,usage)=>{const b=device.createBuffer({size,usage});all.push(b);return b;},storage=GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_SRC|GPUBufferUsage.COPY_DST;
 const vel=buf(C*16,storage),adv=buf(C*16,storage),field=[buf(C*8,storage),buf(C*8,storage)],div=buf(C*4,storage),p=[buf(C*4,storage),buf(C*4,storage)],params=buf(16,GPUBufferUsage.UNIFORM|GPUBufferUsage.COPY_DST),read=buf(C*24,GPUBufferUsage.MAP_READ|GPUBufferUsage.COPY_DST);
 try{
 const compile=async code=>{const module=device.createShaderModule({code}),info=await module.getCompilationInfo();if(info.messages.some(m=>m.type==='error'))throw Error(info.messages.map(m=>m.message).join(';'));return device.createComputePipelineAsync({layout:'auto',compute:{module,entryPoint:'main'}});};
 const [vp,dp,jp,pp,fp]=await Promise.all([velCode,divCode,jacCode,projCode,fieldCode].map(compile));
 const bind=(pipe,bs)=>device.createBindGroup({layout:pipe.getBindGroupLayout(0),entries:bs.map((buffer,binding)=>({binding,resource:{buffer}}))});
 const vb=field.map(f=>bind(vp,[vel,f,adv,params])),db=bind(dp,[adv,div]),jb=[bind(jp,[div,p[0],p[1]]),bind(jp,[div,p[1],p[0]])],pb=bind(pp,[adv,p[iterations%2],vel]),fb=field.map((f,i)=>bind(fp,[vel,f,field[1-i],params]));
 let current=0,step=0;
 return {device,get fieldBuffer(){return field[current];},get stepCount(){return step;},reset(){const e=device.createCommandEncoder();for(const b of [vel,adv,...field,div,...p])e.clearBuffer(b);device.queue.submit([e.finish()]);current=0;step=0;},
 advance(){device.queue.writeBuffer(params,0,new Uint32Array([step,0,0,0]));const e=device.createCommandEncoder();for(const b of p)e.clearBuffer(b);function run(pipe,b){const pass=e.beginComputePass();pass.setPipeline(pipe);pass.setBindGroup(0,b);pass.dispatchWorkgroups(C/64);pass.end();}run(vp,vb[current]);run(dp,db);for(let k=0;k<iterations;k++)run(jp,jb[k%2]);run(pp,pb);run(fp,fb[current]);device.queue.submit([e.finish()]);current=1-current;step++;},
 async read(){const e=device.createCommandEncoder();e.copyBufferToBuffer(vel,0,read,0,C*16);e.copyBufferToBuffer(field[current],0,read,C*16,C*8);device.queue.submit([e.finish()]);await read.mapAsync(GPUMapMode.READ);const bytes=read.getMappedRange().slice(0);read.unmap();return {vel:new Float32Array(bytes,0,C*4),field:new Float32Array(bytes,C*16,C*2),step};},
 dispose(){all.forEach(b=>b.destroy());device.destroy();}};
 }catch(e){all.forEach(b=>b.destroy());device.destroy();throw e;}
}
export function measure(s){let density=0,heat=0,cy=0,maxSpeed=0;for(let i=0;i<C;i++){const d=s.field[2*i],h=s.field[2*i+1];if(!Number.isFinite(d)||!Number.isFinite(h)||d<0||h<0||d>1.001||h>1.001)throw Error('invalid scalar');density+=d;heat+=h;cy+=d*(Math.floor(i/N)%N);maxSpeed=Math.max(maxSpeed,Math.hypot(s.vel[4*i],s.vel[4*i+1],s.vel[4*i+2]));}return {step:s.step,density,heat,centerY:density?cy/density:0,maxSpeed,divergence:rms(divergence(s.vel))};}
