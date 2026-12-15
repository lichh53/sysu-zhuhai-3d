// A north-up drawing of exactly the same centre lines used by the walker.
import { network, boxes } from './walk.js'

const line=(p)=>p.map(pair=>pair.join(',')).join(' ')
const coast='M 1096 535 Q 1174 600 1080 705 Q 1002 805 1037 980'
const boulevard='M 1082 675 Q 978 766 966 922 L 954 984'
const treeAreas=[
 'M260 365H1100V500L930 573L815 526L740 499L715 517L692 458L644 443L606 558L577 535L590 419L516 390L468 499L390 481L279 533Z',
 'M277 572L310 613L397 632L477 683L591 683L653 728L672 865L636 980H244Z'
]
const offsets=[
 [0,18],[1,21],[-6,-14],[8,-14],[16,1],[-2,-17],[-11,-17],
 [-20,-14],[-13,18],[0,20],[-6,18],[0,-16],[0,-16],[6,19],[0,20],[7,-16]
]
const names=['校门（示意）','海琴楼前','草坪','若海桥','槿园运动场','图书馆（规划）','逸仙大道','隐湖','音乐厅','图书馆（现用）','南门方向','榕园','荔园','海琴 6 号','博物馆（规划）','体育馆']
export function basemap(){
 const paths=network.streets.map(([w,ps])=>'<polyline stroke-width="'+(w+.9)+'" points="'+line(ps)+'"/>').join('')
 const blocks=boxes.filter(([x,y,w,d])=>y<944 && x>=300 && w*d>=40).map(([x,z,w,d,t])=>
  '<rect width="'+w+'" height="'+d+'" x="'+(x-w/2)+'" y="'+(z-d/2)+'" transform="rotate('+(t*180/Math.PI)+' '+x+' '+z+')" rx=".9"/>').join('')
 const hills=treeAreas.map(d=>'<path d="'+d+'"/>').join('')
 return `<rect x="220" y="260" width="975" height="860" fill="#dde9d6"/>
 <g fill="#c6ddc5">${hills}</g>
 <g fill="none" stroke="#a5c8ad" opacity=".52">${[12,26,40,54,68,82,96].map(n=>'<g transform="translate(-'+(n/2)+' '+(-n)+')">'+hills+'</g>').join('')}</g>
 <path d="${coast}H1300V535Z" fill="#a4d4d6" stroke="#f4e3c4" stroke-width="13"/>
 <path d="${boulevard}" stroke="#f7f5e9" stroke-width="10" fill="none"/>
 <g fill="#93cdd1" stroke="#87c2bf" stroke-width="1.1">${network.lakes.map(p=>'<polygon points="'+line(p)+'"/>').join('')}</g>
 <rect x="784" y="558" width="30" height="57" rx="15" fill="#c88970"/><rect x="788" y="562" width="22" height="49" rx="11" fill="#97c48a"/>
 <g fill="#a6bfaf" stroke="#92ac9d" stroke-width=".6">${blocks}${network.ellipses.map(([x,z,r,d])=>'<ellipse cx="'+x+'" cy="'+z+'" rx="'+r+'" ry="'+d+'"/>').join('')}</g>
 <g fill="none" stroke="white" stroke-linecap="round" stroke-linejoin="round">${paths}</g>
 <g font-size="12" fill="#2b7378" font-weight="600" text-anchor="middle">
 <text x="852" y="723">若海</text><text x="406" y="560">琴湖</text>
 <text x="1043" y="852" transform="rotate(-77 1043 852)">唐 家 湾</text></g>
 <text x="739" y="620" font-size="12" fill="#536b5b" text-anchor="end">公共教学楼</text>`
}
export function traceLine(points,color='#cf542d',width=5){
 if(!points?.length)return ''
 const p=line(points)
 return `<g stroke-linejoin="round" stroke-linecap="round" fill="none">
 <polyline points="${p}" stroke="#fffdf4" stroke-width="${width+3}"/>
 <polyline points="${p}" stroke="${color}" stroke-width="${width}"/></g>`
}
export function markers(start,end){
 return network.stops.map(([name,[x,z]],i)=>{
  const [dx,dy]=offsets[i], active=i===start||i===end
  const color=i===end?'#c74922':'#09674e'
  return `<g data-stop="${i}" tabindex="0" role="button" aria-label="去${name}" transform="translate(${x} ${z})">
   <circle r="15" fill="transparent"/>
   <circle class="spot" r="${active?10:5}" fill="${active?color:'#fffdf7'}" stroke="${active?'white':color}" stroke-width="2.4"/>
   ${active?'<text text-anchor="middle" y="3.7" fill="white" font-size="11" font-weight="700">'+(i===start?'起':'终')+'</text>':''}
   <text class="map-label" font-size="13" font-weight="650" fill="${active?color:'#214e40'}" stroke="#f9fcf2" stroke-width="4" stroke-linejoin="round" paint-order="stroke" x="${dx}" y="${dy+4}" text-anchor="${i===4?'start':'middle'}">${names[i]}</text>
  </g>`
 }).join('')
}
export function timeText(seconds){
 const total=Math.max(0,Math.ceil(seconds))
 return Math.floor(total/60)+':'+String(total%60).padStart(2,'0')
}
