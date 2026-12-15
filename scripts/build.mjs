import { build } from 'esbuild'
import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises'
import { existsSync } from 'node:fs'
const complete=existsSync('docs/assets/zhuhai.mp4') && existsSync('docs/assets/atlas-7.jpg')
await mkdir('docs/assets', { recursive:true })
for(const file of ['mark.svg','style.css'])await copyFile('src/'+file,'docs/'+file)
let html=await readFile('src/index.html','utf8')
if(complete)await copyFile('src/atlas.html','docs/atlas.html')
else html=html.replace(/.*data-mode="film".*\n/,'').replace(/.*class="atlas".*\n/,'')
 .replace(/.*class="film-guide".*\n/,'').replace(/<a href="assets\/zhuhai.mp4[^"]*".*?<\/a>/,'')
await writeFile('docs/index.html',html)
await copyFile('node_modules/three/LICENSE','licenses/three.txt')
await build({entryPoints:['src/app.js'],outfile:'docs/app.js',bundle:true,minify:true,
 define:{HAS_MOVIE:JSON.stringify(complete)},target:'es2022',legalComments:'inline'})
