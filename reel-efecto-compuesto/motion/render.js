// python3 sound.py; node render.js   -> los dos MP4 (1080x1920, 30 fps)
// node render.js A   |   node render.js B   -> solo uno (se pueden correr en paralelo)
// node render.js still A 3  -> un cuadro PNG para revisar
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),path=require('path');
const FPS=30,dir=__dirname,[,,mode,...rest]=process.argv;
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>console.error('ERROR',e.message));
 await p.goto('file://'+path.join(dir,'motion.html')+'#r');await p.evaluate(()=>window.ready.then(()=>1));
 const grab=(c,t,n,q)=>p.evaluate(([c,t,n,q])=>{frame(c,t,n);return cv.toDataURL(q?'image/jpeg':'image/png',.95).split(',')[1]},[c,t,n,q]);
 if(mode==='still'){const [c,...ts]=rest;for(const t of ts)fs.writeFileSync(path.join(process.env.OUT||dir,`s_${c}_${t}.png`),Buffer.from(await grab(c,+t,1,0),'base64'));await b.close();return}
 for(const [c,name] of [['A','MG-1-escena-4'],['B','MG-2-escena-6']]){if(mode&&mode!==c)continue;const D=await p.evaluate(c=>DUR[c],c),N=Math.round(D*FPS);
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-i',path.join(dir,name+'.wav'),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','slow','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',path.join(dir,'..',name+'.mp4')],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<N;i++){const t=i/FPS;const fast=c==='B'&&((t>3.4&&t<7.2)||(t>8.3&&t<9.7));const buf=Buffer.from(await grab(c,t,fast?12:3,1),'base64');if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log(name,N,'cuadros')}
 await b.close()})();
