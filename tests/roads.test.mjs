import test from 'node:test'
import assert from 'node:assert/strict'
import {gunzipSync} from 'node:zlib'
import {readFileSync} from 'node:fs'
import {network as net, distance, floorAt, routeBetween, pointAt, poseAt, stepPosition} from '../src/walk.js'
import {walks} from '../src/places.js'

const mask=gunzipSync(readFileSync('docs/assets/walk.bin'))
const edges=net.streets.flatMap(([,ps])=>ps.slice(1).map((b,i)=>[ps[i],b]))
const near=(a,b,tol=1e-5)=>assert.ok(distance(a,b)<tol,'gap from '+a+' to '+b)
const xy=p=>[p[0],p[2]]
test('every rendered street is connected and unobstructed, including the approaches',()=>{
 assert.equal(mask.length*8,net.grid.cols*net.grid.rows)
 const seen=new Set([edges[0][0].join()])
 const degree=new Map()
 for(const p of edges.flat())degree.set(p.join(),(degree.get(p.join())??0)+1)
 let old
 do{
  old=seen.size
  for(const [a,b] of edges){
   if(seen.has(a.join()))seen.add(b.join())
   if(seen.has(b.join()))seen.add(a.join())
  }
 }while(old!==seen.size)
 assert.equal(seen.size,degree.size)
 for(const [key,n] of degree)assert.ok(n>1,'orphan end '+key)
 for(const [a,b] of edges){
  const steps=Math.ceil(distance(a,b)*8)
  const dx=(b[0]-a[0])/steps,dz=(b[1]-a[1])/steps
  let h=floorAt(...a,mask)
  let [x,z]=a
  for(let i=0;i<=steps;i++){
   const y=floorAt(x,z,mask)
   assert.notEqual(y,null,'blocked at '+x+','+z)
   assert.ok(Math.abs(h-y)<.03,'abrupt height change')
   h=y
   if(i<steps)[x,,z]=stepPosition(x,z,dx,dz,mask)
  }
  near([x,z],b)
 }
})
test('all pairs share the same route endpoints as the walk rail',()=>{
 for(let i=0;i<walks.length;i++){
  assert.equal(walks[i][1],net.stops[i][0])
  assert.equal(routeBetween(i,i),null)
  for(let j=0;j<i;j++){
   const route=routeBetween(i,j)
   assert.ok(route)
   const rev=routeBetween(j,i)
   assert.ok(Math.abs(route.length-rev.length)<1e-5)
   near(pointAt(route,0),xy(walks[i][3]))
   near(pointAt(route,route.length),xy(walks[j][3]))
   for(const d of route.lengths){
    const pose=poseAt(route,d,mask)
    assert.ok(pose&&Number.isFinite(pose.yaw))
   }
  }
 }
})
test('the library entrance, playing field, lake deck and underpasses stay distinct',()=>{
 for(const [x,z] of [[760,543],[770,777],[715,744],[857,695.5],[849,771],[849,761.6],[763,624],[764,668],[738,680],[748,871]]){
  assert.equal(floorAt(x,z,mask),null,'expected obstacle at '+x+','+z)
 }
 for(const [x,z] of [[762,603],[765,647],[766,696],[834,763],[884,763],[771,895],[990,697],[506,575]]){
  assert.equal(floorAt(x,z,mask),0,'expected passage at '+x+','+z)
 }
 assert.equal(floorAt(835.25,763,mask),.11)
 assert.equal(floorAt(850,763,mask),.22)
 assert.ok(routeBetween(0,6).points.some(([x,z])=>x===747&&z===642))
 assert.ok(routeBetween(1,14).points.some(([x,z])=>x===834&&z===763))
})
test('room to steer on both sides of each centre line',()=>{
 for(const [a,b] of edges){
  const d=distance(a,b),n=Math.ceil(d*8)
  const dx=b[0]-a[0],dz=b[1]-a[1]
  for(const side of [-.55,.55]){
   for(let i=0;i<=n;i++){
    const x=a[0]+dx*i/n+side*dz/d,z=a[1]+dz*i/n-side*dx/d
    assert.notEqual(floorAt(x,z,mask),null,'side clearance at '+x+','+z)
   }
  }
 }
})
test('every crossing is a routable junction, including T intersections',()=>{
 const cross=([x,z],[a,b])=>x*b-z*a
 const delta=(a,b)=>[b[0]-a[0],b[1]-a[1]]
 for(const [a,b] of edges){
  const ab=delta(a,b),eps=1e-6
  assert.ok(distance(a,b)>eps)
  for(const [c,d] of edges){
   const cd=delta(c,d),det=cross(ab,cd)
   if(Math.abs(det)<eps)continue
   const ac=delta(a,c),t=cross(ac,cd)/det,u=cross(ac,ab)/det
   if(u>=-eps&&u<=1+eps)assert.ok(t<=eps||t>=1-eps,'unconnected crossing on '+a+' to '+b)
  }
 }
})
