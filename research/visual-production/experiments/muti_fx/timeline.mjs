// Original Young Blood research prototype. No upstream code or artwork copied.
// Source inspiration: https://github.com/iamtechartist/spell-vfx-pack (MIT).
export const spells=Object.freeze([
{id:'fire',name:'Flame projectile',release:1.1,hit:1.7,end:3.6,color:0xff6824},
{id:'pillar',name:'Flame pillar',release:1.4,hit:1.9,end:4.2,color:0xffa434},
{id:'lightning',name:'Lightning chain',release:1.1,hit:1.25,end:3.0,color:0x98caff},
{id:'earth',name:'Earth spike wave',release:1.0,hit:1.85,end:3.8,color:0xbe9672},
{id:'ice',name:'Frost lances',release:1.3,hit:1.95,end:4.2,color:0x8fe6ff},
{id:'meteor',name:'Falling star',release:1.2,hit:2.4,end:4.6,color:0xff8740},
{id:'orb',name:'Aura missiles',release:1.1,hit:2.1,end:3.8,color:0xb6a0ff},
{id:'blade',name:'Aura blades',release:1.2,hit:2.0,end:4.0,color:0x6bf2cc}
]);
const clamp=x=>Math.max(0,Math.min(1,x));
const lerp=(a,b,t)=>a+(b-a)*t;
const rand=(i,k=0)=>{const v=Math.sin(i*127.1+k*311.7+19.19)*43758.5453;return v-Math.floor(v)};
export function evaluate(id,t){
 const s=spells.find(x=>x.id===id);if(!s)throw Error('unknown spell');t=Math.max(0,Math.min(s.end,Number.isFinite(t)?t:0));
 const balls=[],shards=[],ribbons=[],rings=[];
 const from=[-3,1.15,0],to=[3,1,0],age=t-s.hit;
 const emit=(p,size,alpha=1)=>balls.push({p,size,alpha});
 const ring=(p,size,alpha)=>rings.push({p,size,alpha});
 const shard=(p,size,angle)=>shards.push({p,size,angle});
 const burst=(origin,count,elapsed,life,scale)=>{if(elapsed<0||elapsed>=life)return;for(let i=0;i<count;i++){const a=rand(i,1)*Math.PI*2,v=(.4+rand(i,2)*2.6)*scale;emit([origin[0]+Math.cos(a)*v*elapsed,Math.max(.08,origin[1]+(1+rand(i,3)*2)*elapsed-2.1*elapsed*elapsed),origin[2]+Math.sin(a)*v*elapsed],(.025+rand(i,4)*.085)*(1-clamp(elapsed/life)*.7),1-elapsed/life)}};
 const flight=clamp((t-s.release)/(s.hit-s.release));
 const charge=clamp(t/s.release);
 if(t<s.release){ring([-3,.035,0],.3+charge*.8,charge*.7);for(let i=0;i<18;i++){const a=i*Math.PI*2/18+t*4;emit([-3+Math.cos(a)*(.7-charge*.4),.8+.18*Math.sin(a*2),Math.sin(a)*(.7-charge*.4)],.04+charge*.04,.7)}}
 if(id==='fire'&&t>=s.release&&t<s.hit){const x=lerp(-3,3,flight),y=1.15+Math.sin(flight*Math.PI)*.28;emit([x,y,0],.29);for(let i=1;i<15;i++)emit([x-i*.12,y+Math.sin(i+t*14)*.08,Math.cos(i)*.08],.18*(1-i/17),1-i/16)}
 if(id==='pillar'&&t>=s.release&&age<1.6){ring([3,.04,0],1.2,1-clamp(age/1.6));for(let i=0;i<72;i++){const a=i*2.399+t*3,z=(rand(i,4)-.5)*.9,h=((rand(i,3)+t*1.5)%1)*3.5;emit([3+Math.cos(a)*(.6-h*.09),h, z],.14+rand(i)*.18,.8*(1-h/4))}}
 if(id==='lightning'&&t>=s.release&&age<.55){const tick=Math.floor(t*24);for(let b=0;b<3;b++){const line=[];for(let i=0;i<=16;i++){const q=i/16;line.push([lerp(-3,3,q),lerp(1.15,1,q)+(i===0||i===16?0:(rand(i+b*17,tick)-.5)*1.1),(i===0||i===16?0:(rand(i,tick+b+4)-.5)*.8)])}ribbons.push(line)}}
 if(id==='earth'&&t>=s.release&&age<1.4){for(let i=0;i<12;i++){const a=t-s.release-i*.065;if(a>=0){const h=clamp(a/.18)*(1-clamp((a-1.0)/.8));shard([-2.5+i*.48,.05+h*.65,Math.sin(i*1.2)*.22],[.18,h*1.2,.22],Math.sin(i)*.18)}}}
 if(id==='ice'&&t>=s.release&&age<1.6){ring([3,.035,0],.4+clamp((t-s.release)/.6)*1.5,.65);for(let i=0;i<9;i++){const a=i*Math.PI*2/9,h=clamp((t-s.release-i*.05)/.22)*(1-clamp((age-.65)/.8));if(h>0)shard([3+Math.cos(a)*.8,h*.85,Math.sin(a)*.8],[.16,h*1.7,.16],Math.cos(a)*.3)}}
 if(id==='meteor'&&t>=s.release&&t<s.hit){const p=[lerp(-.5,3,flight),lerp(6,1,flight),0];emit(p,.45);for(let i=1;i<=20;i++)emit([p[0]-i*.07,p[1]+i*.13,0],.30*(1-i/22),1-i/22)}
 if(id==='orb'||id==='blade'){const count=id==='orb'?6:9;for(let i=0;i<count;i++){const a=t-s.release-i*.075;if(a<0||a>.8)continue;const q=clamp(a/.8),p=[lerp(-3,3,q),1.15+Math.sin(q*Math.PI)*(1+i*.08),Math.sin(q*Math.PI)*Math.sin(i*1.9)*1.25];if(id==='orb')emit(p,.13);else shard(p,[.07,.65,.055],-Math.PI/2);const line=[];for(let j=0;j<8;j++){const k=clamp(q-j*.024);line.unshift([lerp(-3,3,k),1.15+Math.sin(k*Math.PI)*(1+i*.08),Math.sin(k*Math.PI)*Math.sin(i*1.9)*1.25])}ribbons.push(line)}}
 if(age>=0){burst(to,id==='meteor'?100:54,age,1.1,id==='meteor'?1.5:1);if(age<.7)ring([3,.04,0],.25+age*3.5,1-age/.7)}
 return {id,t,color:s.color,balls,shards,ribbons,rings,light:age>=0?Math.max(0,1-age*2.4):charge*.12,cues:[{time:s.release,type:'release'},{time:s.hit,type:'impact'}]};
}
