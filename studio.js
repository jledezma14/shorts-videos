import * as THREE from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
// 3D studio toolkit for 1080x1920 Shorts. See README.md; speaker.html is a full worked example.
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {THREE,RoundedBoxGeometry};
export const W=1080,H=1920,PI=Math.PI;
export const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,eio=k=>{k=cl(k);return k<.5?4*k**3:1-(-2*k+2)**3/2},eo=k=>1-(1-cl(k))**3,eback=k=>{k=cl(k)-1;return k*k*(2.7*k+1.7)+1};
let seed=7;export const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
export const L=await (await fetch('/lines.json')).json(); // [{text,start,voice,dur,end}] made by mix.py
export const T=i=>L[i].start, DUR=L.at(-1).end;
await document.fonts.load('60px P');
const SC=+(new URLSearchParams(location.search).get('scale')||1);
export function noise(w,h,f,rep){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),d=x.createImageData(w,h);for(let j=0;j<h;j++)for(let i=0;i<w;i++){const v=f(i,j);const k=4*(j*w+i);d.data[k]=d.data[k+1]=d.data[k+2]=v;d.data[k+3]=255}x.putImageData(d,0,0);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...rep);t.anisotropy=8;return t}
export const paper=noise(256,256,()=>110+rnd()*80,[10,3]),grain=noise(256,256,()=>100+rnd()*60,[8,4]);const rows=[...Array(256)].map(()=>90+rnd()*90),brushed=noise(64,256,(i,j)=>rows[j],[1,1]);
export const M=(c,m,ro,o={})=>new THREE.MeshPhysicalMaterial({color:c,metalness:m,roughness:ro,side:2,...o});

// a solid of revolution you can slice open like a cake: closed [radius,y] profile spun around Y; set(angle) opens it
export class Part{constructor(p,m,par,c0=PI/2+.32){this.c0=c0;this.p=p;this.par=par;this.b=new THREE.Mesh(new THREE.BufferGeometry(),m);this.c=[0,1].map(()=>new THREE.Mesh(new THREE.BufferGeometry(),m));for(const x of [this.b,...this.c]){x.castShadow=x.receiveShadow=true;par.add(x)}this.o=-1}
set(o,force){if(o===this.o&&!force)return;this.o=o;const v=this.p.map(a=>new THREE.Vector2(...a));v.push(v[0].clone());this.b.geometry.dispose();
 // flat-ish edges: split the profile into segments when angular
 this.b.geometry=new THREE.LatheGeometry(v,this.seg||120,this.c0+o/2,2*PI-o);if(!this.smooth){const g=this.b.geometry.toNonIndexed();g.computeVertexNormals();
  // smooth around the axis, hard across the profile
  const P=g.attributes.position,N=g.attributes.normal,a=new THREE.Vector3(),n=new THREE.Vector3();for(let i=0;i<P.count;i+=3){let nr=0,ny=0;let fx=0,fz=0;for(let j=0;j<3;j++){fx+=P.getX(i+j);fz+=P.getZ(i+j)}const fl=Math.hypot(fx,fz)||1;n.fromBufferAttribute(N,i);nr=(n.x*fx+n.z*fz)/fl;ny=n.y;const q=Math.hypot(nr,ny)||1;for(let j=0;j<3;j++){const x=P.getX(i+j),z=P.getZ(i+j),h=Math.hypot(x,z)||1e-6;N.setXYZ(i+j,x/h*nr/q,ny/q,z/h*nr/q)}}this.b.geometry=g}
 const sh=new THREE.ShapeGeometry(new THREE.Shape(this.p.map(a=>new THREE.Vector2(...a))));this.c.forEach((m,i)=>{m.visible=o>.01;m.geometry=sh;m.rotation.y=(i?this.c0-o/2:this.c0+o/2)-PI/2})}}

const o2=document.createElement('canvas');o2.width=W;o2.height=H;const x=o2.getContext('2d');document.body.append(o2);
export const ctx=x; // 2D overlay context (1080x1920), draw on it only from the overlay callback
export function studio({bg=['#0a1422','#1d3a5c','#08101b'],accent='#ffd166',floor='#0c1726',floorY=-2.35,fog='#14263c',fov=32,bloom=.32,keys}={}){
const r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(Math.round(W*SC),Math.round(H*SC));r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.05;
const S=new THREE.Scene();
{const g=document.createElement('canvas');g.width=64;g.height=512;const x=g.getContext('2d'),q=x.createLinearGradient(0,0,0,512);bg.forEach((c,i)=>q.addColorStop(i/(bg.length-1),c));x.fillStyle=q;x.fillRect(0,0,64,512);const t=new THREE.CanvasTexture(g);t.colorSpace=THREE.SRGBColorSpace;S.background=t;}
{const e=new THREE.Scene();e.background=new THREE.Color('#0c1a2c');const box=(c,i,p,s)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(...s),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(...p);m.lookAt(0,0,0);e.add(m)};
box('#dfeaff',5,[-2,3,9],[6,4]);box('#fff1dd',9,[5,6,5],[5,3]);box('#bfe4ff',5,[-7,2,3],[2,7]);box('#ffb066',5,[6,-1,-5],[2,6]);box('#ffffff',3,[0,8,-2],[8,2]);box('#4cc9f0',2,[-3,-5,5],[6,1.5]);S.environment=new THREE.PMREMGenerator(r).fromScene(e,.02).texture;S.environmentIntensity=.8;}
const key=new THREE.DirectionalLight('#fff0dc',2.6);key.position.set(5,6,6);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-4,right:4,top:4,bottom:-4,near:1,far:20});key.shadow.radius=5;key.shadow.bias=-.0006;key.shadow.normalBias=.02;S.add(key);
const rim=new THREE.DirectionalLight('#4cc9f0',.7);rim.position.set(-5,2,-4);S.add(rim);const fill=new THREE.DirectionalLight('#dbe8ff',1.5);fill.position.set(-2,2,9);S.add(fill);
const fl=new THREE.Mesh(new THREE.PlaneGeometry(60,60),new THREE.MeshStandardMaterial({color:floor,roughness:.62,metalness:0,envMapIntensity:.35}));fl.rotation.x=-PI/2;fl.position.y=floorY;fl.receiveShadow=true;S.add(fl);S.fog=new THREE.Fog(fog,11,26);
const cam=new THREE.PerspectiveCamera(fov,W/H,.1,80);
const comp=new EffectComposer(r,new THREE.WebGLRenderTarget(r.domElement.width,r.domElement.height,{type:THREE.HalfFloatType,samples:4}));comp.addPass(new RenderPass(S,cam));
const bl=new UnrealBloomPass(new THREE.Vector2(W/4,H/4),bloom,.55,.92);bl.setSize=(f=>function(w,h){f.call(this,w/2,h/2)})(bl.setSize);comp.addPass(bl);comp.addPass(new OutputPass());
function camAt(t){const K=keys;let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1]||a,k=eio((t-a[0])/((b[0]-a[0])||1));const f=j=>new THREE.Vector3(...[0,1,2].map(n=>mix(a[j][n],b[j][n],k)));cam.position.copy(f(1));cam.position.y+=.05*Math.sin(t*.9);cam.lookAt(f(2))}
const project=(obj,a,b,c)=>{const v=obj.localToWorld(new THREE.Vector3(a,b,c)).project(cam);return[(v.x*.5+.5)*W,(-v.y*.5+.5)*H]};
// update(t,n): move the 3D things. overlay(t,n): 2D labels. n = current line
function start(update,overlay){window.frame=t=>{let n=L.findIndex(l=>t<l.end);if(n<0)n=L.length-1;update(t,n);camAt(t);comp.render();x.imageSmoothingQuality='high';x.drawImage(r.domElement,0,0,W,H);
const g=x.createLinearGradient(0,0,0,620);g.addColorStop(0,'rgba(5,10,18,.62)');g.addColorStop(1,'rgba(5,10,18,0)');x.fillStyle=g;x.fillRect(0,0,W,620);
S.updateMatrixWorld();cam.updateMatrixWorld();if(overlay)overlay(t,n);caption(L[n],n,t,accent);return o2.toDataURL('image/jpeg',.93).slice(23)};window.DUR=DUR;window.STARTS=L.map(l=>[l.start,l.end]);window.ready=1}
return{r,S,cam,key,rim,fill,floor:fl,project,start}}
// label pill at (lx,ly) with a line that draws on from the 3D point (px,py); k 0..1 = progress
export function pill(txt,px,py,lx,ly,k,col){if(k<=0)return;x.globalAlpha=cl(k*1.5);x.strokeStyle=col;x.lineWidth=5;x.lineCap='round';x.beginPath();x.moveTo(px,py);x.lineTo(mix(px,lx,eo(k)),mix(py,ly,eo(k)));x.stroke();x.fillStyle=col;x.beginPath();x.arc(px,py,10,0,7);x.fill();if(k>.45){const q=eo((k-.45)/.55);x.globalAlpha=q;x.font='42px P';const w=x.measureText(txt).width+64;x.fillStyle='rgba(9,16,30,.9)';x.beginPath();x.roundRect(lx-w/2,ly-40,w,80,40);x.fill();x.strokeStyle=col;x.lineWidth=3;x.stroke();x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';x.fillText(txt,lx,ly+3)}x.globalAlpha=1}
// time window helper: fades in over .6 s after a, out before b
export const win=(t,a,b)=>Math.min(cl((t-a)/.6),cl((b-t)/.25));
export function badge(txt,cx,cy,col,k=1,size=64){if(k<=0)return;x.globalAlpha=cl(k);x.font=size+'px P';x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';x.strokeStyle='#08101d';x.lineWidth=12;x.strokeText(txt,cx,cy);x.fillStyle=col;x.fillText(txt,cx,cy);x.globalAlpha=1}
// end pill: follow('Follow How It Actually Works',k)
export function follow(txt,k,y=1560,col='#ffd166'){if(k<=0)return;x.globalAlpha=cl(k);x.font='42px P';x.textAlign='center';x.textBaseline='middle';const w=x.measureText(txt).width+90;x.fillStyle='rgba(9,16,30,.92)';x.beginPath();x.roundRect(W/2-w/2,y-46,w,92,46);x.fill();x.strokeStyle=col;x.lineWidth=4;x.stroke();x.fillStyle='#fff';x.fillText(txt,W/2,y+3);x.globalAlpha=1}
function caption(l,i,t,accent='#ffd166'){const sz=i?62:76,ws=l.text.split(' ');x.font=sz+'px P';const sw=x.measureText(' ').width,tot=ws.reduce((a,w)=>a+w.length+1,0);let ac=0;const lines=[[]];let lw=0;for(const w of ws){const ww=x.measureText(w).width,st=l.voice+l.dur*ac/tot;ac+=w.length+1;if(lw+ww>900&&lines.at(-1).length){lines.push([]);lw=0}lines.at(-1).push({w,ww,st,en:l.voice+l.dur*ac/tot});lw+=ww+sw}
 const fade=i===L.length-1?1:cl((l.end-t)/.12);let y=330-(lines.length-1)*sz*.62;x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';for(const ln of lines){let X=W/2-(ln.reduce((a,b)=>a+b.ww,0)+sw*(ln.length-1))/2;for(const b of ln){const k=i===0?1:eo((t-b.st+.08)/.18);if(k>0){x.save();x.globalAlpha=k*fade;x.translate(X+b.ww/2,y);const s=mix(.75,1,k);x.scale(s,s);x.strokeStyle='#08101d';x.lineWidth=14;x.strokeText(b.w,0,0);x.fillStyle=t>=b.st&&t<b.en?accent:'#fff';x.fillText(b.w,0,0);x.restore()}X+=b.ww+sw}y+=sz*1.24}}
