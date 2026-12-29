// node render2.js <scene.html> <out_dir> <fps> [t1,t2,...]   (senza tempi: video completo, in parti parallele)
const http=require('http'),fs=require('fs'),path=require('path'),os=require('os'),{spawn,execFileSync}=require('child_process');
const {chromium}=require('playwright');
const [,,SCENE,OUT0,FPS0,ONLY]=process.argv, FPS=+FPS0, OUT=path.resolve(OUT0), ROOT=path.join(__dirname,'..');
const types={'.html':'text/html','.js':'text/javascript','.json':'application/json'};
const srv=http.createServer((q,r)=>{const p=decodeURIComponent(q.url.split('?')[0]);
  const f=p==='/'?path.join(__dirname,SCENE):p.startsWith('/out/')?path.join(OUT,p.slice(5)):path.join(ROOT,p);
  fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();}else{r.writeHead(200,{'Content-Type':types[path.extname(f)]||'application/octet-stream'});r.end(d);}});}).listen(0);
const open1=async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const p=await b.newPage({viewport:{width:720,height:1280}});p.on('pageerror',e=>console.log('[err]',e.message));p.on('console',m=>{if(m.type()==='error')console.log('[page]',m.text());});
  await p.goto(`http://localhost:${srv.address().port}/`);await p.waitForFunction('window.READY===true',null,{timeout:60000,polling:200}).catch(async e=>{await b.close();throw e;});return [b,p];};
const open=async()=>{for(let k=1;;k++)try{return await open1();}catch(e){if(k>3)throw e;console.log('avvio lento, riprovo',k);}};
(async()=>{
  if(ONLY){const [b,p]=await open();for(const t of ONLY.split(',').map(Number)){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:`${OUT}/f_${t}.jpg`,type:'jpeg',quality:90});}await b.close();}
  else{const dur=JSON.parse(fs.readFileSync(`${OUT}/timeline.json`)).duration,n=Math.floor(dur*FPS),K=Math.max(1,Math.min(6,os.cpus().length)),t0=Date.now();let done=0;
    const pages=[];for(let k=0;k<K;k++)pages.push(await open());   // uno alla volta: in parallelo qualcuno puo' bloccarsi
    await Promise.all([...Array(K)].map(async(_,k)=>{const [b,p]=pages[k],a=Math.floor(n*k/K),z=Math.floor(n*(k+1)/K);
      const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',`${OUT}/part${k}.mp4`],{stdio:['pipe','inherit','inherit']});
      for(let i=a;i<z;i++){const t=i/FPS;let s;
        if(t<3.05){await p.evaluate(t=>renderAt(t),t);s=await p.screenshot({type:'jpeg',quality:94});}   // c'e' il testo sopra la scena
        else s=Buffer.from((await p.evaluate(t=>{renderAt(t);return document.querySelector('canvas').toDataURL('image/jpeg',.94)},t)).slice(23),'base64');if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r));if(++done%300===0)console.log(done,'/',n,((Date.now()-t0)/1000).toFixed(0)+'s');}
      ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();}));
    fs.writeFileSync(`${OUT}/parts.txt`,[...Array(K)].map((_,k)=>`file 'part${k}.mp4'`).join('\n'));
    execFileSync('ffmpeg',['-y','-loglevel','error','-f','concat','-safe','0','-i',`${OUT}/parts.txt`,'-i',`${OUT}/audio.wav`,'-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',`${OUT}/video.mp4`]);}
  srv.close();console.log('done');
})();
