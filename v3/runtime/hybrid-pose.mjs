import {bodyPose,gaitFoot,softKnee,lukaArmPose,softJoint} from './approved-pose.mjs';
export const FPS=60;
export const shots=[
 [[-4,-.35],[-4,-.35],[-8,1],[-8,1],'idle','idle'],
 [[-2.4,-.35],[.5,-.35],[-8,1],[-8,1],'walk','idle'],
 [[1.8,.5],[1.8,.5],[4,.55],[4,.55],'ask','explain'],
 [[-5,-.5],[-5,-.5],[-7,-.5],[-7,-.5],'idle','idle'],
 [[43.2,.4],[43.2,.4],[46.6,.4],[46.6,.4],'look','explain'],
 [[43.95,.9],[43.95,.9],[46.2,.8],[46.2,.8],'reach','look'],
 [[43.6,.5],[43.6,.5],[46.2,.5],[46.2,.5],'show','surprise'],
 [[.3,.45],[2.35,.45],[4.2,.7],[4.2,.7],'carry','look'],
 [[2.4,1.3],[2.4,1.3],[4.5,1],[4.5,1],'show','surprise'],
 [[1,.1],[1,.1],[3.1,.1],[3.1,.1],'happy','happy']
];
const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
export function sample(frame,idx=0){
 frame=Math.max(1,Math.min(3600,Math.floor(frame)));const sh=Math.floor((frame-1)/360),u=((frame-1)%360)/359,s=shots[sh],a=s[idx*2],b=s[idx*2+1],mode=s[4+idx],walk=mode==='walk'||mode==='carry',x=a[0]+(b[0]-a[0])*ease(u),y=a[1]+(b[1]-a[1])*ease(u),d=Math.abs(x-a[0]),amp=walk?Math.min(1,d/.18,Math.abs(b[0]-a[0]-d)/.18):0,ge=ease(u/.2)*(1-ease((u-.76)/.24));
 const k=bodyPose(u*6,walk,d,amp),legs=[],arms=[];
 for(const side of [-1,1]){
  const h=256+side*24,f=gaitFoot(d,side<0?.5:0,amp,h),root={x:h,y:464+k.bob},end={x:f.x,y:f.y-7},joint=softKnee(root.x,root.y,end.x,end.y,720-f.y,15);
  legs.push({root,joint,end,foot:f});
  const active=idx===0?side>0:side<0,gest=active&&['ask','explain','show','reach','carry','happy'].includes(mode)?(.13+.22*ge):0,surprise=active&&mode==='surprise'?ge:0;
  const arm=lukaArmPose(side,k.swing,side>0?gest:0,side<0?Math.max(gest*2,surprise):0);arms.push(arm);
 }
 return {frame,sh,u,x,y,mode,walk,amp,bob:k.bob,lean:(walk?.12:0)*amp+(mode==='reach'?.10:0)*ge,swing:k.swing,legs,arms};
}
export function bake(){const frames=[...new Set([...Array.from({length:600},(_,i)=>1+i*6),3600,...Array.from({length:9},(_,i)=>(i+1)*360)])].sort((a,b)=>a-b);return {fps:60,frames,cast:[frames.map(f=>sample(f,0)),frames.map(f=>sample(f,1))]};}
