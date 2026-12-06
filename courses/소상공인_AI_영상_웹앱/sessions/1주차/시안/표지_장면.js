/* 표지 3D — 「가게에서 소식이 흘러나온다」.
   three.js r160 원문은 문서 끝 text/plain 블록에 들어 있다. 파일로 열어도(file://) 돌도록 Blob URL로 만들어 import한다
   (file://에서는 외부 파일 module import가 CORS로 막힌다). RoomEnvironment의 'three' import도 같은 Blob URL로 바꾼다. */
const srcOf=id=>document.getElementById(id).textContent;
const blobUrl=s=>URL.createObjectURL(new Blob([s],{type:'text/javascript'}));
const threeUrl=blobUrl(srcOf('three-src'));
const THREE=await import(threeUrl);
const {RoomEnvironment}=await import(blobUrl(srcOf('room-src').replace(/from\s*'three'/,"from '"+threeUrl+"'")));

const KG=1.8, NP=6, HI=3, PSC=.34, PATH=[[1015,468],[1080,360],[1200,300],[1360,262],[1640,236]];
const C={navy:'#002B7A',blue:'#2F5BD3',sky:'#8FB6FF',mist:'#D0E0FF',white:'#FFFFFF',page:'#F5F7FA',orange:'#FF5A36',line:'#E2E8F0'};
const sec=document.querySelector('.cover'), host=document.getElementById('gl'), W=1280, H=720;
const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
renderer.setSize(W,H,false); renderer.domElement.style.width=W+'px'; renderer.domElement.style.height=H+'px';
renderer.setClearColor(C.page,1);
renderer.toneMapping=THREE.NoToneMapping;
renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFSoftShadowMap;
host.appendChild(renderer.domElement);

const scene=new THREE.Scene();
scene.fog=new THREE.Fog(C.page,15,44);
const pm=new THREE.PMREMGenerator(renderer); scene.environment=pm.fromScene(new RoomEnvironment(),0.04).texture;
const cam=new THREE.PerspectiveCamera(24,W/H,0.1,120);
const CAM0=new THREE.Vector3(0,5.6,22), target=new THREE.Vector3(0,1.4,0);
cam.position.copy(CAM0); cam.lookAt(target); cam.updateMatrixWorld(true);
/* 화면 좌표(px)로 장면 자리 잡기: ray(x,y)를 카메라에서 d만큼 · 또는 바닥(y=0)과 만나는 점 */
const ray=(x,y)=>new THREE.Vector3(x/W*2-1,1-y/H*2,.5).unproject(cam).sub(cam.position).normalize();
const at=(x,y,d)=>cam.position.clone().add(ray(x,y).multiplyScalar(d));
const onFloor=(x,y)=>{const r=ray(x,y);return cam.position.clone().add(r.multiplyScalar(-cam.position.y/r.y));};

/* 둥근 모서리 사각형 · 둥근 판(ExtrudeGeometry + 베벨) */
function rr(w,h,r){const s=new THREE.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r);s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s;}
function slab(w,h,d,r,b){const g=new THREE.ExtrudeGeometry(rr(w,h,r),{depth:d,bevelEnabled:true,bevelThickness:b,bevelSize:b,bevelSegments:3,curveSegments:10});g.center();return g;}
const phys=(color,o)=>new THREE.MeshPhysicalMaterial(Object.assign({color,roughness:.3,metalness:0,clearcoat:1,clearcoatRoughness:.08},o||{}));
const flat=color=>new THREE.MeshBasicMaterial({color});
const mesh=(g,m,cast)=>{const x=new THREE.Mesh(g,m);x.castShadow=!!cast;return x;};

/* ── 가게: 무광 건축 모형 — 받침 · 흰 몸체 · Navy 처마와 간판 띠 · 줄무늬 차양 · 칸 나눈 진열창 · 열린 문(빛) ── */
const matte=(color,o)=>new THREE.MeshStandardMaterial(Object.assign({color,roughness:.66,metalness:0,envMapIntensity:.95},o||{}));
const wallM=matte(C.white), navyM=matte(C.navy,{roughness:.55}), lineM=matte(C.line), blueM=matte(C.blue,{roughness:.6});
const glassM=new THREE.MeshPhysicalMaterial({color:C.mist,roughness:.1,metalness:0,clearcoat:1,clearcoatRoughness:.04,envMapIntensity:1.3});
const shop=new THREE.Group(); shop.position.copy(onFloor(842,572)); shop.rotation.y=.42; shop.scale.setScalar(.7); scene.add(shop);
const SW=3.0, SH=2.5, SD=2.2, BASE=.14, FZ=SD/2;
const put=(g,m,x,y,z,parent,cast)=>{const o=mesh(g,m,cast!==false);o.position.set(x,y,z);(parent||shop).add(o);return o;};
put(slab(SW+.4,BASE,SD+.4,.1,.02),lineM,0,BASE/2,0);                    /* 받침 */
put(slab(.9,.07,.36,.03,.01),lineM,.82,BASE+.035,FZ+.36);                /* 문 앞 계단 */
put(slab(SW,SH,SD,.07,.02),wallM,0,BASE+SH/2,0);                         /* 몸체 */
put(slab(SW+.3,.13,SD+.3,.05,.015),navyM,0,BASE+SH+.065,0);              /* 처마 */
put(slab(SW-.36,.34,.05,.05,.01),navyM,0,BASE+SH-.3,FZ+.03);             /* 간판 띠(글자 없음) */
put(slab(.74,.07,.02,.035,.005),matte(C.mist),0,BASE+SH-.3,FZ+.065,shop,false); /* 간판 위 짧은 막대 하나 */
/* 앞면: 왼쪽 진열창(가는 Navy 틀 · 가운데 세로 살 · 위 가로 살) + 오른쪽 문 */
const FH=1.46, Y0=BASE+.1, WX=-.52, WW=1.56, DX=.86, DW=.68;
put(slab(WW,FH,.05,.05,.01),navyM,WX,Y0+FH/2,FZ+.025);
put(slab(WW-.12,FH-.12,.03,.03,.008),glassM,WX,Y0+FH/2,FZ+.05,shop,false);
put(slab(.045,FH-.12,.04,.01,.006),navyM,WX,Y0+FH/2,FZ+.07,shop,false);
put(slab(WW-.12,.045,.04,.01,.006),navyM,WX,Y0+FH-.36,FZ+.07,shop,false);
put(slab(DW+.1,FH+.12,.05,.04,.01),navyM,DX,Y0+(FH+.12)/2,FZ+.025);
put(slab(DW-.04,FH+.02,.02,.03,.005),new THREE.MeshStandardMaterial({color:C.white,emissive:C.white,emissiveIntensity:.95,roughness:1}),DX,Y0+(FH+.02)/2,FZ+.05,shop,false);
const hinge=new THREE.Group(); hinge.position.set(DX+DW/2-.02,Y0,FZ+.06); hinge.rotation.y=1.15; shop.add(hinge);   /* 바깥으로 열린 문짝 */
put(slab(DW-.06,FH,.04,.03,.008),navyM,-(DW-.06)/2,FH/2,0,hinge);
put(new THREE.SphereGeometry(.035,16,12),matte(C.white),-(DW-.06)+.09,FH*.48,.04,hinge,false);
/* 차양: 앞으로 기운 얇은 판을 Blue · White 일곱 칸으로 · 끝은 같은 줄무늬의 짧은 드림 */
const aw=new THREE.Group(); aw.position.set(0,Y0+FH+.34,FZ+.02); aw.rotation.x=.52; shop.add(aw);
const NS=7, AWW=SW-.08, sw=AWW/NS;
for(let k=0;k<NS;k++){const m=k%2?wallM:blueM, x=-AWW/2+sw*(k+.5);
  put(slab(sw+.002,.035,.78,.006,.006),m,x,0,.39,aw);
  const lip=put(slab(sw+.002,.16,.03,.006,.006),m,x,-.08,.79,aw); lip.rotation.x=-.52;}
const doorW=new THREE.Vector3(); shop.updateMatrixWorld(true);
shop.localToWorld(doorW.set(DX,Y0+FH*.42,FZ+.3));
/* 바닥 그림자 */
const floor=new THREE.Mesh(new THREE.PlaneGeometry(40,40),new THREE.ShadowMaterial({color:C.navy,opacity:.12}));
floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; scene.add(floor);

/* ── 소식 판: 같은 모양의 불투명 흰 판 N장이 문에서 나와 곡선을 따라 앞으로. 서로 겹치지 않는 간격 · 흔들림 없음 ── */
const toScreen=v=>{const p=v.clone().project(cam);return new THREE.Vector3((p.x+1)/2*W,(1-p.y)/2*H,0);};
const camB=cam.clone();                                            /* 길 계산용 기준 카메라(흔들림과 무관) */
const atB=(x,y,d)=>{const r=new THREE.Vector3(x/W*2-1,1-y/H*2,.5).unproject(camB).sub(camB.position).normalize();return camB.position.clone().addScaledVector(r,d);};
const dS=cam.position.distanceTo(doorW), K=KG, grow=u=>(Math.exp(K*u)-1)/(Math.exp(K)-1);
const path2=new THREE.CatmullRomCurve3([toScreen(doorW),...PATH.map(([x,y])=>new THREE.Vector3(x,y,0))],false,'catmullrom',.5);
function along(u){const q=path2.getPointAt(grow(u));return atB(q.x,q.y,dS*Math.exp(-K*u));}
const PS=PSC, PW=.9, PH=1.6;
const panelGeo=slab(PW,PH,.035,.12,.012);
const edgeGeo=new THREE.BufferGeometry().setFromPoints(rr(PW+.03,PH+.03,.125).getPoints(64).map(p=>new THREE.Vector3(p.x,p.y,.03)));
const paperM=new THREE.MeshStandardMaterial({color:C.white,roughness:.5,envMapIntensity:.9});
const heroM=matte(C.navy,{roughness:.45});
const edgeM=new THREE.LineBasicMaterial({color:C.mist});
const pill=(w,h)=>new THREE.ShapeGeometry(rr(w,h,h/2),6);
function tri(s){const t=new THREE.Shape();t.moveTo(-s*.45,-s*.55);t.lineTo(s*.6,0);t.lineTo(-s*.45,s*.55);t.lineTo(-s*.45,-s*.55);return new THREE.ShapeGeometry(t);}
const N=NP, HERO=HI, panels=[];
for(let i=0;i<N;i++){
  const hero=i===HERO, g=new THREE.Group();
  g.add(mesh(panelGeo,hero?heroM:paperM,false));
  if(!hero) g.add(new THREE.LineLoop(edgeGeo,edgeM));
  const c=new THREE.Group(); c.position.z=.06; g.add(c);
  const add=(geo,mat,x,y)=>{const m=new THREE.Mesh(geo,mat);m.position.set(x,y,0);c.add(m);};
  if(hero) add(tri(.24),flat(C.orange),.02,0);                     /* 강조 판: Navy 면 · 작은 재생 표시 하나 */
  else add(pill(.42,.07),flat(C.mist),-.1,-.56);                   /* 나머지: 아래 짧은 줄 하나 */
  g.userData={u:i/N}; scene.add(g); panels.push(g);
}

/* ── 빛: 환경광(RoomEnvironment) + 왼쪽 위 주광(그림자) + 약한 채움 ── */
scene.add(new THREE.AmbientLight(C.white,.35));
const key=new THREE.DirectionalLight(C.white,1.6); key.position.set(-6,10,8); key.castShadow=true;
key.shadow.mapSize.set(2048,2048); Object.assign(key.shadow.camera,{left:-10,right:10,top:10,bottom:-10,near:1,far:40}); key.shadow.radius=6; key.shadow.bias=-.0004;
scene.add(key);

const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches; let mx=0,my=0;
if(!reduce) sec.addEventListener('pointermove',e=>{const r=sec.getBoundingClientRect(); mx=(e.clientX-r.left)/r.width-.5; my=(e.clientY-r.top)/r.height-.5;});
const SP=.0075;                                                    /* 한 바퀴 약 133초 — 아주 천천히 */
const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
function place(t){
  cam.position.set(CAM0.x+Math.sin(t*.07)*.22+mx*.3, CAM0.y+Math.sin(t*.09)*.1-my*.2, CAM0.z); cam.lookAt(target);
  panels.forEach(g=>{
    const u=(g.userData.u+t*SP)%1;
    g.position.copy(along(u)); g.lookAt(cam.position); g.rotateY(-.3);
    g.scale.setScalar(ease(u/.05)*PS);
  });
}
function render(){ renderer.render(scene,cam); }
if(reduce){
  place(0); render();
  new MutationObserver(()=>{ if(sec.classList.contains('cur')) render(); }).observe(sec,{attributes:true,attributeFilter:['class']});
}else{
  const clock=new THREE.Clock();
  (function loop(){ if(sec.classList.contains('cur')){ place(clock.getElapsedTime()); render(); } requestAnimationFrame(loop); })();
}
window.__cv={ok:true,panels,cam,THREE,place};
