// All coordinates use the same plan units as the GLB, east then south.
import network from '../docs/assets/network.json' with { type:'json' }
import boxes from '../docs/assets/footprints.json' with { type:'json' }

export { network, boxes }
const {grid, lakes, ellipses, bridge, streets, stops}=network
const bounds=lakes.map(loop=>{
 const xs=loop.map(p=>p[0]),zs=loop.map(p=>p[1])
 return [Math.min(...xs),Math.min(...zs),Math.max(...xs),Math.max(...zs)]
})
const solids=boxes.map(([x,z,w,d,t])=>[x,z,w/2+.38,d/2+.38,Math.cos(t),Math.sin(t)])
function inside(x,z,path){
 let hit=false
 for(let i=0,j=path.length-1;i<path.length;j=i++){
  const [a,b]=path[i],[c,d]=path[j]
  if((b>z)!=(d>z) && x<(c-a)*(z-b)/(d-b)+a)hit=!hit
 }
 return hit
}
export function floorAt(x,z,mask){
 const u=Math.floor((x-grid.x)*grid.scale),v=Math.floor((z-grid.y)*grid.scale)
 if(!Number.isFinite(x+z)||u<0||u>=grid.cols||v<0||v>=grid.rows)return null
 const offset=v*grid.cols+u
 if(mask[offset>>3] & (1<<(offset&7)))return null
 // The railings are set back from both junctions. Two short ramps
 // interpolate the camera height continuously from the pavement.
 const along=Math.min(x-bridge[0][0],bridge[1][0]-x)
 if(along>=0 && Math.abs(z-bridge[0][1])<=1.08)return .22*Math.min(1,along/2.5)
 for(const [a,b,r,d] of ellipses)if(((x-a)/(r+.33))**2+((z-b)/(d+.33))**2<1)return null
 for(const [a,b,w,d,c,s] of solids){
  const dx=x-a,dz=z-b
  if(Math.abs(dx)+Math.abs(dz)>2*(w+d))continue
  if(Math.abs(dx*c+dz*s)<w&&Math.abs(dz*c-dx*s)<d)return null
 }
 for(let i=0;i<lakes.length;i++){
  const [x0,z0,x1,z1]=bounds[i]
  if(x>=x0&&z>=z0&&x<=x1&&z<=z1&&inside(x,z,lakes[i]))return null
 }
 return 0
}

// Subdivide fast steps. Try the full vector before sliding along a wall so
// diagonal motion through a passage doesn't catch on the side of the portal.
export function stepPosition(x,z,dx,dz,mask){
 const n=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.17))
 dx/=n;dz/=n
 for(let i=0;i<n;i++){
  if(floorAt(x+dx,z+dz,mask)!==null){x+=dx;z+=dz}
  else if(floorAt(x+dx,z,mask)!==null)x+=dx
  else if(floorAt(x,z+dz,mask)!==null)z+=dz
 }
 return [x,.87+floorAt(x,z,mask),z]
}

const graph=new Map()
export const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
function vertex(pt){
 const key=pt.join(',')
 if(!graph.has(key))graph.set(key,{pt,edges:new Map()})
 return graph.get(key)
}
for(const [,line] of streets){
 for(let i=1;i<line.length;i++){
  const a=vertex(line[i-1]),b=vertex(line[i])
  const d=distance(a.pt,b.pt)
  if(d===0)continue
  a.edges.set(b,d);b.edges.set(a,d)
 }
}
export function routeBetween(start,end){
 if(!stops[start]||!stops[end]||Number(start)===Number(end))return null
 const a=graph.get(stops[start][1].join(',')),b=graph.get(stops[end][1].join(','))
 const cost=new Map([[a,0]]),via=new Map(),open=new Set([a])
 while(open.size){
  let curr=null
  for(const v of open)if(!curr||cost.get(v)<cost.get(curr))curr=v
  if(curr===b)break
  open.delete(curr)
  for(const [next,len] of curr.edges){
   const d=cost.get(curr)+len
   if(d>=(cost.get(next)??Infinity))continue
   cost.set(next,d);via.set(next,curr);open.add(next)
  }
 }
 if(!via.has(b))return null
 const points=[],lengths=[]
 for(let v=b;v;v=via.get(v)){points.unshift(v.pt);lengths.unshift(cost.get(v))}
 return {start,end,points,lengths,length:cost.get(b)}
}
export function pointAt(route,d){
 const {points,lengths,length}=route
 if(d<=0)return points[0]
 if(d>=length)return points.at(-1)
 const i=lengths.findIndex(t=>t>d)
 const a=points[i-1],b=points[i]
 const u=(d-lengths[i-1])/(lengths[i]-lengths[i-1])
 return [a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u]
}
export const pace=4.2
export function poseAt(route,d,mask){
 const [x,z]=pointAt(route,d)
 const a=pointAt(route,d-1.6),b=pointAt(route,d+4.6)
 const height=floorAt(x,z,mask)
 if(height===null)return null
 return {x,z,y:.87+height,yaw:Math.atan2(b[0]-a[0],a[1]-b[1])}
}
