// Run: node studio-tests.mjs
import assert from 'node:assert/strict';
import * as C from './studio-core.mjs';
import {createCharacter,createSet} from './studio-assets.mjs';
const p=C.newProject(),compiled=C.compile(p);
assert.equal(compiled.total,3600);assert.equal(compiled.shots.length,10);
for(let i=0;i<compiled.total;i++){const s=C.sample(compiled,i);assert.equal(s.frame,i);assert.ok(s.local>=0&&s.local<s.shot.frames&&Number.isFinite(s.x));}
for(const s of compiled.shots){assert.equal(C.sample(compiled,s.start).shot.id,s.id);assert.equal(C.sample(compiled,s.end-1).shot.id,s.id);}
assert.equal(C.cueSheet(p).length,10);assert.ok(C.srt(p,'th').includes('00:01:00,000'));
const bad=C.newProject();bad.shots[0].frames=0;assert.throws(()=>C.validateProject(bad));const copy=C.newProject();C.cloneShot(copy,0);C.shiftShot(copy,1,1);assert.equal(C.compile(copy).total,3960);
// Canvas/Three.js API test doubles: exercise source-level scene construction and pose updates.
// These do not render pixels, prove GPU support, or listen to audio.
const gradient={addColorStop(){}},methods=new Set(['save','restore','clearRect','fillRect','strokeRect','beginPath','moveTo','lineTo','closePath','stroke','fill','arc','ellipse','quadraticCurveTo','translate','scale','rotate','fillText','strokeText']);
const ctx=new Proxy({createRadialGradient:()=>gradient,createLinearGradient:()=>gradient},{get(t,k){if(k in t)return t[k];if(methods.has(k))return ()=>{};}});
globalThis.document={createElement(tag){assert.equal(tag,'canvas');return {width:0,height:0,getContext:()=>ctx};}};
class Vec{constructor(){this.x=this.y=this.z=0;}set(x,y,z){Object.assign(this,{x,y,z});return this;}setScalar(x){return this.set(x,x,x);}}
class Obj{constructor(g,m){this.geometry=g;this.material=m;this.position=new Vec();this.rotation=new Vec();this.scale=new Vec();this.children=[];this.parent=null;this.visible=true;}add(o){o.removeFromParent();this.children.push(o);o.parent=this;}removeFromParent(){if(this.parent){this.parent.children=this.parent.children.filter(x=>x!==this);this.parent=null;}}}
class Geo{constructor(...p){assert.ok(p.every(x=>typeof x!=='number'||Number.isFinite(x)));}translate(){return this;}dispose(){}}
class Mat{constructor(p){Object.assign(this,p);}dispose(){}}
class Light extends Obj{constructor(...p){super();this.intensity=p[1];this.shadow={mapSize:{set(){}},camera:{updateProjectionMatrix(){}}};}}
class Tex{constructor(){this.repeat={set(){}};}dispose(){}}
const T={Scene:Obj,Group:Obj,Mesh:Obj,MeshStandardMaterial:Mat,MeshBasicMaterial:Mat,CanvasTexture:Tex,Color:class{},Fog:class{},HemisphereLight:Light,DirectionalLight:Light,PointLight:Light,PlaneGeometry:Geo,BoxGeometry:Geo,CylinderGeometry:Geo,CircleGeometry:Geo,TorusGeometry:Geo,OctahedronGeometry:Geo,DoubleSide:2,LinearFilter:1,RepeatWrapping:1,SRGBColorSpace:'srgb'};
const sets=new Map(Object.keys(C.SETS).map(k=>[k,createSet(T,k)])),cast=new Map(Object.keys(C.CAST).filter(x=>x!=='none').map(k=>[k,createCharacter(T,k)]));
for(let i=0;i<compiled.total;i+=3){const s=C.sample(compiled,i),env=sets.get(s.shot.environment);env.update(s.worldTime,s.shot,s.progress);const ch=cast.get(s.shot.cast);if(ch){ch.pose(s,env.style);env.scene.add(ch.group);}}
for(const e of sets.values())e.dispose();for(const e of cast.values())e.dispose();delete globalThis.document;
console.log('PASS: 3600 timeline frames, 20 shot boundaries, 1200 mocked pose/scene updates, four set builders and three character builders. GPU, browser export and audio listening NOT TESTED.');
