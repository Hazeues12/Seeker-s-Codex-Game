import fs from 'node:fs';
import assert from 'node:assert/strict';
import {gzipSync,brotliCompressSync} from 'node:zlib';
import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer';
await Promise.all([MeshoptEncoder.ready,MeshoptDecoder.ready]);
const ext='EXT_meshopt_compression',pad=n=>(4-n%4)%4;
function compress(input,output){
 const original=fs.readFileSync(input);assert.equal(original.toString('ascii',0,4),'glTF');assert.equal(original.readUInt32LE(4),2);
 const jl=original.readUInt32LE(12),json=JSON.parse(original.toString('utf8',20,20+jl));assert.equal(original.readUInt32LE(16),0x4e4f534a);
 const bo=20+jl;assert.equal(original.readUInt32LE(bo+4),0x004e4942);const bin=original.subarray(bo+8,bo+8+original.readUInt32LE(bo));
 assert.equal(json.buffers.length,1);assert(!json.extensionsUsed?.includes(ext));
 const parts=[];let offset=0,compressed=0,verifiedBytes=0;
 const append=b=>{const start=offset;parts.push(b,Buffer.alloc(pad(b.length)));offset+=b.length+pad(b.length);return start;};
 const indexAccessors=new Set((json.meshes||[]).flatMap(m=>m.primitives.map(p=>p.indices).filter(x=>x!==undefined)));
 const sizes={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4},counts={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT2:4,MAT3:9,MAT4:16};
 for(const [i,v] of json.bufferViews.entries()){
  assert.equal(v.buffer,0);
  const data=bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);assert.equal(data.length,v.byteLength);
  const acc=(json.accessors||[]).map((a,j)=>({a,j})).filter(x=>x.a.bufferView===i);
  const indexed=acc.some(x=>indexAccessors.has(x.j));
  let stride=v.byteStride??(acc.length===1?sizes[acc[0].a.componentType]*counts[acc[0].a.type]:4);
  const mode=indexed?'INDICES':'ATTRIBUTES';
  const isImage=(json.images||[]).some(im=>im.bufferView===i);
  const eligible=!isImage&&acc.length>0&&data.length%stride===0&&stride>0&&(indexed?[2,4].includes(stride):stride%4===0&&stride<=256);
  if(eligible){
   const count=data.length/stride,enc=Buffer.from(MeshoptEncoder.encodeGltfBuffer(data,count,stride,mode));
   const decoded=new Uint8Array(data.length);MeshoptDecoder.decodeGltfBuffer(decoded,count,stride,enc,mode,'NONE');
   assert(Buffer.from(decoded).equals(data),'Lossless roundtrip failed for '+i);
   if(enc.length+pad(enc.length)<data.length){const p=append(enc);v.buffer=1;v.extensions={...v.extensions,[ext]:{buffer:0,byteOffset:p,byteLength:enc.length,byteStride:stride,count,mode,filter:'NONE'}};compressed++;verifiedBytes+=data.length;continue;}
  }
  v.byteOffset=append(data);verifiedBytes+=data.length;
 }
 assert(compressed>0);
 json.buffers=[{byteLength:offset},{byteLength:bin.length,extensions:{[ext]:{fallback:true}}}];
 json.extensionsUsed=[...(json.extensionsUsed||[]),ext];json.extensionsRequired=[...(json.extensionsRequired||[]),ext];
 const j=Buffer.from(JSON.stringify(json)),jp=Buffer.concat([j,Buffer.alloc(pad(j.length),0x20)]),b=Buffer.concat(parts);
 const header=Buffer.alloc(20),bh=Buffer.alloc(8);header.write('glTF');header.writeUInt32LE(2,4);header.writeUInt32LE(28+jp.length+b.length,8);header.writeUInt32LE(jp.length,12);header.writeUInt32LE(0x4e4f534a,16);bh.writeUInt32LE(b.length,0);bh.writeUInt32LE(0x004e4942,4);
 const result=Buffer.concat([header,jp,bh,b]);fs.writeFileSync(output,result);
 return {asset:input.split('/').at(-1),original:original.length,compressed:result.length,gzipOriginal:gzipSync(original).length,gzipCompressed:gzipSync(result).length,brotliOriginal:brotliCompressSync(original).length,brotliCompressed:brotliCompressSync(result).length,compressedViews:compressed,verifiedBytes};
}
const root=process.argv[2],names=['character','shop','residence','workshop'];const results=names.map(n=>compress(root+'/'+n+'.glb',root+'/'+n+'-meshopt.glb'));
fs.writeFileSync(root+'/compression.json',JSON.stringify(results,null,2));console.log('MESHOPT_ROUNDTRIP_PASS',JSON.stringify(results));
