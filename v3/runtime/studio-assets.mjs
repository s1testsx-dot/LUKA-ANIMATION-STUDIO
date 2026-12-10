// V1.21–1.23. Reusable code-only assets. Luka's drawing and joint solver derived from approved V1.19.9.
// Three.js is supplied by the host, not downloaded by this module.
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

function texture(T,w,h,paint){const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;const ctx=canvas.getContext('2d');if(!ctx)throw Error('Canvas 2D unavailable');paint(ctx,w,h);const tex=new T.CanvasTexture(canvas);tex.colorSpace=T.SRGBColorSpace;return tex;}
function lightingAt(style){return style==='warm'?{cool:.015,warm:.14,back:.10}:style==='twilight'?{cool:.09,warm:.075,back:.12}:style==='cool'?{cool:.15,warm:.035,back:.09}:{cool:.20,warm:.045,back:.12};}
function tint(ctx,w,h,style){const l=lightingAt(style);ctx.save();ctx.globalCompositeOperation='source-atop';const c=ctx.createLinearGradient(w,0,w*.3,h);c.addColorStop(0,'rgba(132,211,255,'+l.cool+')');c.addColorStop(1,'rgba(132,211,255,0)');ctx.fillStyle=c;ctx.fillRect(0,0,w,h);const g=ctx.createLinearGradient(0,0,w,h);g.addColorStop(0,'rgba(255,208,144,'+l.warm+')');g.addColorStop(.60,'rgba(255,208,144,0)');g.addColorStop(1,'rgba(28,37,60,'+l.back+')');ctx.fillStyle=g;ctx.fillRect(0,0,w,h);ctx.restore();}
export function createCharacter(T,id){
 if(!['luka','teal','amber'].includes(id))throw Error('Unknown cast '+id);
 const isLuka=id==='luka',w=isLuka?512:256,h=isLuka?768:384,canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;const a=canvas.getContext('2d');if(!a)throw Error('Canvas 2D unavailable');const ct=new T.CanvasTexture(canvas);ct.colorSpace=T.SRGBColorSpace;ct.minFilter=T.LinearFilter;ct.magFilter=T.LinearFilter;
 const height=isLuka?2.55:1.95,width=isLuka?1.5:1.30,foot=isLuka?720:356;
 const mesh=new T.Mesh(new T.PlaneGeometry(width,height).translate(0,(foot/h-.5)*height,0),new T.MeshBasicMaterial({map:ct,transparent:true,alphaTest:.035,side:T.DoubleSide,depthWrite:true,toneMapped:false}));
 const group=new T.Group();group.add(mesh);
 const shadowTex=texture(T,96,96,(ctx,w,h)=>{const g=ctx.createRadialGradient(w/2,h/2,1,w/2,h/2,w/2);g.addColorStop(0,'rgba(15,17,23,.48)');g.addColorStop(.5,'rgba(15,17,23,.22)');g.addColorStop(1,'rgba(15,17,23,0)');ctx.fillStyle=g;ctx.fillRect(0,0,w,h);});
 const shadow=new T.Mesh(new T.PlaneGeometry(width*1.25,.65),new T.MeshBasicMaterial({map:shadowTex,transparent:true,depthWrite:false,toneMapped:false}));shadow.rotation.x=-Math.PI/2;shadow.position.y=.008;group.add(shadow);mesh.position.y=.025;
 let currentStyle='warm',currentMotion='idle';
 function worldTime(t){return t}function openingWindAmount(t){return currentStyle==='twilight'?.20:0}
 function actingAt(t){const studying=currentMotion==='study'?1:0,wonder=currentMotion==='wonder'?1:0;const phase=((t+1.7)%3.8+3.8)%3.8;return {curious:.22,alert:wonder*.35,resolve:0,gaze:studying?-.60:.12,lid:phase<.12?.16+.84*smooth01(phase/.12):1,study:studying,wonder,scan:0};}
 function characterLighting(){return lightingAt(currentStyle);}
 function applyCharacterLighting(ctx){tint(ctx,512,768,currentStyle);}
 function draw(t,walking=true,distance=0,dir=1,lookUp=0,gesture=0,strength=1,surprise=0){
 a.clearRect(0,0,512,768);a.lineCap='round';a.lineJoin='round';
 const ink='#28252a',{phase,amp,bob,lean,swing}=bodyPose(t,walking,distance,strength,gesture);
 a.save();if(dir<0){a.translate(512,0);a.scale(-1,1)}
 function line(p,w=13,col=ink){a.strokeStyle=col;a.lineWidth=w;a.beginPath();a.moveTo(...p[0]);for(const v of p.slice(1))a.lineTo(...v);a.stroke()}
 function shape(points,fill,w=12){a.fillStyle=fill;a.strokeStyle=ink;a.lineWidth=w;a.beginPath();a.moveTo(...points[0]);for(const v of points.slice(1))a.lineTo(...v);a.closePath();a.fill();a.stroke()}
 function limb(hip,offset,back){
 const foot=gaitFoot(distance,offset,amp,hip),hx=hip+lean,hy=464+bob,fx=foot.x,fy=foot.y-7;
 const knee=softKnee(hx,hy,fx,fy,groundPixel-foot.y,15);a.strokeStyle=back?'#42373a':ink;a.lineWidth=13;a.beginPath();a.moveTo(hx,hy);a.lineTo(knee.x,knee.y);a.lineTo(fx,fy);a.stroke();
 shape([[fx-11,fy-4],[fx+9,fy-4],[fx+24,fy+3],[fx+23,foot.y-3],[fx-11,foot.y-3]],'#eee3d1',6);
 }
 limb(232,.5,true);limb(280,0,false);
 a.save();a.translate(lean,bob);
 // Back arm: opposing swing, wrist follows the shoulder.
 const backArm=lukaArmPose(-1,swing,0,surprise);line([[backArm.root.x,backArm.root.y],[backArm.elbow.x,backArm.elbow.y],[backArm.hand.x,backArm.hand.y]],13,ink);a.fillStyle=ink;a.beginPath();a.arc(backArm.hand.x,backArm.hand.y,9,0,Math.PI*2);a.fill();
 const coat=a.createLinearGradient(185,310,321,476);coat.addColorStop(0,'#f4ca8e');coat.addColorStop(1,'#c48a50');
 a.fillStyle=coat;a.strokeStyle=ink;a.lineWidth=12;a.beginPath();a.moveTo(219,303);a.quadraticCurveTo(187,318,182,384);a.quadraticCurveTo(172,449,214,470);a.quadraticCurveTo(266,488,304,462);a.quadraticCurveTo(324,403,311,344);a.quadraticCurveTo(304,313,284,304);a.closePath();a.fill();a.stroke();
 line([[254,326],[247,457]],5,'#815536');for(const y of [373,406,439]){a.fillStyle='#80553a';a.beginPath();a.arc(268,y,4,0,Math.PI*2);a.fill()}
 // Front arm and hand. Gesture is separate from locomotion.
 const frontArm=lukaArmPose(1,swing,gesture);line([[frontArm.root.x,frontArm.root.y],[frontArm.elbow.x,frontArm.elbow.y],[frontArm.hand.x,frontArm.hand.y]],13,ink);a.fillStyle=ink;a.beginPath();a.arc(frontArm.hand.x,frontArm.hand.y,9,0,Math.PI*2);a.fill();
 // Signature teal scarf and trailing end.
 a.fillStyle='#78b7aa';a.strokeStyle=ink;a.lineWidth=10;a.beginPath();a.ellipse(250,305,52,20,-.12,0,Math.PI*2);a.fill();a.stroke();
 const gust=t<10?openingWindAmount(worldTime(t)):0;const flutter=amp*7*Math.sin(phase*2)+gesture*4+surprise*(8+7*Math.sin(t*7))+gust*(13+8*Math.sin(worldTime(t)*8));
 a.fillStyle='#66a99d';a.strokeStyle=ink;a.lineWidth=8;a.beginPath();a.moveTo(277,303);a.quadraticCurveTo(316+gust*15,303-gust*8,330+flutter+gust*15,347-gust*28);a.lineTo(301+flutter+gust*15,350-gust*25);a.quadraticCurveTo(297,325,288,321);a.closePath();a.fill();a.stroke();
 const acting=actingAt(t);a.save();a.translate(256,193);a.rotate((-0.025*amp*Math.sin(phase))-.035*gesture+.08*surprise+.05*acting.curious-.055*acting.resolve+.035*acting.scan-.052*acting.study);
 const face=a.createRadialGradient(-35,-48,15,0,5,128);face.addColorStop(0,'#fffbed');face.addColorStop(1,'#e9dfd2');
 a.fillStyle=face;a.strokeStyle=ink;a.lineWidth=12;a.beginPath();a.ellipse(0,0,121,111,0,0,Math.PI*2);a.fill();a.stroke();
 a.fillStyle='#80513b';a.beginPath();a.moveTo(-119,-18);a.quadraticCurveTo(-112,-105,-32,-108);a.lineTo(-18,-130);a.lineTo(0,-110);a.lineTo(32,-124);a.lineTo(36,-105);a.quadraticCurveTo(112,-99,120,-19);a.quadraticCurveTo(52,-68,-26,-62);a.lineTo(-83,-43);a.closePath();a.fill();a.stroke();
 line([[31,-93],[61,-83],[79,-67]],5,'#bc825d');
 const blush=a.createRadialGradient(-45,34,1,-45,34,23);blush.addColorStop(0,'#eab1a48c');blush.addColorStop(1,'#eab1a400');a.fillStyle=blush;a.fillRect(-70,10,50,50);
 const eyeY=8-lookUp*11+Math.max(0,-acting.gaze)*12+acting.study*5,eyeX=acting.gaze*13-surprise*5;
 const open=Math.min(1,Math.max(surprise*.65,acting.alert)+acting.wonder*.15),lid=acting.lid*(1-.15*acting.study);
 a.fillStyle=ink;for(const x of [-19,49]){a.beginPath();a.ellipse(x+eyeX,eyeY,8+open*2.4,Math.max(1.5,(14+open*7-acting.resolve*3)*lid),0,0,Math.PI*2);a.fill();if(lid>.65){a.fillStyle='#fff7e6';a.beginPath();a.arc(x+eyeX-2,eyeY-4,1.8+open*.5,0,Math.PI*2);a.fill();a.fillStyle=ink;}}
 const brow=lookUp*9+open*13;
 line([[-34,-17-brow-acting.curious*5],[-8,-22-brow+acting.resolve*7]],7);line([[36,-22-brow+acting.resolve*7],[62,-17-brow+acting.curious*2]],7);
 a.strokeStyle=ink;a.lineWidth=6;a.beginPath();
 const mouthOpen=smooth01(open/.7),smile=(1-mouthOpen)*(1-.7*acting.study)*(1-.5*acting.curious);const mouthHalf=15-8*mouthOpen-3*acting.study,mouthHeight=.7+10*mouthOpen;a.moveTo(24-mouthHalf,44);a.quadraticCurveTo(24,44+10*smile-mouthHeight,24+mouthHalf,44-3*acting.resolve);a.quadraticCurveTo(24,44+10*smile+mouthHeight,24-mouthHalf,44);a.stroke();
 a.restore();a.restore();a.restore();applyCharacterLighting(a,t);ct.needsUpdate=true;
}

 function extraFeet(distance,offset,strength=1){const f=straightStep(distance,offset,.64,256/1.30,strength,8);return {x:f.dx,y:356-f.lift,stance:f.stance};}
function extraRig(distance,strength=1){const phase=distance/.64*Math.PI*2,swing=Math.sin(phase)*strength,legs=[],arms=[],support=[extraFeet(distance,0,strength),extraFeet(distance,.5,strength)].find(f=>f.stance),bob=129-Math.sqrt(129*129-support.x*support.x);for(const side of [-1,1]){const hip=128+side*12,foot=extraFeet(distance,side===-1?.5:0,strength);const knee=softKnee(hip,220+bob,hip+foot.x,foot.y-7,356-foot.y,8);legs.push({root:[hip,220+bob],joint:[knee.x,knee.y],end:[hip+foot.x,foot.y-7],foot});const shoulder=128+side*27,angle=side*(.13+swing*.30),armLength=40,elbow=[shoulder+Math.sin(angle)*armLength,151+bob+Math.cos(angle)*armLength],wrist=[elbow[0]+Math.sin(angle+side*.21)*armLength,elbow[1]+Math.cos(angle+side*.21)*armLength];arms.push({root:[shoulder,151+bob],joint:elbow,end:wrist});}return {bob,legs,arms};}
function drawStreetExtra(k,distance,p=0,strength=1){const a=k.ctx,pose=extraRig(distance,strength),ink='#29252c';
 a.clearRect(0,0,256,384);a.save();if(k.dir<0){a.translate(256,0);a.scale(-1,1);}a.lineCap='round';a.lineJoin='round';
 function path(points,fill,w=5){a.beginPath();a.moveTo(...points[0]);for(const pt of points.slice(1))a.lineTo(...pt);a.closePath();a.fillStyle=fill;a.fill();a.strokeStyle=ink;a.lineWidth=w;a.stroke();}
 function line(points,col,w){a.beginPath();a.moveTo(...points[0]);for(const pt of points.slice(1))a.lineTo(...pt);a.strokeStyle=col;a.lineWidth=w;a.stroke();}
 for(const leg of pose.legs){const [x,y]=leg.end;line([leg.root,leg.joint,leg.end],ink,8);path([[x-7,y-3],[x+5,y-3],[x+13,y+3],[x+12,y+5],[x-8,y+5]],'#ded6c8',4);}
 function arm(limb){line([limb.root,limb.joint,limb.end],ink,8);a.fillStyle='#e7dac4';a.beginPath();a.arc(...limb.end,4.5,0,Math.PI*2);a.fill();a.strokeStyle=ink;a.lineWidth=2;a.stroke();}
 arm(pose.arms[0]);a.save();a.translate(0,pose.bob);
 const coat=a.createLinearGradient(94,138,160,222);coat.addColorStop(0,k.coatLight);coat.addColorStop(1,k.coat);
 path([[107,139],[145,139],[155,166],[151,223],[105,223],[101,166]],coat,6);
 path([[111,144],[137,151],[128,167]],'#bda98a',3);line([[128,170],[128,216]],'#403d40',2);
 const face=a.createRadialGradient(107,67,5,128,96,55);face.addColorStop(0,'#f8ead3');face.addColorStop(1,'#cbbfb2');a.fillStyle=face;a.strokeStyle=ink;a.lineWidth=6;a.beginPath();a.ellipse(128,91,51,47,0,0,Math.PI*2);a.fill();a.stroke();
 a.fillStyle=k.hair;a.beginPath();a.moveTo(78,88);a.quadraticCurveTo(75,43,116,41);a.quadraticCurveTo(158,25,179,75);a.lineTo(163,67);a.lineTo(130,64);a.lineTo(98,82);a.lineTo(88,100);a.closePath();a.fill();a.stroke();
 a.fillStyle=ink;for(const x of [122,150]){a.beginPath();a.ellipse(x,91,3.6,6.5,0,0,Math.PI*2);a.fill();}line([[116,80],[125,78]],ink,2.5);line([[145,78],[154,80]],ink,2.5);line([[132,109],[141,111],[148,107]],ink,2.6);a.restore();arm(pose.arms[1]);a.restore();
 const light=characterLighting(p);a.save();a.globalCompositeOperation='source-atop';const shade=a.createLinearGradient(10,30,240,360);shade.addColorStop(0,'rgba(255,218,165,'+(light.warm*.70)+')');shade.addColorStop(.42,'rgba(0,0,0,0)');shade.addColorStop(1,'rgba(39,52,69,.16)');a.fillStyle=shade;a.fillRect(0,0,256,384);const cool=a.createLinearGradient(256,20,65,340);cool.addColorStop(0,'rgba(132,211,255,'+(light.cool*.72)+')');cool.addColorStop(1,'rgba(132,211,255,0)');a.fillStyle=cool;a.fillRect(0,0,256,384);a.restore();k.tex.needsUpdate=true;
}

 const watch=new T.Group(),watchGeo=[],watchMats=[];group.add(watch);watch.visible=false;function watchPart(geo,material,x,y,z){watchGeo.push(geo);watchMats.push(material);const m=new T.Mesh(geo,material);m.position.set(x,y,z);watch.add(m);return m;}
 if(isLuka){const brass=()=>new T.MeshStandardMaterial({color:0xc7a15d,metalness:.67,roughness:.36});watchPart(new T.CylinderGeometry(.113,.113,.045,32),brass(),0,0,0).rotation.x=Math.PI/2;watchPart(new T.CircleGeometry(.092,32),new T.MeshBasicMaterial({color:0xe9ddc5}),0,0,.025);watchPart(new T.BoxGeometry(.014,.064,.009),new T.MeshBasicMaterial({color:0x3a302c}),0,.021,.031).rotation.z=.8;watchPart(new T.TorusGeometry(.028,.007,6,20),brass(),0,.139,0);}
 const extra={ctx:a,tex:ct,dir:1,coatLight:id==='teal'?'#819991':'#b28c65',coat:id==='teal'?'#55766f':'#88603f',hair:id==='teal'?'#4d3730':'#514b42'};
 function pose(state,style){currentStyle=style;currentMotion=state.shot.motion;group.position.set(state.x,.01,.48);group.rotation.y=0;
 if(isLuka){draw(state.worldTime,state.walking,state.distance,1,state.look,state.gesture,state.strength,state.surprise);watch.visible=['study','reach'].includes(currentMotion);const wrist=wristPose(state.worldTime,state.walking,state.distance,state.strength,state.gesture);watch.position.set((wrist.x-256)*rigWidth/512+.105,.025+(groundPixel-wrist.y)*rigHeight/768,.035);}
 else drawStreetExtra(extra,state.distance,state.worldTime,state.strength);
 }
 return {group,mesh,texture:ct,pose,height,width,dispose(){group.removeFromParent();mesh.geometry.dispose();mesh.material.dispose();ct.dispose();shadow.geometry.dispose();shadow.material.dispose();shadowTex.dispose();for(const g of watchGeo)g.dispose();for(const m of watchMats)m.dispose();}};
}
function seeded(seed){let n=seed>>>0;return ()=>{n=(Math.imul(1664525,n)+1013904223)>>>0;return n/4294967296};}
export function createSet(T,id){
 const schemes={archive:{bg:0x42332c,fog:0x695748,sky:0xffdfb8,ground:0x71615a,wall:0x947c61,accent:0xffc784,style:'warm'},alley:{bg:0x5c7084,fog:0x71879c,sky:0xffdfb2,ground:0x6e7275,wall:0x887b75,accent:0xffc17a,style:'twilight'},station:{bg:0x344351,fog:0x5e758b,sky:0xd3e6f3,ground:0x7d8790,wall:0x667688,accent:0xffdcab,style:'cool'},tower:{bg:0x101d31,fog:0x304762,sky:0x9fd4ff,ground:0x455268,wall:0x415875,accent:0xe8c17c,style:'blue'}};
 const p=schemes[id];if(!p)throw Error('Unknown set '+id);const scene=new T.Scene();scene.background=new T.Color(p.bg);scene.fog=new T.Fog(p.fog,13,34);const rand=seeded(233+id.length*17);const textures=[],mats=[],geos=[],clocks=[],rings=[],glows=[];
 function tex(w,h,fn){const t=texture(T,w,h,fn);textures.push(t);return t;}
 function mat(color,opts={}){const m=new T.MeshStandardMaterial({color,roughness:.78,...opts});mats.push(m);return m;}
 function basic(color,opts={}){const m=new T.MeshBasicMaterial({color,...opts});mats.push(m);return m;}
 function mesh(geo,m,x,y,z,parent=scene){geos.push(geo);const o=new T.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;parent.add(o);return o;}
 function box(w,h,d,x,y,z,m,parent){return mesh(new T.BoxGeometry(w,h,d),m,x,y,z,parent);}
 function cyl(r,h,x,y,z,m,parent){return mesh(new T.CylinderGeometry(r,r,h,24),m,x,y,z,parent);}
 const hemi=new T.HemisphereLight(p.sky,0x354257,2.1);scene.add(hemi);const key=new T.DirectionalLight(id==='tower'?0xc0e7ff:0xffdfb7,3.05);key.position.set(-4,7,5);key.castShadow=true;key.shadow.mapSize.set(1024,1024);Object.assign(key.shadow.camera,{left:-8,right:8,top:8,bottom:-8,near:.1,far:25});key.shadow.camera.updateProjectionMatrix();key.shadow.normalBias=.03;key.shadow.bias=-.0002;key.shadow.radius=3;scene.add(key);const fill=new T.DirectionalLight(0x89b4ed,.85);fill.position.set(7,3,-1);scene.add(fill);
 const stoneTex=tex(512,512,(a,w,h)=>{a.fillStyle='#807b76';a.fillRect(0,0,w,h);const bw=128,bh=id==='archive'?256:96;for(let y=0;y<h;y+=bh)for(let x=-bw;x<w;x+=bw){let c=105+Math.floor(rand()*36);a.fillStyle='rgb('+c+','+(c-3)+','+(c-8)+')';a.fillRect(x+(y/bh%2)*bw/2+3,y+3,bw-5,bh-5);}for(let i=0;i<10000;i++){a.fillStyle=i%2?'#ffffff12':'#00000018';a.fillRect(rand()*w,rand()*h,2,2);}});
 stoneTex.wrapS=stoneTex.wrapT=T.RepeatWrapping;stoneTex.repeat.set(9,8);
 const floor=mat(p.ground,{map:stoneTex,bumpMap:stoneTex,bumpScale:.018});const wall=mat(p.wall),dark=mat(0x313a44),trim=mat(id==='archive'?0x9e7952:0x8f9aa4),gold=mat(0xb9945d,{metalness:.65,roughness:.34}),glass=mat(0x394e60,{metalness:.24,roughness:.25}),wood=mat(0x72523c),paper=mat(0xd7c49e),warm=basic(p.accent);
 box(24,.22,20,0,-.11,-4,floor);
 function label(text,x,y,z,w=2,h=.45){const t=tex(512,128,(a,W,H)=>{a.fillStyle='#233b47';a.fillRect(0,0,W,H);a.strokeStyle='#c3a472';a.lineWidth=5;a.strokeRect(8,8,W-16,H-16);a.fillStyle='#e9d8b4';a.font='bold 39px Georgia,serif';a.textAlign='center';a.textBaseline='middle';a.fillText(text,W/2,H/2,W-30);});const m=basic(0xffffff,{map:t});return mesh(new T.PlaneGeometry(w,h),m,x,y,z);}
 function lamp(x,y,z){const g=new T.Group();g.position.set(x,y,z);scene.add(g);box(.055,.40,.055,0,.30,0,dark,g);box(.39,.07,.39,0,.13,0,dark,g);box(.30,.33,.30,0,-.04,0,warm,g);for(const X of [-.17,.17])for(const Z of [-.17,.17])box(.035,.40,.035,X,-.035,Z,dark,g);box(.39,.075,.39,0,-.24,0,dark,g);const l=new T.PointLight(p.accent,14,4.5,2);l.position.set(x,y-.02,z+.05);scene.add(l);glows.push(l);}
 function clock(x,y,z,r,index=0){const g=new T.Group();g.position.set(x,y,z);scene.add(g);mesh(new T.CylinderGeometry(r,r,.13,64),gold,0,0,0,g).rotation.x=Math.PI/2;mesh(new T.CircleGeometry(r*.87,64),paper,0,0,.075,g);for(let j=0;j<12;j++){const q=j*TAU/12;const m=box(r*.043,r*.115,.023,Math.sin(q)*r*.72,Math.cos(q)*r*.72,.087,dark,g);m.rotation.z=-q;}
 for(const len of [.48,.69]){const hand=new T.Group();hand.position.z=.13;g.add(hand);box(r*.045,r*len,.025,0,r*len/2,0,dark,hand);clocks.push({hand,len,index});}return g;}
 function pilaster(x,z,h=5){box(.23,h,.36,x,h/2,z,trim);box(.44,.16,.49,x,.10,z,trim);box(.46,.19,.52,x,h-.12,z,trim);}
 function arch(x,y,z,w,h){box(w,h,.24,x,y+h/2,z,glass);for(const side of [-1,1])box(.12,h+.14,.32,x+side*w/2,y+h/2,z+.05,trim);box(w+.22,.14,.36,x,y+.05,z+.05,trim);const radius=w/2;const ring=mesh(new T.TorusGeometry(radius,.07,8,40,Math.PI),trim,x,y+h,z+.19);box(.075,h,.28,x,y+h/2,z+.20,trim);box(w,.065,.28,x,y+h*.56,z+.20,trim);return ring;}
 if(id==='archive'){
 box(18,6,.35,0,3,-3.1,wall);box(18,.23,.50,0,5.56,-2.85,wood);box(18,.20,.54,0,.11,-2.85,wood);
 for(const x of [-6,-3,0,3,6]){pilaster(x,-2.83,5.5);if(x!==6){const bx=x+1.5;box(2.6,3.7,.45,bx,2,-2.64,wood);box(2.35,3.45,.45,bx,2.03,-2.39,dark);for(let j=0;j<5;j++){const y=.45+j*.66;box(2.5,.09,.65,bx,y,-2.19,wood);for(let k=0;k<11;k++){let h=.23+rand()*.34;box(.12+rand()*.07,h,.22,bx-1.05+k*.20,y+h/2+.05,-1.99,mat([0xa98658,0x667d79,0x775449,0x9b9c83][k%4]));}}}}
 clock(0,4.5,-2.53,.64);lamp(-2.65,3.9,-1.84);lamp(2.65,3.9,-1.84);label('THE CLOCK ARCHIVE',0,5.1,-2.75,3.3,.48);
 }else if(id==='alley'){
 for(let i=-3;i<=3;i++){const x=i*3.5,h=4.5+(i%3+3)%3*.65;box(3.35,h,3.4,x,h/2,-4.6,mat([0x9a7f67,0x6c7c83,0xa39279][(i+3)%3]));box(3.55,.17,3.65,x,h,-4.6,trim);pilaster(x-1.55,-2.87,h);arch(x,1.12,-2.78,1.65,1.70);arch(x,3.15,-2.78,1.40,1.05);box(3.1,.14,.7,x,2.98,-2.69,trim);lamp(x+1.16,2.45,-2.35);if(i%2===0)label(['CLOCKS','TEA ROOM','BOOKS'][(i+4)%3],x,3,-2.24,1.75,.42);}
 for(let i=-4;i<=4;i++){const x=i*2.8;box(1.7,.03,.08,x,.012,-.95,trim);}for(let i=0;i<12;i++){const h=3+rand()*5;box(2.4,h,3,-17+i*3,h/2,-10,mat(0x536779));}
 }else if(id==='station'){
 box(22,6,.35,0,3,-3.4,wall);for(const x of [-8,-4,0,4,8]){pilaster(x,-3.08,5.5);if(x!==8){arch(x+2,.5,-3.02,2.7,2.85);box(3.7,.16,.65,x+2,4.68,-2.96,trim);}}box(22,.20,.7,0,5.4,-3.04,trim);
 clock(0,4.65,-2.62,.80);label('THE SILENT STATION',0,5.85,-3.12,3.75,.47);lamp(-2.5,3.45,-2.15);lamp(2.5,3.45,-2.15);
 for(const x of [-5.6,5.6]){box(1.65,.14,.45,x,.55,-1.38,wood);for(const side of [-1,1])box(.10,.55,.35,x+side*.65,.275,-1.38,dark);box(1.65,.42,.10,x,.86,-1.58,wood);}
 // Far track decoration, behind the walking corridor.
 for(const z of [-6.5,-7.4])box(24,.11,.06,0,.04,z,gold);for(let x=-11;x<=11;x+=.55)box(.18,.05,1.35,x,.02,-6.95,wood);
 }else{
 box(20,8,.35,0,4,-3.6,wall);for(const x of [-6,-3,0,3,6]){pilaster(x,-3.27,7.5);if(x!==6)arch(x+1.5,1.2,-3.15,1.8,3.65);}
 clock(0,4.3,-2.92,1.72);label('THE MINUTE CHAMBER',0,6.75,-3.15,4,.48);
 for(let i=0;i<3;i++){const ring=mesh(new T.TorusGeometry(1.85+i*.29,.035,8,90),gold,0,4.3,-2.55+i*.08);rings.push(ring);}
 for(const x of [-2.7,2.7]){lamp(x,2.8,-1.9);cyl(.32,1.2,x,.60,-1.85,gold);const o=mesh(new T.OctahedronGeometry(.27),basic(0xb7e5ff),x,1.48,-1.85);rings.push(o);}
 }
 // Ground-level path stays free of furniture; all large set props are behind z=-1.2.
 function update(t,shot,progress){const minute=shot.cue==='bell'||shot.id==='s10'?48:47;const active=shot.cue==='resume';for(const q of clocks){const hand=q.len>.6?-(minute+(active?progress:0))*TAU/60:-(11+minute/60)*TAU/12;q.hand.rotation.z=hand+(id==='archive'&&shot.id!=='s10'?t*.025:0);}
 for(let i=0;i<rings.length;i++){rings[i].rotation.z=t*(i%2?-.18:.12);if(i<3)rings[i].rotation.y=.15*Math.sin(t*.7+i);}
 for(let i=0;i<glows.length;i++)glows[i].intensity=14+1.1*Math.sin(t*1.8+i);}
 return {scene,style:p.style,update,dispose(){for(const g of geos)g.dispose();for(const m of mats)m.dispose();for(const t of textures)t.dispose();}};
}
