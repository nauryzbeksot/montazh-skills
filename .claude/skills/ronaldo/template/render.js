// node render.js sheet -> preview.jpg (one still per scene) | node render.js -> out/*.jpg (all frames) + info.json
const {chromium}=require('playwright');const fs=require('fs');const sheet=process.argv[2]=='sheet';
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});let bad=0,next=0;
const mk=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{bad=1;console.log('ERR',e.message)});await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>document.fonts.ready);return p};
const p0=await mk();const I=await p0.evaluate(()=>info);fs.writeFileSync('info.json',JSON.stringify(I));
const n=Math.round(I.dur*30),st=I.scenes.map(s=>Math.round(s[0]*30));
const list=sheet?st.map((s,j)=>(st[j+1]??n-10)-2):[...Array(n).keys()],dir=sheet?'still':'out';
fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);
const ps=[p0,await mk(),await mk(),await mk()];
await Promise.all(ps.map(async p=>{while(next<list.length){const f=list[next++];await p.evaluate(f=>seek(f),f);await p.screenshot({path:`${dir}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:100})}}));
if(sheet){const q=await b.newPage({viewport:{width:1500,height:900}});await q.setContent(`<body style="margin:0;padding:24px;background:#17101c;color:#fff;font:24px Inter;display:flex;flex-wrap:wrap;gap:24px;justify-content:center">`+list.map((f,j)=>`<div style="text-align:center"><img style="width:340px;border-radius:18px;display:block;margin-bottom:8px" src="data:image/jpeg;base64,${fs.readFileSync(`still/${String(f).padStart(4,'0')}.jpg`).toString('base64')}">${j+1}. ${I.scenes[j][0].toFixed(1)}</div>`).join(''));await q.waitForTimeout(400);await q.screenshot({path:'preview.jpg',type:'jpeg',quality:92,fullPage:true})}
await b.close();console.log(dir,list.length,'dur',I.dur.toFixed(2));process.exit(bad)})()
