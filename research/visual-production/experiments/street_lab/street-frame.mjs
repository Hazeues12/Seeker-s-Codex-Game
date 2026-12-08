// Independent implementation inspired by the supplied build-japanese-driving-towns guide.
// Input: densely sampled polyline in metres, [x,y,z]. Distance is 3D arc length.
// Positive side is right (+X for +Z heading); heading yaw uses +Z as forward.
export function makeStreet(points,{crossfall=0}={}){
 if(!Array.isArray(points)||points.length<2||!Number.isFinite(crossfall))throw Error('Invalid street');
 const p=points.map(v=>{if(!Array.isArray(v)||v.length!==3||!v.every(Number.isFinite))throw Error('Invalid point');return [...v];});
 const segments=[];let length=0;
 for(let i=1;i<p.length;i++){const a=p[i-1],b=p[i],dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],h=Math.hypot(dx,dz),l=Math.hypot(h,dy);if(h<1e-7)throw Error('Repeated or vertical road segment');segments.push({a,b,start:length,length:l,dx,dy,dz,h});length+=l;}
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
 function at(distance,side=0,elevation=0){
  if(![distance,side,elevation].every(Number.isFinite))throw Error('Nonfinite placement');
  const s=clamp(distance,0,length);let lo=0,hi=segments.length-1;
  while(lo<hi){const m=(lo+hi)>>1;if(s>segments[m].start+segments[m].length)lo=m+1;else hi=m;}
  const g=segments[lo],u=clamp((s-g.start)/g.length,0,1),fx=g.dx/g.h,fz=g.dz/g.h;
  return {distance:s,side,position:[g.a[0]+g.dx*u+fz*side,g.a[1]+g.dy*u+side*crossfall+elevation,g.a[2]+g.dz*u-fx*side],yaw:Math.atan2(fx,fz),grade:g.dy/g.h,tangent:[fx,0,fz],right:[fz,0,-fx]};
 }
 function nearest(x,z){
  if(!Number.isFinite(x)||!Number.isFinite(z))throw Error('Nonfinite query');
  let best=null;
  for(const g of segments){const u=clamp(((x-g.a[0])*g.dx+(z-g.a[2])*g.dz)/(g.h*g.h),0,1),px=g.a[0]+g.dx*u,pz=g.a[2]+g.dz*u,d2=(x-px)**2+(z-pz)**2;
   if(!best||d2<best.d2){const side=(x-px)*g.dz/g.h-(z-pz)*g.dx/g.h;best={d2,distance:g.start+u*g.length,side,height:g.a[1]+u*g.dy+side*crossfall};}
  }return best;
 }
 return {length,at,nearest,roadHeight:(x,z)=>nearest(x,z).height};
}
// C1-continuous closed route for a generic port/shopping/hillside design study.
// Catmull-Rom samples are metre coordinates, not canon geography.
export function sampleLoop(nodes,subdivisions=32){
 if(nodes.length<4||!Number.isInteger(subdivisions)||subdivisions<2)throw Error('Invalid loop');
 const out=[],n=nodes.length;
 for(let i=0;i<n;i++){const a=nodes[(i+n-1)%n],b=nodes[i],c=nodes[(i+1)%n],d=nodes[(i+2)%n];for(let j=0;j<subdivisions;j++){const t=j/subdivisions,t2=t*t,t3=t2*t;out.push(b.map((v,k)=>.5*((2*v)+(-a[k]+c[k])*t+(2*a[k]-5*v+4*c[k]-d[k])*t2+(-a[k]+3*v-3*c[k]+d[k])*t3)));}}
 out.push([...out[0]]);return out;
}
export const speedMetresPerSecond=kmh=>kmh/3.6;
export const readingDistance=(kmh,seconds)=>speedMetresPerSecond(kmh)*seconds;
