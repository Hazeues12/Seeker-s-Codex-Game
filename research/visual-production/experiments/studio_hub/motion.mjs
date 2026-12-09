// Original interface motion utility. No third-party component or shader code.
export function createMotionController({preference=matchMedia('(prefers-reduced-motion: reduce)')}={}){
 const active=new Map();let started=0,finished=0,cancelled=0,skipped=0,disposed=false;
 const tokens=Object.freeze({fast:120,normal:180,enter:240,easing:'cubic-bezier(.2,.75,.25,1)'});
 function cancel(el){const a=active.get(el);if(a){active.delete(el);a.cancel();cancelled++;}}
 function cancelAll(){for(const el of [...active.keys()])cancel(el);}
 function animate(el,frames,{duration=tokens.normal,delay=0}={}){
  cancel(el);
  if(disposed||preference.matches||document.hidden||!el?.isConnected||typeof el.animate!=='function'){skipped++;return null;}
  const a=el.animate(frames,{duration,delay,easing:tokens.easing,fill:'none'});active.set(el,a);started++;
  // Identity check avoids deleting a replacement animation after cancellation.
  a.finished.then(()=>{if(active.get(el)===a){active.delete(el);finished++;}},()=>{if(active.get(el)===a){active.delete(el);cancelled++;}});
  return a;
 }
 function enter(elements,{stagger=24}={}){return [...elements].map((el,i)=>animate(el,[{opacity:.72,transform:'translateY(6px)'},{opacity:1,transform:'translateY(0)'}],{duration:tokens.enter,delay:Math.min(i*stagger,96)}));}
 function preferenceChanged(){if(preference.matches)cancelAll();}
 function visibilityChanged(){if(document.hidden)cancelAll();}
 preference.addEventListener('change',preferenceChanged);document.addEventListener('visibilitychange',visibilityChanged);
 return {tokens,animate,enter,cancel,cancelAll,snapshot:()=>({started,finished,cancelled,skipped,active:active.size,reduced:preference.matches}),dispose(){cancelAll();disposed=true;preference.removeEventListener('change',preferenceChanged);document.removeEventListener('visibilitychange',visibilityChanged);}};
}
