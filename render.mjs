// node render.mjs scene.html stills [times...]   -> stills/sheet.png
// node render.mjs scene.html full out.mp4 [scale] -> resumable: run it again and it continues. Delete segs/ after changing the scene.
import {chromium} from 'playwright-core';import http from 'http';import fs from 'fs';import {spawn,execFileSync} from 'child_process';
const [,,scene,mode,...a]=process.argv,FPS=30,scale=mode==='full'?(a[1]||'0.8'):'0.8';
const srv=http.createServer((q,r)=>{const p='.'+decodeURIComponent(q.url.split('?')[0]);if(!fs.existsSync(p)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':/\.m?js$/.test(p)?'text/javascript':p.endsWith('.html')?'text/html':'application/octet-stream'});r.end(fs.readFileSync(p))}).listen(0);
const b=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1080,height:1920}});let bad=0;p.on('console',m=>{if(!/ReadPixels|404/.test(m.text()))console.log(m.text())});p.on('pageerror',e=>{bad=1;console.log('SCENE ERROR',e.message)});
await p.goto(`http://localhost:${srv.address().port}/${scene}?scale=${scale}`);
await p.waitForFunction('window.ready',null,{timeout:120000}).catch(()=>{console.log('scene never became ready');process.exit(1)});
const D=await p.evaluate('DUR'),S=await p.evaluate('STARTS'),shot=async t=>Buffer.from(await p.evaluate(t=>frame(t),t),'base64');const t0=Date.now();
if(mode==='stills'){fs.rmSync('stills',{recursive:true,force:true});fs.mkdirSync('stills');const ts=a.length?a.map(Number):[0,...S.flatMap(([s,e])=>[s+(e-s)*.45,e-.25])];
 for(let i=0;i<ts.length;i++)fs.writeFileSync(`stills/${String(i).padStart(2,0)}.jpg`,await shot(ts[i]));
 execFileSync('ffmpeg',['-v','error','-y','-i','stills/%02d.jpg','-vf',`scale=360:-2,tile=6x${Math.ceil(ts.length/6)}`,'-frames:v','1','stills/sheet.png']);console.log('stills/sheet.png times:',ts.map(t=>t.toFixed(1)).join(' '),'| sec/frame',((Date.now()-t0)/ts.length/1000).toFixed(2))}
else{const N=Math.floor(D*FPS),C=120;fs.mkdirSync('segs',{recursive:true});const list=[];let done=0;
 for(let s=0;s<N;s+=C){const f=`segs/${String(s).padStart(5,0)}.mp4`;list.push(f);if(fs.existsSync(f))continue;
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',''+FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',f+'.tmp.mp4'],{stdio:['pipe','inherit','inherit']});
  for(let i=s;i<Math.min(N,s+C);i++){const buf=await shot(i/FPS);done++;if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));fs.renameSync(f+'.tmp.mp4',f);const el=(Date.now()-t0)/1000;console.log(`${Math.min(N,s+C)}/${N} frames, ${(el/done).toFixed(2)} s/frame, about ${Math.round((N-s-C)*el/done/60)} min left`)}
 fs.writeFileSync('segs/list.txt',list.map(f=>`file '${f.slice(5)}'`).join('\n'));
 execFileSync('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i','segs/list.txt','-i','a.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','21','-maxrate','10M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',a[0]||'out.mp4'],{stdio:'inherit'});console.log('DONE',a[0]||'out.mp4')}
await b.close();srv.close();process.exit(bad);
