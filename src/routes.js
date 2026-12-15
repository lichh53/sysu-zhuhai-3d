import { network,routeBetween,pace } from './walk.js'
import { basemap,traceLine,markers,timeText } from './map.js'

const $=id=>document.getElementById(id)
export function createPlanner(onStart){
 const modal=$('routePlanner'),from=$('origin'),to=$('destination')
 const mini=$('miniMap')
 const map=$('routeMap')
 const zoomLevels=[1,1.55,2.35,3.3]
 let zoom=0,cx=695,cy=678,pan=null,dragged=false
 function zoomTo(level){
  zoom=Math.max(0,Math.min(zoomLevels.length-1,level))
  const w=790/zoomLevels[zoom],h=592/zoomLevels[zoom]
  cx=Math.max(300+w/2,Math.min(1090-w/2,cx))
  cy=Math.max(382+h/2,Math.min(974-h/2,cy))
  map.setAttribute('viewBox',[cx-w/2,cy-h/2,w,h].join(' '))
  map.classList.toggle('magnified',zoom>0)
  $('mapPlus').disabled=zoom===zoomLevels.length-1
  $('mapMinus').disabled=zoom===0
  $('mapReset').disabled=zoom===0
 }
 $('mapPlus').onclick=()=>{
  if(!zoom&&choice){
   const points=choice.points
   cx=(Math.max(...points.map(p=>p[0]))+Math.min(...points.map(p=>p[0])))/2
   cy=(Math.max(...points.map(p=>p[1]))+Math.min(...points.map(p=>p[1])))/2
  }
  zoomTo(zoom+1)
 }
 $('mapMinus').onclick=()=>zoomTo(zoom-1)
 $('mapReset').onclick=()=>zoomTo(0)
 map.onpointerdown=e=>{
  dragged=false
  if(zoom&&e.isPrimary)pan={x:e.clientX,y:e.clientY,cx,cy,id:e.pointerId}
 }
 map.onpointermove=e=>{
  if(!pan||pan.id!==e.pointerId)return
  const dx=pan.x-e.clientX,dy=pan.y-e.clientY
  if(!dragged&&Math.hypot(dx,dy)<5)return
  dragged=true
  map.setPointerCapture(e.pointerId)
  const scale=790/zoomLevels[zoom]/map.getBoundingClientRect().width
  cx=pan.cx+dx*scale;cy=pan.cy+dy*scale
  zoomTo(zoom)
 }
 map.onpointerup=map.onpointercancel=map.onlostpointercapture=()=>{pan=null}
 const drawing=basemap()
 const pins=$('routePins')
 let choice=null
 $('mapGround').innerHTML=drawing
 $('miniGround').innerHTML=drawing
 for(const [i,[name]] of network.stops.entries()){
  for(const select of [from,to])select.add(new Option(name,i))
 }
 function show(a,b){
  from.value=String(a);to.value=String(b)
  choice=routeBetween(a,b)
  if(zoom&&choice){
   const {x,y,width,height}=map.viewBox.baseVal
   if(choice.points.some(([u,v])=>u<x+12||v<y+12||u>x+width-12||v>y+height-12))zoomTo(0)
  }
  $('routeLine').innerHTML=traceLine(choice?.points)
  pins.innerHTML=markers(a,b)
  $('planTime').textContent=choice?'约 '+timeText(choice.length/pace):'请选择不同的起点和终点'
  $('depart').disabled=!choice
  for(const el of modal.querySelectorAll('[data-path]')){
   el.setAttribute('aria-pressed',el.dataset.path===a+','+b)
  }
 }
 from.onchange=to.onchange=()=>show(+from.value,+to.value)
 $('swapStops').onclick=()=>show(+to.value,+from.value)
 for(const b of modal.querySelectorAll('[data-path]'))b.onclick=()=>show(...b.dataset.path.split(',').map(Number))
 function pick(e){
  const b=e.target.closest('[data-stop]')
  if(!b||(dragged&&e.type==='click'&&e.detail>0))return
  const i=Number(b.dataset.stop)
  if(i===+from.value)show(+to.value,i)
  else show(+from.value,i)
  if(e.type==='keydown')pins.querySelector('[data-stop="'+i+'"]').focus()
 }
 pins.onclick=pick
 pins.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();pick(e)}}
 $('closePlanner').onclick=()=>modal.close()
 $('depart').onclick=()=>{if(choice){modal.close();onStart(choice)}}
 modal.addEventListener('click',e=>{if(e.target===modal)modal.close()})
 function open(start,end){
  if(!modal.open){
   show(start,end??(start===6?0:6))
   zoomTo(0)
   modal.showModal()
   modal.scrollTop=0
  }
 }
 function track(route){
  $('miniTrace').innerHTML=traceLine(route?.points,'#d94c25',3)
  if(route){
   const [x,z]=route.points.at(-1)
   $('miniTrace').insertAdjacentHTML('beforeend','<circle cx="'+x+'" cy="'+z+'" fill="#c44721" r="5" stroke="white" stroke-width="2"/>')
  }
 }
 function position(x,z,yaw){
  mini.setAttribute('viewBox',[x-79,z-52,158,104].join(' '))
  const marker=$('myPosition')
  marker.setAttribute('transform','translate('+x+' '+z+') rotate('+(yaw*180/Math.PI)+')')
 }
 return {open,position,track}
}
