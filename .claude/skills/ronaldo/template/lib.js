// Building blocks. Every time is in SOURCE seconds of raw.mp4.
// icon drawn stroke by stroke: src time t, duration d
const svg=(b,st,t,d=.5)=>`<svg viewBox="0 0 100 100" class="dr" data-d="${t},${d}" style="position:absolute;fill:none;stroke-width:4;stroke-linecap:round;stroke-linejoin:round;${st}">${b}</svg>`;
const ball='<circle cx="50" cy="50" r="42"/><path d="M50 32l17 12-6 20H39l-6-20zM50 32V8M67 44l23-7M61 64l14 19M39 64L25 83M33 44L10 37"/>';
const heart='<path d="M50 86C20 62 8 48 8 32 8 18 19 10 30 10c9 0 16 5 20 13 4-8 11-13 20-13 11 0 22 8 22 22 0 16-12 30-42 54z"/><path d="M22 32c0-6 4-10 9-10" />';
const cloud='<path d="M20 62a17 17 0 0 1 3-34 24 24 0 0 1 45-3 19 19 0 0 1 11 37z"/><path d="M32 74l-5 12M50 74l-5 12M68 74l-5 12"/>';
const ppl=[0,1,2,3,4].map(j=>`<svg viewBox="0 0 40 60" width="${j==2?84:64}" fill="#fff"><circle cx="20" cy="13" r="11"/><path d="M2 58c0-20 6-30 18-30s18 10 18 30z"/></svg>`).join('');
const im=(n,st,k=1920,w=1080,t="")=>`<div class="im" data-from="${t}" data-n="${n}" data-h="${k}" data-w="${w}" style="${st}"></div>`;
const BOX='left:70px;top:330px;width:940px;height:1180px;border-radius:56px';
const box=n=>`<div class="ins">${im(n,BOX,1180,940)}<div class="bs"></div></div>`;
const boxS=n=>`<div class="ins">${im(n,'left:70px;top:290px;width:940px;height:820px;border-radius:56px',820,940)}<div class="bs" style="top:780px;height:330px"></div></div>`;
const people=t=>`<div class="pp" data-t="${t}">${ppl}</div>`;
const full=n=>im(n,'inset:0')+'<div class="sh"></div>';
const T=(y,h,c='')=>`<div class="t ${c}" style="top:${y}px">${h}</div>`;
// i('word@src word@src'), words appear at their time
const i=s=>`<div class="i">${s.split(' ').map(w=>{const[a,b]=w.split('@');return `<span class="wd" data-t="${b}">${a.replace(/_/g,' ')}</span>`}).join(' ')}</div>`;
const k=(w,s,t,e,f)=>`<div class="k" style="font-size:${s}px"><span class="kw ${f?'fl':''}" data-t="${t}" data-e="${e}">${w}</span></div>`;
const P='<div class="p"></div>';
const ring=(t,y=845)=>`<svg class="dr" data-d="${t},.5" style="position:absolute;left:20px;top:${y}px" width="1040" height="330" fill="none" stroke="var(--card)" stroke-width="5" stroke-linecap="round"><path d="M880 60C640 0 180 10 60 110c-120 110 160 190 480 185 330-5 510-90 460-180C960 50 760 25 600 28"/></svg>`;
const under=(t,y=1660)=>`<svg class="dr" data-d="${t},.36" style="position:absolute;left:70px;top:${y}px" width="940" height="70" fill="none" stroke="var(--acc)" stroke-width="13" stroke-linecap="round"><path d="M10 40C250 8 620 6 925 26C700 26 430 36 260 58"/></svg>`;
// phone feed: clip A, swipes to clip B at src time t, heart lights up at src time like
const phone=(A,B,t,like)=>`<div class="ph" data-t="${t}" data-like="${like}"><div class="feed">${im(A,'left:0;top:0;width:640px;height:1170px',1170,640)}${im(B,'left:0;top:1170px;width:640px;height:1170px',1170,640,t)}</div><div class="phs"></div><div class="top"><span>‹</span><b>Reels</b><span>◎</span></div>
<div class="side"><div class="like">♥<s>12K</s></div><div><svg width="46" height="46" viewBox="0 0 46 46" fill="none" stroke="#fff" stroke-width="4"><path d="M23 5a18 18 0 1 1-9 33l-9 3 3-9A18 18 0 0 1 23 5z"/></svg><s>348</s></div><div>➤<s>96</s></div><div>⋯</div></div><div class="usr"><em></em>username <u>Follow</u></div><div class="cap"></div><div class="cap" style="width:220px;bottom:44px"></div></div>`;
// video seen through giant letters, footage inside the word
const cut=(n,w,s,y,h)=>`<div class="ins"><div class="im cut" data-from="" data-n="${n}" data-h="${h}" data-w="1080" style="left:0;top:${y}px;width:1080px;height:${h}px;font-size:${s}px;line-height:${h}px">${w}</div></div>`;
// three bands that slide in from alternating sides at src times [t1,t2,t3]
const bands=(a,ts,y=150,h=430)=>a.map((n,q)=>`<div class="bn" data-t="${ts[q]}" data-s="${q%2?1:-1}" style="position:absolute;left:0;top:${y+q*(h+18)}px;width:1080px;height:${h}px;overflow:hidden">${im(n,`left:0;top:${(h-600)/2}px;width:1080px;height:600px`,600,1080)}</div>`).join('');
