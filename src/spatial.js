import * as T from 'three'

// A campus-wide bounding sphere defeats frustum culling in a narrow street.
// Keep the GLB intact for download, but index nearby faces in small groups
// for the viewer. All groups reuse the original vertex and colour buffers.
function blocks(mesh, size){
 const geo=mesh.geometry, pos=geo.attributes.position
 const index=geo.index.array
 const buckets=new Map()
 const v=new T.Vector3()
 for(let i=0;i<index.length;i+=3){
  v.fromBufferAttribute(pos,index[i])
  const key=Math.floor(v.x/size)*1024+Math.floor(v.z/size)
  if(!buckets.has(key))buckets.set(key,{box:new T.Box3(),faces:[]})
  const {box,faces}=buckets.get(key)
  for(let k=i;k<i+3;k++){
   faces.push(index[k])
   box.expandByPoint(v.fromBufferAttribute(pos,index[k]))
  }
 }
 for(const {box,faces} of buckets.values()){
  const g=new T.BufferGeometry()
  for(const [attr,buffer] of Object.entries(geo.attributes))g.setAttribute(attr,buffer)
  g.setIndex(new T.BufferAttribute(new index.constructor(faces),1))
  g.boundingBox=box
  g.boundingSphere=box.getBoundingSphere(new T.Sphere())
  const part=new T.Mesh(g,mesh.material)
  part.castShadow=mesh.castShadow
  part.receiveShadow=mesh.receiveShadow
  mesh.parent.add(part)
 }
 mesh.removeFromParent()
}

export function partition(campus,trees){
 for(const key of ['Haiqin','Teaching','Avenue','Bay','Mountains']){
  const mesh=campus.getObjectByName(key)
  if(mesh?.geometry.index)blocks(mesh,key==='Mountains'?330:108)
 }
 if(!trees.length)return
 const groups=new Map(),matrix=new T.Matrix4()
 // The GLB uses one material per tree species. Store the colour on each
 // instance so a grove needs only one draw call regardless of species.
 for(const tree of trees){
  for(let i=0;i<tree.count;i++){
   tree.getMatrixAt(i,matrix)
   const e=matrix.elements
   const key=Math.floor(e[12]/118)*1024+Math.floor(e[14]/118)
   if(!groups.has(key))groups.set(key,[])
   groups.get(key).push([tree,i])
  }
  tree.removeFromParent()
 }
 const geometry=trees[0].geometry
 const material=trees[0].material.clone()
 material.color.set(0xffffff)
 trees.length=0
 for(const entries of groups.values()){
  const group=new T.InstancedMesh(geometry,material,entries.length)
  entries.forEach(([tree,id],i)=>{
   tree.getMatrixAt(id,matrix)
   group.setMatrixAt(i,matrix)
   group.setColorAt(i,tree.material.color)
  })
  group.computeBoundingSphere()
  group.castShadow=group.receiveShadow=true
  campus.add(group)
  trees.push(group)
 }
}
