// Original lab: transported scalar fields with prescribed swirl and heat-dependent rise.
// This is not an incompressible Navier-Stokes solver: no velocity integration/pressure projection.
export const N=32,CELLS=N*N*N,DT=1/30;
const ix=(x,y,z)=>(x+y*N+z*N*N)*2;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
export function cpuStep(src,step){
 const dst=new Float32Array(src.length),t=step*DT;
 const read=(x,y,z,c)=>src[ix(clamp(x,0,N-1),clamp(y,0,N-1),clamp(z,0,N-1))+c];
 function sample(x,y,z,c){x=clamp(x,0,N-1);y=clamp(y,0,N-1);z=clamp(z,0,N-1);const a=Math.floor(x),b=Math.floor(y),d=Math.floor(z),u=x-a,v=y-b,w=z-d;let sum=0;
 for(let dz=0;dz<2;dz++)for(let dy=0;dy<2;dy++)for(let dx=0;dx<2;dx++)sum+=read(a+dx,b+dy,d+dz,c)*(dx?u:1-u)*(dy?v:1-v)*(dz?w:1-w);return sum;}
 for(let z=0;z<N;z++)for(let y=0;y<N;y++)for(let x=0;x<N;x++){
 const i=ix(x,y,z),px=x-15.5,pz=z-15.5,heat=src[i+1];
 const vx=-.26*pz+.7*Math.sin(y*.31+t*2),vy=3.2+4*heat,vz=.26*px+.6*Math.cos(y*.26-t*2);
 const bx=x-vx*DT,by=y-vy*DT,bz=z-vz*DT;
 const emit=step<100?Math.max(0,1-(px*px+pz*pz+(y-4)**2)/18):0;
 dst[i]=Math.min(1,sample(bx,by,bz,0)*.987+emit*.11);
 dst[i+1]=Math.min(1,sample(bx,by,bz,1)*.965+emit*.18);
 }return dst;
}
const shader=`
struct Params { step:u32, pad0:u32,pad1:u32,pad2:u32 }
@group(0) @binding(0) var<storage,read> src:array<vec2<f32>>;
@group(0) @binding(1) var<storage,read_write> dst:array<vec2<f32>>;
@group(0) @binding(2) var<uniform> params:Params;
fn at(p:vec3<i32>)->vec2<f32>{let q=vec3<u32>(clamp(p,vec3<i32>(0),vec3<i32>(31)));return src[q.x+q.y*32u+q.z*1024u];}
fn interp(p:vec3<f32>)->vec2<f32>{let q=clamp(p,vec3<f32>(0),vec3<f32>(31));let b=vec3<i32>(floor(q));let f=fract(q);var v=vec2<f32>(0);for(var z=0;z<2;z++){for(var y=0;y<2;y++){for(var x=0;x<2;x++){let d=vec3<i32>(x,y,z);let w=mix(vec3<f32>(1)-f,f,vec3<f32>(d));v+=at(b+d)*w.x*w.y*w.z;}}}return v;}
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3<u32>){
 let i=id.x;if(i>=32768u){return;}let p=vec3<f32>(f32(i%32u),f32((i/32u)%32u),f32(i/1024u));let t=f32(params.step)/30.;let px=p.x-15.5;let pz=p.z-15.5;
 let vel=vec3<f32>(-.26*pz+.7*sin(p.y*.31+t*2.),3.2+4.*src[i].y,.26*px+.6*cos(p.y*.26-t*2.));
 let prev=interp(p-vel/30.);let y=p.y-4.;let emitter=select(0.,max(0.,1.-(px*px+pz*pz+y*y)/18.),params.step<100u);
 dst[i]=min(vec2<f32>(1),prev*vec2<f32>(.987,.965)+emitter*vec2<f32>(.11,.18));
}`;
export async function makeGpu(){
 if(!navigator.gpu)throw Error('WebGPU unavailable');const adapter=await navigator.gpu.requestAdapter();if(!adapter)throw Error('No adapter');const device=await adapter.requestDevice();
 const bytes=CELLS*8,buffers=[0,1].map(()=>device.createBuffer({size:bytes,usage:GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_SRC|GPUBufferUsage.COPY_DST}));
 const uniform=device.createBuffer({size:16,usage:GPUBufferUsage.UNIFORM|GPUBufferUsage.COPY_DST}),readback=device.createBuffer({size:bytes,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ});
 const mod=device.createShaderModule({code:shader});const info=await mod.getCompilationInfo();if(info.messages.some(m=>m.type==='error'))throw Error(info.messages.map(m=>m.message).join(';'));
 const pipeline=await device.createComputePipelineAsync({layout:'auto',compute:{module:mod,entryPoint:'main'}});
 const groups=buffers.map((b,i)=>device.createBindGroup({layout:pipeline.getBindGroupLayout(0),entries:[{binding:0,resource:{buffer:b}},{binding:1,resource:{buffer:buffers[1-i]}},{binding:2,resource:{buffer:uniform}}]}));
 let current=0;
 return {
 reset(){const zero=new Float32Array(CELLS*2);for(const b of buffers)device.queue.writeBuffer(b,0,zero);current=0;},
 step(s){device.queue.writeBuffer(uniform,0,new Uint32Array([s,0,0,0]));const e=device.createCommandEncoder(),p=e.beginComputePass();p.setPipeline(pipeline);p.setBindGroup(0,groups[current]);p.dispatchWorkgroups(CELLS/64);p.end();device.queue.submit([e.finish()]);current=1-current;},
 async read(){const e=device.createCommandEncoder();e.copyBufferToBuffer(buffers[current],0,readback,0,bytes);device.queue.submit([e.finish()]);await readback.mapAsync(GPUMapMode.READ);const copy=new Float32Array(readback.getMappedRange().slice(0));readback.unmap();return copy;},
 dispose(){for(const b of buffers)b.destroy();uniform.destroy();readback.destroy();device.destroy();}
 };
}
export function stats(data){let density=0,heat=0,weightedY=0;for(let i=0;i<CELLS;i++){const d=data[i*2],h=data[i*2+1];if(!Number.isFinite(d)||!Number.isFinite(h)||d<0||h<0||d>1.001||h>1.001)throw Error('Invalid field');density+=d;heat+=h;weightedY+=d*(Math.floor(i/N)%N);}return{density,heat,centerY:density?weightedY/density:0};}
