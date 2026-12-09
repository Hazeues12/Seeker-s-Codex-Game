import fs from 'node:fs';
import assert from 'node:assert/strict';
import {PNG} from 'pngjs';
const dir=process.argv[2];fs.mkdirSync(dir,{recursive:true});
const N=512,fract=x=>x-Math.floor(x),clamp=x=>Math.max(0,Math.min(1,x)),mix=(a,b,t)=>a+(b-a)*t,smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
function hash(x,y,s=0){return fract(Math.sin(x*127.1+y*311.7+s*19.19)*43758.5453)}
function noise(u,v,k,s=0){let x=u*k,y=v*k,i=Math.floor(x),j=Math.floor(y),a=fract(x),b=fract(y);a=a*a*(3-2*a);b=b*b*(3-2*b);const h=(x,y)=>hash((x%k+k)%k,(y%k+k)%k,s);return mix(mix(h(i,j),h(i+1,j),a),mix(h(i,j+1),h(i+1,j+1),a),b)}
const configs={stone:{meters:2,base:[.43,.46,.48]},wood:{meters:2,base:[.40,.26,.17]},roof:{meters:2,base:[.24,.31,.37]}};
function evaluate(kind,u,v){
 u=fract(u);v=fract(v);const n=noise(u,v,8),fine=noise(u,v,128,3),w=noise(u,v,32,5),wet=smooth(.38,.72,noise(u,v,8,6)*.8+noise(u,v,32,4)*.2);
 if(kind==='stone'){const row=Math.floor(v*6),x=fract(u*4+(row%2)*.5),y=fract(v*6),edge=Math.min(x,1-x,y,1-y),bevel=smooth(.018,.085,edge),tile=hash(Math.floor(u*4+(row%2)*.5)%4,row,2);const h=.18+.52*bevel+.07*fine+.08*w;return {h,c:configs.stone.base.map(c=>clamp(c*(.48+.52*bevel)*(.83+.22*tile)+.08*(n-.5)+.04*(fine-.5))),r:mix(.86,.65,bevel)+.08*(w-.5),wet:wet*bevel};}
 if(kind==='wood'){const x=fract(u*5),edge=Math.min(x,1-x),bevel=smooth(.012,.045,edge),grain=.5+.5*Math.sin((u*48+.22*Math.sin(v*Math.PI*4)+.18*n)*Math.PI*2);const h=.30+.35*bevel+.045*grain+.025*fine;return {h,c:configs.wood.base.map(c=>clamp(c*(.55+.45*bevel)*(.79+.25*grain+.14*n))),r:.72+.12*w,wet:wet*.6};}
 const x=fract(u*8),y=fract(v*5),ridge=Math.sin(x*Math.PI),overlap=smooth(.02,.16,y),h=.18+.44*ridge+.13*overlap+.02*fine;return {h,c:configs.roof.base.map(c=>clamp(c*(.65+.35*ridge)*(.78+.22*overlap)+.06*(n-.5))),r:.67+.15*w,wet:wet*.8};
}
const report=[];
for(const [name,config] of Object.entries(configs)){
 const pngs=Object.fromEntries(['base','normal','roughness','wet','height'].map(k=>[k,new PNG({width:N,height:N})]));
 const write=(k,i,r,g=r,b=r)=>{const d=pngs[k].data;d[i]=Math.round(clamp(r)*255);d[i+1]=Math.round(clamp(g)*255);d[i+2]=Math.round(clamp(b)*255);d[i+3]=255};
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N,v=y/N,i=4*(y*N+x),q=evaluate(name,u,v);const dx=(evaluate(name,u+1/N,v).h-evaluate(name,u-1/N,v).h)*4,dy=(evaluate(name,u,v+1/N).h-evaluate(name,u,v-1/N).h)*4,len=Math.hypot(dx,dy,1);
 write('base',i,...q.c);write('normal',i,.5-.5*dx/len,.5+.5*dy/len,.5+.5/len);write('roughness',i,q.r);write('wet',i,q.wet);write('height',i,q.h);}
 let bytes=0;for(const [k,p] of Object.entries(pngs)){const b=PNG.sync.write(p);fs.writeFileSync(dir+'/'+name+'-'+k+'.png',b);bytes+=b.length;}
 let seam=0;for(let i=0;i<128;i++){const t=i/128;for(const [a,b] of [[evaluate(name,0,t),evaluate(name,1,t)],[evaluate(name,t,0),evaluate(name,t,1)]])seam=Math.max(seam,Math.abs(a.h-b.h),Math.abs(a.r-b.r),Math.abs(a.wet-b.wet),...a.c.map((x,j)=>Math.abs(x-b.c[j])));}assert(seam<1e-9);
 report.push({name,size:N,meters:config.meters,maps:Object.keys(pngs),bytes,seam});}
fs.writeFileSync(dir+'/manifest.json',JSON.stringify(report,null,2));console.log('MATERIAL_BAKE_PASS',JSON.stringify(report));
