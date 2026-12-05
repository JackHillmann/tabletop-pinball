<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
(function(){
const STL = __STL_JSON__, CTR = __CTR__;
const $ = id => document.getElementById(id);
const C = {wood:0xc9a978, hole:0x2b2b2b, red:0xa3192e, gold:0xd4a017, white:0xf3f1ea, steel:0xb9c0c7, dark:0x2a2d31, blue:0x4f86c6, green:0x3f9a5c, copper:0xb87333};
const CFG = __CFG__;
const PARTS = CFG.PARTS, STEPS = CFG.STEPS;
const view=$('viewer'), renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2)); view.prepend(renderer.domElement);
const scene=new THREE.Scene(), camera=new THREE.PerspectiveCamera(35,1,1,5000);
const controls=new THREE.OrbitControls(camera,renderer.domElement); controls.enableDamping=true;
scene.add(new THREE.HemisphereLight(0xffffff,0x80868d,.8)); const sun=new THREE.DirectionalLight(0xffffff,.55); sun.position.set(200,400,300); scene.add(sun);
const sun2=new THREE.DirectionalLight(0xffffff,.35); sun2.position.set(-200,-300,-200); scene.add(sun2);
const flipG=new THREE.Group(); scene.add(flipG);
const root=new THREE.Group(); root.rotation.x=-Math.PI/2; root.position.set(-CTR[0],0,CTR[1]); flipG.add(root);
function parseSTL(b64){const bin=atob(b64),buf=new ArrayBuffer(bin.length),u8=new Uint8Array(buf);for(let i=0;i<bin.length;i++)u8[i]=bin.charCodeAt(i);
  const dv=new DataView(buf),n=dv.getUint32(80,true),pos=new Float32Array(n*9);let o=84;
  for(let i=0;i<n;i++){o+=12;for(let k=0;k<9;k++){pos[i*9+k]=dv.getFloat32(o,true);o+=4;}o+=2;}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.computeVertexNormals();return g;}
const meshes={};
for(const [n,cn] of Object.entries(PARTS)){const c=C[cn];const g=parseSTL(STL[n]);const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:c,roughness:.6,metalness:c===C.steel?.6:.05,emissive:0xff3344,emissiveIntensity:0,side:THREE.DoubleSide}));
  meshes[n]=m;root.add(m);}
const lbls=CFG.LABELS.map(([t,p,z])=>{const d=document.createElement('div');d.className='lbl';d.textContent=t;view.appendChild(d);return [d,p,z];});
const VIEWS={}; for(const [k,p] of Object.entries(CFG.VIEWS)) VIEWS[k]=Array.isArray(p)?{p:p,t:[0,k==='under'?-20:0,0]}:{p:p.p,t:p.t};   // {p,t}: own target
let step=0, fireT=-1, tween=null, flipCur=0, flipTarget=0, dropT=1;
function setCam(v){const V=VIEWS[v],p=new THREE.Vector3(...V.p),t=new THREE.Vector3(...V.t);
  if(matchMedia('(prefers-reduced-motion: reduce)').matches){camera.position.copy(p);controls.target.copy(t);return;}
  tween={t0:performance.now(),p0:camera.position.clone(),q0:controls.target.clone(),p1:p,q1:t};}
const dots=$('dots'); STEPS.forEach((s,i)=>{const b=document.createElement('button');b.textContent=i+1;b.title=s.title;b.onclick=()=>{step=i;show();};dots.appendChild(b);});
function show(){
  const s=STEPS[step]; const seen=new Set(['pf','holes'].concat(CFG.PRE));
  if(step===0) s.show.forEach(n=>seen.add(n)); else STEPS.slice(1,step+1).forEach(x=>{if(!x.bench)(x.show||[]).forEach(n=>seen.add(n));});
  if(s.bench){seen.clear();['pf','holes'].concat(CFG.PRE,s.show).forEach(n=>seen.add(n));}
  for(const [n,m] of Object.entries(meshes)){m.visible=seen.has(n);m.material.emissiveIntensity=(s.hi||[]).includes(n)?.35:0;m.position.set(0,0,0);}
  if(s.bench) for(const [n,z] of Object.entries(CFG.BENCH)) if(meshes[n]) meshes[n].position.z=z;
  $('num').textContent='Step '+(step+1)+' of '+STEPS.length; $('title').textContent=s.title; $('text').innerHTML=s.t;
  $('prev').disabled=step===0; $('next').disabled=step===STEPS.length-1; $('fire').hidden=!s.fire;
  [...dots.children].forEach((b,i)=>{if(i===step)b.setAttribute('aria-current','step');else b.removeAttribute('aria-current');});
  flipTarget=s.flip?Math.PI:0; $('sideTag').textContent=s.tag?s.tag:s.flip?'UNDERSIDE (board flipped, left edge on your right)':(s.bench?'AT THE BENCH':'TOP OF THE PLAYFIELD');
  lbls.forEach(([d])=>d.hidden=!s.labels);
  dropT=s.drop?0:1; setCam(s.view); fireT=-1;
  try{history.replaceState(null,'','#'+(step+1));}catch(e){}
}
$('prev').onclick=()=>{if(step>0){step--;show();}}; $('next').onclick=()=>{if(step<STEPS.length-1){step++;show();}};
$('fire').onclick=()=>{fireT=0;};
function applyTheme(){scene.background=new THREE.Color(getComputedStyle(document.documentElement).getPropertyValue('--scene').trim());}
applyTheme(); matchMedia('(prefers-color-scheme: dark)').addEventListener('change',applyTheme);
new MutationObserver(applyTheme).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
function resize(){const w=view.clientWidth,h=view.clientHeight;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();}
new ResizeObserver(resize).observe(view); resize();
camera.position.set(...VIEWS.top.p); step=Math.max(0,Math.min(STEPS.length-1,(parseInt(location.hash.slice(1))||1)-1)); show(); $('loading').hidden=true;
let last=performance.now();
(function frame(now){const dt=Math.min(.05,(now-last)/1000);last=now;
  if(tween){const k=Math.min(1,(now-tween.t0)/700),e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;camera.position.lerpVectors(tween.p0,tween.p1,e);controls.target.lerpVectors(tween.q0,tween.q1,e);if(k>=1)tween=null;}
  if(Math.abs(flipCur-flipTarget)>1e-3){const sp=matchMedia('(prefers-reduced-motion: reduce)').matches?10:2.6;flipCur+=Math.sign(flipTarget-flipCur)*Math.min(Math.abs(flipTarget-flipCur),sp*dt);
    flipG.rotation.z=flipCur; flipG.position.y=Math.sin(flipCur)*60;}
  const s=STEPS[step];
  if(s.drop&&dropT<1){dropT=Math.min(1,dropT+dt*1.4);const z=60*(1-Math.min(1,dropT*1.3));s.drop.forEach(n=>meshes[n]&&(meshes[n].position.z=z));}
  if(fireT>=0){fireT+=dt;const k=fireT<.06?fireT/.06:fireT<.3?1:Math.max(0,1-(fireT-.3)/.25);
    CFG.FIRE.forEach(([n,dx,dy,dz])=>{if(meshes[n]&&meshes[n].visible)meshes[n].position.set(dx*k,dy*k,dz*k);}); if(fireT>.9)fireT=0;}
  controls.update();renderer.render(scene,camera);
  const W=view.clientWidth,H=view.clientHeight;
  lbls.forEach(([d,p,z])=>{if(d.hidden)return;const v=root.localToWorld(new THREE.Vector3(p[0],p[1],z)).project(camera);d.style.left=((v.x+1)/2*W)+'px';d.style.top=((1-v.y)/2*H)+'px';});
  requestAnimationFrame(frame);})(last);
})();
</script>
