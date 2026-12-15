import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {views,walks,movie} from '../src/places.js'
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
test('stay on the bridge and outside the library',()=>{
 assert.equal(floorAt(760,543,boxes),null)
 assert.equal(floorAt(852,728,boxes),null)
 assert.equal(floorAt(857,695.5,boxes),.22)
})
