import {createRequire} from 'node:module'
import {existsSync,readFileSync,writeFileSync,mkdirSync,renameSync} from 'node:fs'
import {spawn,execFileSync} from 'node:child_process'
import {createServer} from 'node:http'
import {once} from 'node:events'
import {resolve,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
import {shots} from '../shared/timeline.js'
process.chdir(dirname(fileURLToPath(import.meta.url))+'/..')
const args=Object.fromEntries(process.argv.slice(2).map(a=>a.slice(2).split('=')))
const mode=args.mode
if(!['contact-sheet','benchmark','animatic','master'].includes(mode))throw Error('Specify --mode=contact-sheet|animatic|benchmark|master')
const small=mode==='animatic',W=small?640:1920,H=small?268:804
const py=existsSync('/opt/film-venv/bin/python')?'/opt/film-venv/bin/python':'python'
const modules='/opt/film-runtime/node_modules'
const vendor=existsSync(modules+'/three')?modules+'/three':'shared/vendor/three'
if(existsSync('/opt/pw-browsers'))process.env.PLAYWRIGHT_BROWSERS_PATH='/opt/pw-browsers'
const {chromium}=createRequire(import.meta.url)(existsSync(modules+'/playwright')?modules+'/playwright':'playwright')
for(const d of ['previews','.cache'])mkdirSync(d,{recursive:true})
if(!existsSync('.cache/field.png'))execFileSync(py,['scripts/fields.py'])
if((small||mode==='master')&&!existsSync('audio/master.wav'))execFileSync(py,['audio/generate_score.py'],{stdio:'inherit'})
let enc
const server=createServer(async(req,res)=>{
 const path=req.url.split('?')[0]
 if(path==='/frame'&&enc){
  for await(const b of req)if(!enc.stdin.write(b))await once(enc.stdin,'drain')
  return res.end('ok')
 }
 if(path==='/favicon.ico')return res.end()
 if(path==='/'){res.setHeader('Content-Type','text/html');return res.end('<script type="module" src="/shared/main.js"></script>')}
 const file=resolve(path.replace(/^\/vendor\/three\//,'/'+vendor+'/').slice(1))
 if(!(file.startsWith(process.cwd()+'/')||file.startsWith(modules+'/three/'))||!existsSync(file)){res.statusCode=404;return res.end()}
 res.setHeader('Content-Type',path.endsWith('.js')?'text/javascript':path.endsWith('.png')?'image/png':'text/plain')
 res.end(readFileSync(file))
}).listen(0,'127.0.0.1')
await once(server,'listening')
const browser=await chromium.launch({executablePath:existsSync(chromium.executablePath())?undefined:'/usr/bin/chromium',
 args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist']})
try{
 const page=await browser.newPage()
 let failed=false
 page.on('pageerror',e=>{failed=true;console.error(e)})
 page.on('console',m=>{if(m.type()==='error'){console.error(m.text());if(m.text().includes('Shader Error'))failed=true}})
 await page.goto('http://127.0.0.1:'+server.address().port+'/?'+W+'x'+H)
 await page.waitForFunction(()=>!!window.renderFrame)
 async function encode(start,end,out){
  const temp=out+'.partial.mp4'
  enc=spawn('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-framerate','24','-i','-','-vf',small?'vflip':'vflip,pad=1920:1080:0:138:black','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset',small?'veryfast':'medium',...(small?['-b:v','830k','-maxrate','940k','-bufsize','1800k']:['-crf','15']),temp],{stdio:['pipe','inherit','inherit']})
  const done=once(enc,'close'),t=Date.now()
  for(let f=start;f<end;f+=24){
   await page.evaluate(async([a,b])=>{
    let pending
    for(let j=a;j<b;j++){
     const el=window.renderFrame(j),gl=el.getContext('webgl2')
     const pixels=new Uint8Array(el.width*el.height*4)
     gl.readPixels(0,0,el.width,el.height,gl.RGBA,gl.UNSIGNED_BYTE,pixels)
     if(gl.isContextLost())throw Error('WebGL context lost')
     await pending;pending=fetch('/frame',{method:'POST',body:pixels})
    }
    await pending
   },[f,Math.min(f+24,end)])
   if(failed)throw Error('Renderer failure')
   console.log(Math.min(f+24,end),((Date.now()-t)/1000).toFixed(2)+'s')
  }
  enc.stdin.end();if((await done)[0])throw Error('ffmpeg failed')
  renameSync(temp,out);enc=null
  return (Date.now()-t)/1000/(end-start)
 }
 if(mode==='contact-sheet'){
  for(const s of shots){
   if(args.only&&!args.only.split(',').includes(s.id))continue
   const data=await page.evaluate(f=>window.renderFrame(f).toDataURL(),s.hero)
   if(failed)throw Error('Shader failed')
   writeFileSync('.cache/'+s.id+'.png',Buffer.from(data.split(',')[1],'base64'));console.log(s.id)
  }
  execFileSync(py,['scripts/sheet.py',JSON.stringify(shots)])
 }else if(mode==='benchmark'){
  await page.evaluate(()=>window.renderFrame(1939).toDataURL())
  console.log('seconds/frame',await encode(1940,1964,'.cache/benchmark.mp4'))
 }else{
  const dir=small?'.cache/animatic':'master'
  mkdirSync(dir,{recursive:true})
  const parts=[]
  for(const s of shots){
   console.log('Shot',s.id,new Date().toISOString())
   const file=dir+'/'+s.id+'.mp4'
   if(!existsSync(file)||(args.only?args.only.split(',').includes(s.id):small))await encode(s.start,s.end,file)
   parts.push("file '"+resolve(file)+"'")
  }
  writeFileSync('.cache/concat.txt',parts.join('\n'))
  // AAC uses overlapping windows. A short guard keeps their tails out of the 12-frame vacuum.
  // The AAC zero run lands 320 samples late on the bundled FFmpeg. Compensate in track PTS.
  // Preserve the PCM gate unaltered in the lossless master export.
  const sound=small?['-af','afade=t=out:ss=3765720:ns=600:curve=hsin:enable=lt(t\\,78.75),afade=t=in:ss=3792480:ns=240:curve=hsin:enable=gte(t\\,78.75),apad=pad_len=320,asetpts=PTS-320', '-c:a','aac','-b:a','128k','-movie_timescale','48000']:['-c:a','alac']
  execFileSync('ffmpeg',['-loglevel','error','-y','-f','concat','-safe','0','-i','.cache/concat.txt','-i','audio/master.wav','-c:v','copy',...sound,'-movflags','+faststart',small?'previews/animatic_preview.mp4':'master/primary_ignition.mp4'])
 }
}finally{enc?.stdin.end();await browser.close();server.close()}
