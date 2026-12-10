const TAU=Math.PI*2;
const smooth01=v=>{v=Math.max(0,Math.min(1,v));return v*v*(3-2*v)};
const rigWidth=1.5,rigHeight=2.55,groundPixel=720;
function straightStep(distance,offset,cycle,pixels,amp,lift){const phase=((distance/cycle+offset)%1+1)%1,span=cycle*pixels*.5;let dx,y=0;if(phase<.5){dx=span*.5-phase*cycle*pixels;}else{const u=(phase-.5)*2,u2=u*u,u3=u2*u,m=-span;dx=(2*u3-3*u2+1)*(-span*.5)+(u3-2*u2+u)*m+(-2*u3+3*u2)*(span*.5)+(u3-u2)*m;y=lift*Math.sin(Math.PI*u)**2;}return {dx:dx*amp,lift:y*amp,stance:phase<.5};}
// V1.19.9: gentle articulated 2D joints, keeping the existing foot trajectory.
function softJoint(ax,ay,bx,by,degrees,side=1){const dx=bx-ax,dy=by-ay,d=Math.hypot(dx,dy),offset=.5*Math.tan(degrees*Math.PI/360)*side;return {x:(ax+bx)*.5+dy*offset,y:(ay+by)*.5-dx*offset};}
function softKnee(ax,ay,bx,by,lift,maxLift){const amount=Math.max(0,Math.min(1,lift/maxLift));return softJoint(ax,ay,bx,by,9+9*amount,1);}
function lukaArmPose(side,swing,gesture=0,surprise=0){const sx=256+side*63,sy=332,angle=side*(.17+.38*swing),bend=side*.21,L=70;
 const elbow={x:sx+Math.sin(angle)*L,y:sy+Math.cos(angle)*L},hand={x:elbow.x+Math.sin(angle+bend)*L,y:elbow.y+Math.cos(angle+bend)*L};
 // Preserve the established reach contact at full gesture and share it with the watch.
 const blend=side>0?smooth01(gesture/.35):smooth01(surprise);
 if(blend>0){const tx=side>0?331+swing*65+gesture*60:179-swing*66-surprise*46,ty=side>0?438-gesture*130:438-surprise*105;hand.x+=(tx-hand.x)*blend;hand.y+=(ty-hand.y)*blend;const joint=softJoint(sx,sy,hand.x,hand.y,14+10*blend,-side);elbow.x=joint.x;elbow.y=joint.y;}
 return {root:{x:sx,y:sy},elbow,hand};
}
function gaitFoot(distance,offset,strength,hip){const k=straightStep(distance,offset,.78,512/rigWidth,strength,15);return {x:hip+k.dx,y:groundPixel-k.lift,stance:k.stance};}
function bodyPose(t,walking,distance,strength,gesture=0){const phase=distance/.78*Math.PI*2,amp=walking?strength:0,lean=0;const support=[gaitFoot(distance,0,amp,0),gaitFoot(distance,.5,amp,0)].find(f=>f.stance)||{x:0};const bob=249-Math.sqrt(249*249-support.x*support.x);return {phase,amp,bob,lean,swing:Math.sin(phase)*amp};}
function wristPose(t,walking,distance,strength,gesture){const k=bodyPose(t,walking,distance,strength,gesture),hand=lukaArmPose(1,k.swing,gesture).hand;return {x:hand.x+k.lean,y:hand.y+k.bob};}


export {straightStep,softJoint,softKnee,lukaArmPose,gaitFoot,bodyPose,wristPose};
