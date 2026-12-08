import {spells,evaluate} from './timeline.mjs';
export const SR=44100;
const profiles={fire:[180,95,.8],pillar:[90,65,1.2],lightning:[850,140,.28],earth:[65,42,.6],ice:[1300,480,.8],meteor:[110,38,1.4],orb:[520,190,.5],blade:[970,340,.7]};
export function renderTrack(id){
 const s=spells.find(x=>x.id===id);if(!s)throw Error('unknown spell');
 const [tone,bass,decay]=profiles[id],n=Math.round(s.end*SR),L=new Float32Array(n),R=new Float32Array(n);
 const cues=evaluate(id,0).cues;let seed=73+spells.indexOf(s)*997,low=0,phase=0;
 for(let i=0;i<n;i++){
  const t=i/SR;seed=(Math.imul(seed,1664525)+1013904223)>>>0;const noise=seed/2147483648-1;low+=.045*(noise-low);
  let charge=0,release=0,impact=0;
  if(t<s.release){const q=t/s.release;phase+=2*Math.PI*(tone*(.35+.65*q))/SR;charge=.085*Math.sin(phase)*Math.sin(Math.PI*q)**1.4;}
  const a=t-s.release,b=t-s.hit;
  if(a>=0&&a<.6){const env=Math.min(1,a/.009)*Math.exp(-a/(id==='lightning'?.065:.18));release=env*(.19*(noise-low)+.13*Math.sin(2*Math.PI*(tone*a- tone*.5*a*a)));}
  if(b>=0){const env=Math.min(1,b/.005)*Math.exp(-b/decay);impact=env*(.35*Math.sin(2*Math.PI*(bass*b+45*(1-Math.exp(-b*20))/20))+.28*low+.08*(noise-low)*Math.exp(-b*12));if(id==='ice'||id==='blade')impact+=env*.09*Math.sin(2*Math.PI*tone*1.73*b);}
  const fade=Math.min(1,t/.025,(s.end-t)/.06);
  L[i]=Math.tanh((charge*.95+release*.78+impact*.5)*1.15)*fade;
  R[i]=Math.tanh((charge*.45+release*.68+impact*.96)*1.15)*fade;
 }
 let peak=0;for(let i=0;i<n;i++)peak=Math.max(peak,Math.abs(L[i]),Math.abs(R[i]));
 if(peak>0)for(let i=0;i<n;i++){L[i]*=.72/peak;R[i]*=.72/peak;}
 return {id,sr:SR,seconds:s.end,L,R,cues};
}
export function wav(track){
 const n=track.L.length,b=new ArrayBuffer(44+n*4),v=new DataView(b);
 const str=(o,s)=>[...s].forEach((c,i)=>v.setUint8(o+i,c.charCodeAt(0)));
 str(0,'RIFF');v.setUint32(4,36+n*4,true);str(8,'WAVE');str(12,'fmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,2,true);v.setUint32(24,track.sr,true);v.setUint32(28,track.sr*4,true);v.setUint16(32,4,true);v.setUint16(34,16,true);str(36,'data');v.setUint32(40,n*4,true);
 for(let i=0;i<n;i++){v.setInt16(44+i*4,Math.round(track.L[i]*32767),true);v.setInt16(46+i*4,Math.round(track.R[i]*32767),true);}return new Uint8Array(b);
}
