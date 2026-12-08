// LUKA Studio V1.21–1.24 — integer-frame production contract. No external dependencies.
export const FPS=60;
export const CAST=Object.freeze({
 luka:{name:'Luka',height:2.55,width:1.5,kind:'approved 2D rig',palette:['#f4ca8e','#c48a50','#78b7aa']},
 teal:{name:'Teal pedestrian',height:1.95,width:1.3,kind:'approved supporting rig',palette:['#819991','#55766f','#4d3730']},
 amber:{name:'Amber pedestrian',height:1.95,width:1.3,kind:'approved supporting rig',palette:['#b28c65','#88603f','#514b42']},
 none:{name:'Environment only',height:0,width:0,kind:'no character',palette:[]}
});
export const SETS=Object.freeze({
 archive:{name:'Clock archive',description:'Warm wooden archive, brass clocks, glass shelves',from:-1.8,to:1.2,light:'warm'},
 alley:{name:'Lantern passage',description:'Stone paving, shopfronts, glowing lanterns',from:-2.2,to:2.2,light:'twilight'},
 station:{name:'The silent station',description:'Clock above an arched station, platform and distant rails',from:-2.2,to:1.8,light:'cool'},
 tower:{name:'Minute chamber',description:'Astronomical clock, suspended rings and luminous brass',from:-1.7,to:1.2,light:'blue'}
});
export const MOTIONS=Object.freeze({idle:'Idle',walk:'Grounded walk',study:'Examine clue',reach:'Reach toward clue',wonder:'Look up',freeze:'Frozen pose'});
export const CAMERAS=Object.freeze({wide:{name:'Establishing',distance:7.4,height:2.6,focus:1.48,fov:43,pan:.6},medium:{name:'Medium',distance:5.05,height:1.95,focus:1.4,fov:43,pan:.20},close:{name:'Close',distance:3.7,height:1.83,focus:1.82,fov:40,pan:.12},reveal:{name:'Architectural reveal',distance:8.5,height:3.45,focus:2.3,fov:46,pan:1.0}});
export const AUDIO_CUES=Object.freeze({none:'No sound cue',clock:'Clock mechanism',steps:'Footsteps',wind:'Wind ambience',bell:'Tower bell',freeze:'Time suspension',resume:'Time restored',portal:'Dimensional transition'});
const row=(id,name,environment,cast,motion,camera,seconds,th,en,cue='none')=>({id,name,environment,cast,motion,camera,frames:seconds*FPS,th,en,cue});
export const EP02=Object.freeze({version:1,title:'THE MISSING MINUTE',episode:'EP02',fps:FPS,shots:[
 row('s01','A clue in the watch','archive','luka','study','close',6,'เข็มนาฬิกาชี้ไปยังสถานีเก่า...','The watch points to the old station.','clock'),
 row('s02','Through the lantern passage','alley','luka','walk','medium',6,'แต่ทำไมถนนถึงเงียบขนาดนี้?','Why is the street so quiet?','steps'),
 row('s03','The silent station','station','none','idle','reveal',6,'11:47 น. ไม่มีรถไฟขบวนไหนออกเดินทาง','11:47. No train has left.','wind'),
 row('s04','Time is standing still','station','luka','wonder','medium',6,'ที่นี่ถูกหยุดเวลาไว้อีกแล้ว','Time has stopped here too.','freeze'),
 row('s05','The keeper','station','teal','idle','medium',6,'ผู้ดูแลสถานี: นาทีที่หายไปอยู่ในหอนาฬิกา','Keeper: The missing minute is in the tower.','clock'),
 row('s06','Into the minute chamber','tower','luka','walk','wide',6,'ถ้าคืนเวลาหนึ่งนาที ทุกอย่างอาจกลับมา','One minute might restore everything.','steps'),
 row('s07','The locked mechanism','tower','luka','reach','close',6,'นี่คือกลไกที่ล็อกเวลาเอาไว้','This is the mechanism holding time.','portal'),
 row('s08','A single second moves','tower','luka','study','medium',6,'หนึ่งวินาที... เข็มเริ่มเดินแล้ว!','One second... the hand is moving!','resume'),
 row('s09','The bell at 11:48','station','none','idle','reveal',6,'เสียงระฆังดังขึ้น เวลาเดินอีกครั้ง','The bell rings. Time moves again.','bell'),
 row('s10','The borrowed minute','archive','luka','wonder','close',6,'แต่บนกระดาษเขียนว่า “นาทีนี้ถูกยืมไป”','But the note says: “This minute was borrowed.”','clock')
]});
export const newProject=()=>JSON.parse(JSON.stringify(EP02));
const has=(o,k)=>typeof k==='string'&&Object.hasOwn(o,k);
export function validateProject(p){
 if(!p||p.version!==1||p.fps!==FPS||typeof p.title!=='string'||p.title.trim().length<1||p.title.length>100||!Array.isArray(p.shots)||p.shots.length<1||p.shots.length>60)throw Error('Invalid project header or shot count');
 const ids=new Set();let total=0;
 for(const s of p.shots){if(!s||typeof s.id!=='string'||!/^[a-zA-Z0-9_-]{1,40}$/.test(s.id)||ids.has(s.id)||typeof s.name!=='string'||s.name.length<1||s.name.length>100||!has(SETS,s.environment)||!has(CAST,s.cast)||!has(MOTIONS,s.motion)||!has(CAMERAS,s.camera)||!has(AUDIO_CUES,s.cue)||!Number.isInteger(s.frames)||s.frames<30||s.frames>1800||typeof s.th!=='string'||s.th.length>400||typeof s.en!=='string'||s.en.length>400)throw Error('Invalid shot '+(s?.id||'?'));ids.add(s.id);total+=s.frames;}
 if(total>18000)throw Error('Maximum duration is 300 seconds');return total;
}
export function compile(p){const total=validateProject(p);let cursor=0;const shots=p.shots.map((s,i)=>{const start=cursor;cursor+=s.frames;return {...s,index:i,start,end:cursor};});return {total,shots,fps:FPS,title:p.title,episode:p.episode||'EP02'};}
export function clampFrame(frame,total){return Math.max(0,Math.min(total-1,Math.floor(Number.isFinite(frame)?frame:0)));}
export function sample(compiled,frame){frame=clampFrame(frame,compiled.total);const shot=compiled.shots.find(s=>frame>=s.start&&frame<s.end);const local=frame-shot.start,progress=local/Math.max(1,shot.frames-1),set=SETS[shot.environment],camera=CAMERAS[shot.camera],motion=shot.motion;const walk=motion==='walk',distance=walk?(set.to-set.from)*progress:0,x=walk?set.from+distance:0;const strength=walk?Math.min(1,progress*8,(1-progress)*8):0,gesture=motion==='reach'?Math.min(1,progress*4,(1-progress)*4):motion==='study'?.35:0;return {shot,frame,local,seconds:frame/FPS,localSeconds:local/FPS,progress,x,distance,walking:walk,strength,gesture,look:motion==='wonder'?.8:motion==='study'?.12:0,surprise:motion==='wonder'?.28:0,worldTime:motion==='freeze'?0:local/FPS,camera};}
export function cueSheet(p){return compile(p).shots.filter(s=>s.cue!=='none').map(s=>({id:s.id+'-audio',type:s.cue,at:s.start/FPS,end:s.end/FPS,source:'unassigned'}));}
export function srt(p,lang='th'){const ts=f=>{const ms=Math.round(f*1000/FPS);return [Math.floor(ms/3600000),Math.floor(ms/60000)%60,Math.floor(ms/1000)%60].map(x=>String(x).padStart(2,'0')).join(':')+','+String(ms%1000).padStart(3,'0');};return compile(p).shots.filter(s=>s[lang]).map((s,i)=>(i+1)+'\n'+ts(s.start)+' --> '+ts(s.end)+'\n'+s[lang]).join('\n\n')+'\n';}
export function shiftShot(p,index,delta){if(!Number.isInteger(index)||![-1,1].includes(delta)||index<0||index>=p.shots.length)return index;const dest=index+delta;if(dest<0||dest>=p.shots.length)return index;[p.shots[index],p.shots[dest]]=[p.shots[dest],p.shots[index]];return dest;}
export function cloneShot(p,index){if(p.shots.length>=60||!p.shots[index])throw Error('Cannot duplicate shot');const s={...p.shots[index]};let i=1;while(p.shots.some(q=>q.id===s.id+'-copy'+i))i++;s.id=s.id.slice(0,20)+'-copy'+i;while(p.shots.some(q=>q.id===s.id)){i++;s.id=p.shots[index].id.slice(0,20)+'-copy'+i;}s.name=(s.name+' copy').slice(0,100);p.shots.splice(index+1,0,s);try{validateProject(p);}catch(e){p.shots.splice(index+1,1);throw e;}return index+1;}
