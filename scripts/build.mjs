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

// The README preview is generated from the same data as the interactive map.
const { basemap, markers, traceLine }=await import('../src/map.js')
const { routeBetween }=await import('../src/walk.js')
const route=routeBetween(1,14)
const artwork=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="300 382 790 592" width="1580" height="1184" font-family="'PingFang SC','Microsoft YaHei',sans-serif">
 <title>珠海校区步行路线示意图 · 海琴楼前至博物馆规划选址</title>
 ${basemap()}
 ${traceLine(route.points)}
 ${markers(route.start,route.end)}
 <g fill="#163d30">
  <text x="336" y="764" font-size="11" letter-spacing="2">SYSU  /  ZHUHAI</text>
  <text x="333" y="803" font-size="30" font-weight="700">走过若海桥</text>
  <text x="335" y="834" font-size="14">海琴楼前 → 博物馆（规划）</text>
  <path d="M336 855h40" stroke="#cf542d" stroke-width="4"/>
  <text x="335" y="910" font-size="13">模型步行示意 · 仅供观赏</text>
  <g transform="translate(335,414)"><text x="0" y="0" font-size="11" text-anchor="middle">N</text><path d="M0 5L7 28 0 23 -7 28Z"/></g>
 </g>
</svg>`
await writeFile('docs/assets/route.svg',artwork.replace(/[ \t]+$/gm,'')+'\n')
