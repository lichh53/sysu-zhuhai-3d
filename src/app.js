import './icons.js'
import {createPlanner} from './routes.js'
import {timeText} from './map.js'
import {pace} from './walk.js'
import {createWorld,modelData} from './world.js'
import {views,walks,movie} from './places.js'

const $=s=>document.querySelector(s)
let screen='view',index=0,world=null
const qs=new URLSearchParams(location.search)
function param(name,n){const x=Number(qs.get(name));return Number.isInteger(x)&&x>=0&&x<n?x:0}
let pending=null,currentTrip=null
const last={view:param('view',views.length),walk:param('walk',walks.length),film:param('shot',movie.length)}
const video=$('video'),guide=$('#guide'),cards=$('#cards')
const num=i=>String(i).padStart(2,'0')
const items=()=>({view:views,walk:walks,film:movie}[screen])
const small=()=>matchMedia('(pointer:coarse), (max-width:650px)').matches
function info(i,scroll=true){
 const entry=items()[i]
 index=i;last[screen]=i
 const mode=screen==='film'?'shot':screen
 const query=i?'?'+mode+'='+i:''
 const hash=screen==='view'?'':'#'+screen
 const link=location.pathname+query+hash
 if(location.pathname+location.search+location.hash!==link)history.replaceState(null,'',link)
 $('#number').textContent=screen==='film'?'00:'+num(i*5)+' / 00:40':num(i+1)+' / '+num(items().length)
 $('#modeName').textContent={view:'导览机位',walk:'漫步起点',film:'影片章节'}[screen]
 $('h1').textContent=screen==='film'?entry[0]:entry[1]
 $('#caption').textContent=screen==='film'?entry[1]:entry[2]
 for(const [idx,card] of [...cards.children].entries())card.setAttribute('aria-current',idx===i)
 const card=cards.children[i]
 if(scroll)cards.scrollTo({left:card.offsetLeft-cards.offsetLeft-(cards.clientWidth-card.offsetWidth)/2,behavior:'smooth'})
}
function play(){video.play().catch(()=>{})}
// Some static HTTP servers cannot satisfy byte ranges. On the first seek
// in that case, turn one complete response into a local, seekable URL.
const movieUrl=$('a[download]')?.href
let localSource=null, seekId=0, waiting=false
async function seek(i){
 const id=++seekId,t=i*5
 const ranges=video.seekable
 const canSeek=Array.from({length:ranges.length},(_,k)=>k)
   .some(k=>ranges.start(k)<=t && ranges.end(k)>t)
 if(video.readyState>0&&!canSeek&&!video.src.startsWith('blob:')){
  waiting=true
  video.pause()
  $('#caption').textContent='正在准备章节跳转…'
  try{
   if(!localSource)localSource=fetch(movieUrl).then(r=>{
    if(!r.ok)throw Error('HTTP '+r.status)
    return r.blob()
   }).then(b=>URL.createObjectURL(b))
   const url=await localSource
   if(id!==seekId||screen!=='film')return
   video.src=url
  }catch{
   localSource=null
   if(id===seekId){waiting=false;$('#caption').textContent='无法切换章节，请检查网络后重试。'}
   return
  }
 }
 waiting=false
 video.currentTime=t
 info(i)
 play()
}
function choose(i,instant=false){
 pending=null
 resetProgress()
 i=(i+items().length)%items().length
 info(i)
 if(screen==='film')seek(i)
 else world?.go(i,screen==='walk',instant)
}
function setScreen(next){
 if(next!==screen){
  pending=null
  world?.cancelTrip()
  resetProgress()
 }
 if(screen==='film'&&next!=='film'){seekId++;waiting=false;video.pause()}
 screen=next;document.body.dataset.screen=next
 for(const b of document.querySelectorAll('nav button'))b.setAttribute('aria-pressed',b.dataset.mode===next)
 $('#cinema').hidden=next!=='film'
 world?.pause(next==='film')
 cards.replaceChildren()
 items().forEach((a,i)=>{
  const b=document.createElement('button')
  const im=new Image()
  im.alt=''
  im.src='assets/'+(screen==='film'?'f':screen==='walk'?'w':'v')+i+'.jpg?v=4'
  const span=document.createElement('span')
  span.textContent=a[0]
  if(next==='film'){
   const time=document.createElement('small')
   time.textContent='00:'+num(i*5)
   span.prepend(time)
  }
  b.append(im,span);b.onclick=()=>choose(i);cards.append(b)
 })
 if(screen==='film'){
  if(!video.src){video.src=movieUrl;video.currentTime=last.film*5}
  info(last.film);play()
 }else{
  startModel()
  const hint=$('#hint')
  hint.textContent=screen==='walk'?(small()?'左下摇杆移动 · 拖动画面环视':'WASD 移动 · 按住 Shift 加速 · 拖动环视'):small()?'单指旋转 · 双指缩放或平移':'拖动旋转 · 滚轮缩放 · 右键平移'
  hint.style.animation='none';void hint.offsetWidth;hint.style.animation=''
  choose(last[screen],true)
 }
}
video.onerror=()=>{
 $('#caption').textContent='视频加载失败，请刷新重试或打开校园图册。'
}
video.ontimeupdate=()=>{
 const n=Math.min(movie.length-1,Math.floor(video.currentTime/5))
 if(!waiting&&screen==='film'&&n!==index)info(n)
}
for(const b of document.querySelectorAll('nav button'))b.onclick=()=>setScreen(b.dataset.mode)
$('#prev').onclick=()=>choose(index-1)
$('#next').onclick=()=>choose(index+1)
for(const b of document.querySelectorAll('#side button'))b.onclick=()=>world?.control(b.id)
function clean(){
 const hidden=document.body.classList.toggle('clean')
 $('#restore').hidden=!hidden
}
$('#hide').onclick=$('#restore').onclick=clean
$('#help').onclick=()=>{world?.clear();guide.showModal()}
$('#close').onclick=()=>guide.close()
guide.onclick=e=>{if(e.target===guide && !guide.contains(document.elementFromPoint(e.clientX,e.clientY)))guide.close()}
$('#full').onclick=async()=>{
 try{
  if(document.fullscreenElement)await document.exitFullscreen()
  else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen()
  else clean()
 }catch{clean()}
}
$('#download').onclick=async()=>{
 const b=$('#download')
 try{
  b.disabled=true;b.textContent='准备模型…'
  const file=new Blob([world?.data??await modelData()],{type:'model/gltf-binary'})
  const a=document.createElement('a')
  a.href=URL.createObjectURL(file);a.download='SYSU-Zhuhai.glb';a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),4000)
  b.textContent='下载三维模型 · GLB'
 }catch{b.textContent='下载未完成，点击重试'}
 finally{b.disabled=false}
}
window.onkeydown=e=>{
 if(e.metaKey||e.ctrlKey||e.altKey||document.querySelector('dialog[open]')||e.target===video)return
 if(e.code==='KeyM'&&screen!=='film'){openPlanner();return}
 if(e.code==='Space'&&currentTrip&&!e.target.closest('button')){
  e.preventDefault()
  if(!e.repeat)world?.toggleTrip()
  return
 }
 if(e.code==='KeyH'||(e.code==='Escape'&&document.body.classList.contains('clean')))clean()
 if(e.code==='KeyR'&&screen!=='film')choose(index,true)
 if(e.code==='ArrowLeft'||e.code==='ArrowRight'){
  e.preventDefault();choose(index+(e.code==='ArrowLeft'?-1:1))
 }
}

let loading=false
function startModel(){
 if(world||loading)return
 loading=true
 createWorld($('#world'),i=>choose(i),planner.position,showProgress).then(w=>{
 world=w
 if(screen!=='film')world.go(index,screen==='walk',true)
 else world.pause(true)
 if(pending&&screen==='walk'){world.beginTrip(pending);pending=null}
 $('#load').hidden=true
}).catch(e=>{
 console.error(e)
 $('#load').innerHTML='三维模型未能载入，请检查网络和 WebGL 2。<button>直接看短片 →</button> 或 <a href="atlas.html?v=4">看静态图册</a>'
 if(HAS_MOVIE)$('#load button').onclick=()=>setScreen('film')
 else $('#load').textContent='三维模型未能载入，请检查网络和 WebGL 2。'
})

}
const planner=createPlanner(begin)
let replay=null
function begin(route){
 last.walk=route.start
 setScreen('walk')
 planner.track(route)
 if(!world)pending=route
 else world.beginTrip(route)
 const link='?walk='+route.start+'&to='+route.end+'#walk'
 history.replaceState(null,'',location.pathname+link)
 $('#world').focus({preventScroll:true})
}
function openPlanner(){
 world?.clear()
 const start=currentTrip?.route.start??last.walk
 planner.open(start,currentTrip?.route.end)
}
function resetProgress(){
 currentTrip=replay=null
 planner.track(null)
 $('#progress').hidden=true
}
function write(id,value){
 const el=$(id)
 if(el.textContent!==value)el.textContent=value
}
function showProgress(trip){
 if(!trip){
  if(screen==='walk')info(index,false)
  resetProgress()
  return
 }
 const {route,speed,d,paused,arrived}=trip
 currentTrip=arrived?null:trip
 $('#progress').hidden=false
 write('#arrival',(arrived?'已到达 ':'前往 ')+walks[route.end][1])
 $('#bar').value=arrived?100:100*d/route.length
 write('#eta',arrived?'':timeText((route.length-d)/(speed*pace)))
 write('#speed',speed+'×')
 write('#pauseRoute',arrived?'再走一遍':paused?'继续':'暂停')
 $('#speed').hidden=arrived
 write('#endRoute',arrived?'完成':'结束漫步')
 if(arrived){
  info(route.end)
  planner.track(null)
  replay=route
 }
}
$('#pauseRoute').onclick=()=>replay?begin(replay):world?.toggleTrip()
$('#endRoute').onclick=()=>{world?.cancelTrip();resetProgress()}
$('#speed').onclick=()=>{world?.speedUp();$('#world').focus({preventScroll:true})}
$('#openMini').onclick=$('#openRoute').onclick=openPlanner
const initialHash=location.hash
setScreen(location.hash==='#film'&&HAS_MOVIE?'film':location.hash==='#walk'?'walk':'view')
if(screen==='walk'&&qs.has('to'))planner.open(last.walk,param('to',walks.length))
if(initialHash==='#map')openPlanner()
