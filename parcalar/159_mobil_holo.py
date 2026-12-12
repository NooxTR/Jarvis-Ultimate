# ═══════════════════════════════════════════════════════════════
# MOBİL HOLO: telefon kamerasıyla el jestleriyle Jarvis kontrolü (HoloOS tabanlı).
# Sayfa /holo adresinden sunulur; komutlar mevcut /api/cmd, PC fare /api/m/kontrol (izin + süre sınırlı) üzerinden gider.
# ═══════════════════════════════════════════════════════════════
HOLO_HTML = r'''<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
<title>Jarvis HOLO</title>
<script src="https://cdn.jsdelivr.net/npm/@mediapipe/hands/hands.js" crossorigin="anonymous"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<style>
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600&display=swap');
*{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent;}
html,body{width:100%;height:100%;overflow:hidden;background:#000;font-family:'Rajdhani',sans-serif;touch-action:none;}
#container{position:relative;width:100vw;height:100vh;height:100dvh;}
#video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.5;}
#video.mirror{transform:scaleX(-1);}
#canvas{position:absolute;inset:0;width:100%;height:100%;z-index:2;pointer-events:none;}
#three-canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:3;}
@keyframes slideUp{from{opacity:0;transform:translateY(20px);}to{opacity:1;transform:translateY(0);}}

/* ===== ANA MENÜ ===== */
#mainScreen{position:fixed;inset:0;background:linear-gradient(160deg,rgba(0,6,20,.96),rgba(0,14,40,.94));display:none;flex-direction:column;z-index:20;padding-bottom:env(safe-area-inset-bottom);}
#mainScreen.active{display:flex;animation:slideUp .3s ease-out;}
.ms-topbar{display:flex;align-items:center;justify-content:space-between;padding:max(12px,env(safe-area-inset-top)) 14px 10px;background:rgba(0,120,255,.1);border-bottom:1px solid rgba(0,180,255,.18);flex-shrink:0;}
.ms-title{font-family:'Orbitron',monospace;font-size:12px;color:#00d4ff;letter-spacing:3px;text-shadow:0 0 8px #00d4ff;}
.ms-close,.ap-close{background:rgba(255,50,50,.1);border:1px solid rgba(255,80,80,.4);color:#ff6666;width:38px;height:38px;border-radius:50%;font-size:16px;cursor:pointer;display:flex;align-items:center;justify-content:center;}
.ms-tabs{display:flex;border-bottom:1px solid rgba(0,180,255,.15);flex-shrink:0;}
.ms-tab{flex:1;padding:12px 4px;text-align:center;font-size:12px;color:rgba(0,212,255,.45);border-bottom:2px solid transparent;cursor:pointer;letter-spacing:.5px;transition:all .2s;}
.ms-tab.active{color:#00d4ff;border-bottom-color:#00d4ff;background:rgba(0,212,255,.06);}
.ms-body{flex:1;overflow-y:auto;overflow-x:hidden;-webkit-overflow-scrolling:touch;padding:12px 10px 80px;touch-action:pan-y;}
.ms-body::-webkit-scrollbar{width:2px;}
.ms-body::-webkit-scrollbar-thumb{background:rgba(0,212,255,.3);}
.ms-panel{display:none;}.ms-panel.active{display:block;}
.sec-lbl{font-family:'Orbitron',monospace;font-size:8px;letter-spacing:2px;color:rgba(0,212,255,.45);margin:14px 0 8px;padding-left:7px;border-left:2px solid rgba(0,212,255,.35);}
.sec-lbl:first-child{margin-top:0;}
.app-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:4px;}
@media(min-width:480px){.app-grid{grid-template-columns:repeat(5,1fr);}}
.app-item{background:rgba(0,80,180,.1);border:1px solid rgba(0,160,255,.18);border-radius:14px;padding:10px 4px 8px;text-align:center;cursor:pointer;transition:all .15s;position:relative;}
.app-item:active,.app-item.selected{background:rgba(0,180,255,.25);border-color:#00d4ff;transform:scale(.94);}
.app-icon-w{width:44px;height:44px;margin:0 auto 6px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:24px;position:relative;}
.app-name{font-size:10px;color:rgba(180,220,255,.85);line-height:1.2;word-break:break-word;}
.app-badge{position:absolute;top:-3px;right:-3px;background:#ff3366;color:#fff;font-size:8px;width:14px;height:14px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:'Orbitron',monospace;}
.file-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;}
.file-item{background:rgba(0,60,140,.12);border:1px solid rgba(0,160,255,.16);border-radius:10px;padding:10px 6px;text-align:center;cursor:pointer;transition:all .15s;}
.file-item:active,.file-item.selected{background:rgba(0,160,255,.22);transform:scale(.95);}
.file-icon{font-size:24px;margin-bottom:4px;}
.file-name{font-size:10px;color:rgba(180,220,255,.8);word-break:break-all;line-height:1.2;}
.file-size{font-size:9px;color:rgba(0,212,255,.45);margin-top:2px;}
.set-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;}
.set-item{background:rgba(0,60,140,.12);border:1px solid rgba(0,160,255,.16);border-radius:10px;padding:12px 10px;display:flex;align-items:center;justify-content:space-between;}
.set-lbl{font-size:12px;color:rgba(180,220,255,.9);}
.toggle{width:42px;height:24px;background:rgba(0,212,255,.15);border:1px solid rgba(0,212,255,.35);border-radius:12px;position:relative;cursor:pointer;transition:all .3s;flex-shrink:0;}
.toggle.on{background:rgba(0,212,255,.45);}
.toggle::after{content:'';position:absolute;top:3px;left:3px;width:16px;height:16px;background:#00d4ff;border-radius:50%;transition:all .3s;}
.toggle.on::after{left:21px;}
.gesture-info{grid-column:1/-1;background:rgba(0,60,140,.12);border:1px solid rgba(0,160,255,.16);border-radius:10px;padding:12px 14px;}
.gesture-info p{font-size:12px;color:rgba(180,220,255,.8);margin-bottom:6px;line-height:1.4;}
.gesture-info p:last-child{margin-bottom:0;}

/* ===== UYGULAMA PANELİ (alt sayfa — 3D obje üstte görünür kalır) ===== */
#app-panel{position:fixed;left:0;right:0;bottom:0;height:62vh;height:62dvh;background:rgba(0,8,24,.93);border-top:1px solid rgba(0,212,255,.35);border-radius:22px 22px 0 0;display:none;flex-direction:column;z-index:100;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);padding-bottom:env(safe-area-inset-bottom);}
#app-panel.open{display:flex;animation:slideUp .3s ease-out;}
.ap-topbar{display:flex;align-items:center;justify-content:space-between;padding:10px 14px;border-bottom:1px solid rgba(0,180,255,.18);flex-shrink:0;}
.ap-title{font-family:'Orbitron',monospace;font-size:13px;color:#00d4ff;letter-spacing:2px;}
.ap-body{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:14px 12px;touch-action:pan-y;}
.ap-body::-webkit-scrollbar{width:2px;}
.ap-body::-webkit-scrollbar-thumb{background:rgba(0,212,255,.3);}
.launch-btn{display:block;margin:10px auto;max-width:260px;padding:13px;border-radius:14px;background:rgba(0,160,255,.22);border:1px solid #00d4ff;color:#00d4ff;text-decoration:none;font-family:'Orbitron',monospace;font-size:12px;letter-spacing:2px;text-align:center;}
.launch-btn.alt{background:rgba(0,60,150,.2);border-color:rgba(0,160,255,.3);color:#cde;}

.calc-display{background:rgba(0,0,0,.6);border:1px solid rgba(0,212,255,.3);border-radius:12px;padding:12px 16px;font-family:'Orbitron',monospace;font-size:26px;color:#00d4ff;text-align:right;margin-bottom:10px;min-height:54px;word-break:break-all;}
.calc-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:7px;}
.calc-btn{background:rgba(0,60,150,.2);border:1px solid rgba(0,160,255,.22);color:#cde;padding:13px 6px;border-radius:12px;font-size:18px;font-family:'Rajdhani',sans-serif;cursor:pointer;text-align:center;}
.calc-btn:active,.calc-btn.selected{background:rgba(0,180,255,.35);transform:scale(.92);}
.calc-btn.op{color:#00d4ff;}
.calc-btn.eq{background:rgba(0,160,255,.28);color:#fff;}
.music-art{width:90px;height:90px;margin:0 auto 10px;border-radius:50%;background:linear-gradient(135deg,#003388,#00d4ff);display:flex;align-items:center;justify-content:center;font-size:38px;box-shadow:0 0 30px rgba(0,212,255,.4);animation:spinArt 4s linear infinite;}
@keyframes spinArt{to{transform:rotate(360deg);}}
.music-title{font-family:'Orbitron',monospace;font-size:13px;color:#00d4ff;text-align:center;margin-bottom:2px;}
.music-artist{font-size:11px;color:rgba(0,212,255,.5);text-align:center;margin-bottom:12px;}
.music-controls{display:flex;justify-content:center;gap:12px;margin-bottom:14px;}
.mc-btn{background:rgba(0,60,150,.2);border:1px solid rgba(0,160,255,.3);color:#00d4ff;width:46px;height:46px;border-radius:50%;font-size:18px;cursor:pointer;display:flex;align-items:center;justify-content:center;}
.mc-btn:active,.mc-btn.selected{background:rgba(0,180,255,.35);}
.music-list{list-style:none;}
.music-list li{padding:10px;border-bottom:1px solid rgba(0,160,255,.1);cursor:pointer;border-radius:8px;display:flex;align-items:center;gap:10px;color:rgba(200,230,255,.8);font-size:13px;}
.music-list li.playing{color:#00d4ff;background:rgba(0,160,255,.1);}
.weather-big{text-align:center;padding:4px 0 12px;}
.weather-icon-big{font-size:56px;}
.weather-temp{font-family:'Orbitron',monospace;font-size:40px;color:#00d4ff;}
.weather-city{font-size:14px;color:rgba(0,212,255,.65);margin-top:2px;}
.weather-row{display:flex;justify-content:space-around;margin-top:14px;}
.weather-col{text-align:center;}
.wlbl{font-size:9px;letter-spacing:2px;color:rgba(0,212,255,.45);}
.wval{font-size:16px;color:#cde;margin-top:3px;}
.forecast{display:flex;gap:8px;margin-top:14px;overflow-x:auto;-webkit-overflow-scrolling:touch;padding-bottom:4px;}
.fc-day{background:rgba(0,60,140,.15);border:1px solid rgba(0,160,255,.18);border-radius:10px;padding:8px 12px;text-align:center;flex-shrink:0;min-width:62px;}
.fc-day .day{font-size:9px;color:rgba(0,212,255,.5);letter-spacing:1px;}
.fc-day .fi{font-size:22px;margin:4px 0;}
.fc-day .tmp{font-size:12px;color:#cde;}
.notes-area{width:100%;min-height:150px;background:rgba(0,0,0,.5);border:1px solid rgba(0,160,255,.3);border-radius:12px;padding:12px;color:#cde;font-family:'Rajdhani',sans-serif;font-size:15px;resize:vertical;outline:none;}
.notes-area:focus{border-color:#00d4ff;}
.notes-bar{display:flex;gap:6px;margin-top:10px;flex-wrap:wrap;}
.notes-tag{background:rgba(0,60,150,.2);border:1px solid rgba(0,160,255,.25);color:rgba(0,212,255,.8);padding:7px 12px;border-radius:14px;font-size:12px;cursor:pointer;}
.msg-list{display:flex;flex-direction:column;gap:8px;margin-bottom:12px;max-height:30vh;overflow-y:auto;-webkit-overflow-scrolling:touch;}
.msg-bubble{max-width:78%;padding:9px 13px;border-radius:16px;font-size:13px;word-break:break-word;}
.msg-bubble.in{background:rgba(0,60,150,.25);border:1px solid rgba(0,160,255,.2);color:#cde;align-self:flex-start;border-bottom-left-radius:4px;}
.msg-bubble.out{background:rgba(0,160,255,.2);border:1px solid rgba(0,212,255,.35);color:#fff;align-self:flex-end;border-bottom-right-radius:4px;}
.mtime{font-size:9px;color:rgba(200,230,255,.35);margin-top:3px;}
.msg-input-row{display:flex;gap:8px;}
.msg-input{flex:1;background:rgba(0,0,0,.4);border:1px solid rgba(0,160,255,.3);border-radius:20px;padding:10px 14px;color:#cde;font-size:14px;outline:none;font-family:'Rajdhani',sans-serif;}
.msg-send{background:rgba(0,160,255,.25);border:1px solid rgba(0,212,255,.4);color:#00d4ff;padding:10px 16px;border-radius:20px;cursor:pointer;font-size:14px;font-family:'Rajdhani',sans-serif;}
.browser-bar{display:flex;gap:8px;margin-bottom:12px;}
.browser-input{flex:1;background:rgba(0,0,0,.4);border:1px solid rgba(0,160,255,.3);border-radius:10px;padding:11px 14px;color:#cde;font-size:14px;outline:none;font-family:'Rajdhani',sans-serif;}
.browser-go{background:rgba(0,160,255,.2);border:1px solid rgba(0,212,255,.4);color:#00d4ff;padding:11px 16px;border-radius:10px;cursor:pointer;font-size:13px;}
.browser-links{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;}
.blink{background:rgba(0,60,150,.15);border:1px solid rgba(0,160,255,.18);border-radius:12px;padding:12px 4px;text-align:center;cursor:pointer;}
.blink .bi{font-size:26px;margin-bottom:4px;}
.blink .bn{font-size:10px;color:rgba(200,230,255,.65);}
.stat-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0;}
.stat-box{background:rgba(0,60,150,.18);border:1px solid rgba(0,160,255,.2);border-radius:10px;padding:10px;text-align:center;}
.stat-val{font-family:'Orbitron',monospace;font-size:15px;color:#00d4ff;}
.stat-key{font-size:9px;color:rgba(0,212,255,.5);letter-spacing:1px;margin-top:3px;}
.chip-row{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;}
.chip{background:rgba(0,60,150,.2);border:1px solid rgba(0,160,255,.25);color:rgba(180,220,255,.8);padding:7px 12px;border-radius:10px;font-size:12px;cursor:pointer;}
.chip:active,.chip.selected,.notes-tag:active,.notes-tag.selected,.blink.selected{background:rgba(0,180,255,.3);}

/* ===== KONTROLLER ===== */
#controls{position:fixed;top:max(10px,env(safe-area-inset-top));right:10px;z-index:50;display:flex;flex-direction:column;gap:6px;}
.btn{background:rgba(0,12,35,.85);border:1px solid rgba(0,212,255,.38);color:#00d4ff;padding:9px 14px;border-radius:18px;cursor:pointer;font-size:12px;font-family:'Rajdhani',sans-serif;letter-spacing:1px;backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);}
.btn:active,.btn.selected{background:rgba(0,180,255,.25);}
#camMode{position:fixed;top:max(10px,env(safe-area-inset-top));left:10px;z-index:50;background:rgba(0,12,35,.85);border:1px solid rgba(0,212,255,.3);border-radius:14px;padding:6px 11px;color:rgba(0,212,255,.8);font-size:10px;letter-spacing:1px;backdrop-filter:blur(8px);}
body.layer-open #controls,body.layer-open #camMode{display:none;}
.status-bar{position:fixed;bottom:max(12px,env(safe-area-inset-bottom));left:10px;display:flex;align-items:center;gap:10px;z-index:50;}
body.layer-open .status-bar{display:none;}
.status-item{display:flex;align-items:center;gap:5px;font-size:11px;color:rgba(0,212,255,.7);}
.status-dot{width:6px;height:6px;border-radius:50%;background:#333;}
.status-dot.active{background:#00ff88;box-shadow:0 0 5px #00ff88;}
.gesture-bar{position:fixed;bottom:max(12px,env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);background:rgba(0,8,24,.9);border:1px solid rgba(0,212,255,.18);border-radius:18px;padding:6px 14px;color:rgba(0,212,255,.65);font-size:10px;letter-spacing:.5px;display:none;gap:12px;white-space:nowrap;z-index:50;backdrop-filter:blur(8px);}
.gesture-bar.visible{display:flex;}
#finger-cursor{position:fixed;width:22px;height:22px;border:2px solid #00d4ff;border-radius:50%;background:rgba(0,212,255,.1);box-shadow:0 0 12px #00d4ff;pointer-events:none;z-index:500;transform:translate(-50%,-50%);transition:width .1s,height .1s;display:none;}
#finger-cursor.visible{display:block;}
#finger-cursor.hovering{width:34px;height:34px;background:rgba(0,212,255,.25);box-shadow:0 0 22px #00d4ff;}
#finger-cursor.dwell{border-color:#ff9900;box-shadow:0 0 16px #ff9900;}
#dwell-ring{position:fixed;border:2.5px solid #ff9900;border-radius:50%;pointer-events:none;z-index:499;transform:translate(-50%,-50%);display:none;}
.notif{position:fixed;top:max(10px,env(safe-area-inset-top));left:50%;transform:translateX(-50%) translateY(-90px);background:rgba(0,14,40,.96);border:1px solid rgba(0,212,255,.45);border-radius:12px;padding:10px 18px;color:#00d4ff;font-size:13px;letter-spacing:1px;z-index:600;backdrop-filter:blur(16px);transition:transform .3s cubic-bezier(.34,1.56,.64,1);pointer-events:none;max-width:92vw;text-align:center;}
.notif.show{transform:translateX(-50%) translateY(0);}
#startScreen{position:fixed;inset:0;background:radial-gradient(ellipse at 50% 38%,#020c24,#000 70%);display:flex;flex-direction:column;justify-content:center;align-items:center;z-index:1000;padding:env(safe-area-inset-top) 20px env(safe-area-inset-bottom);}
.holo-logo{position:relative;width:160px;height:160px;margin-bottom:28px;}
.holo-title{font-family:'Orbitron',monospace;font-size:clamp(30px,8vw,62px);font-weight:900;color:#00d4ff;text-shadow:0 0 40px #00d4ff,0 0 80px rgba(0,140,255,.5);letter-spacing:8px;animation:tp 3s ease-in-out infinite;}
@keyframes tp{0%,100%{text-shadow:0 0 40px #00d4ff,0 0 80px rgba(0,140,255,.4);}50%{text-shadow:0 0 60px #00d4ff,0 0 120px rgba(0,140,255,.7);}}
.holo-sub{font-size:11px;color:rgba(0,212,255,.4);letter-spacing:4px;text-align:center;margin-top:5px;}
.start-ring{position:absolute;top:50%;left:50%;border:1px solid rgba(0,212,255,.18);border-radius:50%;transform:translate(-50%,-50%);animation:rexp 3s ease-out infinite;}
.start-ring:nth-child(2){animation-delay:.9s;}.start-ring:nth-child(3){animation-delay:1.8s;}
@keyframes rexp{0%{width:60px;height:60px;opacity:.5;}100%{width:260px;height:260px;opacity:0;}}
#startBtn{margin-top:28px;font-size:14px;padding:14px 34px;letter-spacing:4px;}
.start-note{color:rgba(0,212,255,.3);margin-top:16px;font-size:10px;letter-spacing:2px;text-align:center;}
/* ===== JARVIS ENTEGRASYONU ===== */
#hud{position:fixed;left:10px;right:10px;bottom:max(64px,calc(env(safe-area-inset-bottom) + 54px));z-index:15;display:flex;flex-direction:column;gap:5px;pointer-events:none;max-height:34vh;overflow:hidden;justify-content:flex-end;}
.hud-msg{align-self:flex-start;max-width:92%;background:rgba(0,12,34,.82);border:1px solid rgba(0,200,255,.35);border-left:3px solid #00d4ff;color:#bfeaff;font-size:13px;line-height:1.35;padding:7px 10px;border-radius:8px;animation:slideUp .25s ease-out;white-space:pre-wrap;word-break:break-word;}
.hud-msg.bad{border-left-color:#ff4d4d;color:#ffd0d0;}.hud-msg.warn{border-left-color:#ffb020;}.hud-msg.me{align-self:flex-end;border-left-color:rgba(0,212,255,.3);color:#8fdcff;}
#pcBanner{position:fixed;top:max(8px,env(safe-area-inset-top));left:50%;transform:translateX(-50%);z-index:30;display:none;background:rgba(150,0,20,.9);border:1px solid #ff6677;color:#fff;font-family:'Orbitron',monospace;font-size:10px;letter-spacing:1.5px;padding:7px 12px;border-radius:999px;align-items:center;gap:8px;}
#pcBanner.on{display:flex;}#pcBanner button{background:#fff;color:#a00;border:0;border-radius:999px;padding:3px 9px;font-weight:700;font-size:10px;}
.pc-info{background:rgba(0,60,140,.12);border:1px solid rgba(0,160,255,.16);border-radius:10px;padding:12px 14px;font-size:12px;color:rgba(180,220,255,.85);line-height:1.5;margin-bottom:10px;}
.pc-info b{color:#00d4ff;}.pc-state{font-family:'Orbitron',monospace;font-size:10px;letter-spacing:1px;margin:8px 0;color:#ffb020;}.pc-state.ok{color:#4ade80;}
#cmdInput{width:100%;background:rgba(0,20,50,.8);border:1px solid rgba(0,180,255,.3);color:#cfefff;border-radius:8px;padding:9px 10px;font-size:14px;margin-top:6px;}
#pcPoint{position:fixed;width:16px;height:16px;border:2px solid #ff4466;border-radius:50%;z-index:12;pointer-events:none;display:none;transform:translate(-50%,-50%);box-shadow:0 0 10px #ff4466;}

</style>
</head>
<body>
<div id="container">
  <video id="video" playsinline muted autoplay></video>
  <canvas id="canvas"></canvas>
  <div id="three-canvas"></div>

  <div id="mainScreen">
    <div class="ms-topbar">
      <span class="ms-title">J.A.R.V.I.S · HOLO</span>
      <button class="ms-close" id="closeScreen">✕</button>
    </div>
    <div class="ms-tabs">
      <div class="ms-tab active" data-tab="cmds">KOMUTLAR</div>
      <div class="ms-tab" data-tab="apps">UYGULAMALAR</div>
      <div class="ms-tab" data-tab="pc">PC FARE</div>
      <div class="ms-tab" data-tab="settings">AYARLAR</div>
    </div>
    <div class="ms-body">
      <div class="ms-panel active" id="tab-cmds">
        <div class="sec-lbl">JARVIS KOMUTLARI</div><div class="app-grid" id="cmdGrid"></div>
        <div class="sec-lbl" id="favLbl" style="display:none">KISAYOLLARIM</div><div class="app-grid" id="favGrid"></div>
        <div class="sec-lbl">YAZARAK</div>
        <input id="cmdInput" type="text" placeholder="Jarvis'e yaz… (Enter)" autocomplete="off" enterkeyhint="send">
      </div>
      <div class="ms-panel" id="tab-apps">
        <div class="sec-lbl">BİLGİSAYARDA AÇ (parmağını karenin üstünde tut)</div><div class="app-grid" id="appGrid"></div>
        <div class="sec-lbl">İSTEDİĞİN UYGULAMA</div>
        <input id="appInput" type="text" placeholder="Uygulama adı… (Enter)" autocomplete="off" enterkeyhint="send">
      </div>
      <div class="ms-panel" id="tab-pc">
        <div class="pc-info"><b>PC fare modu:</b> işaret parmağınla bilgisayarın imlecini oynatırsın. Parmağını <b>1 sn sabit tutarsan tıklar</b>; <b>✌️ iki parmak</b> 0,7 sn sabit = <b>çift tık</b>; <b>🤟 üç parmak</b> 0,7 sn sabit = <b>sağ tık</b>.
          <b>Yumruk</b> yapıp yukarı/aşağı oynatırsan sayfa kayar. Güvenlik: bilgisayarda <b>mobil kontrol aç</b> demen gerekir; süre bitince kendiliğinden kapanır. Fareyi bilgisayarda sol üst köşeye götürürsen anında durur.</div>
        <div class="pc-state" id="pcState">KONTROL: kontrol ediliyor…</div>
        <div class="set-grid"><div class="set-item"><span class="set-lbl">🖱️ PC Fare Modu</span><div class="toggle" data-key="pcmode"></div></div></div>
      </div>
      <div class="ms-panel" id="tab-settings">
        <div class="sec-lbl">EKRAN</div>
        <div class="set-grid">
          <div class="set-item"><span class="set-lbl">🔆 Parlak Kamera</span><div class="toggle" data-key="brightness"></div></div>
          <div class="set-item"><span class="set-lbl">✋ El Takibi</span><div class="toggle" data-key="handtrack"></div></div>
          <div class="set-item"><span class="set-lbl">💡 3D Holo</span><div class="toggle" data-key="glow"></div></div>
          <div class="set-item"><span class="set-lbl">📸 Arka Kamera</span><div class="toggle" data-key="backcam"></div></div>
          <div class="set-item"><span class="set-lbl">🔊 Cevapları Sesli Oku</span><div class="toggle" data-key="say"></div></div>
        </div>
        <div class="sec-lbl">JESTLER</div>
        <div class="gesture-info">
          <p>👌 <b>OK</b> → yarım saniye tut: Menüyü aç / kapat</p>
          <p>☝️ <b>İşaret parmağı</b> → İmleç. Bir karenin üstünde bekle = seç (komut gider)</p>
          <p>☝️ <b>PC fare modunda</b> → bilgisayarın imleci. 1 sn sabit = tık</p>
          <p>✊ <b>Yumruk</b> → 3D objeyi tut ve taşı (PC modunda: yukarı/aşağı kaydır)</p>
          <p>✊ + 🖐️ <b>Yumruk + açık el</b> → objeyi döndür</p>
          <p>🖐️ + 🖐️ <b>İki açık el</b> → aç / yaklaştır: objeyi büyüt / küçült</p>
        </div>
      </div>
    </div>
  </div>

  <div class="notif" id="notif"></div>
  <div id="pcBanner"><span>🖱️ PC FARE MODU AÇIK <span id="pcKalan"></span></span><button id="pcStop">DURDUR</button></div>
  <div id="pcPoint"></div>
  <div id="hud"></div>

  <div id="controls">
    <button class="btn" id="camToggle">📷 Arka</button>
    <button class="btn" id="filesBtn">📂 Menü</button>
    <button class="btn" id="modelBtn">✨ 3D Model</button>
  </div>
  <div id="camMode">🔵 ÖN</div>

  <div class="status-bar">
    <div class="status-item"><div class="status-dot" id="handDot"></div><span id="handText">El Bekleniyor</span></div>
    <div class="status-item"><div class="status-dot" id="connDot"></div><span id="connText">Jarvis…</span></div>
  </div>

  <div class="gesture-bar" id="gestureHint">
    <span>👌 OK=Menü</span><span>☝️ Parmak=Seç</span><span>✊=3D Tut</span><span>✊+🖐️=Döndür</span>
  </div>

  <div id="finger-cursor"></div>
  <div id="dwell-ring"></div>

  <div id="startScreen">
    <div class="holo-logo"><div class="start-ring"></div><div class="start-ring"></div><div class="start-ring"></div></div>
    <h1 class="holo-title">J.A.R.V.I.S</h1>
    <p class="holo-sub">HOLOGRAPHIC INTERFACE</p>
    <button class="btn" id="startBtn">▶ BAŞLAT</button>
    <p class="start-note">KAMERA ERİŞİMİ GEREKTİRİR · GÖRÜNTÜ TELEFONDAN ÇIKMAZ</p>
  </div>
</div>

<script>
'use strict';

/* =====================================================================
   0) YARDIMCILAR
   ===================================================================== */
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const store = {
  get(k, d){ try{ const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); }catch(e){ return d; } },
  set(k, v){ try{ localStorage.setItem(k, JSON.stringify(v)); }catch(e){} },
  del(k){ try{ localStorage.removeItem(k); }catch(e){} }
};
const vibrate = ms => { try{ navigator.vibrate && navigator.vibrate(ms); }catch(e){} };

const video = $('video'), canvas = $('canvas'), ctx = canvas.getContext('2d');
const fingerCursor = $('finger-cursor'), dwellRing = $('dwell-ring');

let screenOpen = false, panelOpen = false;
let isFrontCamera = true, mirrored = true, currentStream = null;
function closePanel(){}
function syncLayers(){ document.body.classList.toggle('layer-open', screenOpen); }

const settings = Object.assign({brightness:false, handtrack:true, glow:true, backcam:false, say:false, pcmode:false}, store.get('jvholo_settings', {}));
settings.backcam = false; settings.pcmode = false;   // kamera ön kamerayla, PC modu her açılışta KAPALI başlar

function applySettings(){
  video.style.opacity = settings.brightness ? .85 : .5;
  $('three-canvas').style.display = settings.glow ? 'block' : 'none';
  document.querySelectorAll('.toggle').forEach(t => t.classList.toggle('on', !!settings[t.dataset.key]));
}
document.querySelectorAll('.toggle').forEach(t => {
  t.addEventListener('click', () => {
    const k = t.dataset.key;
    if(k === 'pcmode'){ if(PC.on) setPc(false, 'PC fare modu kapatıldı'); else pcAc(); return; }
    settings[k] = !settings[k];
    const kay = Object.assign({}, settings); delete kay.pcmode; delete kay.backcam; store.set('jvholo_settings', kay);
    if(k === 'backcam') setupCamera(!settings.backcam);
    if(k === 'handtrack' && !settings.handtrack) noHands(performance.now());
    applySettings();
  });
});

function gotoTab(name){
  if(!screenOpen) openScreen();
  document.querySelectorAll('.ms-tab').forEach(x => x.classList.toggle('active', x.dataset.tab === name));
  document.querySelectorAll('.ms-panel').forEach(x => x.classList.toggle('active', x.id === 'tab-' + name));
  if(name === 'pc' || name === 'cmds') favYukle();
}
document.querySelectorAll('.ms-tab').forEach(t => t.addEventListener('click', () => gotoTab(t.dataset.tab)));

let notifTimer = null;
function showNotif(msg, ms = 2500){
  const el = $('notif'); el.textContent = msg; el.classList.add('show');
  clearTimeout(notifTimer); notifTimer = setTimeout(() => el.classList.remove('show'), ms);
}

/* =====================================================================
   JARVIS BAĞLANTISI (aynı kaynak: telefon sayfasındaki anahtar 'jk' burada da geçerli)
   ===================================================================== */
(function(){ const m = /[#&]k=([^&]+)/.exec(location.hash); if(m){ try{ localStorage.setItem('jk', decodeURIComponent(m[1])); }catch(e){} try{ history.replaceState(null, '', location.pathname); }catch(e){} } })();
const JV = {key: (() => { try{ return localStorage.getItem('jk') || ''; }catch(e){ return ''; } })(), last: 0, ok: false, seen: false};
function japi(p, o){ o = o || {}; o.headers = Object.assign({'X-Key': JV.key}, o.headers || {}); return fetch(p, o); }
function jpost(p, body){ return japi(p, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body)}); }

function hudAdd(text, kind){
  const h = $('hud'), d = document.createElement('div');
  d.className = 'hud-msg ' + (kind || ''); d.textContent = String(text).slice(0, 600);
  h.appendChild(d);
  while(h.children.length > 4) h.removeChild(h.firstChild);
  setTimeout(() => { if(d.parentNode) d.remove(); }, kind === 'me' ? 6000 : 16000);
}
function say(text){
  if(!settings.say || !window.speechSynthesis) return;
  try{ const u = new SpeechSynthesisUtterance(String(text).slice(0, 300)); u.lang = 'tr-TR'; speechSynthesis.cancel(); speechSynthesis.speak(u); }catch(e){}
}
function setConn(ok, txt){ JV.ok = ok; $('connDot').classList.toggle('active', ok); $('connText').textContent = txt || (ok ? 'Jarvis' : 'Bağlı değil'); }

async function jkomut(t){
  t = String(t || '').trim(); if(!t) return;
  if(!JV.key){ showNotif('🔑 Anahtar yok: telefondaki Jarvis sayfasında bir kez anahtarı girin', 4500); return; }
  hudAdd('› ' + t, 'me');
  try{
    const r = await jpost('/api/cmd', {text: t});
    if(r.status === 401){ setConn(false, 'Anahtar hatalı'); showNotif('🔑 Anahtar hatalı', 3500); }
    else if(!r.ok){ showNotif('Komut gönderilemedi (' + r.status + ')', 3000); }
  }catch(e){ setConn(false, 'Bağlantı yok'); }
}
async function jpoll(){
  try{
    const r = await japi('/api/feed?since=' + JV.last);
    if(r.status === 401){ setConn(false, 'Anahtar yok/hatalı'); return setTimeout(jpoll, 4000); }
    const d = await r.json();
    if(d.last < JV.last) JV.last = 0;
    for(const it of d.items){
      JV.last = Math.max(JV.last, it.id);
      if(!JV.seen || it.kind === 'me') continue;       // ilk yükleme: geçmişi gösterme
      hudAdd(it.text, it.level); if(it.level !== 'bad' && it.level !== 'warn') say(it.text);
    }
    JV.seen = true; setConn(true);
  }catch(e){ setConn(false, 'Bağlantı yok'); }
  setTimeout(jpoll, 1500);
}

const KOMUTLAR = [
  ['⏰','Saat','saat kaç'], ['🌤️','Hava','hava durumu'], ['💻','Sistem','sistem durumu'], ['📋','Görevler','görevler'],
  ['🧠','Kontrol','kendini kontrol et'], ['📊','Kota','kota'], ['🔁','Rutinler','rutinler'], ['🌅','Özet','sabah özeti'],
  ['🛡️','Güvenlik','güvenlik özet'], ['🗂️','Hafıza','hafıza özet'], ['🧪','Testler','testleri çalıştır'], ['🔊','Ses','ses durum'],
];
function tileGrid(id, list, star){
  const g = $(id); g.innerHTML = '';
  list.forEach(([ic, ad, cmd]) => {
    const el = document.createElement('div'); el.className = 'app-item'; el.dataset.cmd = cmd;
    const w = document.createElement('div'); w.className = 'app-icon-w'; w.style.cssText = 'background:#00d4ff22;border:1px solid #00d4ff44';
    const sp = document.createElement('span'); sp.textContent = star ? '⭐' : ic; w.appendChild(sp);
    const nm = document.createElement('div'); nm.className = 'app-name'; nm.textContent = ad;
    el.appendChild(w); el.appendChild(nm); g.appendChild(el);
  });
}
tileGrid('cmdGrid', KOMUTLAR, false);
const UYGULAMALAR = [
  ['🌐','Chrome','chrome aç'], ['🎵','Spotify','spotify aç'], ['💬','Discord','discord aç'], ['🎮','Steam','steam aç'],
  ['📝','Not Defteri','not defteri aç'], ['🧮','Hesap Mak.','hesap makinesi aç'], ['📁','Dosyalar','dosya gezgini aç'], ['▶️','YouTube','youtube aç'],
];
tileGrid('appGrid', UYGULAMALAR, false);
$('appInput').addEventListener('keydown', e => { if(e.key === 'Enter'){ const v = e.target.value.trim(); e.target.value = ''; if(v){ jkomut(/\baç$|\bac$/i.test(v) ? v : v + ' aç'); closeScreen(); } } });
document.addEventListener('click', e => { const t = e.target.closest && e.target.closest('.app-item[data-cmd]'); if(t){ jkomut(t.dataset.cmd); closeScreen(); } });
$('cmdInput').addEventListener('keydown', e => { if(e.key === 'Enter'){ const v = e.target.value; e.target.value = ''; jkomut(v); closeScreen(); } });

/* ---- PC fare modu: yalnızca sunucu 'kontrol' iznini açtıysa (bilgisayarda: mobil kontrol aç) ---- */
const PC = {mod:'', on:false, kalan:0, lastMove:0, ax:0, ay:0, still:0, clickCool:0, scrollRef:null, lastScroll:0, sx:-1, sy:-1, nx:0, ny:0};
async function izinDurum(){
  try{
    const r = await japi('/api/m/ayar'); if(!r.ok) return null;
    const d = await r.json(); return d;
  }catch(e){ return null; }
}
async function favYukle(){
  const d = await izinDurum(); if(!d) return;
  const fav = (d.kisayol || []).filter(x => Array.isArray(x) && x[0] && x[1]).map(x => ['⭐', x[0], x[1]]);
  tileGrid('favGrid', fav, true); $('favLbl').style.display = fav.length ? 'block' : 'none';
  PC.kalan = (d.izin && d.izin.kontrol) ? (d.kontrol_kalan || 0) : 0;
  const st = $('pcState');
  if(PC.kalan > 0){ st.textContent = 'KONTROL: AÇIK · kalan ' + Math.ceil(PC.kalan/60) + ' dk'; st.className = 'pc-state ok'; }
  else { st.textContent = 'KONTROL: KAPALI — bilgisayarda "mobil kontrol aç" deyin'; st.className = 'pc-state'; if(PC.on) setPc(false); }
  return d;
}
function setPc(on, why){
  PC.on = !!on; settings.pcmode = PC.on;
  $('pcBanner').classList.toggle('on', PC.on); $('pcPoint').style.display = 'none';
  PC.still = 0; PC.scrollRef = null; PC.sx = -1;
  document.querySelectorAll('.toggle[data-key="pcmode"]').forEach(t => t.classList.toggle('on', PC.on));
  if(why) showNotif(why, 3500);
}
async function pcAc(){
  const d = await favYukle();
  if(!d){ showNotif('Jarvis\'e ulaşılamadı', 3000); return; }
  if(!(d.izin && d.izin.kontrol)){ showNotif('🔒 PC kontrolü kapalı. Bilgisayarda: mobil kontrol aç', 5000); return; }
  setPc(true, '🖱️ PC fare modu açık: işaret parmağınla imleci oynat'); closeScreen();
}
$('pcStop').addEventListener('click', () => setPc(false, 'PC fare modu kapatıldı'));
// güvenlik: sayfa arka plana giderse (başka uygulama, ekran kilidi) PC fare modu kendiliğinden kapanır
document.addEventListener('visibilitychange', () => { if(document.hidden && PC.on) setPc(false, 'PC fare modu kapatıldı (sayfa arka planda)'); });
setInterval(() => { if(PC.on || screenOpen) favYukle().then(() => { $('pcKalan').textContent = PC.kalan ? '· ' + Math.ceil(PC.kalan/60) + ' dk' : ''; }); }, 8000);

async function pcSend(d){
  try{
    const r = await jpost('/api/m/kontrol', d);
    if(r.status === 403){ setPc(false, '🔒 PC kontrolü kapandı (süre bitti ya da kapalı)'); }
    else if(r.status === 409){ setPc(false, '🛑 Fare köşeye gitti: kontrol kapatıldı'); }
    else if(r.status === 429){ showNotif('Çok hızlı; yavaşla', 1200); }
  }catch(e){}
}
// Kameradaki işaret parmağı → ekranın % 12–88 bölgesi → bilgisayar ekranı 0-1
function pcKoord(lm){
  let x = mirrored ? 1 - lm[8].x : lm[8].x, y = lm[8].y;
  return {x: clamp((x - .12)/.76, 0, 1), y: clamp((y - .12)/.76, 0, 1)};
}
// İşaret ☝️ = imleç + 1 sn sabit → TIK · ✌️ + 0,7 sn sabit → ÇİFT TIK · 🤟 + 0,7 sn sabit → SAĞ TIK
const PC_EYLEM = {
  point: {sure:1000, renk:'255,70,100',  ek:{}},
  peace: {sure:700,  renk:'60,160,255',  ek:{adet:2}},
  three: {sure:700,  renk:'255,176,32',  ek:{dugme:'sag'}},
};
function handlePC(H, now){
  const p = H.find(h => PC_EYLEM[h.label]), f = H.find(h => h.label === 'fist');
  const dot = $('pcPoint');
  if(p){
    const ey = PC_EYLEM[p.label];
    const c = pcKoord(p.lm);
    if(PC.sx < 0){ PC.sx = c.x; PC.sy = c.y; } else { PC.sx += (c.x - PC.sx)*.5; PC.sy += (c.y - PC.sy)*.5; }   // titreme süzgeci
    dot.style.display = 'block'; dot.style.left = (PC.sx*innerWidth) + 'px'; dot.style.top = (PC.sy*innerHeight) + 'px';
    if(now - PC.lastMove > 160 && Math.hypot(PC.sx - PC.nx, PC.sy - PC.ny) > .004){
      PC.lastMove = now; PC.nx = PC.sx; PC.ny = PC.sy; pcSend({e:'hareket', x:PC.sx, y:PC.sy});
    }
    // jest değişince ya da el oynayınca sabit-sayacı sıfırlanır
    if(PC.mod !== p.label || !PC.still || Math.hypot(PC.sx - PC.ax, PC.sy - PC.ay) > .035){
      PC.mod = p.label; PC.still = now; PC.ax = PC.sx; PC.ay = PC.sy; dot.style.background = 'transparent'; dot.style.borderColor = 'rgb(' + ey.renk + ')';
    } else {
      const pct = Math.min((now - PC.still)/ey.sure, 1); dot.style.background = 'rgba(' + ey.renk + ',' + (pct*.6) + ')';
      if(pct >= 1 && now > PC.clickCool){
        PC.clickCool = now + 1300; PC.still = 0; vibrate(p.label === 'point' ? 30 : [30,40,30]);
        pcSend(Object.assign({e:'tikla', x:PC.sx, y:PC.sy}, ey.ek));
      }
    }
  } else { dot.style.display = 'none'; PC.still = 0; PC.sx = -1; PC.mod = ''; }
  if(f && !p){
    const y = f.lm[9].y;
    if(PC.scrollRef === null) PC.scrollRef = y;
    const dy = y - PC.scrollRef;
    if(Math.abs(dy) > .06 && now - PC.lastScroll > 260){ PC.lastScroll = now; PC.scrollRef = y; pcSend({e:'kaydir', dy: dy > 0 ? 3 : -3}); }
  } else PC.scrollRef = null;
}

const T = THREE;
const scene = new T.Scene();
const camera3d = new T.PerspectiveCamera(60, innerWidth/innerHeight, .1, 100);
camera3d.position.z = 6;
const renderer = new T.WebGLRenderer({alpha:true, antialias:true, powerPreference:'low-power'});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
$('three-canvas').appendChild(renderer.domElement);
scene.add(new T.AmbientLight(0x404040, 2));
const ptLight = new T.PointLight(0x00d4ff, 3, 100); ptLight.position.set(0,0,10); scene.add(ptLight);
const ptLight2 = new T.PointLight(0xff44ff, 1.5, 80); ptLight2.position.set(-4,3,5); scene.add(ptLight2);

const hMat = (color, op = .25) => new T.MeshPhongMaterial({color, transparent:true, opacity:op, side:T.DoubleSide, emissive:color, emissiveIntensity:.25});
const wMat = (color = 0x88ddff) => new T.MeshBasicMaterial({color, wireframe:true, transparent:true, opacity:.35});
const mesh = (geo, mat, x = 0, y = 0, z = 0) => { const m = new T.Mesh(geo, mat); m.position.set(x, y, z); return m; };
const sph = (r, s = 8) => new T.SphereGeometry(r, s, s);
const lineOf = (pts, color, op = .8) => new T.Line(new T.BufferGeometry().setFromPoints(pts), new T.LineBasicMaterial({color, transparent:true, opacity:op}));
const rnd = () => Math.random();

// Model kayıt sistemi: build(g) modeli kurar, istenirse tick(t,dt) döner (iç animasyon).
const MODELS = [];
const def = (name, spin, bob, build) => MODELS.push({name, spin, bob, build});

def('☕ Kupa',[0,.012,0],.12,g => {
  g.add(mesh(new T.CylinderGeometry(1,.8,2.5,32,1,true),hMat(0x00d4ff)));
  g.add(mesh(new T.CylinderGeometry(1.02,.82,2.52,16,6,true),wMat()));
  g.add(mesh(new T.CylinderGeometry(1.05,1.05,.18,32),hMat(0x00d4ff,.35),0,1.34,0));
  const h = mesh(new T.TorusGeometry(.55,.09,10,24,Math.PI),hMat(0x00d4ff,.4),.95,0,0); h.rotation.z = -Math.PI/2; g.add(h);
});
def('🥽 Gözlük',[0,.009,0],.1,g => {
  const tr = new T.TorusGeometry(.6,.08,16,40);
  [-.75,.75].forEach(x => {
    g.add(mesh(tr,hMat(0x00d4ff,.28),x)); g.add(mesh(tr,wMat(0x88eeff),x)); g.add(mesh(new T.CircleGeometry(.55,40),hMat(0x00aaff,.1),x));
  });
  const br = mesh(new T.CylinderGeometry(.04,.04,.3,8),hMat(0x00d4ff,.28)); br.rotation.z = Math.PI/2; g.add(br);
  [-1.35,1.35].forEach(x => { const ar = mesh(new T.CylinderGeometry(.035,.035,1.4,8),hMat(0x00d4ff,.28),x,0,-.7); ar.rotation.x = Math.PI/2; g.add(ar); });
});
def('🧬 DNA',[0,.008,0],.2,g => {
  const c1 = [], c2 = [];
  for(let i = 0; i <= 60; i++){
    const t = i/60*Math.PI*4, h = (i/60-.5)*4;
    c1.push(new T.Vector3(Math.cos(t)*.8,h,Math.sin(t)*.8)); c2.push(new T.Vector3(Math.cos(t+Math.PI)*.8,h,Math.sin(t+Math.PI)*.8));
  }
  g.add(lineOf(c1,0x00d4ff)); g.add(lineOf(c2,0xff44ff));
  for(let i = 0; i < 40; i++){
    const t = i/40*Math.PI*4, h = (i/40-.5)*4;
    const a = new T.Vector3(Math.cos(t)*.8,h,Math.sin(t)*.8), b = new T.Vector3(Math.cos(t+Math.PI)*.8,h,Math.sin(t+Math.PI)*.8);
    g.add(mesh(sph(.1),hMat(0x00d4ff,.6),a.x,a.y,a.z)); g.add(mesh(sph(.1),hMat(0xff44ff,.6),b.x,b.y,b.z));
    if(i%2 === 0){
      const rung = mesh(new T.CylinderGeometry(.035,.035,1.6,6),hMat(0x88ffaa,.4),0,h,0);
      rung.quaternion.setFromUnitVectors(new T.Vector3(0,1,0), b.clone().sub(a).normalize()); g.add(rung);
    }
  }
});
def('💎 Kristal',[.005,.012,0],.15,g => {
  g.add(mesh(new T.OctahedronGeometry(1.2,0),hMat(0xaa44ff,.2))); g.add(mesh(new T.OctahedronGeometry(1.22,0),wMat(0xcc88ff)));
  const inner = mesh(new T.OctahedronGeometry(.7,0),hMat(0xff44ff,.15)); g.add(inner);
  for(let i = 0; i < 3; i++){ const r = mesh(new T.TorusGeometry(1.4+i*.15,.03,8,40),hMat(0x00d4ff,.4)); r.rotation.set(Math.PI/3*i,Math.PI/4*i,0); g.add(r); }
  return () => { inner.rotation.y -= .025; };
});
def('🚀 Uzay Gemisi',[0,.014,0],.18,g => {
  const body = mesh(new T.ConeGeometry(.5,2.5,6),hMat(0x00d4ff,.25)); body.rotation.x = Math.PI/2; g.add(body);
  const bw = mesh(new T.ConeGeometry(.52,2.52,6),wMat()); bw.rotation.x = Math.PI/2; g.add(bw);
  [-1,1].forEach(s => {
    const w = mesh(new T.BoxGeometry(1.5,.05,.8),hMat(0x0099ff,.3),s*.9,0,-.5); w.rotation.z = s*-.3; g.add(w);
    g.add(mesh(sph(.15),hMat(0x00ffaa,.7),s*1.6,-.2,-.5));
  });
  for(let i = 0; i < 3; i++){ const a = i/3*Math.PI*2; const en = mesh(new T.CylinderGeometry(.12,.18,.4,8),hMat(0xff6600,.5),Math.cos(a)*.3,Math.sin(a)*.3,-1.4); en.rotation.x = Math.PI/2; g.add(en); }
});
def('❤️ Kalp',[0,.01,0],.12,g => {
  const hp = t => new T.Vector3(16*Math.pow(Math.sin(t),3)*.08,(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t))*.08,0);
  const pts = []; for(let i = 0; i <= 80; i++) pts.push(hp(i/80*Math.PI*2));
  g.add(lineOf(pts,0xff0055,.9));
  for(let i = 0; i < 40; i++){ const p = hp(rnd()*Math.PI*2); g.add(mesh(sph(.05,6),hMat(0xff0055,.7),p.x,p.y,(rnd()-.5)*.4)); }
  const core = mesh(sph(.85,16),hMat(0xff0055,.07)); core.scale.set(1.1,1,.5); g.add(core);
  let beat = 0; return (t) => { beat = 1 + Math.pow(Math.max(0,Math.sin(t*4)),8)*.08; g.scale.setScalar(beat); };
});
def('🔮 Matrix',[.007,.01,0],.15,g => {
  const cols = [0x00d4ff,0x44ffaa,0xff44ff];
  for(let x = 0; x < 3; x++) for(let y = 0; y < 3; y++) for(let z = 0; z < 3; z++){
    if((x+y+z)%2 === 0) continue;
    g.add(mesh(sph(.12),hMat(cols[(x+y+z)%3],.7),x-1,y-1,z-1));
  }
  g.add(mesh(new T.BoxGeometry(2,2,2),new T.MeshBasicMaterial({color:0x00d4ff,wireframe:true,transparent:true,opacity:.18})));
});
def('🌀 Portal',[0,.005,.01],.15,g => {
  g.add(mesh(new T.TorusGeometry(1,.35,20,60),hMat(0x00d4ff,.2))); g.add(mesh(new T.TorusGeometry(1,.36,10,40),wMat(0x44ddff)));
  g.add(mesh(new T.CircleGeometry(.65,40),hMat(0x0044ff,.12)));
  for(let i = 0; i < 5; i++) g.add(mesh(new T.TorusGeometry(.7-i*.08,.02,6,40),hMat(0x00ffff,.5)));
  for(let i = 0; i < 12; i++){ const a = i/12*Math.PI*2; g.add(mesh(sph(.09),hMat(0x00ffaa,.9),Math.cos(a)*1.35,Math.sin(a)*1.35,0)); }
});
def('🪐 Satürn',[0,.009,0],.15,g => {
  g.add(mesh(sph(1,32),hMat(0x00aaff,.3))); g.add(mesh(sph(1.01,16),wMat(0x44ccff)));
  for(let i = 0; i < 4; i++){ const r = mesh(new T.TorusGeometry(1.5+i*.22,.04,6,80),hMat([0x00d4ff,0x44ffaa,0xaa44ff,0xff6600][i],.5)); r.rotation.x = Math.PI/2.2; g.add(r); }
  const moon = mesh(sph(.2,12),hMat(0xffffff,.4)); g.add(moon);
  return t => { moon.position.set(Math.cos(t*2)*2.4,0,Math.sin(t*2)*2.4); };
});
def('⚛️ Atom',[0,.008,0],.15,g => {
  g.add(mesh(sph(.3,16),hMat(0xff4400,.8)));
  const els = [];
  [[0,0],[Math.PI/3,Math.PI/4],[Math.PI*2/3,Math.PI/2]].forEach(([rx,ry],i) => {
    const c = [0x00d4ff,0x44ffaa,0xff44ff][i];
    const o = mesh(new T.TorusGeometry(1.2,.025,8,60),hMat(c,.4)); o.rotation.set(rx,ry,0); g.add(o);
    const el = mesh(sph(.14,10),hMat(c,.9)); el.userData = {rx,phase:i*Math.PI*2/3}; g.add(el); els.push(el);
  });
  return t => els.forEach(el => { const {rx,phase} = el.userData; el.position.set(Math.cos(t*2+phase)*1.2,Math.sin(t*2+phase)*Math.sin(rx)*1.2,Math.sin(t*2+phase)*Math.cos(rx)*1.2); });
});
def('🔺 Piramit',[0,.011,0],.15,g => {
  g.add(mesh(new T.ConeGeometry(1.2,2.4,4),hMat(0xffaa00,.2))); g.add(mesh(new T.ConeGeometry(1.22,2.42,4),wMat(0xffcc44)));
  const inner = mesh(new T.ConeGeometry(.6,1.8,4),hMat(0xff6600,.15)); g.add(inner);
  const base = mesh(new T.TorusGeometry(1.2,.05,8,40),hMat(0xffaa00,.6),0,-1.2,0); base.rotation.x = Math.PI/2; g.add(base);
  g.add(mesh(new T.CylinderGeometry(.02,.15,2,8),hMat(0xffffff,.15),0,2.2,0));
  return () => { inner.rotation.y -= .02; };
});
def('🌪️ Tornado',[0,.02,0],.1,g => {
  const pts = [];
  for(let i = 0; i <= 80; i++){ const t = i/80, h = t*4-2, r = t*1.4+.1; pts.push(new T.Vector3(Math.cos(t*Math.PI*8)*r,h,Math.sin(t*Math.PI*8)*r)); }
  for(let j = 0; j < 3; j++){
    const off = j/3*Math.PI*2;
    const lp = pts.map(p => { const a = Math.atan2(p.z,p.x)+off, r = Math.hypot(p.x,p.z); return new T.Vector3(Math.cos(a)*r,p.y,Math.sin(a)*r); });
    g.add(lineOf(lp,[0x00d4ff,0x44ffaa,0xff44ff][j],.7));
  }
  for(let i = 0; i < 6; i++){ const t = i/6, ring = mesh(new T.TorusGeometry(t*1.4+.1,.03,6,30),hMat(0x00d4ff,.3),0,t*4-2,0); ring.rotation.x = Math.PI/2; g.add(ring); }
});
def('⭐ Yıldız',[.005,.008,.008],.15,g => {
  const sp = []; for(let i = 0; i <= 10; i++){ const a = i/10*Math.PI*2-Math.PI/2, r = i%2 === 0 ? 1.4 : .55; sp.push(new T.Vector3(Math.cos(a)*r,Math.sin(a)*r,0)); }
  g.add(lineOf(sp,0xffee00,.9));
  [-.15,0,.15].forEach((z,i) => sp.slice(0,-1).forEach((p,j) => { if(j%2 === 0) g.add(mesh(sph(.05+i*.02,8),hMat(0xffee00,.6),p.x,p.y,z)); }));
  g.add(mesh(sph(.35,16),hMat(0xffff44,.3)));
  for(let i = 0; i < 3; i++){ const r = mesh(new T.TorusGeometry(1.6+i*.1,.02,6,50),hMat(0xffaa00,.35)); r.rotation.z = i*Math.PI/6; g.add(r); }
});
def('🤖 Robot',[0,.009,0],.12,g => {
  g.add(mesh(new T.BoxGeometry(.8,.8,.8),hMat(0x00d4ff,.25),0,1.5,0)); g.add(mesh(new T.BoxGeometry(.82,.82,.82),wMat(),0,1.5,0));
  [-.18,.18].forEach(x => g.add(mesh(sph(.1),hMat(0x00ffff,.9),x,1.55,.42)));
  g.add(mesh(new T.BoxGeometry(1.1,1.2,.7),hMat(0x0099cc,.25),0,.4,0)); g.add(mesh(new T.BoxGeometry(1.12,1.22,.72),wMat(),0,.4,0));
  [-.85,.85].forEach(x => {
    const arm = mesh(new T.CylinderGeometry(.15,.12,.9,8),hMat(0x00d4ff,.3),x,.5,0); arm.rotation.z = x > 0 ? .3 : -.3; g.add(arm);
    g.add(mesh(sph(.18),hMat(0x00ffaa,.5),x > 0 ? 1.1 : -1.1,.1,0));
  });
  [-.28,.28].forEach(x => g.add(mesh(new T.CylinderGeometry(.18,.15,1.1,8),hMat(0x0099cc,.3),x,-.6,0)));
  g.add(mesh(new T.CylinderGeometry(.03,.03,.5,6),hMat(0x00d4ff,.5),0,2.15,0));
  const bulb = mesh(sph(.1),hMat(0xff4444,.8),0,2.45,0); g.add(bulb);
  return t => { bulb.material.opacity = .4 + .5*Math.abs(Math.sin(t*3)); };
});
def('💠 Elmas',[0,.013,0],.15,g => {
  g.add(mesh(new T.ConeGeometry(1,1.2,8),hMat(0x88ffff,.2),0,.3,0));
  const bot = mesh(new T.ConeGeometry(1,1.8,8),hMat(0x00d4ff,.2),0,-.6,0); bot.rotation.z = Math.PI; g.add(bot);
  g.add(mesh(new T.ConeGeometry(1.02,1.22,8),wMat(0xaaffff),0,.3,0));
  const bw = mesh(new T.ConeGeometry(1.02,1.82,8),wMat(0x44ddff),0,-.6,0); bw.rotation.z = Math.PI; g.add(bw);
  for(let i = 0; i < 8; i++){ const a = i/8*Math.PI*2; g.add(mesh(sph(.06,6),hMat(0xffffff,.9),Math.cos(a)*.5,.1,Math.sin(a)*.5)); }
});
def('🌙 Ay',[0,.007,0],.1,g => {
  g.add(mesh(sph(1.2,32),hMat(0xffee88,.25))); g.add(mesh(sph(1.22,16),wMat(0xffdd44)));
  [[.4,.6,0],[-.5,.2,.8],[.2,-.7,.6],[-.3,-.3,-.9],[.8,-.1,-.4]].forEach(([x,y,z]) => g.add(mesh(sph(.18,10),hMat(0xcc9900,.4),x,y,z)));
  g.add(mesh(new T.TorusGeometry(1.6,.06,8,60),hMat(0xffee44,.3)));
});
def('❄️ Kar Tanesi',[0,.004,.008],.15,g => {
  for(let i = 0; i < 6; i++){
    const a = i/6*Math.PI*2;
    const arm = mesh(new T.CylinderGeometry(.03,.03,1.1,6),hMat(0xaaeeff,.7),Math.cos(a)*.55,Math.sin(a)*.55,0); arm.rotation.z = a - Math.PI/2; g.add(arm);
    [.4,.8].forEach(dist => [-1,1].forEach(side => {
      const br = mesh(new T.CylinderGeometry(.02,.02,.5,6),hMat(0xaaeeff,.6),Math.cos(a)*dist,Math.sin(a)*dist,0); br.rotation.z = a - Math.PI/2 + side*Math.PI/4; g.add(br);
    }));
    g.add(mesh(sph(.08),hMat(0xffffff,.8),Math.cos(a)*1.1,Math.sin(a)*1.1,0));
  }
  g.add(mesh(sph(.15,12),hMat(0xffffff,.7)));
});
def('🌌 Galaksi',[0,.006,.002],.1,g => {
  const cols = [0x00d4ff,0x44ffaa,0xff44ff,0xffaa00,0xffffff];
  for(let i = 0; i < 120; i++){
    const t = i/120, a = t*Math.PI*8, r = t*2;
    [0,Math.PI].forEach(off => g.add(mesh(sph(.04,4),hMat(cols[i%5],.8),Math.cos(a+off)*r,(rnd()-.5)*.3,Math.sin(a+off)*r)));
  }
  g.add(mesh(sph(.4,16),hMat(0xffee88,.4)));
});
def('🌲 Ağaç',[0,.009,0],.1,g => {
  g.add(mesh(new T.CylinderGeometry(.15,.25,1.5,8),hMat(0x885533,.4),0,-1,0));
  [[.5,1.4],[1,1.1],[1.5,.8],[2,.5]].forEach(([y,r]) => { g.add(mesh(new T.ConeGeometry(r,.9,8),hMat(0x44ff66,.2),0,y,0)); g.add(mesh(new T.ConeGeometry(r+.02,.92,8),wMat(0x88ff88),0,y,0)); });
  const star = mesh(sph(.18,12),hMat(0xffff00,.8),0,2.6,0); g.add(star);
  for(let i = 0; i < 14; i++){ const a = rnd()*Math.PI*2, r = rnd()*.8, y = rnd()*2; g.add(mesh(sph(.07,6),hMat([0xff0000,0x00ff88,0xffaa00][i%3],.9),Math.cos(a)*r,y,Math.sin(a)*r)); }
  return t => { star.scale.setScalar(1 + .25*Math.sin(t*5)); };
});
def('🔥 Ateş',[0,0,0],.1,g => {
  const fc = [0xff2200,0xff6600,0xffaa00,0xffff00];
  for(let i = 0; i < 5; i++) g.add(mesh(new T.ConeGeometry(1.1-i*.18,i*.4+1,8),hMat(fc[Math.min(i,3)],.25-i*.02),0,i*.5-.5,0));
  const ps = [];
  for(let i = 0; i < 24; i++){ const p = mesh(sph(.06,6),hMat(fc[Math.floor(rnd()*4)],.8),(rnd()-.5)*.8,rnd()*2-.2,(rnd()-.5)*.8); p.userData.v = .01+rnd()*.02; g.add(p); ps.push(p); }
  return (t,dt) => ps.forEach(p => { p.position.y += p.userData.v*dt; if(p.position.y > 2){ p.position.set((rnd()-.5)*.8,-.2,(rnd()-.5)*.8); } });
});
def('🌊 Dalga',[0,.005,0],0,g => {
  for(let x = -2; x <= 2.01; x += .4){ const row = []; for(let z = -2; z <= 2.01; z += .1) row.push(new T.Vector3(x,0,z)); g.add(lineOf(row,0x00d4ff,.5)); }
  for(let z = -2; z <= 2.01; z += .4){ const col = []; for(let x = -2; x <= 2.01; x += .1) col.push(new T.Vector3(x,0,z)); g.add(lineOf(col,0x44ffaa,.5)); }
  return t => g.children.forEach(line => {
    const pos = line.geometry.attributes.position;
    for(let i = 0; i < pos.count; i++) pos.setY(i, Math.sin(pos.getX(i)*2+t*2)*Math.cos(pos.getZ(i)*2+t*2)*.4);
    pos.needsUpdate = true;
  });
});
def('👑 Taç',[0,.01,0],.12,g => {
  const base = mesh(new T.TorusGeometry(1,.12,10,60),hMat(0xffcc00,.5)); base.rotation.x = Math.PI/2; g.add(base);
  for(let i = 0; i < 8; i++){
    const a = i/8*Math.PI*2, h = i%2 === 0 ? 1.6 : .9;
    g.add(mesh(new T.ConeGeometry(.12,h,6),hMat(0xffcc00,.4),Math.cos(a),h/2,Math.sin(a)));
    if(i%2 === 0) g.add(mesh(sph(.12),hMat([0xff0000,0x0044ff,0x00ff44,0xff00ff][(i/2)%4],.9),Math.cos(a),h+.05,Math.sin(a)));
  }
});
def('🦋 Kelebek',[0,.008,0],.2,g => {
  const wings = [];
  [-1,1].forEach(side => [[.8,.6],[.3,1]].forEach(([sy,sz],wi) => {
    const col = side > 0 ? 0xff44ff : 0x44aaff;
    const w = mesh(sph(1,16),hMat(col,.2)); w.scale.set(.7,sy,sz); w.position.set(side*.8,wi*.2-.1,0); g.add(w);
    const ww = mesh(sph(1.02,8),wMat(side > 0 ? 0xff88ff : 0x88ccff)); ww.scale.set(.72,sy+.02,sz+.02); ww.position.copy(w.position); g.add(ww);
    wings.push({w, ww, side, pivotX:side*.8});
  }));
  g.add(mesh(new T.CylinderGeometry(.07,.1,1.2,8),hMat(0x885500,.6)));
  [-1,1].forEach(s => { const a = mesh(new T.CylinderGeometry(.02,.02,.8,6),hMat(0x885500,.5),s*.2,.8,0); a.rotation.z = s*.4; g.add(a); g.add(mesh(sph(.07,6),hMat(0xffcc00,.8),s*.38,1.15,0)); });
  return t => { const f = Math.sin(t*8)*.35; wings.forEach(o => { o.w.rotation.y = o.ww.rotation.y = -o.side*f; }); };
});
def('🏙️ Şehir',[0,.007,0],.08,g => {
  [[0,0,1.5,1.5,2],[1.8,0,1,1,3.5],[-1.8,0,1,1,2.8],[.8,1.2,.8,.8,1.8],[-1,1.2,.7,.7,2.2],[2.5,1.2,.7,.7,1.5],[-2.5,1.2,.8,.8,2],[0,-1.5,.6,.6,4],[1.4,-1.5,.6,.6,1.2],[-1.4,-1.5,.9,.9,1.6]].forEach(([x,z,w,d,h]) => {
    g.add(mesh(new T.BoxGeometry(w,h,d),hMat(0x0044aa,.2),x,h/2,z)); g.add(mesh(new T.BoxGeometry(w+.02,h+.02,d+.02),wMat(0x0088ff),x,h/2,z));
    for(let i = 0; i < Math.floor(h*2); i++) g.add(mesh(new T.BoxGeometry(.1,.1,.05),hMat(0xffff88,.9),x+(rnd()-.5)*w*.7,i*.5+.3,z+d/2+.05));
  });
  const ground = mesh(new T.PlaneGeometry(8,6),hMat(0x0033aa,.15)); ground.rotation.x = Math.PI/2; g.add(ground);
});
def('👁️ Göz',[0,.007,0],.1,g => {
  const eye = mesh(sph(1.2,32),hMat(0xeeeeff,.15)); eye.scale.z = .6; g.add(eye);
  const ew = mesh(sph(1.22,16),wMat(0xaaaaff)); ew.scale.z = .61; g.add(ew);
  g.add(mesh(new T.CircleGeometry(.7,40),hMat(0x0066ff,.5),0,0,.72));
  const pupil = mesh(new T.CircleGeometry(.28,30),hMat(0x000022,.9),0,0,.73); g.add(pupil);
  g.add(mesh(new T.CircleGeometry(.1,16),hMat(0xffffff,.8),.2,.2,.74));
  for(let i = 0; i < 16; i++){ const a = i/16*Math.PI*2; const l = mesh(new T.CylinderGeometry(.02,.01,.4,4),hMat(0x222244,.7),Math.cos(a)*1.25,Math.sin(a)*.75,0); l.rotation.z = a - Math.PI/2; g.add(l); }
  return t => pupil.position.set(Math.sin(t)*.2,Math.cos(t*.7)*.15,.73);
});
def('🦅 Anka',[0,.01,0],.2,g => {
  const body = mesh(sph(.5,16),hMat(0xff4400,.35)); body.scale.set(1,1.5,1); g.add(body);
  [-1,1].forEach(s => { for(let i = 0; i < 5; i++){ const f = mesh(new T.ConeGeometry(.15+i*.05,.8+i*.2,6),hMat([0xff2200,0xff6600,0xffaa00,0xffdd00][i%4],.4),s*(i*.3+.5),.1-i*.15,0); f.rotation.z = s*(Math.PI/2+i*.15); g.add(f); } });
  for(let i = 0; i < 6; i++){ const tl = mesh(new T.ConeGeometry(.08,.8+i*.15,6),hMat([0xff2200,0xff6600,0xffaa00][i%3],.5),(i%2?1:-1)*i*.1,-.9,-.2); tl.rotation.x = Math.PI + (i%2?1:-1)*i*.1; g.add(tl); }
  g.add(mesh(sph(.28,12),hMat(0xff3300,.4),0,.85,0));
  const beak = mesh(new T.ConeGeometry(.06,.3,6),hMat(0xffaa00,.7),0,.85,.3); beak.rotation.x = Math.PI/2; g.add(beak);
  const fl = [];
  for(let i = 0; i < 18; i++){ const p = mesh(sph(.06,6),hMat([0xff2200,0xff6600,0xffff00][i%3],.7),(rnd()-.5)*1.5,rnd()-.5,(rnd()-.5)*.5); p.userData.v = .02+rnd()*.02; g.add(p); fl.push(p); }
  return (t,dt) => fl.forEach(p => { p.position.y += p.userData.v*dt; if(p.position.y > 1.2) p.position.set((rnd()-.5)*1.5,-.5,(rnd()-.5)*.5); });
});
def('🕐 Saat',[0,0,0],.1,g => {
  g.add(mesh(new T.TorusGeometry(1.1,.07,12,60),hMat(0x00d4ff,.5))); g.add(mesh(new T.CircleGeometry(1.05,60),hMat(0x001133,.3)));
  for(let i = 1; i <= 12; i++){ const a = i/12*Math.PI*2-Math.PI/2; const tk = mesh(new T.BoxGeometry(.04,.15,.01),hMat(0x00d4ff,.8),Math.cos(a)*.88,Math.sin(a)*.88,0); tk.rotation.z = a - Math.PI/2; g.add(tk); }
  const mk = (w,h,c) => { const piv = new T.Group(); piv.add(mesh(new T.BoxGeometry(w,h,.02),hMat(c,.9),0,h/2,.02)); g.add(piv); return piv; };
  const hour = mk(.06,.55,0x00ffff), min = mk(.04,.8,0x44ffaa), sec = mk(.02,.9,0xff4444);
  g.add(mesh(sph(.06),hMat(0xffffff,.9)));
  return () => {
    const n = new Date(), s = n.getSeconds()+n.getMilliseconds()/1000, m = n.getMinutes()+s/60, h = n.getHours()%12+m/60;
    sec.rotation.z = -s/60*Math.PI*2; min.rotation.z = -m/60*Math.PI*2; hour.rotation.z = -h/12*Math.PI*2;
  };
});
def('🐉 Ejder',[0,.009,0],.15,g => {
  [[0,0,0],[.3,.3,-.5],[.5,.1,-1],[.3,-.1,-1.5],[0,.2,-2]].forEach(([x,y,z],i) => g.add(mesh(sph(.25-i*.03,10),hMat(0x44ff44,.3),x,y,z)));
  g.add(mesh(sph(.4,12),hMat(0x44ff44,.35),0,0,.5));
  [-1,1].forEach(s => { const h = mesh(new T.ConeGeometry(.06,.5,6),hMat(0xffaa00,.6),s*.25,.4,.5); h.rotation.z = s*.4; g.add(h); g.add(mesh(sph(.08),hMat(0xff0000,.9),s*.2,.1,.85)); });
  [-1,1].forEach(s => { for(let i = 0; i < 4; i++){ const w = mesh(new T.ConeGeometry(.1,.6+i*.1,5),hMat(0x00aa00,.3),s*(.4+i*.15),.3-i*.1,-.3); w.rotation.set(.3,0,s*(Math.PI/3+i*.1)); g.add(w); } });
  const fl = [];
  for(let i = 0; i < 10; i++){ const f = mesh(sph(.07,6),hMat([0xff2200,0xff6600,0xffff00][i%3],.7),(rnd()-.5)*.3,.1,.7+rnd()*.5); f.userData.v = .015+rnd()*.01; g.add(f); fl.push(f); }
  return (t,dt) => fl.forEach(f => { f.position.z += f.userData.v*dt; if(f.position.z > 1.5) f.position.set((rnd()-.5)*.3,.1,.7); });
});
def('🧠 Beyin',[0,.008,0],.12,g => {
  const brain = mesh(sph(1.1,32),hMat(0xff66aa,.2)); brain.scale.set(1.1,1,1); g.add(brain);
  for(let i = 0; i < 12; i++){ const a = i/12*Math.PI*2; const f = mesh(new T.TorusGeometry(.25,.06,6,20),hMat(0xff44aa,.35),Math.cos(a)*.8,(rnd()-.5)*.8,Math.sin(a)*.8); f.rotation.z = a; g.add(f); }
  const rp = () => new T.Vector3((rnd()-.5)*1.5,(rnd()-.5),(rnd()-.5)*1.5);
  for(let i = 0; i < 20; i++) g.add(lineOf([rp(),rp()],0x00ffff,.5));
  const nodes = []; for(let i = 0; i < 15; i++){ const p = rp(); const n = mesh(sph(.07,6),hMat(0x00ffff,.8),p.x,p.y,p.z); g.add(n); nodes.push(n); }
  return t => nodes.forEach((n,i) => { n.material.opacity = .3 + .6*Math.abs(Math.sin(t*3+i)); });
});
def('🫧 Baloncuklar',[0,.005,0],0,g => {
  const bs = [];
  for(let i = 0; i < 18; i++){
    const r = .1+rnd()*.35, c = [0x00d4ff,0xff44ff,0x44ffaa,0xffaa00,0xff4444][i%5];
    const bg = new T.Group();
    bg.add(mesh(sph(r,16),hMat(c,.12))); bg.add(mesh(sph(r+.01,10),wMat(c))); bg.add(mesh(sph(r*.2,6),hMat(0xffffff,.6),r*.4,r*.4,r*.4));
    bg.position.set((rnd()-.5)*3,(rnd()-.5)*2.5,(rnd()-.5)*2); bg.userData = {vy:.005+rnd()*.015,vx:(rnd()-.5)*.008};
    g.add(bg); bs.push(bg);
  }
  return (t,dt) => bs.forEach(b => { b.position.y += b.userData.vy*dt; b.position.x += b.userData.vx*dt; if(b.position.y > 1.6) b.position.y = -1.6; if(Math.abs(b.position.x) > 1.8) b.userData.vx *= -1; });
});

/* ---- sahne yönetimi: holder (kullanıcı) > spinner (otomatik dönüş) > g (model) ---- */
let obj = null, modelIndex = 0;

function viewHalf(){ const h = Math.tan(camera3d.fov*Math.PI/360)*camera3d.position.z; return {h, w:h*camera3d.aspect}; }
function homePose(){
  const v = viewHalf(), portrait = innerHeight > innerWidth;
  if(panelOpen) return {x:portrait ? 0 : v.w*.5, y:v.h*.6, s:Math.min(v.w*1.2, v.h*.55, 2.2)};
  if(portrait)  return {x:0, y:v.h*.12, s:Math.min(v.w*1.4, v.h*.9, 3.4)};
  return {x:v.w*.5, y:0, s:Math.min(v.h*.9, 3.4)};
}
function relayout(){
  if(!obj) return;
  obj.home = homePose(); obj.userScale = 1;
  obj.t = {x:obj.home.x, y:obj.home.y, s:obj.home.s};
}
function disposeObj(o){
  o.holder.traverse(n => { if(n.geometry) n.geometry.dispose(); if(n.material) n.material.dispose(); });
}
function removeObj(){ if(obj){ scene.remove(obj.holder); disposeObj(obj); obj = null; } }

function spawn(i){
  removeObj();
  modelIndex = (i + MODELS.length) % MODELS.length;
  const m = MODELS[modelIndex];
  const holder = new T.Group(), spinner = new T.Group(), g = new T.Group();
  let tick = null;
  try{ tick = m.build(g) || null; }catch(err){ console.error(m.name, err); }
  const box = new T.Box3().setFromObject(g), size = box.getSize(new T.Vector3()), c = box.getCenter(new T.Vector3());
  g.position.sub(c);
  const fit = 1/Math.max(size.x, size.y, size.z, .01);
  spinner.add(g); holder.add(spinner); scene.add(holder);
  const home = homePose();
  holder.position.set(home.x, home.y, 0); holder.scale.setScalar(.001);
  obj = {holder, spinner, g, tick, spin:m.spin, bob:m.bob, fit, home, t:{x:home.x,y:home.y,s:home.s}, curS:.001, userScale:1, grab:false, rv:{x:0,y:0}, rotUntil:0};
}
function nextModel(){
  spawn(obj ? modelIndex + 1 : modelIndex);
  showNotif('✨ ' + MODELS[modelIndex].name + ' (' + (modelIndex+1) + '/' + MODELS.length + ')');
}

let lastT = performance.now();
function loop(now){
  requestAnimationFrame(loop);
  const dt = Math.min((now - lastT)/16.667, 3); lastT = now;
  if(obj){
    const o = obj, k = Math.min(1, .16*dt);
    o.holder.position.x += (o.t.x - o.holder.position.x)*k;
    o.holder.position.y += (o.t.y - o.holder.position.y)*k;
    const targetS = o.fit*o.t.s;
    o.curS += (targetS - o.curS)*k; o.holder.scale.setScalar(o.curS);
    if(!o.grab){ o.spinner.rotation.x += o.spin[0]*dt; o.spinner.rotation.y += o.spin[1]*dt; o.spinner.rotation.z += o.spin[2]*dt; }
    o.spinner.position.y = o.grab ? 0 : Math.sin(now*.0012)*o.bob;
    if(now > o.rotUntil){ o.holder.rotation.y += o.rv.y*dt; o.holder.rotation.x += o.rv.x*dt; o.rv.x *= .93; o.rv.y *= .93; }
    if(o.tick) o.tick(now*.001, dt);
  }
  renderer.render(scene, camera3d);
}
requestAnimationFrame(loop);

/* =====================================================================
   7) KAMERA + MEDIAPIPE
   ===================================================================== */
function resizeCanvas(){
  const dpr = Math.min(devicePixelRatio || 1, 2);
  canvas.width = innerWidth*dpr; canvas.height = innerHeight*dpr;
  ctx.setTransform(dpr,0,0,dpr,0,0);
}
resizeCanvas();

function syncCamUI(){
  $('camToggle').textContent = isFrontCamera ? '📷 Arka' : '📷 Ön';
  $('camMode').textContent = isFrontCamera ? '🔵 ÖN' : '🟠 ARKA';
  $('connText').textContent = isFrontCamera ? 'Ön' : 'Arka';
  $('connDot').classList.add('active');
  settings.backcam = !isFrontCamera; applySettings();
}

async function setupCamera(front = true){
  if(!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia){
    showNotif('❌ Kamera için HTTPS (güvenli bağlantı) gerekli!', 4000); return;
  }
  if(currentStream){ currentStream.getTracks().forEach(t => t.stop()); currentStream = null; }
  video.srcObject = null;
  try{
    const s = await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:front?'user':'environment'}, width:{ideal:640}, height:{ideal:480}}, audio:false});
    currentStream = s; video.srcObject = s;
    await video.play();
    const fm = s.getVideoTracks()[0].getSettings().facingMode;
    isFrontCamera = fm ? fm === 'user' : front;
    mirrored = isFrontCamera;                       // ön kamera ayna, arka kamera düz
    video.classList.toggle('mirror', mirrored);
    syncCamUI();
    showNotif(isFrontCamera ? '🔵 Ön kamera' : '🟠 Arka kamera');
  }catch(err){
    console.error(err);
    showNotif('❌ Kamera erişimi reddedildi / bulunamadı!', 3500);
  }
}

// Hands'i bir kere kur; kare gönderme tek bir rAF döngüsünde (Camera util kullanılmıyor)
let hands = null, handsReady = false, sending = false, lastVT = -1;
async function initHands(){
  if(handsReady) return;
  hands = new Hands({locateFile:f => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${f}`});
  hands.setOptions({maxNumHands:2, modelComplexity:0, minDetectionConfidence:.6, minTrackingConfidence:.5});
  hands.onResults(onResults);
  await hands.initialize();
  handsReady = true;
}
function pump(){
  requestAnimationFrame(pump);
  if(!handsReady || sending || !settings.handtrack || video.readyState < 2 || video.paused) return;
  if(video.currentTime === lastVT) return;
  lastVT = video.currentTime; sending = true;
  hands.send({image:video}).catch(() => {}).finally(() => { sending = false; });
}
requestAnimationFrame(pump);

// Video "cover" kırpmasını + aynalamayı hesaba katan koordinat çevirici
function makeMapper(){
  const vw = video.videoWidth || 640, vh = video.videoHeight || 480, W = innerWidth, H = innerHeight;
  const s = Math.max(W/vw, H/vh), dw = vw*s, dh = vh*s, ox = (W-dw)/2, oy = (H-dh)/2, m = mirrored;
  return (nx, ny) => { let x = ox + nx*dw; const y = oy + ny*dh; if(m) x = W - x; return {x, y}; };
}
function toWorld(sx, sy){
  const v = viewHalf();
  return {x:(sx/innerWidth*2-1)*v.w, y:-(sy/innerHeight*2-1)*v.h};
}

/* =====================================================================
   8) JEST MOTORU — dönmeye/duruşa bağımsız, el boyuna göre ölçekli
   ===================================================================== */
const d2 = (a, b) => Math.hypot(a.x-b.x, a.y-b.y);
const FINGERS = [[8,6],[12,10],[16,14],[20,18]]; // [uç, PIP]  işaret, orta, yüzük, serçe

// Parmak oranı = (bilek→uç) / (bilek→PIP).  >1.12 açık, <1.0 kıvrık.
// Y eksenine bakmadığı için el ters/yan/eğik olsa bile çalışır.
function analyze(l){
  const palm = d2(l[0], l[9]) || 1e-6;
  const r = FINGERS.map(([t,p]) => d2(l[0], l[t]) / (d2(l[0], l[p]) || 1e-6));
  const ext = r.map(x => x > 1.12), cur = r.map(x => x < 1.0);
  const extN = ext.filter(Boolean).length, curN = cur.filter(Boolean).length;
  const pinch = d2(l[4], l[8]) / palm;            // başparmak–işaret mesafesi / avuç boyu
  let label = 'none';
  if(extN === 0 && curN >= 3) label = 'fist';
  else if(pinch < .38 && ext[1] && ext[2] && !cur[3]) label = 'ok';
  else if(ext[0] && !ext[1] && !ext[2] && !ext[3] && pinch > .5) label = 'point';
  else if(ext[0] && ext[1] && !ext[2] && !ext[3] && pinch > .5) label = 'peace';          // ✌️ iki parmak
  else if(ext[0] && ext[1] && ext[2] && !ext[3] && pinch > .5) label = 'three';          // 🤟 üç parmak (işaret+orta+yüzük)
  else if(extN >= 4 || (extN >= 3 && ext[0] && ext[1])) label = 'open';
  return {label, pinch, r};
}

// Titremeyi önleyen oylama: son 5 karede en az 3 kez görülen jest "kararlı" sayılır
class Vote{
  constructor(n = 5, need = 3){ this.n = n; this.need = need; this.h = []; this.cur = 'none'; }
  push(l){
    this.h.push(l); if(this.h.length > this.n) this.h.shift();
    const c = {}; this.h.forEach(x => c[x] = (c[x]||0) + 1);
    let best = this.cur, bc = 0;
    for(const k in c) if(c[k] >= this.need && c[k] > bc){ best = k; bc = c[k]; }
    this.cur = best; return best;
  }
  reset(){ this.h = []; this.cur = 'none'; }
}
const votes = [new Vote(), new Vote()];
const EMO = {fist:'✊', ok:'👌', point:'☝️', peace:'✌️', three:'🤟', open:'🖐️', none:'✋'};
const CONN = [[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],[13,17],[17,18],[18,19],[19,20],[0,17]];
const HCOL = ['rgba(140,80,255,.9)', 'rgba(0,212,255,.9)'];

function drawHand(pts, color, h){
  ctx.save(); ctx.lineCap = 'round';
  ctx.shadowColor = color; ctx.shadowBlur = 12; ctx.strokeStyle = color; ctx.lineWidth = 3;
  CONN.forEach(([a,b]) => { ctx.beginPath(); ctx.moveTo(pts[a].x,pts[a].y); ctx.lineTo(pts[b].x,pts[b].y); ctx.stroke(); });
  ctx.shadowBlur = 0;
  pts.forEach((p,i) => { const tip = i > 0 && i%4 === 0; ctx.fillStyle = tip ? '#fff' : 'rgba(200,130,255,.8)'; ctx.beginPath(); ctx.arc(p.x,p.y,tip?5:3,0,Math.PI*2); ctx.fill(); });
  const c = pts[9];
  ctx.font = '26px sans-serif'; ctx.textAlign = 'center'; ctx.fillText(EMO[h.label] || '', c.x, c.y - 56);
  if(h.okP > 0){ ctx.strokeStyle = '#00ff88'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(c.x, c.y, 36, -Math.PI/2, -Math.PI/2 + Math.PI*2*h.okP); ctx.stroke(); }
  ctx.restore();
}

/* ---- imleç + bekleyerek seçme ---- */
const INTERACTIVE = '.app-item,.ms-tab,.ms-close,.toggle,#controls .btn,#startBtn,#pcStop';
const GRACE = 250;
let cx = -200, cy = -200, cursorInit = false;
const dwell = {el:null, start:0, fired:false, firedAt:0, seen:0};

const hitTest = (x, y) => { const el = document.elementFromPoint(x, y); return el ? el.closest(INTERACTIVE) : null; };
const dwellMs = el => el.matches('.calc-btn,.mc-btn,.ms-tab,.notes-tag,.chip,.blink,.toggle') ? 650 : 1000;

function resetDwell(){ dwell.el = null; dwell.fired = false; dwellRing.style.display = 'none'; fingerCursor.classList.remove('hovering','dwell'); }

function updateCursor(sx, sy, active, now){
  if(!active){
    fingerCursor.classList.remove('visible'); dwellRing.style.display = 'none'; cursorInit = false;
    if(dwell.el && now - dwell.seen > GRACE) resetDwell();
    return;
  }
  if(!cursorInit){ cx = sx; cy = sy; cursorInit = true; }
  const d = Math.hypot(sx-cx, sy-cy), a = Math.min(.6, .1 + d*.01);   // yavaşken titremeyi süz, hızlıyken yetiş
  cx += (sx-cx)*a; cy += (sy-cy)*a;
  fingerCursor.style.left = cx + 'px'; fingerCursor.style.top = cy + 'px';
  fingerCursor.classList.add('visible');

  let t = hitTest(cx, cy);
  if(!t && dwell.el && dwell.el.isConnected){              // hedefin hemen dışına kayma toleransı
    const r = dwell.el.getBoundingClientRect(), M = 28;
    if(cx > r.left-M && cx < r.right+M && cy > r.top-M && cy < r.bottom+M) t = dwell.el;
  }
  if(!t){
    fingerCursor.classList.remove('hovering','dwell'); dwellRing.style.display = 'none';
    if(dwell.el && now - dwell.seen > GRACE) resetDwell();
    return;
  }
  dwell.seen = now; fingerCursor.classList.add('hovering');
  if(t !== dwell.el){ dwell.el = t; dwell.start = now; dwell.fired = false; }
  if(dwell.fired){
    dwellRing.style.display = 'none';
    if(t.matches('.calc-btn') && now - dwell.firedAt > 1500){ dwell.start = now; dwell.fired = false; }  // hesap makinesinde tekrar basış
    return;
  }
  const pct = Math.min((now - dwell.start)/dwellMs(t), 1), sz = 20 + pct*32;
  dwellRing.style.cssText = `display:block;left:${cx}px;top:${cy}px;width:${sz}px;height:${sz}px;opacity:${.2+pct*.8}`;
  fingerCursor.classList.toggle('dwell', pct > .05);
  if(pct >= 1){
    dwell.fired = true; dwell.firedAt = now; dwellRing.style.display = 'none';
    t.classList.add('selected'); setTimeout(() => t.classList.remove('selected'), 400);
    vibrate(15); t.click();
  }
}

/* ---- menü jesti (OK) ---- */
function openScreen(){ screenOpen = true; $('mainScreen').classList.add('active'); $('gestureHint').classList.add('visible'); syncLayers(); }
function closeScreen(){ screenOpen = false; $('mainScreen').classList.remove('active'); $('gestureHint').classList.remove('visible'); syncLayers(); }
$('closeScreen').addEventListener('click', closeScreen);
function toggleMenu(){
  vibrate(25);
  if(screenOpen) closeScreen(); else openScreen();
}

const OK_HOLD = 450;
let okStart = 0, okLatched = false, okCool = 0, lastFist = 0, grabbing = false;

function handleMenuGesture(H, now){
  if(H.some(h => h.raw.label === 'fist' || h.label === 'fist')) lastFist = now;
  // hem kararlı hem de anlık kare "OK" olmalı; son 600 ms içinde yumruk görüldüyse sayılmaz
  const okHand = H.find(h => h.label === 'ok' && h.raw.label === 'ok');
  if(okHand && now - lastFist > 600 && !grabbing){
    if(!okStart) okStart = now;
    const p = Math.min((now - okStart)/OK_HOLD, 1);
    okHand.okP = p;
    if(p >= 1 && !okLatched && now > okCool){ okLatched = true; okCool = now + 900; okHand.okP = 0; toggleMenu(); }
  } else {
    okStart = 0;
    if(!okHand) okLatched = false;   // OK bırakılmadan tekrar tetiklenmez
  }
}

/* ---- 3D etkileşimi ---- */
let rotPrev = null, scaleBase = null;
function releaseGrab(){ if(obj) obj.grab = false; grabbing = false; rotPrev = null; scaleBase = null; }

function handle3D(H, now){
  if(!obj || screenOpen || panelOpen){ releaseGrab(); return; }
  const fists = H.filter(h => h.label === 'fist'), opens = H.filter(h => h.label === 'open' || h.label === 'three');
  if(fists.length){
    const v = viewHalf(), w = toWorld(fists[0].palm.x, fists[0].palm.y);
    obj.grab = true; grabbing = true; scaleBase = null;
    obj.t.x = clamp(w.x, -v.w*.85, v.w*.85); obj.t.y = clamp(w.y, -v.h*.85, v.h*.85);
    if(opens.length){                                     // yumruk + açık el → döndür
      const o = opens[0].palm;
      if(rotPrev){
        const dx = (o.x - rotPrev.x)/innerWidth, dy = (o.y - rotPrev.y)/innerHeight;
        obj.holder.rotation.y += dx*7; obj.holder.rotation.x += dy*7;
        obj.rv.y = obj.rv.y*.6 + dx*7/2.4*.4; obj.rv.x = obj.rv.x*.6 + dy*7/2.4*.4;
        obj.rotUntil = now + 150;
      }
      rotPrev = {x:o.x, y:o.y};
    } else rotPrev = null;
  } else {
    obj.grab = false; grabbing = false; rotPrev = null;
    if(opens.length >= 2){                                // iki açık el → ölçekle
      const d = d2(opens[0].palm, opens[1].palm);
      if(!scaleBase) scaleBase = {d, us:obj.userScale};
      obj.userScale = clamp(scaleBase.us * d/scaleBase.d, .4, 2.4);
      obj.t.s = obj.home.s * obj.userScale;
    } else scaleBase = null;
  }
}

/* ---- sonuçlar ---- */
function noHands(now){
  ctx.clearRect(0,0,innerWidth,innerHeight);
  $('handText').textContent = settings.handtrack ? 'El Bekleniyor' : 'El Takibi Kapalı';
  $('handDot').classList.remove('active');
  votes.forEach(v => v.reset());
  releaseGrab(); okStart = 0; okLatched = false;
  PC.still = 0; PC.sx = -1; PC.scrollRef = null; $('pcPoint').style.display = 'none';
  updateCursor(0, 0, false, now);
}

function onResults(res){
  const now = performance.now();
  const L = res.multiHandLandmarks || [];
  if(!settings.handtrack || !L.length){ noHands(now); return; }
  ctx.clearRect(0,0,innerWidth,innerHeight);
  const map = makeMapper();
  const H = L.slice(0,2).map((lm, i) => {
    const raw = analyze(lm), label = votes[i].push(raw.label);
    return {lm, raw, label, okP:0, palm:map(lm[9].x, lm[9].y), tip:map(lm[8].x, lm[8].y), pts:lm.map(p => map(p.x, p.y))};
  });
  for(let i = H.length; i < 2; i++) votes[i].reset();

  $('handDot').classList.add('active');
  $('handText').textContent = H.map(h => EMO[h.label]).join(' ');

  handleMenuGesture(H, now);
  const pointer = H.find(h => h.label === 'point');
  const pcAktif = PC.on && !screenOpen;                  // PC modunda parmak bilgisayarın imlecidir, ekrandaki karelere basmaz
  updateCursor(pointer ? pointer.tip.x : 0, pointer ? pointer.tip.y : 0, !!pointer && !pcAktif, now);
  if(pcAktif) handlePC(H, now); else handle3D(H, now);

  H.forEach((h, i) => drawHand(h.pts, HCOL[i], h));
}

$('camToggle').addEventListener('click', () => setupCamera(!isFrontCamera));
$('filesBtn').addEventListener('click', toggleMenu);
$('modelBtn').addEventListener('click', nextModel);
document.addEventListener('keydown', e => { if(e.key === 'Escape'){ if(screenOpen) closeScreen(); else if(PC.on) setPc(false); } });

applySettings();
jpoll();
favYukle();

$('startBtn').addEventListener('click', async () => {
  const s = $('startScreen');
  s.style.transition = 'opacity .4s'; s.style.opacity = '0';
  setTimeout(() => s.style.display = 'none', 400);
  spawn(0);
  await setupCamera(true);
  showNotif('⏳ El takibi yükleniyor...', 6000);
  try{ await initHands(); showNotif('🖐️ Elinizi kameraya gösterin! (👌 = menü)', 3500); }
  catch(e){ console.error(e); showNotif('❌ El takibi yüklenemedi (internet?)', 4000); }
});

addEventListener('resize', () => {
  camera3d.aspect = innerWidth/innerHeight; camera3d.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  resizeCanvas(); relayout();
});

</script>
</body>
</html>
'''


# ---------- sunucu tarafı ----------
_holo = {"istek": 0.0}

# Telefondaki ana sayfa açıksa HOLO'ya geçer (kamera için sayfadaki ▶ BAŞLAT'a bir kez dokunmak gerekir: tarayıcılar kamerayı jestsiz açtırmaz).
_HOLO_YONLENDIR = r"""<style>#holoBtn{background:rgba(0,40,90,.85);color:#7fe0ff;border:1px solid rgba(0,200,255,.5);border-radius:999px;padding:3px 10px;font-size:12px;text-decoration:none;font-family:sans-serif;white-space:nowrap}
#holoBtn.fx{position:fixed;right:10px;top:max(52px,calc(env(safe-area-inset-top) + 46px));z-index:60}
.hdr-sag{display:flex;align-items:center;gap:8px}</style>
<a id="holoBtn" class="fx" href="/holo">✋ HOLO</a>
<script>(function(){try{var h=document.querySelector('header'),st=document.getElementById('st'),a=document.getElementById('holoBtn');
if(h&&st&&a){var w=document.createElement('span');w.className='hdr-sag';h.insertBefore(w,st);w.appendChild(a);w.appendChild(st);a.className=''}}catch(e){}})();</script>
<script>(function(){var k='';try{k=localStorage.getItem('jk')||''}catch(e){}
function t(){if(!k){try{k=localStorage.getItem('jk')||''}catch(e){}return setTimeout(t,4000)}
fetch('/api/status',{headers:{'X-Key':k}}).then(function(r){return r.ok?r.json():null}).then(function(d){if(d&&d.holo){location.href='/holo'}}).catch(function(){}).then(function(){setTimeout(t,3000)})}t()})();</script>"""
for _n in ("MOBIL_HTML", "PHONE_HTML"):
    if _n in globals() and "holoBtn" not in globals()[_n]:
        globals()[_n] = globals()[_n].replace("</body>", _HOLO_YONLENDIR + "</body>", 1)


def holo_durum():
    """Telefon sayfası 'HOLO'ya geç' bayrağı: istek 90 sn geçerli, /holo açılınca tüketilir."""
    return bool(_holo["istek"] and time.time() - _holo["istek"] < 90)


def holo_sayfa_gonder(h):
    _holo["istek"] = 0.0
    return h._send(200, HOLO_HTML, "text/html; charset=utf-8")


def mobil_holo_dispatch(q, tq, ef):
    m = re.match(r"^(?:mobil\s+(?:hareket|holo)|holo|hareket\s+modu|jestle\s+kontrol|iron\s*man\s+modu)\s*(ac|kapat|durum|adres)?\s*$", tq)
    if not m:
        return None
    k = m.group(1) or "ac"
    if k == "kapat":
        _holo["istek"] = 0.0
        return f"Hareket modu isteği iptal edildi, {ef}. Telefonda HOLO sayfasını kapatmanız yeterli (kamera da kapanır)."
    if k == "durum":
        kal = mb_kontrol_kalan() if "mb_kontrol_kalan" in globals() else 0
        return (f"Hareket modu, {ef}: telefonda '✋ HOLO' düğmesi ya da {phone_url().split('#')[0]}holo adresi. "
                f"PC fare modu: {'AÇIK ' + str(kal // 60) + ' dk' if kal else 'kapalı (bilgisayarda: mobil kontrol aç)'}.")
    ok = "phone_start" in globals()
    if ok:
        try:
            if not _phone["httpd"]:
                ok, _ = phone_start()
        except Exception:
            ok = False
    if not ok:
        return f"Telefon köprüsü başlatılamadı, {ef}. Önce 'telefon' ya da 'mobil jarvis' deyin."
    _holo["istek"] = time.time()
    adres = phone_url().split("#")[0] + "holo"
    return (f"Hareket modu hazır, {ef}. Telefonda Jarvis sayfası açıksa kendiliğinden HOLO ekranına geçer; değilse '✋ HOLO' düğmesine ya da {adres} adresine gidin. "
            f"Kameranın çalışması için HTTPS gerekir (Tailscale: 'mobil https'); sayfada ▶ BAŞLAT'a dokunun. "
            f"Jestler: 👌 OK = menü, ☝️ parmak = seç. Bilgisayarın imlecini de elinle oynatmak için ayrıca: mobil kontrol aç")
