# ------------------------------------------------------------------
# 11. SES GİRİŞİ: Chrome köprüsü (+ SpeechRecognition)
# ------------------------------------------------------------------
_vcmd_lock = threading.Lock()

_VOICE_PAGE = """<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1,user-scalable=no"><title>J.A.R.V.I.S SES</title>
<style>
body{margin:0;background:#000a15;color:#00d4ff;font-family:monospace;display:flex;flex-direction:column;height:100vh}
h1{letter-spacing:6px;font-size:.95rem;text-align:center;margin:8px 0 2px;text-shadow:0 0 14px #0cf}
#st{text-align:center;font-size:.7rem;opacity:.8;min-height:1.2em}
#log{flex:1;overflow:auto;padding:8px 12px;font-size:.85rem}
.m{margin:5px 0;padding:6px 9px;border-radius:8px;max-width:88%;white-space:pre-wrap}
.j{background:rgba(0,180,255,.1);border:1px solid rgba(0,210,255,.3)}
.s{background:rgba(255,200,0,.1);border:1px solid rgba(255,200,0,.3);margin-left:auto;color:#ffd24a}
.x{color:#ff6b6b}
.b{display:flex;gap:8px;padding:8px;flex-wrap:wrap;justify-content:center}
button{background:rgba(0,180,255,.08);border:1px solid rgba(0,210,255,.4);color:#00d4ff;padding:12px 14px;border-radius:8px;font-size:.9rem;cursor:pointer}
button.on{background:rgba(0,255,150,.2);border-color:#00ff96;color:#00ff96}
input{flex:1;min-width:150px;background:#001428;border:1px solid rgba(0,210,255,.4);color:#fff;padding:10px;border-radius:8px}
#ov{position:fixed;inset:0;background:rgba(0,10,21,.96);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;z-index:9;text-align:center;padding:20px}
#ov button{font-size:1.2rem;padding:18px 30px}
#orb{width:100%;height:52vh;min-height:240px;flex:0 0 auto;display:block;cursor:pointer}
body{transition:background .6s,color .6s}
body.ult{background:#0f0004;color:#ff4a55}
body.ult h1{text-shadow:0 0 14px #f23}
body.ult button{background:rgba(255,40,60,.08);border-color:rgba(255,70,90,.45);color:#ff4a55}
body.ult button.on{background:rgba(255,120,0,.2);border-color:#ff8a00;color:#ffa040}
body.ult input{background:#1a0008;border-color:rgba(255,70,90,.45)}
body.ult .j{background:rgba(255,40,60,.1);border-color:rgba(255,70,90,.35)}
#log{min-height:70px}
</style></head><body>
<div id=ov><div style="font-size:1.1rem;letter-spacing:5px">J.A.R.V.I.S</div>
<button onclick="go()">▶ SESİ BAŞLAT</button><div style="font-size:.75rem;opacity:.7">Tıkla, sonra mikrofon iznini ver.<br>Bu sekme açık kalmalı.</div></div>
<h1 id=h1>J.A.R.V.I.S — SES</h1><canvas id=orb onclick="nextMode()" title="efekti değiştir"></canvas><div id=st>hazır</div><div id=log></div>
<div class=b><button id=bw onclick="togw()">👂 UYANMA: HEY JARVIS</button><button id=bm onclick="tog()">🎙 SÜREKLİ DİNLE</button><button onclick="once()">🎤 BİR KEZ</button><button onclick="stopAll()">⏹ SUSTUR</button><button id=bo onclick="nextMode()">🌀 EFEKT</button></div>
<div class=b><input id=ti placeholder="komut yaz..." onkeydown="if(event.key==='Enter')snd()"><button onclick="snd()">➤</button></div>
<script>
const SR=window.SpeechRecognition||window.webkitSpeechRecognition,L=document.getElementById('log'),ST=document.getElementById('st');
let rec=null,always=false,speaking=false,wantOnce=false,started=false,wake=true;
try{if(localStorage.getItem('wake')==='0')wake=false}catch(e){}
function log(c,t){const d=document.createElement('div');d.className='m '+c;d.textContent=t;L.appendChild(d);L.scrollTop=L.scrollHeight}
function setSt(t){ST.textContent=t}
function post(u,o){return fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(o)}).catch(()=>{})}
function go(){started=true;document.getElementById('ov').style.display='none';initMic();sync();setTimeout(maybe,500);
 try{speechSynthesis.speak(new SpeechSynthesisUtterance(' '))}catch(e){} if(!SR)log('x','Bu tarayıcı konuşma tanımayı desteklemiyor, Chrome kullan.');}
function speak(t,eng){if(!('speechSynthesis' in window))return;const u=new SpeechSynthesisUtterance(t);u.lang=(eng||LANG==='en')?'en-US':'tr-TR';u.rate=ult?.78:.95;u.pitch=ult?.12:.8;
 const v=speechSynthesis.getVoices().find(v=>v.lang&&v.lang.toLowerCase().startsWith(eng?'en':'tr'));if(v)u.voice=v;
 u.onboundary=()=>{pulse=1};u.onstart=()=>{speaking=true;stopRec();setSt('konuşuyor...')};u.onend=u.onerror=()=>{speaking=false;setSt('hazır');setTimeout(maybe,250)};speechSynthesis.speak(u)}
function beep(hi){try{if(!auCtx)auCtx=new (window.AudioContext||window.webkitAudioContext)();if(auCtx.state==='suspended')auCtx.resume();
 const o=auCtx.createOscillator(),g=auCtx.createGain();o.type=ult?'sawtooth':'sine';o.frequency.value=ult?(hi?220:150):(hi?880:660);
 g.gain.setValueAtTime(.001,auCtx.currentTime);g.gain.exponentialRampToValueAtTime(.25,auCtx.currentTime+.02);g.gain.exponentialRampToValueAtTime(.001,auCtx.currentTime+.22);
 o.connect(g);g.connect(auCtx.destination);o.start();o.stop(auCtx.currentTime+.25)}catch(e){}}
function startRec(){if(!SR||rec||speaking||!started)return;const me=new SR();rec=me;const wm=wake&&!always&&!wantOnce;me.lang=(ult||wm||LANG==='en')?'en-US':'tr-TR';me.maxAlternatives=5;me.interimResults=wm;me.continuous=false;
 me.onresult=e=>{const r=e.results[e.results.length-1],alts=[];for(let i=0;i<r.length;i++)alts.push(r[i].transcript);const t=alts[0];
  if(wm){if(!r.isFinal){setSt('duyulan: '+t);return}setSt('duyulan: '+t);
   fetch('/api/wake',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t,alts:alts})}).then(x=>x.json()).then(d=>{if(!d.hit)return;beep(true);log('s',t);
    if(!d.cmd){wantOnce=true;setSt('dinliyorum...');if(rec){const o=rec;rec=null;try{o.abort()}catch(x){}}setTimeout(maybe,80)}}).catch(()=>{});return}
  log('s',t);post('/api/heard',{text:t,alts:alts})};
 me.onerror=e=>{if(e.error==='not-allowed'||e.error==='service-not-allowed'){log('x','Mikrofon izni yok: adres çubuğu kilit simgesi → Mikrofon: İzin ver');always=false;wantOnce=false;wake=false;sync()}else if(e.error==='network')log('x','Konuşma tanıma internet ister (Google).')};
 me.onend=()=>{if(rec!==me)return;rec=null;if(wantOnce&&!wm)wantOnce=false;if(!speaking)setSt(wake&&!always?'uyanma kelimesi bekleniyor (hey jarvis)...':'hazır');setTimeout(maybe,120)};
 try{me.start();setSt(wm?'uyanma kelimesi bekleniyor (hey jarvis)...':'dinliyorum...')}catch(e){rec=null}}
function stopRec(){if(rec){const o=rec;rec=null;try{o.abort()}catch(e){}}}
function maybe(){if(speaking||rec)return;if(always||wantOnce||wake)startRec()}
function sync(){document.getElementById('bm').className=always?'on':'';document.getElementById('bw').className=wake?'on':'';document.getElementById('bw').textContent=wake?(ult?'👂 UYANMA: HEY ULTRON':'👂 UYANMA: HEY JARVIS'):'👂 UYANMA KAPALI'}
function togw(){wake=!wake;try{localStorage.setItem('wake',wake?'1':'0')}catch(e){}sync();if(wake)maybe();else if(!always&&!wantOnce)stopRec()}
function tog(){always=!always;sync();if(always)maybe();else stopRec()}
function once(){wantOnce=true;stopRec();maybe()}
function snd(){const i=document.getElementById('ti'),t=i.value.trim();if(!t)return;i.value='';log('s',t);post('/api/cmd',{text:t})}
async function poll(){try{const d=await (await fetch('/api/poll?s='+(started?1:0))).json();if(typeof d.mode==='string')setUlt(d.mode==='ultron');if(typeof d.lang==='string')LANG=d.lang;
 for(const m of d.q){if(m.stop){stopAll();continue}if(m.au){if(started)playAu(m.au);continue}if(!m.nl)log('j',m.t);if(m.sp&&started)speak(m.t,m.eng)}
 if(d.listen&&!wantOnce){wantOnce=true;maybe()}}catch(e){}setTimeout(poll,500)}
if(location.search.indexOf('auto=1')>=0)window.addEventListener('load',()=>setTimeout(go,400));
/* ---- ORB: ses spektrumuna tepki veren JARVIS / ULTRON görseli ---- */
const OC=document.getElementById('orb'),X=OC.getContext('2d'),MN=['TELLER','PARÇACIK','KÜRE'],PI2=6.2832;
let mode=0,W=0,H=0,DPR=1,lvl=0,pulse=0,tt=0,lt=0,dtc=.016,an=null,ad=null,fd=null,micOK=false,ult=false,LANG='tr';
let cr=64,cg=140,cb=255,bgr=0,bgg=8,bgb=22,tk=1,jg=0,curAu=null,auCtx=null,auAn=null,auData=null;
const NB=64,spec=new Float32Array(NB);
try{const m=parseInt(localStorage.getItem('orbmode'));if(m>=0&&m<3)mode=m}catch(e){}
sync();
function mlabel(){document.getElementById('bo').textContent='🌀 EFEKT: '+MN[mode]}
function nextMode(){mode=(mode+1)%3;try{localStorage.setItem('orbmode',mode)}catch(e){}mlabel();X.globalCompositeOperation='source-over';X.fillStyle='rgb('+(bgr|0)+','+(bgg|0)+','+(bgb|0)+')';X.fillRect(0,0,W,H)}
function setUlt(u){if(u===ult)return;ult=u;setTimeout(sync,0);document.body.classList.toggle('ult',u);document.getElementById('h1').textContent=u?'U.L.T.R.O.N — SES':'J.A.R.V.I.S — SES'}
function rs(){DPR=Math.min(2,window.devicePixelRatio||1);const r=OC.getBoundingClientRect();W=r.width;H=r.height;OC.width=Math.max(1,Math.round(W*DPR));OC.height=Math.max(1,Math.round(H*DPR));X.setTransform(DPR,0,0,DPR,0,0)}
window.addEventListener('resize',rs);
function initMic(){try{if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia)return;
 navigator.mediaDevices.getUserMedia({audio:true}).then(s=>{const AC=window.AudioContext||window.webkitAudioContext;const ac=new AC();
 const src=ac.createMediaStreamSource(s);an=ac.createAnalyser();an.fftSize=1024;an.smoothingTimeConstant=.55;src.connect(an);
 fd=new Uint8Array(an.frequencyBinCount);ad=new Uint8Array(an.fftSize);micOK=true}).catch(()=>{})}catch(e){}}
/* Spektrum: mikrofondan gerçek FFT. JARVIS konuşurken TTS sesi analiz edilemediği için konuşma zarfına bağlı sahte spektrum */
function stopAll(){try{speechSynthesis.cancel()}catch(e){}if(curAu){try{curAu.pause()}catch(e){}curAu=null}speaking=false;auAn=null}
function playAu(url){try{if(curAu)curAu.pause()}catch(e){}
 const a=new Audio(url);curAu=a;
 try{if(!auCtx)auCtx=new (window.AudioContext||window.webkitAudioContext)();if(auCtx.state==='suspended')auCtx.resume();
  const src=auCtx.createMediaElementSource(a),n=auCtx.createAnalyser();n.fftSize=1024;n.smoothingTimeConstant=.5;src.connect(n);n.connect(auCtx.destination);auAn=n;auData=new Uint8Array(n.frequencyBinCount)}catch(e){auAn=null}
 a.onplay=()=>{speaking=true;stopRec();setSt('konuşuyor...')};
 const fin=()=>{if(curAu===a){curAu=null;auAn=null;speaking=false;setSt('hazır');setTimeout(maybe,250)}};
 a.onended=fin;a.onerror=fin;a.play().catch(fin)}
function updSpec(){
 const sp=speaking,au=sp&&auAn,mic=!sp&&micOK;
 if(au)auAn.getByteFrequencyData(auData);else if(mic)an.getByteFrequencyData(fd);
 let env=0;
 if(sp&&!au)env=Math.max(.12,.5+.25*Math.sin(tt*8.5)+.18*Math.sin(tt*4.1+1)*Math.sin(tt*1.7)+Math.random()*.12+pulse*.35);
 for(let i=0;i<NB;i++){
  const f=i/NB,band=.5+.5*Math.sin(tt*(5+i*.55)+i*1.9)*Math.sin(tt*(2.3+i*.21)+i);
  let v;
  if(au)v=Math.pow(auData[2+Math.floor(i*1.4)]/255,1.1)*1.5*(1+f*1.6);
  else if(sp)v=env*(.25+.75*band)*(1.15-f*.75);
  else if(mic)v=Math.pow(fd[2+Math.floor(i*1.4)]/255,1.15)*1.5*(1+f*.8);
  else if(rec)v=(.1+.1*band)*(1-f*.5);
  else v=.05+.035*Math.sin(tt*1.3+i*.4)+.02*Math.sin(tt*.7+i*.9);
  v=Math.max(0,Math.min(1,v));
  spec[i]+=(v-spec[i])*(v>spec[i]?.55:.14)}
 let s=0;for(let i=0;i<NB;i++)s+=spec[i]*(i<40?1:.4);
 const tl=Math.min(1,s/NB*2.6);lvl+=(tl-lvl)*(tl>lvl?.4:.1)}
function SA(a,rot){let t=((a/PI2+rot)%1+1)%1;const m=t<.5?t*2:(1-t)*2,x=m*(NB-1),i=x|0,f=x-i;return spec[i]*(1-f)+spec[Math.min(NB-1,i+1)]*f}
function tint(){
 const t=ult?(speaking?[255,150,130]:(rec?[255,95,70]:[235,36,48])):(speaking?[135,205,255]:(rec?[60,230,255]:[64,140,255]));
 const bt=ult?[16,0,4]:[0,8,22];tk+=((ult?1.9:1)-tk)*.06;jg+=((ult?1:0)-jg)*.06;
 cr+=(t[0]-cr)*.07;cg+=(t[1]-cg)*.07;cb+=(t[2]-cb)*.07;bgr+=(bt[0]-bgr)*.07;bgg+=(bt[1]-bgg)*.07;bgb+=(bt[2]-bgb)*.07}
function C(a){return 'rgba('+(cr|0)+','+(cg|0)+','+(cb|0)+','+a+')'}
function CW(a){return 'rgba('+Math.min(255,(cr|0)+110)+','+Math.min(255,(cg|0)+90)+','+Math.min(255,(cb|0)+60)+','+a+')'}
function halo(cx,cy,b,k){const g=X.createRadialGradient(cx,cy,b*.35,cx,cy,b*1.7);g.addColorStop(0,C(0));g.addColorStop(.55,C((.025+lvl*.07)*k));g.addColorStop(.72,C((.07+lvl*.16)*k));g.addColorStop(1,C(0));X.fillStyle=g;X.fillRect(cx-b*2,cy-b*2,b*4,b*4)}
/* dış HUD halkası: tik çizgileri + dönen yaylar */
function hud(cx,cy,b){const Ro=b*1.8;
 X.lineWidth=1+.6*(tk-1);X.strokeStyle=C(.16+lvl*.14);X.beginPath();
 for(let i=0;i<90;i++){const a=i/90*PI2+tt*.04,l=i%5===0?10:4,ca=Math.cos(a),sa=Math.sin(a);X.moveTo(cx+ca*Ro,cy+sa*Ro);X.lineTo(cx+ca*(Ro-l),cy+sa*(Ro-l))}
 X.stroke();
 X.lineWidth=2*tk;X.strokeStyle=C(.3+lvl*.35);
 for(let k=0;k<3;k++){const a0=tt*(.3+k*.18)*(k%2?-1:1)+k*2.1;X.beginPath();X.arc(cx,cy,Ro-14-k*8,a0,a0+.7+lvl*.5);X.stroke()}
 X.lineWidth=.7;X.strokeStyle=C(.1+lvl*.05);X.beginPath();X.arc(cx,cy,Ro-34,0,PI2);X.stroke()}
/* MOD 0: filmdeki gibi çok telli, kuyruklu parlak halka */
const NP=150,xs=new Float32Array(NP+1),ys=new Float32Array(NP+1),STR=[];
for(let k=0;k<10;k++)STR.push({n1:2+k%4,n2:3+(k*2)%5,s1:(.35+Math.random()*.8)*(k%2?1:-1),s2:(.25+Math.random()*.7)*(k%3?1:-1),p1:Math.random()*PI2,p2:Math.random()*PI2,off:(k-4.5)*.018,hs:(.3+Math.random()*.5)*(k%2?1:-1),ha:Math.random()*PI2,w:.6+Math.random()*.6});
function sr(s,a,b,amp,rot){return b*(1+lvl*.16+s.off)+amp*(Math.sin(a*s.n1+tt*s.s1+s.p1)*.6+Math.sin(a*s.n2+tt*s.s2+s.p2)*.4)+(SA(a,rot+s.p1*.004)-.05)*b*(.1+lvl*.3)*s.w+jg*b*(1+lvl*2)*(.016*Math.sin(a*23+tt*9+s.p1)+.008*Math.sin(a*41-tt*13+s.p2))}
function wires(cx,cy,b){
 const amp=b*(.025+lvl*.17),rot=.25+tt*.012;
 halo(cx,cy,b,1+.6*(tk-1));X.lineJoin='round';
 for(let k=0;k<STR.length;k++){const s=STR[k];
  for(let i=0;i<=NP;i++){const a=i/NP*PI2,r=sr(s,a,b,amp,rot);xs[i]=cx+Math.cos(a)*r;ys[i]=cy+Math.sin(a)*r}
  X.beginPath();X.moveTo(xs[0],ys[0]);for(let i=1;i<=NP;i++)X.lineTo(xs[i],ys[i]);
  X.lineWidth=4*s.w*tk;X.strokeStyle=C(.05+lvl*.04+.03*(tk-1));X.stroke();
  X.lineWidth=(.8+.5*s.w+lvl*.6)*tk;X.strokeStyle=C(Math.min(1,.38+.3*s.w+.15*(tk-1)));X.stroke();
  s.ha+=s.hs*dtc*(1+lvl*2.2);
  const dir=s.hs>0?-1:1;let px=0,py=0,hx=0,hy=0;
  for(let j=0;j<=26;j++){const a=s.ha+dir*j*.03,r=sr(s,a,b,amp,rot),x=cx+Math.cos(a)*r,y=cy+Math.sin(a)*r;
   if(j>0){const f=1-j/27;X.beginPath();X.moveTo(px,py);X.lineTo(x,y);X.lineWidth=(.8+2.6*f)*(1+.5*(tk-1));X.strokeStyle=CW(f*f*.9);X.stroke()}
   else{hx=x;hy=y}
   px=x;py=y}
  const hr=(7+lvl*9+s.w*3)*(1+.4*(tk-1)),hg=X.createRadialGradient(hx,hy,0,hx,hy,hr);
  hg.addColorStop(0,CW(1));hg.addColorStop(.35,C(.55));hg.addColorStop(1,C(0));
  X.fillStyle=hg;X.beginPath();X.arc(hx,hy,hr,0,PI2);X.fill()}}
/* MOD 1: spektrumla kıpırdayan, patlayınca ışın bırakan parçacık halkası */
const PN=900,PP=[];
for(let i=0;i<PN;i++)PP.push({a:Math.random()*PI2,l:Math.random(),o:(Math.random()-.5)*.28,sp:(.1+Math.random()*.45)*(Math.random()<.7?1:-1),k:0,ph:Math.random()*PI2});
function dots(cx,cy,b){
 const R=b*(1+lvl*.12),rot=.25+tt*.012;
 halo(cx,cy,b,.8*(1+.6*(tk-1)));
 X.beginPath();for(let i=0;i<=120;i++){const a=i/120*PI2,r=R*.96+(SA(a,rot)-.05)*b*(.1+lvl*.3),x=cx+Math.cos(a)*r,y=cy+Math.sin(a)*r;if(i===0)X.moveTo(x,y);else X.lineTo(x,y)}
 X.closePath();X.lineWidth=1;X.strokeStyle=C(.22+lvl*.2);X.stroke();
 for(const p of PP){
  p.a+=p.sp*dtc*(1+lvl*2.2);
  if(lvl>.2&&Math.random()<lvl*.012)p.k=b*(.1+Math.random()*.4)*lvl;
  p.k*=.93;
  const ca=Math.cos(p.a),sa=Math.sin(p.a),r=R+p.o*b*(1+lvl*.8)+(SA(p.a,rot)-.05)*b*(.12+lvl*.4)*(.3+p.l)+p.k+Math.sin(tt*1.7+p.ph)*b*.02,x=cx+ca*r,y=cy+sa*r;
  const al=Math.min(1,.25+.6*p.l+(p.k>4?.3:0)),sz=(.8+p.l*1.4+lvl*.9)*(1+.5*(tk-1));
  X.fillStyle=p.k>b*.05?CW(al):C(al);X.fillRect(x-sz/2,y-sz/2,sz,sz);
  if(p.k>b*.04){X.strokeStyle=C(.35);X.lineWidth=.8;X.beginPath();X.moveTo(cx+ca*(r-p.k*.8),cy+sa*(r-p.k*.8));X.lineTo(x,y);X.stroke()}}}
/* MOD 2: bağlantılı ağ küresi, enlem bandı spektruma göre şişer */
const SN=520,SPP=[],SXa=new Float32Array(SN),SYa=new Float32Array(SN),SDa=new Float32Array(SN),SEd=[];
for(let i=0;i<SN;i++){const y=1-2*(i+.5)/SN,r=Math.sqrt(1-y*y),th=i*2.399963;SPP.push({x:Math.cos(th)*r,y:y,z:Math.sin(th)*r,j:Math.random(),ph:Math.random()*PI2})}
(function(){const seen=new Set();for(let i=0;i<SN;i++){const ds=[];for(let j=0;j<SN;j++){if(j===i)continue;const dx=SPP[i].x-SPP[j].x,dy=SPP[i].y-SPP[j].y,dz=SPP[i].z-SPP[j].z;ds.push([dx*dx+dy*dy+dz*dz,j])}
 ds.sort((u,v)=>u[0]-v[0]);for(let k=0;k<3;k++){const j=ds[k][1],key=i<j?i*SN+j:j*SN+i;if(!seen.has(key)){seen.add(key);SEd.push(i<j?[i,j]:[j,i])}}}})();
function sphere(cx,cy,b){
 const R=b*1.05*(1+lvl*.12),ry=tt*.4,rx=.38,cY=Math.cos(ry),sY=Math.sin(ry),cX=Math.cos(rx),sX=Math.sin(rx);
 const g=X.createRadialGradient(cx,cy,0,cx,cy,R*1.3);g.addColorStop(0,C(.06+lvl*.25));g.addColorStop(.6,C(.03+lvl*.08));g.addColorStop(1,C(0));
 X.fillStyle=g;X.fillRect(cx-R*1.4,cy-R*1.4,R*2.8,R*2.8);
 for(let i=0;i<SN;i++){const p=SPP[i],sv=spec[Math.min(NB-1,(Math.abs(p.y)*(NB-1))|0)];
  const d=1+sv*.34+Math.sin(tt*1.6+p.ph)*.02*(1+lvl*3)+(p.j-.5)*lvl*.1;
  const x=p.x*d,y=p.y*d,z=p.z*d,x1=x*cY+z*sY,z1=-x*sY+z*cY,y2=y*cX-z1*sX,z2=y*sX+z1*cX,f=1/(1-z2*.25);
  SXa[i]=cx+x1*R*f;SYa[i]=cy+y2*R*f;SDa[i]=(z2+1)/2}
 X.lineWidth=.8*tk;
 for(let bk=0;bk<4;bk++){X.beginPath();
  for(const e of SEd){const dm=(SDa[e[0]]+SDa[e[1]])*.5,bi=Math.min(3,(dm*4)|0);if(bi!==bk)continue;X.moveTo(SXa[e[0]],SYa[e[0]]);X.lineTo(SXa[e[1]],SYa[e[1]])}
  X.strokeStyle=C(.05+bk*.09+lvl*.06);X.stroke()}
 for(let i=0;i<SN;i++){const dp=SDa[i],sz=(.8+dp*1.8+lvl*.8)*(1+.5*(tk-1));X.fillStyle=dp>.7?CW(.5+.5*dp):C(.15+.7*dp);X.fillRect(SXa[i]-sz/2,SYa[i]-sz/2,sz,sz)}}
function label(){
 X.font='600 11px monospace';X.textAlign='center';try{X.letterSpacing='5px'}catch(e){}
 X.fillStyle=C(.6);X.fillText((ult?'U.L.T.R.O.N':'J.A.R.V.I.S')+'  ·  '+(speaking?'KONUŞUYOR':(rec?'DİNLİYOR':'HAZIR')),W/2,H-10)}
function frame(now){
 requestAnimationFrame(frame);
 if(!W){rs();if(!W)return}
 const dt=Math.min(.05,(now-lt)/1000||.016);lt=now;tt+=dt;dtc=dt;pulse*=.9;
 updSpec();tint();
 const cx=W/2,cy=H/2-6,b=Math.min(W,H)*.25;
 X.globalCompositeOperation='source-over';X.fillStyle='rgba('+(bgr|0)+','+(bgg|0)+','+(bgb|0)+',.3)';X.fillRect(0,0,W,H);
 X.globalCompositeOperation='lighter';
 hud(cx,cy,b);
 if(mode===0)wires(cx,cy,b);else if(mode===1)dots(cx,cy,b);else sphere(cx,cy,b);
 X.globalCompositeOperation='source-over';
 if(ult&&Math.random()<.03+lvl*.06){X.fillStyle=C(.1);X.fillRect(0,Math.random()*H,W,1+Math.random()*3)}
 label()}
mlabel();rs();requestAnimationFrame(frame);
poll();
</script></body></html>"""

class VoiceWeb:
    def __init__(self):
        self.httpd, self.port, self.last_poll = None, 8768, 0.0
        self.q, self.qlock = [], threading.Lock()
        self.heard_evt, self.heard_txt, self.listen_req = threading.Event(), None, False
        self.audio, self.aud_seq, self.page_started = {}, 0, False

    def alive(self):
        """Sayfa açık mı (SESİ BAŞLAT'a basılmamış olsa bile)?"""
        return self.httpd is not None and time.time() - self.last_poll < 4

    def connected(self):
        """Sayfa açık VE 'SESİ BAŞLAT'a basılmış."""
        return self.alive() and self.page_started

    def say(self, text, eng=False, speak=True, nolog=False):
        with self.qlock:
            self.q.append({"t": text, "eng": eng, "sp": speak, "nl": nolog})

    def say_audio(self, wav_bytes):
        with self.qlock:
            self.aud_seq += 1
            key = str(self.aud_seq)
            self.audio[key] = wav_bytes
            for k in list(self.audio)[:-8]:
                self.audio.pop(k, None)
            self.q.append({"au": "/api/audio/" + key + ".wav"})

    def stop_tts(self):
        with self.qlock:
            self.q.append({"stop": True})

    def listen_once(self, timeout=15):
        self.heard_evt.clear()
        self.heard_txt, self.listen_req = None, True
        self.heard_evt.wait(timeout)
        self.listen_req = False
        return self.heard_txt

    def stop(self):
        if self.httpd:
            threading.Thread(target=self.httpd.shutdown, daemon=True).start()
            self.httpd = None
            return True
        return False

    def start(self):
        if self.httpd:
            return self.port
        vw = self

        class Hd(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def _send(self, code, ctype, body):
                try:
                    self.send_response(code)
                    self.send_header("Content-Type", ctype)
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    self.wfile.write(body)
                except Exception:
                    pass

            def do_GET(self):
                p = self.path.split("?")[0]
                if p == "/":
                    self._send(200, "text/html; charset=utf-8", _VOICE_PAGE.encode("utf-8"))
                elif p.startswith("/api/audio/"):
                    data = vw.audio.get(p.rsplit("/", 1)[-1].replace(".wav", ""))
                    if data:
                        self._send(200, "audio/wav", data)
                    else:
                        self._send(404, "text/plain", b"yok")
                elif p == "/api/poll":
                    vw.last_poll = time.time()
                    try:
                        vw.page_started = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("s", ["1"])[0] == "1"
                    except Exception:
                        vw.page_started = True
                    with vw.qlock:
                        items, vw.q = vw.q, []
                    self._send(200, "application/json", json.dumps({"q": items, "listen": vw.listen_req, "mode": current_mode, "lang": (jarvis_dil() if "jarvis_dil" in globals() else "tr")}).encode())
                else:
                    self._send(404, "text/plain", b"yok")

            def do_POST(self):
                try:
                    n = int(self.headers.get("Content-Length", "0"))
                    d = json.loads(self.rfile.read(n) or b"{}")
                except Exception:
                    d = {}
                text = (d.get("text") or "").strip()
                p = self.path.split("?")[0]
                alts = d.get("alts")
                if alts and p == "/api/heard":
                    try:
                        text = pick_alt([text] + [a for a in alts if a != text]) or text
                    except Exception:
                        pass
                if p == "/api/wake":
                    hit = wake_check([text] + [a for a in (alts or []) if a != text])
                    out = {"hit": False}
                    if not hit and text:
                        print(col(f'(uyanma duyulan: "{text}")', "dim"))
                    if hit:
                        name, rest = hit
                        if name == "ultron" and current_mode != "ultron":
                            rest = "ultron mod aç"
                        elif current_mode != "ultron":
                            rest = ""      # normal modda uyanma İngilizce dinlenir; komut Türkçe ayrıca dinlenir
                        out = {"hit": True, "cmd": bool(rest)}
                        if rest:
                            threading.Thread(target=voice_cmd, args=(rest,), daemon=True).start()
                    self._send(200, "application/json", json.dumps(out).encode())
                    return
                if text and p == "/api/heard" and vw.listen_req:
                    vw.heard_txt = text
                    vw.heard_evt.set()
                elif text and p in ("/api/heard", "/api/cmd"):
                    threading.Thread(target=voice_cmd, args=(text, p == "/api/cmd"), daemon=True).start()
                self._send(200, "application/json", b"{}")

        for port in range(8768, 8774):
            try:
                self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), Hd)
                self.httpd.daemon_threads = True
                self.port = port
                threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
                return port
            except OSError:
                continue
        return None

_HEY = {"hey", "hay", "ey", "he", "hi", "hej", "ok", "okay", "selam", "merhaba", "yo", "hadi", "evet"}
_JARV_COMMON = {"servis", "servisi", "survis", "marvis", "harvey", "marvin", "kervan", "jarvik", "arvin", "harvest", "service"}
_JARV_VARS = {"jarvis", "jarvıs", "carvis", "cervis", "cerviz", "cervız", "carviz", "jarviz", "jervis", "gervis", "garvis",
              "charvis", "charvis", "sarvis", "zarvis", "yarvis", "harvis", "tarvis", "darvis", "travis", "ervis", "arvis",
              "ejarvis", "ecarvis", "ecervis", "ejervis", "ejarviz", "ejarvıs", "jarvic", "jarvik", "jarwis", "carvic",
              "cervic", "jarfis", "carfis", "jarvas", "jarves", "jarvus", "jarvist", "jarvisi", "cervise", "jarvise",
              "jarvise", "carvise", "jarvisle", "çarvis", "çervis", "çerviz", "çarviz", "carvıs", "jarvız"}

def _skel(c):
    return re.sub(r"[aeiou]", "", c)

def _jarvis_like(c, after_hey):
    c = T(c)
    c = re.sub(r"[^a-z]", "", c)
    if len(c) < 4 or len(c) > 10:
        return False
    if c in _JARV_COMMON:
        return after_hey
    if c in _JARV_VARS:
        return True
    if re.fullmatch(r"[jcsghyztd]{0,2}r[vwf][sz]", _skel(c)):
        return True
    if re.fullmatch(r"e?[jcg]?[aeiou]?r[vw]i?[sz][a-z]{0,2}", c):
        return True
    return difflib.SequenceMatcher(None, c, "jarvis").ratio() >= (0.62 if after_hey else 0.72)

def _ultron_like(c):
    c = re.sub(r"[^a-z]", "", T(c))
    if len(c) < 5 or len(c) > 9:
        return False
    if c in ("ultra", "ultras", "altin", "alternatif", "alternativ"):
        return False
    if re.fullmatch(r"ltr[nm]", _skel(c)):
        return True
    return difflib.SequenceMatcher(None, c, "ultron").ratio() >= 0.7

def wake_check(alts):
    """'hey jarvis ...' / 'hey ultron ...' var mı? → (isim, kalan komut) veya None. Yanlış duyulmalara toleranslı."""
    for a in alts:
        a = fix_wake(a or "")
        words = a.split()
        for i in range(min(4, len(words))):
            after_hey = i > 0 and re.sub(r"[^a-z]", "", T(words[i - 1])) in _HEY
            if i == 0 and False:
                continue
            for span in (1, 2):
                if i + span > len(words):
                    continue
                cand = "".join(words[i:i + span])
                if span == 2 and len(words[i]) < 2:
                    continue
                name = "jarvis" if _jarvis_like(cand, after_hey) else ("ultron" if _ultron_like(cand) else None)
                if name:
                    rest = " ".join(words[i + span:]).strip(" ,.!?")
                    return name, rest
    return None

voice_web = VoiceWeb()

def voice_cmd(text, typed=False):
    """Sayfadan gelen (söylenen/yazılan) komutu ana döngüdeki gibi çalıştırır."""
    text = fix_wake(text)
    t = re.sub(r"^\s*(hey\s+)?jarvis[,.!]?\s*", "", text, flags=re.I).strip() or text
    if not typed:
        set_heard(t)
    touch()
    with _vcmd_lock:
        try:
            if not terminal_command(t):
                process_cmd(t)
        except SystemExit:
            os._exit(0)
        except Exception as e:
            print(col(f"Hata: {e}", "red"))

def voice_web_open(oto=False):
    port = voice_web.start()
    if not port:
        print(col("✖ Ses sayfası için boş port yok.", "red"))
        return
    url = f"http://127.0.0.1:{port}"
    print(col(f"✔ Ses sayfası → {url}", "grn"))
    if oto:
        print(col("  Açılışta otomatik açıldı; mikrofon izni sorarsa 'İzin ver' deyin (bir kez). Kapatmak için: otomatik ses kapat", "dim"))
    else:
        print(col("  1) Sayfada 'SESİ BAŞLAT'a tıkla, mikrofon iznini ver.", "gold"))
        print(col("  2) Sekme açık kalsın. Artık Jarvis Chrome'dan konuşur; 🎙 SÜREKLİ DİNLE ile komut verirsin, boş Enter de bu sayfadan dinler.", "gold"))
    threading.Thread(target=launch_voice_window, args=(url, oto), daemon=True).start()

def _find_chrome():
    cands = [os.path.join(os.environ.get(v, ""), r"Google\Chrome\Application\chrome.exe")
             for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
    for c in cands:
        if c and os.path.exists(c):
            return c
    return shutil.which("chrome") or shutil.which("google-chrome")

def launch_voice_window(url, oto=False):
    """Başlangıçta: Chrome'u uygulama penceresi + otomatik ses izniyle açar (SESİ BAŞLAT'a tıklamak gerekmez)."""
    if STARTUP or oto:
        ch = _find_chrome()
        if ch:
            try:
                subprocess.Popen([ch, "--autoplay-policy=no-user-gesture-required", "--app=" + url + "/?auto=1"],
                                 creationflags=CNW if IS_WIN else 0)
                return
            except Exception:
                pass
        open_url(url + "/?auto=1")
        return
    open_url(url)

def _py_exe():
    exe = sys.executable or "python"
    return re.sub(r"pythonw(\.exe)?$", lambda m: "python" + (m.group(1) or ""), exe, flags=re.I)

def make_shortcut(lnk, startup_flag, minimized):
    if not IS_WIN:
        return False
    script = os.path.abspath(__file__)
    args = '"' + script + '"' + (" --startup" if startup_flag else "")
    ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut('" + lnk.replace("'", "''") + "');"
          "$s.TargetPath='" + _py_exe().replace("'", "''") + "';"
          "$s.Arguments='" + args.replace("'", "''") + "';"
          "$s.WorkingDirectory='" + os.path.dirname(script).replace("'", "''") + "';"
          "$s.WindowStyle=" + ("7" if minimized else "1") + ";$s.Description='JARVIS';$s.Save()")
    try:
        ps_run(ps, 15)
    except Exception:
        return False
    return os.path.exists(lnk)

def _startup_lnk():
    return os.path.join(os.environ.get("APPDATA", HOME), r"Microsoft\Windows\Start Menu\Programs\Startup", "Jarvis.lnk")

def startup_enable():
    return make_shortcut(_startup_lnk(), True, True)

def _startup_dirs():
    return [os.path.join(os.environ.get("APPDATA", HOME), r"Microsoft\Windows\Start Menu\Programs\Startup"),
            os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), r"Microsoft\Windows\Start Menu\Programs\StartUp")]

def startup_scan():
    """Jarvis'in otomatik başlama kayıtlarını her yerde arar → [(tür, ad, hedef)]"""
    found = []
    if not IS_WIN:
        return found
    for d in _startup_dirs():                       # 1) Başlangıç klasörleri
        try:
            names = os.listdir(d)
        except Exception:
            continue
        for fn in names:
            p = os.path.join(d, fn)
            hit = "jarvis" in fn.lower()
            if not hit and fn.lower().endswith(".lnk"):
                rc, out, err, to = ps_run("$l=(New-Object -ComObject WScript.Shell).CreateShortcut('"
                                          + p.replace("'", "''") + "');$l.TargetPath+' '+$l.Arguments", 10)
                hit = "jarvis" in (out or "").lower()
            elif not hit and fn.lower().endswith((".bat", ".cmd", ".vbs", ".ps1")):
                try:
                    with open(p, encoding="utf-8", errors="ignore") as f:
                        hit = "jarvis" in f.read().lower()
                except Exception:
                    pass
            if hit:
                found.append(("klasör", fn, p))
    for hive in ("HKCU", "HKLM"):                   # 2) Kayıt defteri Run
        key = hive + r"\Software\Microsoft\Windows\CurrentVersion\Run"
        rc, out, err, to = run_ex(["reg", "query", key], 10)
        for line in (out or "").splitlines():
            parts = re.split(r"\s{2,}", line.strip(), maxsplit=2)
            if len(parts) == 3 and "jarvis" in line.lower():
                found.append(("kayıt", parts[0], key))
    rc, out, err, to = run_ex(["schtasks", "/query", "/fo", "csv", "/nh"], 20)   # 3) Zamanlanmış görev
    for line in (out or "").splitlines():
        nm = line.split('","')[0].strip('"')
        if "jarvis" in nm.lower():
            found.append(("görev", nm, nm))
    return found

def startup_disable():
    """Bulunan tüm otomatik başlatma kayıtlarını siler. Silinenlerin listesini döner (boşsa False gibi)."""
    removed = []
    for kind, name, target in startup_scan():
        ok = False
        try:
            if kind == "klasör":
                os.remove(target)
                ok = True
            elif kind == "kayıt":
                ok = subprocess.run(["reg", "delete", target, "/v", name, "/f"], capture_output=True,
                                    creationflags=CNW, timeout=10).returncode == 0
            elif kind == "görev":
                ok = subprocess.run(["schtasks", "/delete", "/tn", name, "/f"], capture_output=True,
                                    creationflags=CNW, timeout=15).returncode == 0
        except Exception:
            pass
        print(col(("✔ Kaldırıldı" if ok else "✖ Kaldırılamadı (yönetici gerekebilir)") + f": {kind} → {name}",
                  "grn" if ok else "red"))
        if ok:
            removed.append(name)
    if not removed and not startup_scan():
        print(col("Elle kontrol: Win+R → shell:startup → Jarvis'i sil. Görev Yöneticisi → Başlangıç uygulamaları → Jarvis/Python → Devre dışı bırak.", "gold"))
    return removed

def desktop_shortcut():
    return make_shortcut(os.path.join(HOME, "Desktop", "Jarvis.lnk"), False, False)

def desktop_shortcut_remove():
    """Masaüstündeki Jarvis kısayollarını siler (OneDrive masaüstü ve ortak masaüstü dahil) → silinenler."""
    dirs = [os.path.join(HOME, "Desktop"), os.path.join(os.environ.get("OneDrive", ""), "Desktop"),
            os.path.join(os.environ.get("OneDrive", ""), "Masaüstü"), os.path.join(HOME, "OneDrive", "Desktop"),
            os.path.join(HOME, "OneDrive", "Masaüstü"), os.path.join(os.environ.get("PUBLIC", r"C:\Users\Public"), "Desktop")]
    gone = []
    for d in dirs:
        try:
            names = os.listdir(d)
        except Exception:
            continue
        for fn in names:
            if fn.lower().endswith(".lnk") and "jarvis" in fn.lower():
                try:
                    os.remove(os.path.join(d, fn))
                    gone.append(os.path.join(d, fn))
                except Exception:
                    pass
    return gone

def sr_listen(timeout=8):
    """SpeechRecognition + PyAudio ile mikrofon (Google tanıma, internet ister)."""
    if sr is None:
        return None, "SpeechRecognition kurulu değil"
    try:
        r = sr.Recognizer()
        with sr.Microphone() as src:
            r.adjust_for_ambient_noise(src, 0.4)
            audio = r.listen(src, timeout=timeout, phrase_time_limit=12)
        return _google_text(r, audio), None
    except sr.WaitTimeoutError:
        return None, "ses gelmedi"
    except sr.UnknownValueError:
        return None, "anlaşılamadı"
    except AttributeError:
        return None, "PyAudio kurulu değil (pip install pyaudio)"
    except Exception as e:
        return None, str(e)[:100]

def _google_text(r, audio):
    lang = "en-US" if (current_mode == "ultron" or ("en_mod" in globals() and en_mod())) else "tr-TR"
    res = r.recognize_google(audio, language=lang, show_all=True)
    alts = []
    if isinstance(res, dict):
        alts = [x.get("transcript", "") for x in res.get("alternative", []) if x.get("transcript")]
    if not alts:
        raise sr.UnknownValueError()
    return pick_alt(alts) or alts[0]

def sd_listen(max_sec=12, wait_sec=8):
    """PyAudio olmadan: sounddevice ile kaydet (sessizlikte kes), SpeechRecognition ile Google'a çözdür."""
    if sr is None or sd is None or _np is None:
        return None, "sounddevice/numpy yok"
    np = _np
    try:
        rate, blk = 16000, 1600
        frames, started, quiet, thr = [], False, 0, None
        t0 = time.time()
        with sd.InputStream(samplerate=rate, channels=1, dtype="int16", blocksize=blk) as st:
            calib = []
            while time.time() - t0 < max_sec + wait_sec:
                data, _ = st.read(blk)
                x = data[:, 0].astype(np.float32)
                rms = float(np.sqrt(np.mean(x * x))) if len(x) else 0.0
                if thr is None:
                    calib.append(rms)
                    if len(calib) >= 4:
                        thr = max(350.0, float(np.median(calib)) * 2.8)
                    continue
                if not started:
                    if rms > thr:
                        started, frames = True, [data.copy()]
                    elif time.time() - t0 > wait_sec:
                        return None, "ses gelmedi"
                else:
                    frames.append(data.copy())
                    quiet = quiet + 1 if rms < thr * 0.7 else 0
                    if quiet >= 9 or len(frames) * blk / rate > max_sec:
                        break
        if not started:
            return None, "ses gelmedi"
        raw = np.concatenate(frames)[:, 0].astype(np.int16).tobytes()
        r = sr.Recognizer()
        audio = sr.AudioData(raw, rate, 2)
        return _google_text(r, audio), None
    except sr.UnknownValueError:
        return None, "anlaşılamadı"
    except Exception as e:
        return None, str(e)[:100]

def _wait_voice_page(sec=30):
    t0 = time.time()
    while time.time() - t0 < sec:
        if voice_web.connected():
            return True
        time.sleep(0.4)
    return False

def voice_listen(timeout=15):
    """Sıra: Chrome ses sayfası → PyAudio mikrofon → sounddevice mikrofon → Chrome sayfasını otomatik aç."""
    if voice_web.connected():
        print(col("🎙 Chrome ses sayfasından dinleniyor...", "b"))
        return voice_web.listen_once(timeout)
    err = None
    if sr is not None:
        txt, err = sr_listen(8)
        if txt:
            return txt
        if err in ("ses gelmedi", "anlaşılamadı"):
            print(col("Ses algılanamadı (" + err + ").", "dim"))
            return None
        txt, err2 = sd_listen()
        if txt:
            return txt
        if err2 in ("ses gelmedi", "anlaşılamadı"):
            print(col("Ses algılanamadı (" + err2 + ").", "dim"))
            return None
        err = err2 if err2 and "yok" not in err2 else err
    print(col("✖ Doğrudan mikrofon kullanılamadı" + (f" ({err})" if err else "") + " → Chrome ses sayfası kullanılacak.", "gold"))
    if voice_web.alive():
        print(col("  Sayfa açık ama 'SESİ BAŞLAT' tıklanmamış. Tıkla; bağlanınca dinleyeceğim (30 sn).", "gold"))
    else:
        voice_web_open()
        print(col("  Sayfada 'SESİ BAŞLAT'a tıkla; bağlanınca otomatik dinleyeceğim (30 sn).", "gold"))
    if _wait_voice_page(30):
        return voice_web.listen_once(timeout)
    print(col("✖ Ses sayfası bağlanmadı. 'ses' yazıp sayfada SESİ BAŞLAT'a bas.", "red"))
    return None

def voice_diag():
    def ok(m): print(col("  ✔ " + m, "grn"))
    def bad(m): print(col("  ✖ " + m, "red"))
    def info(m): print(col("  • " + m, "dim"))
    print(col("── 🔊 SES TANILAMA ──", "b"))
    if have("powershell"):
        print(col("  … Windows sesi deneniyor", "dim"))
        (ok if _ps_speak("Ses testi başarılı.", False) else bad)("Windows TTS (System.Speech)")
        rc, out, err, to = ps_run("Add-Type -AssemblyName System.Speech;(New-Object System.Speech.Synthesis.SpeechSynthesizer)"
                                  ".GetInstalledVoices()|%{$_.VoiceInfo.Culture.Name}", 15)
        langs = sorted(set(out.split())) if out else []
        info("Yüklü ses dilleri: " + (", ".join(langs) or "bilinmiyor"))
        if not any(l.startswith("tr") for l in langs):
            print(col("    Türkçe ses yok → Ayarlar → Zaman ve dil → Dil ve bölge → Türkçe → Konuşma paketini indir.", "gold"))
    else:
        bad("powershell bulunamadı")
    (ok if pyttsx3 else info)("pyttsx3 (yedek ses): " + ("var" if pyttsx3 else "yok — gerekmez"))
    (ok if sr else info)("SpeechRecognition: " + ("var" if sr else "yok →  pip install SpeechRecognition pyaudio"))
    pa = opt("pyaudio")
    (ok if pa else info)("PyAudio (mikrofon): " + ("var" if pa else "yok →  pip install pyaudio  (olmazsa 'ses' sayfası yeter)"))
    (ok if voice_web.connected() else info)("Chrome ses sayfası " + ("bağlı" if voice_web.connected() else "bağlı değil ('ses' yaz)"))

