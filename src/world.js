import {partition} from './spatial.js'
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {water} from './water.js'
import {network, stepPosition, poseAt, pace} from './walk.js'
import {views,walks,labels} from './places.js'
const vec=a=>new T.Vector3(...a)
const clamp=T.MathUtils.clamp
const mobile=matchMedia('(max-width:810px)')
const reduced=matchMedia('(prefers-reduced-motion:reduce)')
async function unpack(url){
 const response=await fetch(url)
 if(!response.ok)throw Error('HTTP '+response.status)
 return new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
export const modelData=()=>unpack('assets/campus.bin?v=4')
export async function createWorld(el,onPin,onPosition,onTrip){
 const renderer=new T.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'})
 renderer.setPixelRatio(Math.min(devicePixelRatio,mobile.matches?1.45:1.55))
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.shadowMap.autoUpdate=false
 renderer.shadowMap.needsUpdate=true
 const scene=new T.Scene()
 const camera=new T.PerspectiveCamera(43,1,.17,4600)
 const orbit=new OrbitControls(camera,renderer.domElement)
 orbit.minDistance=3;orbit.maxDistance=1160
 orbit.minPolarAngle=.04;orbit.maxPolarAngle=Math.PI/2-.016
 orbit.enableDamping=false;orbit.screenSpacePanning=false
 orbit.minTargetRadius=0
 orbit.cursor.set(744,0,680);orbit.maxTargetRadius=468
 const [data,mask]=await Promise.all([modelData(),unpack('assets/walk.bin?v=4').then(buffer=>{
  const bits=new Uint8Array(buffer)
  if(bits.length*8!==network.grid.cols*network.grid.rows)throw Error('Incomplete walk mask')
  return bits
 })])
 const {scene:campus}=await new GLTFLoader().parseAsync(data,'')
 scene.add(campus)
 const trees=[]
 const lake=water()
 campus.traverse(o=>{
  if(!o.isMesh)return
  const surface=['Shore','Lakes','Horizon','Inscription'].includes(o.name)
  if(o.name.startsWith('Trees'))trees.push(o)
  const mat=o.material
  if(mat.map)mat.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())
  // The archive uses flat faces for the masonry, smooth crowns for trees.
  if(o.isInstancedMesh || o.name==='Mountains') o.geometry.computeVertexNormals()
  o.material=new T.MeshLambertMaterial({color:mat.color,vertexColors:!!o.geometry.attributes.color,
   side:T.DoubleSide, flatShading:!o.isInstancedMesh && o.name!=='Mountains',map:mat.map})
  if(o.name==='Lakes')o.material=lake
  o.castShadow=!surface && o.name!=='Mountains'
  o.receiveShadow=true
 })
 partition(campus,trees)
 let walk=false,paused=false,dirty=true,dusk=false,showNames=true,selected=0
 let yaw=0,pitch=0,pointer=null,tween=null,stick=[0,0],last=0
 let width=1,height=1
 const keys=new Set()
 let trip=null
 const hemi=new T.HemisphereLight(0xe4f3ff,0xb3ab94,1.78)
 const sun=new T.DirectionalLight(0xffedce,2.34)
 sun.target.position.set(794,0,686)
 sun.castShadow=true
 sun.shadow.mapSize.setScalar(mobile.matches?2048:4096)
 Object.assign(sun.shadow.camera,{left:-382,right:382,bottom:-382,top:382,near:2,far:1550})
 sun.shadow.camera.updateProjectionMatrix()
 sun.shadow.bias=-.00014;sun.shadow.normalBias=.09
 scene.add(sun.target,hemi,sun)
 const nameBox=document.getElementById('pins')
 const pins=labels.map(([text,id,x,y,z])=>{
  const b=document.createElement('button')
  b.textContent=text;b.addEventListener('click',()=>onPin(id));nameBox.append(b)
  return [b,id,vec([x,y,z]),Math.ceil(text.length*13.5)+24]
 })
 const needle=document.getElementById('needle')
 function light(next){
  dusk=next
  scene.background=new T.Color(dusk?0xffdcc0:0xc2e3f5)
  lake.uniforms.sky.value.copy(scene.background)
  scene.fog=new T.Fog(scene.background,200,1230)
  sun.position.copy(sun.target.position).add(vec(dusk?[-588,360,370]:[420,650,390]))
  sun.color.setHex(dusk?0xffad6d:0xffedce)
  sun.intensity=dusk?3.1:2.4
  hemi.intensity=dusk?1.4:1.9
  renderer.shadowMap.needsUpdate=dirty=true
  document.getElementById('light').setAttribute('aria-pressed',dusk)
 }
 light(false)
 function updatePins(dist){
  const placed=[]
  for(const [b,id,v,w] of pins){
   const p=v.clone().project(camera)
   const x=width*(1+p.x)*.5,y=height*(1-p.y)*.5
   // The museum and the current library are neighbours. Draw the latter's
   // label below its roof so that each dot stays on its own building.
   const below=id===13
   const rise=id===5?30:0
   const top=y+(below?17:-47-rise)
   const offset=mobile.matches && id===12?-23:0
   const left=x-w/2+offset
   const collision=placed.some(([a,c,n,px,py])=>{
    const boxOverlap=left<a+n+7 && a<left+w+7 && Math.abs(c-top)<40
    const coversDot=px>left-8 && px<left+w+8 && py>top-8 && py<top+38
    const dotBehind=x>a-8 && x<a+n+8 && y>c-8 && y<c+38
    return boxOverlap || coversDot || dotBehind
   })
   b.hidden=!showNames || walk || paused || dist<132 || p.z>1 || p.z<0 || left<5 || left+w>width-58 || top<12 || top>height-56 || collision || (mobile.matches && placed.length>=4)
   if(!b.hidden){
    b.classList.toggle('below',below)
    b.style.setProperty('--rise',rise+'px')
    b.style.setProperty('--stem',-offset+'px')
    b.style.transform='translate(-50%,0) translate('+Math.round(x+offset)+'px,'+Math.round(top)+'px)'
    placed.push([left,top,w,x,y])
   }
  }
  needle.style.transform='rotate('+(-orbit.getAzimuthalAngle())+'rad)'
 }
 function resize(){
  width=el.clientWidth;height=el.clientHeight
  if(!width || !height)return
  renderer.setSize(width,height,false);camera.aspect=width/height
  camera.fov=walk?(width<height?76:62):width<height?55:43
  camera.updateProjectionMatrix();dirty=true
 }
 const resizeObserver=new ResizeObserver(resize)
 resizeObserver.observe(el);resize()
 function point(a){
  const a0=vec(a[3]),t0=vec(a[4])
  if(!walk && width<height*1.21)a0.sub(t0).multiplyScalar(Math.min(1.52,height/width*1.23)).add(t0)
  return [a0,t0]
 }
 function go(index,isWalk,instant=false){
  cancelTrip()
  const prevWalk=walk;walk=isWalk;selected=index;orbit.enabled=!walk
  clear();resize()
  const [to,at]=point((walk?walks:views)[index])
  if(dusk!==(!walk && index===11))light(!walk && index===11)
  if(walk){
   camera.position.copy(to)
   const dir=at.clone().sub(to).normalize()
   pitch=Math.asin(dir.y);yaw=Math.atan2(dir.x,-dir.z)
   look()
  } else if(instant||prevWalk||reduced.matches){
   camera.position.copy(to);orbit.target.copy(at);orbit.update()
  } else {
   const from=camera.position.clone(),center=orbit.target.clone()
   const lift=Math.min(74,.22*to.distanceTo(from))
   tween={from,to,at,center,lift,start:performance.now()}
  }
  dirty=true
 }
 function clear(){tween=null;pointer=null;keys.clear();stick=[0,0]}
 function look(){
  // A perfectly level, axis-aligned gaze puts whole edges on the
  // camera plane in some WebGL rasterizers. Keep a tiny downward bias
  // only at that singular orientation.
  const p=Math.abs(pitch)<1e-5 && Math.abs(Math.sin(2*yaw))<1e-5 ? -.002 : pitch
  const d=vec([Math.sin(yaw)*Math.cos(p),Math.sin(p),-Math.cos(yaw)*Math.cos(p)])
  camera.lookAt(d.add(camera.position));dirty=true
 }
 function move(dt){
  const dx=Number(keys.has('KeyD'))-Number(keys.has('KeyA'))+stick[0]
  const dz=Number(keys.has('KeyW'))-Number(keys.has('KeyS'))-stick[1]
  if(!dx&&!dz)return
  const step=dt*(keys.has('ShiftLeft')||keys.has('ShiftRight')?6:2.15)/Math.max(1,Math.hypot(dx,dz))
  const p=camera.position
  cancelTrip()
  const vx=(dx*Math.cos(yaw)+dz*Math.sin(yaw))*step
  const vz=(dx*Math.sin(yaw)-dz*Math.cos(yaw))*step
  p.set(...stepPosition(p.x,p.z,vx,vz,mask))
  dirty=true
 }
 function cancelTrip(){
  if(!trip)return
  trip=null;onTrip(null)
 }
 function beginTrip(route){
  clear()
  trip={route,d:0,paused:false,speed:1}
  yaw=poseAt(route,0,mask).yaw;pitch=0
  advance(0)
 }
 function toggleTrip(){
  if(trip){trip.paused=!trip.paused;onTrip(trip)}
 }
 function speedUp(){
  if(trip){trip.speed=trip.speed===4?1:trip.speed*2;onTrip(trip)}
 }
 function advance(dt){
  if(!trip||trip.paused)return
  const {route,speed}=trip
  trip.d=Math.min(route.length,trip.d+dt*speed*pace)
  const next=poseAt(route,trip.d,mask)
  if(!next){cancelTrip();return}
  // Never cut a corner across a kerb or railing. Only the view turns
  // ahead of each junction, the feet stay on the centre line.
  const diff=next.yaw-yaw
  const blend=1-Math.exp(-dt*9*Math.sqrt(speed))
  yaw+=Math.atan2(Math.sin(diff),Math.cos(diff))*blend
  pitch+=(-.015-pitch)*blend
  camera.position.set(next.x,next.y,next.z)
  look()
  trip.arrived=trip.d===route.length
  onTrip(trip)
  if(trip.arrived)trip=null
 }
 function draw(time){
  const dt=clamp((time-last)/1000,0,.2);last=time
  if(paused || document.hidden)return
  if(walk&&!document.querySelector('dialog[open]')){
   move(Math.min(.08,dt))
   advance(dt)
  }
  if(tween){
   const {from,to,at,center,lift,start}=tween
   const t=clamp((time-start)/1080,0,1)
   const k=t*t*(3-2*t)
   camera.position.lerpVectors(from,to,k)
   camera.position.y+=lift*Math.sin(k*Math.PI)
   orbit.target.lerpVectors(center,at,k);orbit.update()
   if(t>=1)tween=null
   dirty=true
  }
  if(!dirty)return
  dirty=false
  const dist=walk?5:camera.position.distanceTo(orbit.target)
  scene.fog.near=dist*.61;scene.fog.far=dist+(walk?590:840)
  camera.near=dist>200?1.4:.085;camera.far=walk?665:4600;camera.updateProjectionMatrix()
  if(walk)onPosition(camera.position.x,camera.position.z,yaw)
  renderer.render(scene,camera)
  updatePins(dist)
 }
 orbit.addEventListener('change',()=>{
  orbit.target.y=clamp(orbit.target.y,0,33)
  camera.position.y=Math.max(.8,camera.position.y)
  dirty=true
 })
 orbit.addEventListener('start',()=>{tween=null})
 el.addEventListener('pointerdown',e=>{
  if(!walk)return
  if(trip&&!trip.paused)toggleTrip()
  el.setPointerCapture(e.pointerId);pointer=[e.clientX,e.clientY]
 })
 el.addEventListener('pointermove',e=>{
  if(!walk||!pointer)return
  yaw-=(e.clientX-pointer[0])*.004
  pitch=clamp(pitch+(e.clientY-pointer[1])*.004,-1.32,1.32)
  pointer=[e.clientX,e.clientY];look()
 })
 for(const name of ['pointerup','pointercancel','lostpointercapture'])el.addEventListener(name,()=>pointer=null)
 window.addEventListener('blur',clear)
 const pad=document.getElementById('stick')
 pad.onpointerdown=e=>{pad.setPointerCapture(e.pointerId);pad.onpointermove(e)}
 pad.onpointermove=e=>{
  if(!pad.hasPointerCapture(e.pointerId))return
  const b=pad.getBoundingClientRect(),x=e.clientX-b.x-b.width/2,y=e.clientY-b.y-b.height/2
  const len=Math.max(28,Math.hypot(x,y));stick=[x/len,y/len]
  pad.firstChild.style.transform='translate('+stick[0]*28+'px,'+stick[1]*28+'px)'
 }
 pad.onlostpointercapture=()=>{stick=[0,0];pad.firstChild.style.transform=''}
 window.addEventListener('keydown',e=>{if(walk&&!paused&&!document.querySelector('dialog[open]'))keys.add(e.code)})
 window.addEventListener('keyup',e=>keys.delete(e.code))
 function control(id){
  tween=null
  if(id==='home')go(selected,walk)
  if(id==='light')light(!dusk)
  if(id==='trees'||id==='tag'){
   const b=document.getElementById(id),visible=b.getAttribute('aria-pressed')!=='true'
   if(id==='trees'){trees.forEach(o=>o.visible=visible);renderer.shadowMap.needsUpdate=true}
   else showNames=visible
   b.setAttribute('aria-pressed',visible)
  }
  if(id==='plus'||id==='minus'){
   camera.position.sub(orbit.target).multiplyScalar(id==='plus'?.76:1.31).add(orbit.target)
  }
  if(id==='north'){
   const d=camera.position.distanceTo(orbit.target)
   camera.position.copy(orbit.target).add(vec([0,d,.055*d]))
  }
  if(!walk)orbit.update()
  dirty=true
 }
 el.append(renderer.domElement)
 go(0,false,true)
 renderer.setAnimationLoop(draw)
 return {go,control,data,beginTrip,cancelTrip,toggleTrip,speedUp,pause(v){paused=v;dirty=true;clear()},clear}
}
