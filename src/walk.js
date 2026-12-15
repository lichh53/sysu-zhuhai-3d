// Approximate shorelines, buildings and bridges in local model space.
const water=[
 [[834,678],[868,680],[884,690],[872,755],[875,843],[849,852],[802,899],[780,902],[779,861],[841,804],[820,690]],
 [[727,637],[758,646],[757,692],[721,724],[689,717],[691,677]],
 [[738,856],[761,867],[764,900],[739,877]]
]
const inside=(x,y,path)=>path.reduce((yes,[x1,y1],i)=>{
 const [x2,y2]=path[(i+1)%path.length]
 return ((y1>y)!=(y2>y) && x<(x2-x1)*(y-y1)/(y2-y1)+x1)?!yes:yes
},false)
function inBox(x,y,[cx,cy,w,d,t],edge){
 const u=x-cx,v=y-cy
 if(Math.abs(u)+Math.abs(v)>w+d+3)return false
 return Math.abs(u*Math.cos(t)+v*Math.sin(t))<w/2+edge &&
        Math.abs(v*Math.cos(t)-u*Math.sin(t))<d/2+edge
}
export function floorAt(x,y,buildings){
 if(x<688 || x>1017 || y>895 || y<513 || (y<613 && x>958))return null
 if(buildings.some(b=>inBox(x,y,b,.35)))return null
 if(Math.hypot(x-760,y-543)<20.5 || Math.hypot(x-770,y-777)<23)return null
 if(inBox(x,y,[857,695.5,66.8,2.62,.2235],0) ||
    inBox(x,y,[773.5,872,90.8,2.62,.2904],0))return .22
 if(water.some(path=>inside(x,y,path)))return null
 for(const span of [-7.14,-3.36,3.36,7.14]){
  if(inBox(x,y,[990-span*Math.sin(.26),697+span*Math.cos(.26),1.25,1.25,.26],.13))return null
 }
 return 0
}
