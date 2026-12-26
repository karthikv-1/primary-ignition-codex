import {createRequire} from 'node:module';
import {spawn,execFileSync} from 'node:child_process';
import {createServer} from 'node:http';
import {existsSync,readFileSync,mkdirSync} from 'node:fs';
import {once} from 'node:events';
import {resolve} from 'node:path';
import {performance} from 'node:perf_hooks';
const require=createRequire(import.meta.url);
const {chromium}=require(existsSync('/opt/film-runtime/node_modules/playwright')?'/opt/film-runtime/node_modules/playwright':'playwright');
const py=existsSync('/opt/film-venv/bin/python')?'/opt/film-venv/bin/python':'python';
if(existsSync('/opt/pw-browsers'))process.env.PLAYWRIGHT_BROWSERS_PATH='/opt/pw-browsers';
const [mode,...args]=process.argv.slice(2),small=['animatic','proof'].includes(mode),W=small?640:1920,H=small?268:804;
const heroes=[96,288,468,564,720,864,984,1248],dir='previews_v2';
if(!['proof','sheet','benchmark','animatic','mux'].includes(mode))throw Error('Expected proof [frames…], sheet, benchmark, animatic or mux');
mkdirSync(dir,{recursive:true});mkdirSync('.cache',{recursive:true});
function mux(){
  // Put the end of the AAC overlap window at sample 936000 on the movie clock.
  // Shift the input and its timestamps equally so transients elsewhere stay in sync.
  const gate=['adelay=960S:all=1',
    'afade=t=out:ss=934360:ns=600:curve=hsin:enable=lt(t\\,19.75)',
    'afade=t=in:ss=961200:ns=240:curve=hsin:enable=gte(t\\,19.75)',
    'asetpts=PTS-960'].join(',');
  execFileSync('ffmpeg',['-loglevel','error','-y','-i','.cache/cut.mp4','-i','audio/master.wav','-c:v','copy','-af',gate,'-c:a','aac','-b:a','256k','-movie_timescale','48000','-movflags','+faststart',dir+'/animatic_v2.mp4'],{stdio:'inherit'});
}
if(mode==='mux'){mux();process.exit()}
if(!existsSync('.cache/hull.png'))execFileSync(py,['scripts/fields.py'],{stdio:'inherit'});
let sink;
const server=createServer(async(req,res)=>{
  if(req.url==='/pixels' && req.method==='POST'){
    for await(const chunk of req)if(!sink.write(chunk))await once(sink,'drain');
    res.end();return;
  }
  const path=resolve('.'+req.url.split('?')[0]);
  if(!['src/','.cache/'].some(s=>path.startsWith(resolve(s)+'/'))||!existsSync(path)){res.writeHead(404).end();return}
  res.setHeader('content-type',path.endsWith('.js')?'text/javascript':path.endsWith('.html')?'text/html':path.endsWith('png')?'image/png':'text/plain');
  res.end(readFileSync(path));
});
server.listen(0,'127.0.0.1');await once(server,'listening');
const browser=await chromium.launch({executablePath:existsSync(chromium.executablePath())?chromium.executablePath():'/usr/bin/chromium',
  args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
try{
  const page=await browser.newPage();
  page.on('pageerror',e=>console.error(e));page.on('console',m=>{if(m.type()==='error')console.error(m.text())});
  await page.goto('http://127.0.0.1:'+server.address().port+'/src/index.html?'+W);
  await page.waitForFunction(()=>window.sendFrame!==undefined);
  const send=f=>page.evaluate(f=>window.sendFrame(f),f);
  function encode(opts){
    const enc=spawn('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-framerate','24','-i','pipe:0','-vf','vflip',...opts],{stdio:['pipe','inherit','inherit']});
    sink=enc.stdin;return once(enc,'close');
  }
  if(mode==='animatic'||mode==='benchmark'){
    const test=mode==='benchmark',n=test?24:1440;
    if(test)await page.evaluate(()=>{window.renderFrame(540)});
    const start=performance.now();
    const done=encode(['-pix_fmt','yuv420p','-c:v','libx264','-threads','2',...(test?['-crf','15','-preset','medium','-f','null','-']:['-preset','veryfast','-crf','16','-maxrate','1630k','-bufsize','2350k','.cache/cut.mp4'])]);
    for(let i=0;i<n;i++){
      await send(i+(test?540:0));
      if(i%48===0)console.log(i,((performance.now()-start)/1000).toFixed(2));
    }
    const feed=performance.now()-start;sink.end();if((await done)[0])throw Error('encoding failed');
    const sec=(performance.now()-start)/1000;
    console.log({feed:feed/1000,sec,perFrame:sec/n,projectedMinutes:sec*24/n});
    if(!test)mux();
  }else{
    for(const f of (args.length?args.map(Number):heroes)){
      const done=encode(['-frames:v','1','-pix_fmt','rgb24','-update','1','.cache/'+mode+f+'.png']);
      await send(f);sink.end();if((await done)[0])throw Error('still failed');
      console.log(f);
    }
    if(mode==='sheet')execFileSync(py,['scripts/sheet.py']);
  }
}finally{await browser.close();server.close()}
