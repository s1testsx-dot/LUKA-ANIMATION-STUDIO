import {shots} from './hybrid-pose.mjs';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x)};
const mix=(a,b,t)=>a+(b-a)*t;
const pi=Math.PI;
function ik(a,b,l1,l2,bend){
 const dx=b.x-a.x,dz=b.z-a.z,dist=Math.hypot(dx,dz),d=clamp(dist,Math.abs(l1-l2)+.00001,l1+l2-.00001),ux=dist>1e-9?dx/dist:0,uz=dist>1e-9?dz/dist:-1;
 const t=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-t*t));return {x:a.x+ux*t-uz*h*bend,z:a.z+uz*t+ux*h*bend};
}
function feet(d,total,start,i){
 const side=i?1:-1,base=start+side*.17;
 if(total<1e-8)return {x:base,z:.037,stance:true,angle:0};
 const count=Math.max(2,Math.ceil(total/.43)),step=total/count;let x=base;
 for(let j=i;j<count;j+=2){
  const a=j*step,b=(j+.84)*step;
  const target=j>=count-2?start+total+side*.17:start+(j+1)*step+.14;
  if(d<a)break;if(d>=b){x=target;continue;}
  const u=clamp((d-a)/(b-a));return {x:mix(x,target,ease(u)),z:.037+.16*Math.pow(Math.sin(pi*u),1.5),stance:false,angle:.16*Math.sin(2*pi*u)};
 }
 return {x,z:.037,stance:true,angle:0};
}
export function pose(frame,idx=0){
 frame=clamp(Math.floor(frame),1,3600);const sh=Math.floor((frame-1)/360),u=((frame-1)%360)/359,s=shots[sh],a=s[idx*2],b=s[idx*2+1],mode=s[4+idx],walk=['walk','carry'].includes(mode),x=mix(a[0],b[0],ease(u)),y=mix(a[1],b[1],ease(u)),d=x-a[0],total=b[0]-a[0],amp=walk?Math.min(1,d/.15,(total-d)/.15):0;
 const beat=ease(u/.20)*(1-ease((u-.78)/.22)),phase=d/.86*2*pi,feetWorld=[feet(d,total,a[0],0),feet(d,total,a[0],1)];
 const reach=feetWorld.map((q,i)=>q.z+.032+Math.sqrt(Math.max(0,1.165**2-(q.x-x-(i?1:-1)*.16)**2)));
 const hip=Math.min(1.22+(walk?.008*Math.cos(phase*2)*amp:.005*Math.sin(u*2*pi)),...reach);
 const bob=hip-1.14;
 const legs=feetWorld.map((f,i)=>{let a={x:(i?1:-1)*.16,z:hip},b={x:f.x-x,z:f.z+.032};return {a,b,k:ik(a,b,.59,.59,1),foot:f};});
 let lean=walk?.13*amp:mode==='reach'?.12*beat:mode==='surprise'?-.10*beat:.045*Math.sin(u*2*pi);
 const arms=[-1,1].map((side,i)=>{
 const active=idx===0?i===1:i===0,sw=walk?.16*Math.sin(phase+i*pi)*amp:0;
 let ax=side*.36,az=.88,wx=side*.64+sw,wz=.16+.075*Math.abs(sw);
 if(active){
 const target={ask:[.87,.54],explain:[.93,.69],reach:[1.02,.68],show:[.86,.80],surprise:[.78,1.05],happy:[.83,.73],carry:[.57,.53],look:[.65,.36]}[mode];
 if(target){wx=mix(wx,side*target[0],beat);wz=mix(wz,target[1],beat);}
 }
 if(mode==='surprise'&&!active){wx=mix(wx,side*.78,beat);wz=mix(wz,.94,beat);}
 if(mode==='carry'&&!active){wx=side*.68+sw;wz=.23;}
 const a={x:ax,z:az},b={x:wx,z:wz},dx=b.x-a.x,dz=b.z-a.z,dist=Math.hypot(dx,dz);
 if(dist>.825){b.x=a.x+dx*.825/dist;b.z=a.z+dz*.825/dist;}
 return {a,b,k:ik(a,b,.43,.40,side)};
 });
 return {frame,sh,u,x,y,mode,walk,bob,lean,arms,legs};
}
export function bake(){
 const frames=[...new Set([...Array.from({length:600},(_,i)=>1+i*6),3600,...Array.from({length:9},(_,i)=>(i+1)*360)])].sort((a,b)=>a-b);
 return {fps:60,frames,cast:[frames.map(f=>pose(f,0)),frames.map(f=>pose(f,1))]};
}
export function audit(){
 let n=0,drift=0,maxLegError=0,maxArmError=0,airborne=0;let prev;
 for(let f=1;f<=3600;f++)for(let i=0;i<2;i++){
  const p=pose(f,i);if(!p.legs.some(l=>l.foot.stance))airborne++;
  for(const [j,l] of p.legs.entries()){
   const len=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);maxLegError=Math.max(maxLegError,Math.abs(len(l.a,l.k)-.59),Math.abs(len(l.k,l.b)-.59));
   if(i===0&&p.walk&&prev&&prev.sh===p.sh&&prev.legs[j].foot.stance&&l.foot.stance)drift=Math.max(drift,Math.abs(l.foot.x-prev.legs[j].foot.x));
  }
  for(const a of p.arms){const len=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);maxArmError=Math.max(maxArmError,Math.abs(len(a.a,a.k)-.43),Math.abs(len(a.k,a.b)-.40));}
  if(i===0)prev=p;n++;
 }
 return {samples:n,stanceDrift:drift,maxLegError,maxArmError,airborne};
}
