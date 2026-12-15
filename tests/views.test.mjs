import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {views,walks,movie,labels} from '../src/places.js'
import {floorAt} from '../src/walk.js'
const boxes=JSON.parse(readFileSync('docs/assets/footprints.json'))
test('model archive and embedded textures',()=>{
 const bin=gunzipSync(readFileSync('docs/assets/campus.bin'))
 assert.equal(bin.subarray(0,4).toString(),'glTF')
 assert.equal(bin.readUInt32LE(8),bin.length)
 const doc=JSON.parse(bin.subarray(20,20+bin.readUInt32LE(12)))
 assert.equal(doc.images.length,2)
 assert.ok(doc.meshes.length>=10)
})
test('all cameras are distinct and the film names match the render',()=>{
 assert.equal(new Set(views.map(v=>v[1])).size,views.length)
 for(const v of [...views,...walks])assert.notDeepEqual(v[3],v[4])
 const shots=JSON.parse(readFileSync('film/shots.json'))
 assert.deepEqual(movie.map(s=>s[0]),shots.map(s=>s[0]))
})
for(const [name,,,start,end] of walks){
 test('walk '+name,()=>{
  const [x,,z]=start,dx=end[0]-x,dz=end[2]-z
  const d=Math.hypot(dx,dz)
  for(let i=0;i<4;i+=.1)assert.notEqual(floorAt(x+i*dx/d,z+i*dz/d,boxes),null)
 })
}
test('stay on the bridge and outside the northern rotunda',()=>{
 assert.equal(floorAt(760,543,boxes),null)
 assert.equal(floorAt(852,728,boxes),null)
 assert.equal(floorAt(857,695.5,boxes),.22)
})
test('each map pin points to its own site, with the three venue identities preserved',()=>{
 const sites=[
  ['图书馆（规划）',5,760,543],
  ['公共教学楼',4,765,651],
  ['博物馆（规划）',12,770,777],
  ['图书馆（现用）',13,770,810],
  ['槿园运动场',6,799,586],
  ['若海',3,850,737],
  ['隐湖',7,719,687]
 ]
 for(const [name,index,x,z] of sites){
  const pin=labels.find(p=>p[0]===name)
  assert.ok(pin,name)
  assert.deepEqual([pin[1],pin[2],pin[4]],[index,x,z])
  if(index===5 || index===12 || index===13){
   assert.equal(views[index][1],name)
   const [vx,,vz]=views[index][4]
   assert.ok(Math.hypot(vx-x,vz-z)<6)
  }
 }
 assert.equal(movie[5][2],5)
 assert.equal(movie[5][0],views[5][1])
 const shot=JSON.parse(readFileSync('film/shots.json'))[5]
 for(const [x,z] of shot.slice(4,6))assert.ok(Math.hypot(x-760,z-543)<6)
})
test('all atlas titles, translations and links agree with the film sequence',()=>{
 const atlas=readFileSync('src/atlas.html','utf8')
 const shots=JSON.parse(readFileSync('film/shots.json'))
 for(const [i,[title,english]] of shots.entries()){
  assert.ok(atlas.includes("['"+title+"','"+english+"',"+movie[i][2]+","),title)
 }
 for(const [key,entries] of [['v',views],['w',walks]]){
  entries.forEach((_,i)=>assert.ok(readFileSync('docs/assets/'+key+i+'.jpg').length>1000))
 }
})
