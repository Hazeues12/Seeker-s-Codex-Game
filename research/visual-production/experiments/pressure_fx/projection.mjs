// Original pressure projection experiment. Unit cell width, pressure scaled by dt/density.
// Packed positive-face velocities, zero normal velocity at solid box boundaries.
export const N=32,C=N**3;
const idx=(x,y,z)=>x+N*y+N*N*z;
function each(fn){for(let z=0;z<N;z++)for(let y=0;y<N;y++)for(let x=0;x<N;x++)fn(idx(x,y,z),x,y,z);}
export function initial(){const v=new Float32Array(C*4);each((i,x,y,z)=>{
const f=(a,b,c)=>Math.sin(a*1.1+b*.7+c*.4)*.6+Math.cos(a*.47-b*.93+c*.83)*.3;
v[i*4]=x<N-1?f(x,y,z):0;v[i*4+1]=y<N-1?f(y,z,x):0;v[i*4+2]=z<N-1?f(z,x,y):0;});return v;}
export function divergence(v){const d=new Float32Array(C);each((i,x,y,z)=>{d[i]=v[4*i]+v[4*i+1]+v[4*i+2]-(x?v[4*(i-1)]:0)-(y?v[4*(i-N)+1]:0)-(z?v[4*(i-N*N)+2]:0);});return d;}
export function rms(d){let s=0;for(const a of d){if(!Number.isFinite(a))throw Error('nonfinite');s+=a*a;}return Math.sqrt(s/d.length);}
export function projectCpu(v,iterations=80){const d=divergence(v);let a=new Float32Array(C),b=new Float32Array(C);
for(let k=0;k<iterations;k++){each((i,x,y,z)=>{let sum=0,n=0;if(x){sum+=a[i-1];n++;}if(x<N-1){sum+=a[i+1];n++;}if(y){sum+=a[i-N];n++;}if(y<N-1){sum+=a[i+N];n++;}if(z){sum+=a[i-N*N];n++;}if(z<N-1){sum+=a[i+N*N];n++;}b[i]=(sum-d[i])/n;});[a,b]=[b,a];}
const out=v.slice();each((i,x,y,z)=>{out[i*4]=x<N-1?v[i*4]-(a[i+1]-a[i]):0;out[i*4+1]=y<N-1?v[i*4+1]-(a[i+N]-a[i]):0;out[i*4+2]=z<N-1?v[i*4+2]-(a[i+N*N]-a[i]):0;});return out;}
const common=`fn xyz(i:u32)->vec3<u32>{return vec3<u32>(i%32u,(i/32u)%32u,i/1024u);}`;
const divCode=common+`
@group(0) @binding(0) var<storage,read> vel:array<vec4<f32>>;
@group(0) @binding(1) var<storage,read_write> div:array<f32>;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3<u32>){let i=id.x;if(i>=32768u){return;}let p=xyz(i);var d=vel[i].x+vel[i].y+vel[i].z;if(p.x>0u){d-=vel[i-1u].x;}if(p.y>0u){d-=vel[i-32u].y;}if(p.z>0u){d-=vel[i-1024u].z;}div[i]=d;}`;
const jacCode=common+`
@group(0) @binding(0) var<storage,read> div:array<f32>;
@group(0) @binding(1) var<storage,read> old:array<f32>;
@group(0) @binding(2) var<storage,read_write> next:array<f32>;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3<u32>){let i=id.x;if(i>=32768u){return;}let p=xyz(i);var s=0.;var n=0.;if(p.x>0u){s+=old[i-1u];n+=1.;}if(p.x<31u){s+=old[i+1u];n+=1.;}if(p.y>0u){s+=old[i-32u];n+=1.;}if(p.y<31u){s+=old[i+32u];n+=1.;}if(p.z>0u){s+=old[i-1024u];n+=1.;}if(p.z<31u){s+=old[i+1024u];n+=1.;}next[i]=(s-div[i])/n;}`;
const projCode=common+`
@group(0) @binding(0) var<storage,read> vel:array<vec4<f32>>;
@group(0) @binding(1) var<storage,read> pressure:array<f32>;
@group(0) @binding(2) var<storage,read_write> result:array<vec4<f32>>;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3<u32>){let i=id.x;if(i>=32768u){return;}let p=xyz(i);var v=vec4<f32>(0);let q=pressure[i];if(p.x<31u){v.x=vel[i].x-(pressure[i+1u]-q);}if(p.y<31u){v.y=vel[i].y-(pressure[i+32u]-q);}if(p.z<31u){v.z=vel[i].z-(pressure[i+1024u]-q);}result[i]=v;}`;
export async function projectGpu(v,iterations=80){
if(!navigator.gpu)throw Error('WebGPU unavailable');const adapter=await navigator.gpu.requestAdapter();if(!adapter)throw Error('No adapter');const device=await adapter.requestDevice(),all=[];
try{const buf=(size,usage)=>{const b=device.createBuffer({size,usage});all.push(b);return b;};const storage=GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_DST|GPUBufferUsage.COPY_SRC;
const vel=buf(C*16,storage),div=buf(C*4,storage),p=[buf(C*4,storage),buf(C*4,storage)],out=buf(C*16,storage),read=buf(C*16,GPUBufferUsage.MAP_READ|GPUBufferUsage.COPY_DST);
device.queue.writeBuffer(vel,0,v);for(const b of p)device.queue.writeBuffer(b,0,new Float32Array(C));
const pipeline=async code=>{const module=device.createShaderModule({code});const info=await module.getCompilationInfo();if(info.messages.some(m=>m.type==='error'))throw Error(info.messages.map(m=>m.message).join(';'));return device.createComputePipelineAsync({layout:'auto',compute:{module,entryPoint:'main'}});};
const [dp,jp,pp]=await Promise.all([pipeline(divCode),pipeline(jacCode),pipeline(projCode)]);
const bind=(pipe,bs)=>device.createBindGroup({layout:pipe.getBindGroupLayout(0),entries:bs.map((buffer,binding)=>({binding,resource:{buffer}}))});
const db=bind(dp,[vel,div]),jb=[bind(jp,[div,p[0],p[1]]),bind(jp,[div,p[1],p[0]])],pb=bind(pp,[vel,p[iterations%2],out]);
const e=device.createCommandEncoder();function dispatch(pipe,b){const pass=e.beginComputePass();pass.setPipeline(pipe);pass.setBindGroup(0,b);pass.dispatchWorkgroups(C/64);pass.end();}
dispatch(dp,db);for(let k=0;k<iterations;k++)dispatch(jp,jb[k%2]);dispatch(pp,pb);e.copyBufferToBuffer(out,0,read,0,C*16);device.queue.submit([e.finish()]);
await read.mapAsync(GPUMapMode.READ);const result=new Float32Array(read.getMappedRange().slice(0));read.unmap();return result;
}finally{all.forEach(b=>b.destroy());device.destroy();}}

// Reuse the verified compute kernels in coupled simulation experiments.
export {divCode,jacCode,projCode};
