# ------------------------------------------------------------------
# MOBİL JARVİS — yeni telefon sayfası (160_telefon_koprusu.py bunu sunar; yoksa eski sade sayfa kullanılır)
# Sekmeler: Sohbet · PC · Unity · Hata · Hatırlatıcı · ESP32 · Paylaş · Ayar
# Güvenlik: sayfadaki tüm dış metinler textContent ile yazılır (HTML olarak yorumlanmaz); riskli işlemlerde onay sorulur.
# ------------------------------------------------------------------
MOBIL_HTML = r'''<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#050b14"><link rel="manifest" href="/manifest.json"><link rel="icon" href="/icon.svg">
<title>J.A.R.V.I.S</title>
<style>
:root{--bg:#050b14;--pn:#0b1626;--pn2:#0f2036;--ln:#16324d;--ac:#00d4ff;--tx:#d7ecf7;--dm:#6f8da3;--bad:#ff4d5e;--wn:#ffc247;--ok:#3ddc97;--pu:#a78bfa}
*{box-sizing:border-box}html,body{height:100%;margin:0}
body{background:var(--bg);color:var(--tx);font:16px/1.45 system-ui,Segoe UI,Roboto,sans-serif;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 0 0}
header{display:flex;align-items:center;justify-content:space-between;padding:10px 16px;border-bottom:1px solid var(--ln);background:linear-gradient(180deg,#071426,var(--bg))}
.logo{font-weight:700;letter-spacing:.25em;color:var(--ac)}
#st{font-size:12px;padding:3px 10px;border:1px solid var(--ln);border-radius:99px;color:var(--dm)}
#st.on{color:var(--ok);border-color:var(--ok)}#st.off{color:var(--bad);border-color:var(--bad)}
#body{flex:1;min-height:0;display:flex;flex-direction:column;position:relative}
.tab{display:none;flex:1;min-height:0;flex-direction:column}.tab.on{display:flex}
.scroll{flex:1;overflow-y:auto;padding:12px 16px;display:flex;flex-direction:column;gap:12px}
nav{display:flex;border-top:1px solid var(--ln);background:#071120;padding-bottom:env(safe-area-inset-bottom);overflow-x:auto;scrollbar-width:none}
nav button{flex:1 0 46px;background:none;border:0;color:var(--dm);padding:7px 0 6px;font-size:10px;display:flex;flex-direction:column;align-items:center;gap:1px;position:relative}
nav button b{font-size:19px;font-weight:400}nav button.on{color:var(--ac)}nav button.on::before{content:"";position:absolute;top:0;left:20%;right:20%;height:2px;background:var(--ac);border-radius:2px}
nav button i{position:absolute;top:3px;right:22%;width:8px;height:8px;border-radius:50%;background:var(--bad);display:none}
.card{background:var(--pn);border:1px solid var(--ln);border-radius:14px;padding:12px}
.card h3{margin:0 0 8px;font-size:13px;letter-spacing:.08em;color:var(--dm);text-transform:uppercase;font-weight:600}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.chip{font-size:12px;padding:2px 9px;border:1px solid var(--ln);border-radius:99px;color:var(--dm)}
.chip.ok{color:var(--ok);border-color:var(--ok)}.chip.bad{color:var(--bad);border-color:var(--bad)}.chip.wn{color:var(--wn);border-color:var(--wn)}.chip.ac{color:var(--ac);border-color:var(--ac)}
button.b{background:var(--pn2);color:var(--ac);border:1px solid var(--ln);border-radius:10px;padding:9px 14px;font-size:14px}
button.b.y{background:var(--ok);color:#031018;border:0;font-weight:700}button.b.n{color:var(--bad)}button.b.p{background:var(--ac);color:#031018;border:0;font-weight:700}
button.b:disabled{opacity:.45}
input[type=text],textarea,select{width:100%;background:var(--bg);color:var(--tx);border:1px solid var(--ln);border-radius:10px;padding:10px;font:inherit;font-size:15px}
textarea{min-height:70px;resize:vertical}
input:focus,textarea:focus{outline:1px solid var(--ac)}
small,.dm{color:var(--dm)}.sm{font-size:13px}
pre{margin:6px 0 0;white-space:pre-wrap;word-break:break-word;font:12px/1.4 ui-monospace,Consolas,monospace;background:#030912;border:1px solid var(--ln);border-radius:10px;padding:8px;max-height:260px;overflow:auto}
pre .a{color:var(--ok)}pre .d{color:var(--bad)}
img.shot{width:100%;border-radius:10px;border:1px solid var(--ln);display:none;background:#000}
.li{display:flex;justify-content:space-between;gap:8px;align-items:center;padding:8px 0;border-top:1px solid var(--ln)}.li:first-child{border-top:0}
.li>div:first-child{min-width:0;word-break:break-word}
.li.sel{background:#0a2236;margin:0 -8px;padding:8px}
/* sohbet */
#stats{display:flex;gap:14px;padding:7px 16px;font-size:12px;color:var(--dm);border-bottom:1px solid var(--ln);flex-wrap:wrap}#stats b{color:var(--tx);font-weight:600}
#tasks{display:none;flex-direction:column;gap:6px;padding:6px 16px;border-bottom:1px solid var(--ln);max-height:34vh;overflow-y:auto}
.t{border:1px solid var(--ln);background:var(--pn);border-radius:12px;padding:8px 12px;font-size:14px}.t small.s{color:var(--dm)}.t.onay{border-color:var(--wn)}.t.bitti small.s{color:var(--ok)}.t.hata small.s{color:var(--bad)}
.t .r{display:flex;gap:8px;margin-top:6px}.t button{background:var(--bg);color:var(--ac);border:1px solid var(--ln);border-radius:10px;padding:6px 12px;font-size:13px}.t button.y{background:var(--ok);color:#031018;border:0;font-weight:700}.t button.n{color:var(--bad)}
#chips{display:flex;gap:8px;padding:10px 16px;overflow-x:auto;scrollbar-width:none}#chips button{flex:none;background:var(--pn);color:var(--ac);border:1px solid var(--ln);border-radius:99px;padding:8px 14px;font-size:14px}
#log{flex:1;overflow-y:auto;padding:8px 16px;display:flex;flex-direction:column;gap:8px}
.m{max-width:90%;padding:9px 13px;border-radius:14px;white-space:pre-wrap;word-break:break-word;border:1px solid var(--ln);background:var(--pn)}
.m.me{align-self:flex-end;background:#0a3a52;border-color:#0d5b7d}.m.jv.warn{border-color:var(--wn);color:var(--wn)}.m.jv.bad{border-color:var(--bad);color:var(--bad);background:#2a0d12}
.m.pano{border-color:var(--pu)}.m .cp{display:block;margin-top:6px}
form#f{display:flex;gap:8px;padding:10px 16px;border-top:1px solid var(--ln)}
#ti{flex:1;min-width:0}
form#f button{background:var(--ac);color:#031018;border:0;border-radius:12px;padding:0 16px;font-size:18px;font-weight:700}
#vb,#mb{background:var(--pn)!important;color:var(--dm)!important;border:1px solid var(--ln)!important}#vb.on,#mb.on{color:var(--ok)!important;border-color:var(--ok)!important}
/* pc */
#pc-wrap{position:relative;display:block}#pc-wrap img.pcimg{margin:0}
.dk{position:fixed;width:28px;height:28px;margin:-14px 0 0 -14px;border:3px solid #00d4ff;border-radius:50%;pointer-events:none;z-index:9;animation:dk .7s ease-out forwards}
@keyframes dk{from{opacity:1;transform:scale(.5)}to{opacity:0;transform:scale(1.8)}}
#pc-mark{position:absolute;width:34px;height:34px;margin:-17px 0 0 -17px;border:3px solid #ff3b5c;border-radius:50%;pointer-events:none;display:none;box-shadow:0 0 0 3px #ff3b5c55}
.seg{display:flex;gap:6px;flex-wrap:wrap}.seg .b.on{background:var(--ac);color:#001018;border-color:var(--ac)}
.keys{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}.keys .b{padding:10px 4px;font-size:13px;text-align:center}
img.pcimg{width:100%;border-radius:10px;border:1px solid var(--ln);background:#000;display:none;touch-action:pan-y}
#pc-zoom{position:fixed;inset:0;background:#000;z-index:7;display:none;overflow:auto;-webkit-overflow-scrolling:touch}#pc-zoom img{display:block;width:240%;max-width:none}#pc-zoom button{position:fixed;top:calc(10px + env(safe-area-inset-top));right:12px;z-index:8;background:#000a;color:#fff;border:1px solid #fff6;border-radius:99px;padding:8px 14px}
.pad{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.pad .b{padding:12px 6px;text-align:center}
.bar{height:6px;border-radius:4px;background:var(--bg);border:1px solid var(--ln);overflow:hidden}.bar>i{display:block;height:100%;background:var(--ac)}
.crumb{font-size:13px;color:var(--dm);word-break:break-all}
#gate{position:fixed;inset:0;background:var(--bg);display:none;flex-direction:column;gap:12px;align-items:center;justify-content:center;padding:24px;text-align:center;z-index:9}
#gate input{max-width:360px}#gate button{background:var(--ac);color:#031018;border:0;border-radius:12px;padding:12px 24px;font-weight:700}
#toast{position:fixed;left:12px;right:12px;bottom:76px;background:#0d2a40;border:1px solid var(--ac);border-radius:12px;padding:10px 14px;font-size:14px;display:none;z-index:8}#toast.bad{border-color:var(--bad);background:#2a0d12}
</style></head><body>
<header><div class="logo">J.A.R.V.I.S</div><div id="st">bağlanıyor…</div></header>
<div id="body">
<!-- SOHBET -->
<section class="tab on" id="t-sohbet">
  <div id="stats"></div><div id="tasks"></div><div id="chips"></div><main id="log"></main>
  <form id="f"><button type="button" id="vb" title="Sesli yanıt">🔈</button><button type="button" id="mb" title="Konuş">🎤</button><input type="text" id="ti" placeholder="Komut yaz ya da 🎤'a bas" autocomplete="off" enterkeyhint="send"><button>➤</button></form>
</section>
<!-- PC -->
<section class="tab" id="t-pc"><div class="scroll">
  <div class="card"><h3>PC ekranı</h3><div class="row" id="pc-chips"></div><div class="sm dm" id="pc-win" style="margin-top:6px;word-break:break-word"></div>
    <div id="pc-kapali" class="sm" style="display:none;margin-top:8px;color:var(--wn)"></div>
    <div id="pc-wrap" style="margin-top:8px"><img class="pcimg" id="pc-img" alt="PC ekranı"><div id="pc-mark"></div></div><div class="sm dm" id="pc-sure"></div>
    <div class="row" style="margin-top:8px"><button class="b p" id="pc-canli">▶ Canlı izle</button><button class="b" id="pc-tek">↻ Tek kare</button><button class="b" id="pc-buyut">🔍 Büyüt</button><button class="b" id="pc-kaydet">💾 Telefona kaydet</button></div>
    <div class="row" style="margin-top:8px"><select id="pc-kal" style="flex:1"><option value="480">Düşük (az veri)</option><option value="720" selected>Orta</option><option value="1200">Yüksek</option></select><label class="sm"><input type="checkbox" id="pc-tum"> Tüm ekranlar</label></div>
    <div class="row" style="margin-top:8px"><button class="b" data-cmd="ekranıma bak">👁 Jarvis ekrana baksın</button><button class="b" id="pc-ekr-kaydet">📸 PC'ye kaydet</button></div>
    <div class="sm dm" style="margin-top:6px" id="pc-not">Yalnızca izleme: ekrana dokunup tıklayamazsın. Telefon bakınca PC'de bildirim düşer.</div></div>
  <div class="card" id="pc-kon"><h3>Fare ve klavye</h3><div class="row" id="pc-kon-chips"></div>
    <div id="pc-kon-kapali" class="sm" style="display:none;margin-top:6px;color:var(--wn)"></div>
    <div id="pc-kon-ic">
    <div class="sm dm" style="margin-top:6px">Mod seç, sonra yukarıdaki ekrana dokun (uzun bas = sağ tık). "Büyüt" ile daha hassas kullanılır.</div>
    <div class="seg" id="pc-mod" style="margin-top:8px"><button class="b on" data-mod="tikla">👆 Tıkla</button><button class="b" data-mod="cift">✌ Çift</button><button class="b" data-mod="sag">☰ Sağ</button><button class="b" data-mod="surukle">✋ Sürükle</button><button class="b" data-mod="kaydir">↕ Kaydır</button><button class="b" data-mod="hareket">➤ İmleç</button></div>
    <div class="row" style="margin-top:10px"><input type="text" id="pc-gem" placeholder="Şuraya tıkla: örn. adres çubuğu, mavi Giriş düğmesi" style="flex:1"><button class="b p" id="pc-gem-b">🔎 Bul</button></div>
    <div class="row"><label class="sm"><input type="checkbox" id="pc-gem-h"> Bulunca hemen tıkla (riskli ise yine sorar)</label></div>
    <div id="pc-gem-s" class="sm" style="display:none;margin-top:6px"></div>
    <div class="row" id="pc-gem-r" style="display:none;margin-top:6px"><button class="b p" id="pc-gem-t">✔ Tıkla</button><button class="b n" id="pc-gem-i">✖ İptal</button></div>
    <div class="row" style="margin-top:10px"><input type="text" id="pc-yaz" placeholder="PC'ye yazılacak metin" style="flex:1"><button class="b" id="pc-yaz-b">Yaz</button></div>
    <div class="row"><label class="sm"><input type="checkbox" id="pc-yaz-e"> sonra Enter</label></div>
    <div class="keys" style="margin-top:8px">
      <button class="b" data-tus="esc">Esc</button><button class="b" data-tus="tab">Tab</button><button class="b" data-tus="enter">↵ Enter</button><button class="b" data-tus="backspace">⌫</button>
      <button class="b" data-tus="left">←</button><button class="b" data-tus="up">↑</button><button class="b" data-tus="down">↓</button><button class="b" data-tus="right">→</button>
      <button class="b" data-tus="ctrl+c">Kopyala</button><button class="b" data-tus="ctrl+v">Yapıştır</button><button class="b" data-tus="ctrl+a">Tümü</button><button class="b" data-tus="ctrl+z">Geri al</button>
      <button class="b" data-tus="alt+tab">Alt+Tab</button><button class="b" data-tus="win+d">Masaüstü</button><button class="b" data-tus="win">⊞ Başlat</button><button class="b" data-tus="f5">F5</button>
      <button class="b" data-tus="pageup">PgUp</button><button class="b" data-tus="pagedown">PgDn</button><button class="b" data-tus="ctrl+s">Kaydet</button><button class="b" data-tus="ctrl+w">Sekme ✕</button></div>
    <div class="row" style="margin-top:10px"><button class="b n" id="pc-kon-dur">⏹ Kontrolü bitir</button></div>
    <div class="sm dm" style="margin-top:6px">Alt+F4, Win+R, Ctrl+Alt+Del, Görev Yöneticisi gibi tehlikeli tuşlar yalnızca PC'den. Fare köşeye götürülürse kontrol anında kesilir. Kilit ekranı / UAC uzaktan kullanılamaz.</div></div></div>
  <div class="card"><h3>PC kamerası</h3><div id="pc-kam-kapali" class="sm" style="display:none;color:var(--wn)"></div><img class="pcimg" id="pc-kam" alt="PC kamerası"><div class="row" style="margin-top:8px"><button class="b" id="pc-kam-b">📷 Anlık görüntü al</button></div></div>
  <div class="card"><h3>Kumanda</h3>
    <div class="pad"><button class="b" data-pc="onceki">⏮</button><button class="b" data-pc="oynat">⏯</button><button class="b" data-pc="sonraki">⏭</button>
      <button class="b" data-pc="ses_azalt">🔉 −</button><button class="b" data-pc="sessiz">🔇</button><button class="b" data-pc="ses_art">🔊 +</button>
      <button class="b" data-pc="masaustu">🖥 Masaüstü</button><button class="b n" data-pc="kilitle" data-onay="Bilgisayar kilitlensin mi?">🔒 Kilitle</button><button class="b n" data-pc="ekran_kapat" data-onay="PC monitörü kapatılsın mı? (Fareyi oynatınca açılır)">🌙 Monitör</button></div>
    <div class="row" style="margin-top:10px"><input type="text" id="pc-app" placeholder="Uygulama adı (örn. spotify, hesap makinesi)" style="flex:1"><button class="b" id="pc-app-b">Aç</button></div>
    <div class="row" style="margin-top:10px"><button class="b n" id="pc-uyku">💤 Uyku modu</button></div>
    <div class="sm dm" style="margin-top:6px">Kapatma/yeniden başlatma bilerek yok.</div></div>
  <div class="card"><h3>Sistem</h3><div class="row" id="pc-sys"></div><svg id="pc-spark" viewBox="0 0 200 40" preserveAspectRatio="none" style="width:100%;height:44px;margin-top:8px;background:var(--bg);border:1px solid var(--ln);border-radius:8px"></svg><div class="sm dm">CPU geçmişi</div><div id="pc-bars" style="margin-top:8px"></div><div class="sm" id="pc-isl" style="margin-top:8px"></div></div>
  <div class="card"><h3>PC dosyaları</h3><div id="pc-d-kapali" class="sm" style="display:none;color:var(--wn)"></div><div class="row" id="pc-d-kok"></div><div class="crumb" id="pc-d-yol" style="margin-top:8px"></div><div id="pc-d-list" style="margin-top:4px"></div>
    <div class="sm dm">Salt okunur. Yalnızca Masaüstü, İndirilenler, Belgeler, Resimler, Videolar, Müzik. Anahtar/şifre benzeri dosyalar verilmez, her indirme PC'de bildirilir (en çok 25 MB).</div></div>
</div><div id="pc-zoom"><button id="pc-zoom-x">✕ Kapat</button><img alt="PC ekranı büyük"></div></section>
<!-- UNITY -->
<section class="tab" id="t-unity"><div class="scroll">
  <div class="card"><h3>Unity odası</h3><div class="row" id="u-chips"></div><div class="sm dm" id="u-gorev" style="margin-top:8px"></div></div>
  <div class="card"><h3>Sahne</h3><img class="shot" id="u-img" alt="Unity ekran görüntüsü"><div class="sm dm" id="u-noimg">Henüz ekran görüntüsü yok.</div>
    <div class="row" style="margin-top:8px"><button class="b" id="u-ref">↻ Yenile</button></div></div>
  <div class="card"><h3>Ne yapalım?</h3><textarea id="u-txt" placeholder="Örn: sisli bir vadi, ortada eski bir kule…  (büyük iş için 'Plan' düğmesi)"></textarea>
    <div class="row" style="margin-top:8px"><button class="b p" id="u-go">Gönder</button><button class="b" id="u-plan">🗺 Plan</button><button class="b" id="u-imp">🔍 İyileştir</button><button class="b" id="u-scr">📜 Script</button><button class="b n" id="u-stop">■ Dur</button></div></div>
  <div class="card" id="u-sc" style="display:none"><h3>Hazır script</h3><div id="u-sc-ad" style="font-weight:600"></div><div class="sm dm" id="u-sc-ac"></div><div class="sm" id="u-sc-so" style="color:var(--wn)"></div>
    <details style="margin-top:6px"><summary class="sm dm">Kodu göster</summary><pre id="u-sc-kod"></pre></details>
    <div class="row" style="margin-top:8px"><button class="b y" id="u-sc-ok">✔ Projeye ekle</button></div><div class="sm dm" id="u-sc-kur" style="margin-top:6px"></div></div>
  <div class="card"><h3>Akıllı ayarlar</h3><div class="row"><span class="sm" id="u-oz"></span><button class="b" id="u-oz-b">değiştir</button></div>
    <div class="row" style="margin-top:6px"><span class="sm" id="u-sd"></span><button class="b" id="u-sd-b">değiştir</button></div>
    <div class="row" style="margin-top:6px"><button class="b" data-cmd="unity proje">📚 Projeyi oku</button></div></div>
  <div class="card"><h3>Son olanlar</h3><div id="u-log" class="sm"></div></div>
</div></section>
<!-- HATA -->
<section class="tab" id="t-hata"><div class="scroll">
  <div class="card"><h3>Hata Odası</h3><div class="row" id="h-chips"></div><div id="h-list" style="margin-top:6px"></div></div>
  <div class="card" id="h-det" style="display:none"><h3>Seçili hata</h3><div id="h-msg" style="font-weight:600;word-break:break-word"></div><div class="sm dm" id="h-meta"></div>
    <div class="sm" id="h-rapor" style="white-space:pre-wrap;margin-top:8px"></div><pre id="h-diff" style="display:none"></pre>
    <div class="row" style="margin-top:10px"><button class="b" id="h-ts">🔎 Teşhis</button><button class="b y" id="h-ok">✔ Yamayı uygula</button><button class="b n" id="h-no">✖ Reddet</button><button class="b" id="h-geri">↩ Geri al</button><button class="b n" id="h-dur">■ Dur</button></div></div>
</div></section>
<!-- HATIRLATICI -->
<section class="tab" id="t-hz"><div class="scroll">
  <div class="card"><h3>Yeni hatırlatıcı</h3><input type="text" id="hz-txt" placeholder="yarın 17:30'da su iç  ·  her sabah 9'da ilaç  ·  2 saat sonra çamaşır"><div class="row" style="margin-top:8px"><button class="b p" id="hz-ekle">Ekle</button></div></div>
  <div class="card"><h3>Bekleyenler</h3><div id="hz-list"></div></div>
</div></section>
<!-- ESP32 -->
<section class="tab" id="t-esp"><div class="scroll">
  <div class="card"><h3>ESP32</h3><div id="e-ozet" class="sm"></div><div class="row" style="margin-top:8px" id="e-chips"></div></div>
  <div class="card"><h3>Çıkışlar</h3><div class="row" id="e-btn"></div></div>
  <div class="card"><h3>IR kodları</h3><div class="row" id="e-ir"></div></div>
  <div class="card"><h3>Eşlemeler</h3><div id="e-es"></div><div class="row" style="margin-top:8px"><input type="text" id="e-ol" placeholder="olay (buton1)" style="flex:1"><input type="text" id="e-ko" placeholder="komut" style="flex:2"><button class="b" id="e-ek">Ekle</button></div></div>
  <div class="card"><h3>Son olaylar</h3><div id="e-ev" class="sm"></div></div>
</div></section>
<!-- PAYLAŞ -->
<section class="tab" id="t-paylas"><div class="scroll">
  <div class="card"><h3>Pano</h3><textarea id="p-txt" placeholder="PC'ye göndermek istediğin metin / link"></textarea>
    <div class="row" style="margin-top:8px"><button class="b p" id="p-gonder">📋 PC panosuna gönder</button><button class="b" id="p-al">⬇ PC panosunu getir</button></div></div>
  <div class="card"><h3>Dosya / fotoğraf gönder</h3>
    <div class="row"><button class="b" id="p-dosya">📎 Dosya seç</button><button class="b" id="p-foto">📷 Fotoğraf çek</button></div>
    <input type="file" id="fi" multiple style="display:none"><input type="file" id="fc" accept="image/*" capture="environment" style="display:none">
    <label class="sm" style="display:block;margin-top:8px"><input type="checkbox" id="p-an" checked> Fotoğrafı Jarvis açıklasın (yerel model)</label>
    <label class="sm" style="display:block"><input type="checkbox" id="p-bu"> Gemini ile bak (fotoğraf Google'a gider)</label>
    <input type="text" id="p-soru" placeholder="Fotoğraf için soru (isteğe bağlı)" style="margin-top:6px"><div class="sm dm" id="p-durum" style="margin-top:6px"></div>
    <div class="sm dm">Gelenler: ~/.jarvis/mobil/gelen — hiçbir şeyin üzerine yazılmaz, çalıştırılabilir dosyalar .engelli eklenir.</div></div>
  <div class="card"><h3>PC'den telefona</h3><div id="p-ver" class="sm"></div><div id="p-pano" class="sm"></div><div class="sm dm" style="margin-top:6px">PC'de: <b>mobil gönder &lt;metin&gt;</b> · <b>mobil dosya gönder &lt;yol&gt;</b></div></div>
  <div class="card"><h3>Konum</h3><div class="sm" id="k-durum"></div>
    <div class="row" style="margin-top:8px"><button class="b" id="k-gonder">📍 Konumu gönder</button><button class="b" id="k-izle">Takip: kapalı</button></div>
    <div class="row" style="margin-top:8px"><button class="b" id="k-ev">🏠 Burayı ev yap</button><button class="b n" id="k-evk">Evi kaldır</button></div>
    <div class="sm dm" style="margin-top:6px">Takip yalnızca bu sayfa açıkken çalışır. Konum sadece PC'ye gider (geçmiş tutulmaz).</div></div>
</div></section>
<!-- AYAR -->
<section class="tab" id="t-ayar"><div class="scroll">
  <div class="card"><h3>Bağlantı</h3><div class="sm" id="a-https"></div></div>
  <div class="card"><h3>Telefon bildirimi (ntfy)</h3><div class="row"><span class="sm" id="a-nt"></span><button class="b" id="a-nt-b">aç/kapat</button></div>
    <div class="sm dm" id="a-nt-konu" style="margin-top:6px;word-break:break-all"></div>
    <div class="row" style="margin-top:8px"><button class="b" id="a-nt-ic">İçerik: …</button><button class="b" id="a-nt-yk">Yeni konu</button><button class="b" id="a-nt-test">Deneme</button></div>
    <div class="sm dm" style="margin-top:6px">Telefona ücretsiz “ntfy” uygulamasını kur, konu adını ekle. Uygulama kapalıyken de bildirim gelir. Konu adı şifre gibidir.</div>
    <div class="row" style="margin-top:8px"><button class="b" id="a-izin">🔔 Bu sayfa için bildirim izni</button></div></div>
  <div class="card"><h3>Ev eşlemeleri</h3><div class="sm dm">Ev konumunu Paylaş sekmesinden belirle. Riskli komutlar bağlanmaz.</div>
    <input type="text" id="a-var" placeholder="Eve varınca komut (örn. günaydın)" style="margin-top:8px"><input type="text" id="a-ayr" placeholder="Evden çıkınca komut" style="margin-top:6px">
    <div class="row" style="margin-top:8px"><button class="b p" id="a-es">Kaydet</button></div></div>
  <div class="card"><h3>Kısayollar</h3><div id="a-ks"></div>
    <div class="row" style="margin-top:8px"><input type="text" id="k-ad" placeholder="🎵 Ad" style="flex:1"><input type="text" id="k-ko" placeholder="komut" style="flex:2"><button class="b" id="k-ekle">Ekle</button></div>
    <div class="row" style="margin-top:8px"><button class="b" id="k-var">Varsayılanlara dön</button></div></div>
  <div class="card"><h3>Bu telefon</h3><button class="b n" id="a-cik">Anahtarı bu telefondan sil</button></div>
</div></section>
</div>
<nav id="nav"></nav>
<div id="toast"></div>
<div id="gate"><div class="logo">J.A.R.V.I.S</div><div>PC'deki Jarvis'in verdiği bağlantıyı aç ya da anahtarı yapıştır.<br><small>PC'de "mobil jarvis" yaz.</small></div><input type="text" id="gk" placeholder="Anahtar"><button id="gb">Bağlan</button></div>
<script>
const $=id=>document.getElementById(id);
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
let K='';try{if(location.hash.indexOf('#k=')===0){K=decodeURIComponent(location.hash.slice(3));localStorage.setItem('jk',K);history.replaceState(null,'',location.pathname+location.search)}else K=localStorage.getItem('jk')||''}catch(e){}
const SEC=window.isSecureContext;
function api(p,o){o=o||{};o.headers=Object.assign({'X-Key':K},o.headers||{});return fetch(p,o)}
async function jget(p){const r=await api(p);if(r.status===401){gate();throw 401}if(!r.ok)throw r.status;online(true);return r.json()}
async function jpost(p,b){try{const r=await api(p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});if(r.status===401)gate();let d={};try{d=await r.json()}catch(e){}d._s=r.status;return d}catch(e){online(false);return{ok:false,msg:'Bağlantı yok'}}}
function online(v){const s=$('st');s.textContent=v?'çevrimiçi':'bağlantı yok';s.className=v?'on':'off'}
function gate(){$('gate').style.display='flex'}
$('gb').onclick=()=>{const v=$('gk').value.trim();if(!v)return;K=v;try{localStorage.setItem('jk',K)}catch(e){}$('gate').style.display='none';first=true;last=0;$('log').textContent=''};
let tt=0;function toast(t,bad){const x=$('toast');x.textContent=t;x.className=bad?'bad':'';x.style.display='block';clearTimeout(tt);tt=setTimeout(()=>x.style.display='none',3500)}
function conf(t){return confirm(t)}
function age(ts){const s=Math.max(0,Math.round(Date.now()/1000-ts));return s<90?s+' sn':s<5400?Math.round(s/60)+' dk':Math.round(s/3600)+' sa'}
function kb(n){return n>1048576?(n/1048576).toFixed(1)+' MB':Math.max(1,Math.round(n/1024))+' KB'}
function chip(box,t,c){box.appendChild(el('span','chip '+(c||''),t))}
async function copyTxt(t){try{if(navigator.clipboard&&SEC){await navigator.clipboard.writeText(t)}else{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()}toast('Kopyalandı')}catch(e){toast('Kopyalanamadı',1)}}
// ---------- sekmeler
const TABS=[['sohbet','💬','Sohbet'],['pc','🖥','PC'],['unity','🎮','Unity'],['hata','🐞','Hata'],['hz','⏰','Zaman'],['esp','🔌','ESP32'],['paylas','📎','Paylaş'],['ayar','⚙','Ayar']];
let cur='sohbet';
TABS.forEach(t=>{const b=el('button');b.id='n-'+t[0];b.appendChild(el('b',null,t[1]));b.appendChild(document.createTextNode(t[2]));b.appendChild(el('i'));b.onclick=()=>show(t[0]);$('nav').appendChild(b)});
function show(n){if(cur==='pc'&&n!=='pc')pcDur();cur=n;document.querySelectorAll('.tab').forEach(e=>e.classList.toggle('on',e.id==='t-'+n));TABS.forEach(t=>$('n-'+t[0]).classList.toggle('on',t[0]===n));try{sessionStorage.setItem('tab',n)}catch(e){}load(true)}
function dot(n,v){$('n-'+n).querySelector('i').style.display=v?'block':'none'}
const LOAD={pc:loadPc,unity:loadUnity,hata:loadHata,hz:loadHz,esp:loadEsp,paylas:loadPaylas,ayar:loadAyar};
let ltm=0;function load(now){clearTimeout(ltm);const f=LOAD[cur];if(f&&(now||cur!=='ayar'))f().catch(()=>{});ltm=setTimeout(()=>load(),cur==='unity'||cur==='hata'?3000:cur==='pc'?5000:6000)}
// ---------- sohbet
let last=0,first=true,voice=false,actx=null,kisa=[];
function beep(){try{actx=actx||new (window.AudioContext||window.webkitAudioContext)();const o=actx.createOscillator(),g=actx.createGain();o.frequency.value=880;g.gain.value=.2;o.connect(g);g.connect(actx.destination);o.start();o.stop(actx.currentTime+.35)}catch(e){}}
function alarm(){try{navigator.vibrate&&navigator.vibrate([300,150,300,150,300])}catch(e){}beep()}
function say(t){try{if(!voice||!window.speechSynthesis)return;const u=new SpeechSynthesisUtterance(t.replace(/[*_`#]/g,'').slice(0,400));u.lang='tr-TR';speechSynthesis.cancel();speechSynthesis.speak(u)}catch(e){}}
function addMsg(kind,text,level){const d=el('div','m '+kind+(level?' '+level:''),text);if(kind==='pano'){const b=el('button','b cp','📋 Kopyala');b.onclick=()=>copyTxt(text);d.appendChild(b)}const l=$('log');l.appendChild(d);l.scrollTop=l.scrollHeight}
async function send(t){t=(t||'').trim();if(!t)return;try{const r=await api('/api/cmd',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})});if(r.status===401)gate()}catch(e){online(false)}}
$('f').onsubmit=e=>{e.preventDefault();const v=$('ti').value;$('ti').value='';show('sohbet');send(v)};
$('vb').onclick=()=>{voice=!voice;$('vb').className=voice?'on':'';$('vb').textContent=voice?'🔊':'🔈';if(voice){beep();say('Sesli yanıt açık')}else{try{speechSynthesis.cancel()}catch(e){}}};
const SR=window.SpeechRecognition||window.webkitSpeechRecognition;let rec=null;
$('mb').onclick=()=>{if(rec){try{rec.stop()}catch(e){}return}
  if(!SEC||!SR){toast(SEC?'Bu tarayıcı konuşma tanımayı desteklemiyor (Chrome kullan).':'Mikrofon için HTTPS gerekir: PC\'de "mobil https" yaz (Tailscale).',1);return}
  rec=new SR();rec.lang='tr-TR';rec.interimResults=false;rec.maxAlternatives=1;$('mb').classList.add('on');
  rec.onresult=e=>{const t=e.results[0][0].transcript;$('ti').value=t;if(!voice)$('vb').click();send(t);$('ti').value=''};
  rec.onerror=e=>{toast('Mikrofon: '+(e.error==='not-allowed'?'izin verilmedi':e.error),1)};
  rec.onend=()=>{rec=null;$('mb').classList.remove('on')};try{rec.start()}catch(e){rec=null;$('mb').classList.remove('on')}};
function bildir(t,lv){try{if(!SEC||!document.hidden||!window.Notification||Notification.permission!=='granted')return;navigator.serviceWorker.getRegistration().then(r=>r&&r.showNotification('Jarvis',{body:t.slice(0,160),tag:'jv',vibrate:[200,100,200]}))}catch(e){}}
async function poll(){
  try{const r=await api('/api/feed?since='+last);if(r.status===401){gate();online(false);return setTimeout(poll,3000)}
    const d=await r.json();if(d.last<last){last=0;first=true;$('log').textContent='';return setTimeout(poll,200)}
    for(const it of d.items){last=Math.max(last,it.id);
      if(it.kind==='me')addMsg('me',it.text);else if(it.kind==='pano')addMsg('pano',it.text);else addMsg('jv',it.text,it.level);
      if(!first&&it.kind!=='me'){if(it.level==='bad'||it.level==='warn'){alarm();bildir(it.text)}else{say(it.text);if(document.hidden)bildir(it.text)}
        if(cur!=='sohbet'&&it.kind!=='me')dot('sohbet',1)}}
    first=false;online(true)}catch(e){online(false)}
  setTimeout(poll,1500)}
async function stat(){try{const d=await jget('/api/status');
  let h='<span>Mod <b>'+({normal:'Normal',ultron:'Ultron',safe:'Safe'}[d.mode]||d.mode)+'</b></span>';
  if(d.cpu!=null)h+='<span>CPU <b>%'+Math.round(d.cpu)+'</b></span><span>RAM <b>%'+Math.round(d.ram)+'</b></span>';
  if(d.bat!=null)h+='<span>Pil <b>%'+d.bat+(d.plug?' ⚡':'')+'</b></span>';
  h+='<span>Koruma <b>'+(d.guard?(d.mode==='safe'?'izliyor':'hazır'):'yok')+'</b></span><span><b>'+d.host+'</b></span>';$('stats').textContent='';$('stats').insertAdjacentHTML('beforeend',h.replace(/<(?!\/?(span|b)>)/g,'&lt;'))}catch(e){}setTimeout(stat,5000)}
async function tpost(p,b){try{await api(p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})}catch(e){}tasks(true)}
let tmr=0;
async function tasks(once){clearTimeout(tmr);
  try{const d=await jget('/api/gorevler');const box=$('tasks');box.textContent='';
    const act=d.tasks.filter(t=>t.ap||['çalışıyor','kuyrukta','onay bekliyor'].includes(t.status)||t===d.tasks[0]);
    dot('sohbet',d.tasks.some(t=>t.ap)&&cur!=='sohbet');
    act.slice(0,5).forEach(t=>{const c=el('div','t '+(t.ap?'onay':t.status==='bitti'?'bitti':t.status==='hata'?'hata':''));c.appendChild(el('div',null,'#'+t.id+' '+t.text));
      c.appendChild(el('small','s',t.status+(t.cur?' · '+t.cur:'')));
      if(t.ap){c.appendChild(el('div',null,'⏳ '+t.ap.why)).style.marginTop='4px';const r=el('div','r');const y=el('button','y','✔ Onayla');y.onclick=()=>tpost('/api/onay',{id:t.ap.id,ok:true});const n=el('button','n','✖ Reddet');n.onclick=()=>tpost('/api/onay',{id:t.ap.id,ok:false});r.append(y,n);c.appendChild(r)}
      else if(['çalışıyor','kuyrukta'].includes(t.status)){const r=el('div','r');const b=el('button','n','■ Durdur');b.onclick=()=>tpost('/api/durdur',{id:t.id});r.appendChild(b);c.appendChild(r)}
      else if(t.rapor){const r=el('div','r');const b=el('button',null,'📄 Raporu göster');b.onclick=()=>{show('sohbet');addMsg('jv',t.rapor)};r.appendChild(b);c.appendChild(r)}
      box.appendChild(c)});box.style.display=act.length?'flex':'none'}catch(e){}
  if(!once)tmr=setTimeout(tasks,3000)}
function chips(){const b=$('chips');b.textContent='';kisa.forEach(c=>{const x=el('button',null,c[0]);x.onclick=()=>{if(c[1]==='@g'){$('ti').value='görev ';$('ti').focus()}else{show('sohbet');send(c[1])}};b.appendChild(x)})}
async function kisayolYukle(){try{const d=await jget('/api/m/ayar');kisa=d.kisayol;chips()}catch(e){}}
document.addEventListener('click',e=>{const c=e.target.closest&&e.target.closest('[data-cmd]');if(c){send(c.dataset.cmd);toast('Gönderildi: '+c.dataset.cmd)}});
// ---------- pc
let pcIz={ekran:false,kamera:false,dosyalar:false},pcCanli=false,pcUrl='',pcBusy=false,pcTm=0,pcKok='',pcYol='';
function pcKapali(box,ad){box.style.display=pcIz[ad]?'none':'block';box.textContent=pcIz[ad]?'':'Kapalı. Güvenlik için yalnızca PC\'den açılır: PC\'de "mobil '+ad+' aç" yaz.'}
async function pcKare(){if(pcBusy||!pcIz.ekran)return;pcBusy=true;
  try{const t0=Date.now();const r=await api('/api/m/pc_ekran?w='+$('pc-kal').value+'&q=55'+($('pc-tum').checked?'&tum=1':'')+'&_='+t0);
    if(!r.ok){let m='Ekran alınamadı ('+r.status+')';try{const j=await r.json();m=j.msg||m;if(r.status===403){pcIz.ekran=false;pcKapali($('pc-kapali'),'ekran');pcDur()}}catch(e){}$('pc-sure').textContent=m;if(pcCanli&&r.status!==403)pcDur();return}
    const b=await r.blob();if(pcUrl)URL.revokeObjectURL(pcUrl);pcUrl=URL.createObjectURL(b);const im=$('pc-img');im.src=pcUrl;im.style.display='block';$('pc-sure').textContent=new Date().toLocaleTimeString()+' · '+kb(b.size)+' · '+(Date.now()-t0)+' ms'}
  catch(e){$('pc-sure').textContent='Bağlantı hatası';pcDur()}finally{pcBusy=false}}
function pcDongu(){clearTimeout(pcTm);if(!pcCanli)return;if(cur!=='pc'||document.hidden){pcTm=setTimeout(pcDongu,1500);return}pcKare().then(()=>{if(pcCanli)pcTm=setTimeout(pcDongu,700)})}
function pcDur(){pcCanli=false;clearTimeout(pcTm);const b=$('pc-canli');if(b){b.textContent='▶ Canlı izle';b.className='b p'}}
$('pc-canli').onclick=()=>{if(pcCanli)return pcDur();if(!pcIz.ekran)return toast('Ekran izni kapalı: PC\'de "mobil ekran aç" yaz',1);pcCanli=true;$('pc-canli').textContent='■ Durdur';$('pc-canli').className='b n';pcDongu()};
$('pc-tek').onclick=()=>{if(!pcIz.ekran)return toast('Ekran izni kapalı: PC\'de "mobil ekran aç" yaz',1);pcKare()};
$('pc-buyut').onclick=()=>{if(!pcUrl)return toast('Önce bir kare al',1);$('pc-zoom').querySelector('img').src=pcUrl;$('pc-zoom').style.display='block'};
$('pc-zoom-x').onclick=()=>{$('pc-zoom').style.display='none'};
$('pc-kaydet').onclick=()=>{if(!pcUrl)return toast('Önce bir kare al',1);const a=document.createElement('a');a.href=pcUrl;a.download='pc_ekran_'+Date.now()+'.jpg';document.body.appendChild(a);a.click();a.remove()};
$('pc-kal').onchange=()=>{if(pcIz.ekran&&!pcCanli)pcKare()};
$('pc-kam-b').onclick=async()=>{if(!pcIz.kamera)return toast('Kamera izni kapalı: PC\'de "mobil kamera aç" yaz',1);$('pc-kam-b').disabled=true;
  try{const r=await api('/api/m/pc_kamera');if(!r.ok){let m='Kamera alınamadı';try{m=(await r.json()).msg||m}catch(e){}toast(m,1)}else{const b=await r.blob();const im=$('pc-kam');if(im.dataset.u)URL.revokeObjectURL(im.dataset.u);im.dataset.u=URL.createObjectURL(b);im.src=im.dataset.u;im.style.display='block'}}catch(e){toast('Olmadı',1)}$('pc-kam-b').disabled=false};
async function pcEy(b){const r=await jpost('/api/m/pc',b);toast(r.msg||(r.ok?'Tamam':'Olmadı'),!r.ok);return r}
document.querySelectorAll('[data-pc]').forEach(x=>x.onclick=()=>{if(x.dataset.onay&&!conf(x.dataset.onay))return;pcEy({e:x.dataset.pc})});
$('pc-ekr-kaydet').onclick=()=>pcEy({e:'ekran_kaydet'});
$('pc-app-b').onclick=async()=>{const a=$('pc-app').value.trim();if(!a)return;const r=await pcEy({e:'uygulama',ad:a});if(r.ok)$('pc-app').value=''};
$('pc-uyku').onclick=()=>{if(conf('PC uyku moduna alınsın mı? (Uyanana kadar uzaktan erişilemez.)')){send('bilgisayarı uyut');toast('Komut gönderildi')}};
function spark(arr){const s=$('pc-spark');s.textContent='';if(!arr||arr.length<2)return;const NS='http://www.w3.org/2000/svg';const pts=arr.map((v,i)=>(i*200/(arr.length-1)).toFixed(1)+','+(38-v*0.36).toFixed(1)).join(' ');const pl=document.createElementNS(NS,'polyline');pl.setAttribute('points',pts);pl.setAttribute('fill','none');pl.setAttribute('stroke','#00d4ff');pl.setAttribute('stroke-width','1.6');s.appendChild(pl)}
function bar(box,ad,yuzde,ek){const r=el('div',null);r.style.marginTop='6px';r.appendChild(el('div','sm',ad+' %'+yuzde+(ek?' · '+ek:'')));const b=el('div','bar');const i=el('i');i.style.width=Math.min(100,yuzde)+'%';if(yuzde>85)i.style.background='var(--bad)';else if(yuzde>65)i.style.background='var(--wn)';b.appendChild(i);r.appendChild(b);box.appendChild(r)}
async function loadPc(){const d=await jget('/api/m/pc_durum');pcIz=d.izin||pcIz;
  const c=$('pc-chips');c.textContent='';chip(c,d.host||'PC','ac');chip(c,pcIz.ekran?'izleme açık':'izleme kapalı',pcIz.ekran?'ok':'bad');if(!SEC)chip(c,'düz HTTP: görüntü şifresiz','wn');
  $('pc-win').textContent=d.pencere?('Aktif pencere: '+d.pencere):'';pcKapali($('pc-kapali'),'ekran');pcKapali($('pc-d-kapali'),'dosyalar');
  const kk=$('pc-kam-kapali');kk.style.display=pcIz.kamera?'none':'block';kk.textContent=pcIz.kamera?'':'Kapalı. PC\'de "mobil kamera aç" yaz.'+(d.kamera_var?'':' (OpenCV de gerekli.)');
  $('pc-ekr-kaydet').disabled=false;pcKon.acik=!!(d.izin&&d.izin.kontrol);pcKon.kalan=d.kontrol_kalan_sn||0;if(!pcKon.acik)gemTemizle();else pcKonGoster();
  const S=$('pc-sys');S.textContent='';if(d.cpu!=null){chip(S,'CPU %'+d.cpu,d.cpu>85?'bad':d.cpu>65?'wn':'ok');chip(S,'RAM %'+d.ram.yuzde,d.ram.yuzde>85?'bad':d.ram.yuzde>65?'wn':'ok');if(d.pil)chip(S,'Pil %'+d.pil.yuzde+(d.pil.sarjda?' ⚡':''),d.pil.yuzde<20&&!d.pil.sarjda?'bad':'');if(d.ag)chip(S,'↓'+d.ag.indir_kbps+' ↑'+d.ag.yukle_kbps+' KB/sn');if(d.acik_sn!=null)chip(S,'açık '+Math.floor(d.acik_sn/3600)+' sa '+Math.floor(d.acik_sn%3600/60)+' dk')}
  else S.appendChild(el('div','sm dm',d.hata||'Sistem bilgisi yok.'));
  spark(d.cpu_gecmis);const B=$('pc-bars');B.textContent='';if(d.ram)bar(B,'RAM',d.ram.yuzde,d.ram.kullanilan_gb+' / '+d.ram.toplam_gb+' GB');if(d.disk)bar(B,'Disk',d.disk.yuzde,d.disk.bos_gb+' GB boş');
  $('pc-isl').textContent=(d.islemler&&d.islemler.length)?'En çok bellek: '+d.islemler.map(x=>x.ad+' '+x.mb+' MB').join(' · '):'';
  if(pcIz.dosyalar&&!$('pc-d-kok').childElementCount)pcDosya(pcKok,pcYol)}
async function pcDosya(kok,yol){pcKok=kok||'';pcYol=yol||'';
  try{const r=await api('/api/m/gezgin?r='+encodeURIComponent(pcKok)+'&y='+encodeURIComponent(pcYol));if(r.status===403){pcIz.dosyalar=false;pcKapali($('pc-d-kapali'),'dosyalar');return}const d=await r.json();
    const K=$('pc-d-kok');K.textContent='';(d.kokler||[]).forEach(a=>{const b=el('button','b'+(a===pcKok?' p':''),a);b.onclick=()=>pcDosya(a,'');K.appendChild(b)});
    const L=$('pc-d-list');L.textContent='';if(!d.ok){$('pc-d-yol').textContent=pcKok?d.err:'Bir klasör seç.';return}
    pcKok=d.kok;pcYol=d.yol;$('pc-d-yol').textContent=d.kok+(d.yol?' / '+d.yol.split('/').join(' / '):'');
    if(d.yol){const u=el('div','li');u.appendChild(el('div',null,'⬆ Üst klasör'));u.onclick=()=>pcDosya(d.kok,d.yol.split('/').slice(0,-1).join('/'));u.style.cursor='pointer';L.appendChild(u)}
    d.klasorler.forEach(x=>{const r2=el('div','li');r2.appendChild(el('div',null,'📁 '+x.ad));r2.style.cursor='pointer';r2.onclick=()=>pcDosya(d.kok,(d.yol?d.yol+'/':'')+x.ad);L.appendChild(r2)});
    d.dosyalar.forEach(x=>{const r2=el('div','li');const a=el('div');a.appendChild(el('div','sm','📄 '+x.ad));a.appendChild(el('small',null,kb(x.boyut)+' · '+age(x.ts)+' önce'));r2.appendChild(a);
      if(x.koruma)r2.appendChild(el('span','chip','🔒 korumalı'));else if(x.boyut>25*1048576)r2.appendChild(el('span','chip','büyük'));else{const b=el('button','b','⬇');b.onclick=()=>pcIndir(d.kok,(d.yol?d.yol+'/':'')+x.ad,x.ad);r2.appendChild(b)}L.appendChild(r2)});
    if(!d.klasorler.length&&!d.dosyalar.length)L.appendChild(el('div','sm dm','Klasör boş.'));if(d.kisaltildi)L.appendChild(el('div','sm dm','Liste kısaltıldı.'))}catch(e){toast('Dosyalar alınamadı',1)}}
async function pcIndir(kok,yol,ad){try{const r=await api('/api/m/gezgin_indir?r='+encodeURIComponent(kok)+'&y='+encodeURIComponent(yol));if(!r.ok){let m='İndirilemedi';try{m=(await r.json()).msg||m}catch(e){}return toast(m,1)}
  const b=await r.blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=ad;document.body.appendChild(a);a.click();a.remove();toast('İndirildi: '+ad)}catch(e){toast('İndirilemedi',1)}}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&pcCanli)pcDur()});
// ---------- pc kontrol (sanal fare/klavye)
let pcKon={acik:false,kalan:0,mod:'tikla',bul:null},pcKonT=0;
function pcKonGoster(){const a=pcKon.acik;$('pc-kon-kapali').style.display=a?'none':'block';$('pc-kon-kapali').textContent=a?'':'Kapalı. Güvenlik için yalnızca PC\'den açılır: PC\'de "mobil kontrol aç" yaz (varsayılan 15 dk, kendiliğinden kapanır).';
  $('pc-kon-ic').style.display=a?'block':'none';const c=$('pc-kon-chips');c.textContent='';chip(c,a?('kontrol açık · '+Math.floor(pcKon.kalan/60)+':'+String(pcKon.kalan%60).padStart(2,'0')):'kontrol kapalı',a?'ok':'bad');
  const im=$('pc-img');if(im)im.style.touchAction=(a&&!pcKon.bul)?'none':'pan-y';clearInterval(pcKonT);if(a)pcKonT=setInterval(()=>{pcKon.kalan=Math.max(0,pcKon.kalan-1);if(pcKon.kalan<=0){pcKon.acik=false;pcKonGoster()}else{const c2=$('pc-kon-chips');if(c2.firstChild)c2.firstChild.textContent='kontrol açık · '+Math.floor(pcKon.kalan/60)+':'+String(pcKon.kalan%60).padStart(2,'0')}},1000)}
async function kon(b){const r=await jpost('/api/m/kontrol',b);if(r&&r.err==='kapali'){pcKon.acik=false;pcKonGoster()}if(r&&r.msg)toast(r.msg,!r.ok);if(r&&r.ok&&!pcCanli&&b.e!=='bul')setTimeout(pcKare,550);return r}
function dokPing(cx,cy){const d=document.createElement('div');d.className='dk';d.style.left=cx+'px';d.style.top=cy+'px';document.body.appendChild(d);setTimeout(()=>d.remove(),800)}
function pcIsaret(x,y){const m=$('pc-mark');if(x==null){m.style.display='none';return}m.style.left=(x*100)+'%';m.style.top=(y*100)+'%';m.style.display='block'}
function pcBagla(im){let p=null;im.draggable=false;im.addEventListener('dragstart',e=>e.preventDefault());im.style.userSelect='none';im.style.webkitUserDrag='none';
  im.addEventListener('pointerdown',e=>{if(!pcKon.acik||pcKon.bul)return;if($('pc-tum').checked){toast('"Tüm ekranlar" modunda kontrol yok; işareti kaldır',1);return}p={x:e.clientX,y:e.clientY,t:Date.now(),r:im.getBoundingClientRect()};try{im.setPointerCapture(e.pointerId)}catch(_){}e.preventDefault()});
  im.addEventListener('pointerup',e=>{if(!p)return;const q=p;p=null;if(!pcKon.acik)return;const rc=q.r,nx=v=>Math.max(0,Math.min(1,(v-rc.left)/rc.width)),ny=v=>Math.max(0,Math.min(1,(v-rc.top)/rc.height));
    const dx=e.clientX-q.x,dy=e.clientY-q.y,mv=Math.hypot(dx,dy),uz=Date.now()-q.t>600;dokPing(e.clientX,e.clientY);const mod=pcKon.mod;
    if(mod==='surukle'){if(mv<12)return kon({e:'tikla',x:nx(q.x),y:ny(q.y)});return kon({e:'surukle',x:nx(q.x),y:ny(q.y),x2:nx(e.clientX),y2:ny(e.clientY)})}
    if(mod==='kaydir'){const st=Math.round(-dy/(rc.height/10));if(!st)return;return kon({e:'kaydir',dy:st,x:nx(q.x),y:ny(q.y)})}
    if(mod==='hareket')return kon({e:'hareket',x:nx(e.clientX),y:ny(e.clientY)});
    if(mv>=12)return;const x=nx(e.clientX),y=ny(e.clientY);
    if(mod==='sag'||(mod==='tikla'&&uz))return kon({e:'tikla',x,y,dugme:'sag'});if(mod==='cift')return kon({e:'tikla',x,y,adet:2});return kon({e:'tikla',x,y})});
  im.addEventListener('pointercancel',()=>{p=null})}
pcBagla($('pc-img'));pcBagla($('pc-zoom').querySelector('img'));
document.querySelectorAll('#pc-mod [data-mod]').forEach(b=>b.onclick=()=>{pcKon.mod=b.dataset.mod;document.querySelectorAll('#pc-mod [data-mod]').forEach(x=>x.classList.toggle('on',x===b))});
document.querySelectorAll('[data-tus]').forEach(b=>b.onclick=()=>kon({e:'tus',tus:b.dataset.tus}));
$('pc-yaz-b').onclick=async()=>{const t=$('pc-yaz').value;if(!t)return;const r=await kon({e:'yaz',metin:t,enter:$('pc-yaz-e').checked});if(r&&r.ok)$('pc-yaz').value=''};
$('pc-yaz').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();$('pc-yaz-b').click()}});
$('pc-kon-dur').onclick=async()=>{await kon({e:'dur'});pcKon.acik=false;pcKonGoster()};
function gemTemizle(){pcKon.bul=null;pcIsaret(null);$('pc-gem-r').style.display='none';pcKonGoster()}
$('pc-gem-b').onclick=async()=>{const t=$('pc-gem').value.trim();if(t.length<2)return toast('Neye tıklanacağını yaz',1);$('pc-gem-b').disabled=true;$('pc-gem-s').style.display='block';$('pc-gem-s').textContent='Ekrana bakıyorum…';
  try{const r=await kon({e:'bul',metin:t,hemen:$('pc-gem-h').checked});if(!r||!r.ok){$('pc-gem-s').textContent=(r&&r.msg)||'Bulunamadı';return}
    await pcKare();pcIsaret(r.x,r.y);if(r.tiklandi){$('pc-gem-s').textContent='✔ Tıklandı: '+r.aciklama+' ('+r.kaynak+')';setTimeout(()=>pcIsaret(null),1500);return}
    pcKon.bul=r;$('pc-gem-s').textContent=(r.riskli?'⚠ ':'')+'Buldum: '+r.aciklama+' · %'+r.emin+' emin ('+r.kaynak+'). Kırmızı halka doğru yerde mi?';$('pc-gem-r').style.display='flex';pcKonGoster()}
  catch(e){$('pc-gem-s').textContent='Olmadı'}finally{$('pc-gem-b').disabled=false}};
$('pc-gem-t').onclick=async()=>{const b=pcKon.bul;if(!b)return;const r=await kon({e:'tikla',x:b.x,y:b.y});gemTemizle();$('pc-gem-s').textContent=r&&r.ok?'✔ Tıklandı: '+b.aciklama:((r&&r.msg)||'Olmadı');setTimeout(()=>pcIsaret(null),1200)};
$('pc-gem-i').onclick=()=>{gemTemizle();$('pc-gem-s').textContent='İptal edildi.'};
// ---------- unity
let uEk=0,uUrl='';
async function uResim(ts){if(!ts||ts===uEk)return;uEk=ts;try{const r=await api('/api/m/ekran');if(!r.ok)return;const b=await r.blob();if(uUrl)URL.revokeObjectURL(uUrl);uUrl=URL.createObjectURL(b);$('u-img').src=uUrl;$('u-img').style.display='block';$('u-noimg').style.display='none'}catch(e){}}
async function loadUnity(){const d=await jget('/api/m/unity');const c=$('u-chips');c.textContent='';
  chip(c,d.un.bagli===true?'Unity bağlı':d.un.bagli===false?'Unity yok':'Unity ?',d.un.bagli===true?'ok':d.un.bagli===false?'bad':'');
  chip(c,d.busy?'çalışıyor…':'boşta',d.busy?'wn':'ok');if(d.sahne)chip(c,'JV::'+d.sahne,'ac');if(d.un.surum)chip(c,d.un.surum);
  $('u-gorev').textContent=d.gorev?('Görev: '+d.gorev):'';uResim(d.ekran);
  const s=d.script;$('u-sc').style.display=s?'block':'none';
  if(s){$('u-sc-ad').textContent=s.ad||'Script';$('u-sc-ac').textContent=s.aciklama||'';$('u-sc-so').textContent=(s.sorun||[]).join(' · ');$('u-sc-kod').textContent=s.kod;$('u-sc-kur').textContent=s.kuruldu?('Eklendi: '+s.kuruldu):'';$('u-sc-ok').disabled=!!s.kuruldu||d.busy}
  $('u-oz').textContent='Öz kontrol (ekrana bakıp düzeltir): '+(d.oz?'açık':'kapalı');$('u-sd').textContent='Script derleme doğrulama: '+(d.sdog?'açık':'kapalı');
  $('u-oz-b').dataset.v=d.oz?1:0;$('u-sd-b').dataset.v=d.sdog?1:0;
  const l=$('u-log');l.textContent='';d.log.forEach(x=>{const r=el('div',null,(x.w?x.w+': ':'')+x.t);r.style.cssText='padding:4px 0;border-top:1px solid var(--ln);word-break:break-word';l.appendChild(r)});
  dot('unity',false)}
async function uEy(e,extra){const t=$('u-txt').value.trim();const r=await jpost('/api/m/unity',Object.assign({e:e,text:t},extra||{}));toast(r.msg||(r.ok?'Tamam':'Olmadı'),!r.ok);if(r.ok&&(e==='gonder'||e==='script'))$('u-txt').value='';loadUnity()}
$('u-go').onclick=()=>uEy('gonder');$('u-plan').onclick=()=>{const t=$('u-txt').value.trim();if(t.length<4)return toast('Önce isteği yaz',1);$('u-txt').value='plan: '+t.replace(/^plan\s*[:\-]\s*/i,'');uEy('gonder')};
$('u-imp').onclick=()=>uEy('iyilestir');$('u-scr').onclick=()=>uEy('script');$('u-stop').onclick=()=>uEy('dur');
$('u-ref').onclick=()=>{uEk=0;loadUnity()};
$('u-sc-ok').onclick=()=>{if(conf('Bu script Unity projenin Assets/Scripts klasörüne eklensin mi? (Mevcut dosyanın üzerine yazılmaz; derleme izlenir.)'))uEy('script_onay',{onay:true})};
$('u-oz-b').onclick=()=>{send('unity öz kontrol '+($('u-oz-b').dataset.v==='1'?'kapat':'aç'));setTimeout(loadUnity,1200)};
$('u-sd-b').onclick=()=>{send('unity script doğrula '+($('u-sd-b').dataset.v==='1'?'kapat':'aç'));setTimeout(loadUnity,1200)};
// ---------- hata odası
let hSec=null;
async function loadHata(){const d=await jget('/api/m/hata');hSec=d.secili;const c=$('h-chips');c.textContent='';chip(c,d.busy?'çalışıyor…':'boşta',d.busy?'wn':'ok');const yeni=d.liste.filter(x=>x.durum==='yeni').length;if(yeni)chip(c,yeni+' yeni','bad');
  dot('hata',yeni>0&&cur!=='hata');
  const l=$('h-list');l.textContent='';if(!d.liste.length)l.appendChild(el('div','sm dm','Kayıtlı hata yok. 🎉'));
  d.liste.forEach(x=>{const r=el('div','li'+(x.id===d.secili?' sel':''));const a=el('div');a.appendChild(el('div','sm',x.tur+': '+x.mesaj));a.appendChild(el('small',null,age(x.ts)+' önce'+(x.adet>1?' · ×'+x.adet:'')));
    const b=el('span','chip '+({yeni:'bad',onarildi:'ok',reddedildi:'',geri_alindi:'wn'}[x.durum]||'ac'),x.durum);r.append(a,b);r.onclick=async()=>{await jpost('/api/m/hata',{islem:'sec',id:x.id});loadHata()};l.appendChild(r)});
  const e=d.detay;$('h-det').style.display=e?'block':'none';
  if(e){$('h-msg').textContent=e.tur+': '+e.mesaj;$('h-meta').textContent=[e.dosya?e.dosya+(e.satir?':'+e.satir:''):'',e.fonksiyon?e.fonksiyon+'()':'',e.durum,e.guven!=null?'güven '+e.guven:'',e.risk?'risk '+e.risk:''].filter(Boolean).join(' · ');
    $('h-rapor').textContent=e.ozet||e.rapor||'Henüz teşhis yok — Teşhis düğmesine bas.';
    const p=$('h-diff');if(e.yama&&e.yama.diff){p.style.display='block';p.textContent='';e.yama.diff.split('\n').forEach(s=>{const sp=el('span',s[0]==='+'&&s.slice(0,3)!=='+++'?'a':s[0]==='-'&&s.slice(0,3)!=='---'?'d':'',s+'\n');p.appendChild(sp)})}else p.style.display='none';
    $('h-ok').disabled=!(e.yama&&!e.yama.uygulandi)||d.busy;$('h-geri').disabled=!(e.yama&&e.yama.uygulandi)}}
async function hEy(islem,onay){const r=await jpost('/api/m/hata',{islem:islem,id:hSec,onay:!!onay});toast(r.msg&&r.msg!=='ok'?r.msg:(r.ok?'Tamam':'Olmadı'),!r.ok);loadHata()}
$('h-ts').onclick=()=>hEy('teshis');$('h-no').onclick=()=>hEy('reddet');$('h-dur').onclick=()=>hEy('dur');
$('h-ok').onclick=()=>{if(conf('Yama dosyaya uygulansın mı? (Yedek alınır, derleme bozulursa otomatik geri alınır.)'))hEy('onayla',true)};
$('h-geri').onclick=()=>{if(conf('Yama geri alınsın mı?'))hEy('geri',true)};
// ---------- hatırlatıcı
async function loadHz(){const d=await jget('/api/m/hz');const l=$('hz-list');l.textContent='';if(!d.liste.length)l.appendChild(el('div','sm dm','Bekleyen hatırlatıcı yok.'));
  d.liste.forEach(x=>{const r=el('div','li');const a=el('div');a.appendChild(el('div','sm',x.metin));a.appendChild(el('small',null,'#'+x.id+' · '+x.ne_zaman));const b=el('button','b n','Sil');
    b.onclick=async()=>{if(!conf('Hatırlatıcı silinsin mi?\n'+x.metin))return;const r=await jpost('/api/m/hz',{text:'hatırlatıcı sil '+x.id});toast(r.msg,!r.ok);loadHz()};r.append(a,b);l.appendChild(r)})}
$('hz-ekle').onclick=async()=>{const t=$('hz-txt').value.trim();if(!t)return;const r=await jpost('/api/m/hz',{text:t});toast(r.msg,!r.ok);if(r.ok)$('hz-txt').value='';loadHz()};
// ---------- esp32
async function loadEsp(){const d=await jget('/api/m/esp');$('e-ozet').textContent=d.kurulu?d.ozet:'ESP32 bölümü yüklü değil.';
  const c=$('e-chips');c.textContent='';if(d.kurulu){chip(c,d.acik?'köprü açık':'köprü kapalı',d.acik?'ok':'bad');if(d.kart_sn!=null)chip(c,'kart '+(d.kart_sn<120?d.kart_sn+' sn önce':'kapalı olabilir'),d.kart_sn<120?'ok':'wn');if(d.mesafe!=null)chip(c,d.mesafe.toFixed(0)+' cm','ac')}
  const B=$('e-btn');B.textContent='';[['Test','esp32 test'],['Mesafe','esp32 mesafe'],['Bip','esp32 bip'],['🔴','esp32 led kırmızı yan'],['🟡','esp32 led sarı yan'],['🟢','esp32 led yeşil yan'],['Alarm','esp32 melodi alarm'],['Durum','esp32 durum']].forEach(x=>{const b=el('button','b',x[0]);b.onclick=()=>{send(x[1]);toast('Gönderildi: '+x[1])};B.appendChild(b)});
  const I=$('e-ir');I.textContent='';if(!d.irler||!d.irler.length)I.appendChild(el('div','sm dm','Öğrenilmiş IR kodu yok (PC: esp32 ir öğren tv_ac).'));(d.irler||[]).forEach(k=>{const b=el('button','b','📡 '+k);b.onclick=()=>{send('esp32 ir gönder '+k);toast('IR: '+k)};I.appendChild(b)});
  const E=$('e-es');E.textContent='';Object.entries(d.eslemeler||{}).forEach(([k,v])=>{const r=el('div','li');r.appendChild(el('div','sm',k+' → '+v));const b=el('button','b n','✖');b.onclick=()=>{if(conf(k+' eşlemesi silinsin mi?')){send('esp32 eşleme sil '+k);setTimeout(loadEsp,1200)}};r.appendChild(b);E.appendChild(r)});
  const V=$('e-ev');V.textContent='';(d.olaylar||[]).forEach(x=>V.appendChild(el('div',null,x.t+' — '+x.o)));if(!(d.olaylar||[]).length)V.textContent='Henüz olay yok.'}
$('e-ek').onclick=()=>{const o=$('e-ol').value.trim(),k=$('e-ko').value.trim();if(!o||!k)return toast('Olay ve komut gerekli',1);send('esp32 eşle '+o+' '+k);toast('Eşleme istendi — sonucu Sohbet\'te gör');$('e-ol').value=$('e-ko').value='';setTimeout(loadEsp,1500)};
// ---------- paylaş
async function indir(id,ad){try{const r=await api('/api/m/dosya?id='+encodeURIComponent(id));if(!r.ok)throw 0;const b=await r.blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=ad;document.body.appendChild(a);a.click();a.remove()}catch(e){toast('İndirilemedi',1)}}
async function loadPaylas(){const d=await jget('/api/m/paylas');const V=$('p-ver');V.textContent='';
  d.verilen.forEach(x=>{const r=el('div','li');r.appendChild(el('div',null,'📄 '+x.ad+' ('+kb(x.boyut)+')'));const b=el('button','b','⬇');b.onclick=()=>indir(x.id,x.ad);r.appendChild(b);V.appendChild(r)});if(!d.verilen.length)V.appendChild(el('div','dm','PC\'den gelen dosya yok.'));
  const P=$('p-pano');P.textContent='';d.pano.forEach(x=>{const r=el('div','li');r.appendChild(el('div',null,x.t.slice(0,160)));const b=el('button','b','📋');b.onclick=()=>copyTxt(x.t);r.appendChild(b);P.appendChild(r)});
  const k=$('k-durum');k.textContent=(d.konum?'PC\'deki son konum: '+d.konum.lat.toFixed(4)+', '+d.konum.lon.toFixed(4)+' ('+age(Date.now()/1000-d.konum.sn)+' önce)':'Konum gönderilmedi.')+(SEC?'':'  ⚠ Konum için HTTPS gerekir (PC: mobil https).')}
$('p-gonder').onclick=async()=>{const t=$('p-txt').value;if(!t.trim())return;const r=await jpost('/api/m/pano',{text:t});toast(r.ok?'PC panosuna yazıldı':'PC panosuna yazılamadı',!r.ok);if(r.ok)$('p-txt').value=''};
$('p-al').onclick=async()=>{try{const d=await jget('/api/m/pano_al');if(d.ok){$('p-txt').value=d.text;toast('PC panosu getirildi')}else toast('PC panosu okunamadı',1)}catch(e){toast('Olmadı',1)}};
$('p-dosya').onclick=()=>$('fi').click();$('p-foto').onclick=()=>$('fc').click();
async function yukle(files,foto){for(const f of files){if(f.size>25*1048576){toast(f.name+' 25 MB\'tan büyük',1);continue}
  $('p-durum').textContent='Yükleniyor: '+f.name+' ('+kb(f.size)+')…';
  try{const h={'X-Ad':encodeURIComponent(f.name||('foto_'+Date.now()+'.jpg')),'Content-Type':f.type||'application/octet-stream'};
    if(foto&&$('p-an').checked&&(f.type||'').startsWith('image/')){h['X-Analiz']='1';if($('p-bu').checked)h['X-Bulut']='1';const q=$('p-soru').value.trim();if(q)h['X-Soru']=encodeURIComponent(q)}
    const r=await api('/api/m/yukle',{method:'POST',headers:h,body:f});const d=await r.json();
    $('p-durum').textContent=r.ok?('✔ Gönderildi: '+d.ad+(d.analiz?' — analiz Sohbet\'te görünecek':'')):'Olmadı ('+r.status+')'}catch(e){$('p-durum').textContent='Bağlantı hatası'}}}
$('fi').onchange=e=>{yukle([...e.target.files],true);e.target.value=''};$('fc').onchange=e=>{yukle([...e.target.files],true);e.target.value=''};
function konumAl(cb){if(!SEC||!navigator.geolocation){toast('Konum için HTTPS gerekir (PC: mobil https).',1);return}navigator.geolocation.getCurrentPosition(p=>cb(p),er=>toast('Konum: '+er.message,1),{enableHighAccuracy:true,timeout:15000,maximumAge:20000})}
async function konumYolla(p){const r=await jpost('/api/m/konum',{lat:p.coords.latitude,lon:p.coords.longitude,acc:p.coords.accuracy});return r}
$('k-gonder').onclick=()=>konumAl(async p=>{const r=await konumYolla(p);toast(r.ok?('Konum gönderildi'+(r.ev_m!=null?' · eve '+r.ev_m+' m':'')):'Olmadı',!r.ok);loadPaylas()});
let wid=null,wson=0;
$('k-izle').onclick=()=>{if(wid!==null){navigator.geolocation.clearWatch(wid);wid=null;$('k-izle').textContent='Takip: kapalı';return}
  if(!SEC||!navigator.geolocation){toast('Konum için HTTPS gerekir (PC: mobil https).',1);return}
  wid=navigator.geolocation.watchPosition(p=>{if(Date.now()-wson<30000)return;wson=Date.now();konumYolla(p)},er=>toast('Konum: '+er.message,1),{enableHighAccuracy:true,maximumAge:30000});$('k-izle').textContent='Takip: açık (sayfa açık kalmalı)'};
$('k-ev').onclick=()=>konumAl(async p=>{await konumYolla(p);if(!conf('Bulunduğun yer EV konumu olarak kaydedilsin mi?'))return;const r=await jpost('/api/m/ayar',{ev:'buraya'});toast(r.ok?'Ev konumu kaydedildi':'Olmadı',!r.ok)});
$('k-evk').onclick=async()=>{if(!conf('Ev konumu silinsin mi?'))return;const r=await jpost('/api/m/ayar',{ev:'kaldir'});toast(r.ok?'Ev konumu kaldırıldı':'Olmadı',!r.ok)};
// ---------- ayar
let A=null;
// yazı kutusu: kullanıcı yazıyorsa (odakta ya da değiştirdiyse) sunucu değeriyle ezilmez; Kaydet'ten sonra eşitlenir
function inpSet(id,v,zorla){const e=$(id);if(!e)return;if(zorla){delete e.dataset.d;e.value=v;return}if(e.dataset.d==='1'||document.activeElement===e)return;e.value=v}
['a-var','a-ayr'].forEach(id=>$(id).addEventListener('input',()=>{$(id).dataset.d='1'}));
async function loadAyar(){A=await jget('/api/m/ayar');
  $('a-https').textContent=SEC?'🔒 Güvenli bağlantı (HTTPS): mikrofon, konum ve bildirim kullanılabilir.':'⚠ Şu an düz HTTP: mikrofon, konum ve sayfa bildirimi tarayıcı tarafından kapatılır. Evin dışından erişim ve bu özellikler için PC\'de "mobil https" yaz (ücretsiz Tailscale).';
  $('a-nt').textContent='Bildirim: '+(A.ntfy.acik?'açık':'kapalı');$('a-nt-konu').textContent=A.ntfy.konu?('Konu: '+A.ntfy.konu+'  ·  sunucu: '+A.ntfy.sunucu+(A.ntfy.hata?'  ·  son hata: '+A.ntfy.hata:'')):'Açınca bir konu adı üretilir.';
  $('a-nt-ic').textContent='İçerik: '+(A.ntfy.icerik==='tam'?'tam metin':'gizli');
  inpSet('a-var',A.esleme.eve_varis||'');inpSet('a-ayr',A.esleme.evden_ayrilis||'');
  const K2=$('a-ks');K2.textContent='';A.kisayol.forEach(x=>{const r=el('div','li');r.appendChild(el('div','sm',x[0]+' → '+x[1]));const b=el('button','b n','✖');b.onclick=async()=>{if(!conf(x[0]+' kısayolu silinsin mi?'))return;await jpost('/api/m/kisayol',{islem:'sil',ad:x[0]});await kisayolYukle();loadAyar()};r.appendChild(b);K2.appendChild(r)});
  kisa=A.kisayol;chips()}
$('a-nt-b').onclick=async()=>{const r=await jpost('/api/m/ayar',{ntfy_acik:!A.ntfy.acik});toast(r.ok?'Tamam':'Olmadı',!r.ok);loadAyar()};
$('a-nt-ic').onclick=async()=>{const yeni=A.ntfy.icerik==='tam'?'gizli':'tam';if(yeni==='tam'&&!conf('Tam metinde hatırlatıcı/hata metinleri ntfy sunucusundan geçer. Devam?'))return;await jpost('/api/m/ayar',{ntfy_icerik:yeni});loadAyar()};
$('a-nt-yk').onclick=async()=>{if(!conf('Yeni konu üretilsin mi? Telefondaki ntfy uygulamasına yeni konuyu eklemen gerekir.'))return;await jpost('/api/m/ayar',{ntfy_yeni_konu:1});loadAyar()};
$('a-nt-test').onclick=async()=>{const r=await jpost('/api/m/ntfy_test',{});toast(r.ok?'Deneme bildirimi gönderildi':'Gönderilemedi: '+(r.msg||''),!r.ok)};
$('a-izin').onclick=async()=>{if(!SEC||!window.Notification)return toast('Sayfa bildirimi için HTTPS gerekir. ntfy bildirimi HTTPS istemez.',1);const p=await Notification.requestPermission();toast('İzin: '+p,p!=='granted')};
$('a-es').onclick=async()=>{for(const [k,id] of [['eve_varis','a-var'],['evden_ayrilis','a-ayr']]){const r=await jpost('/api/m/ayar',{esleme:k,komut:$(id).value.trim()});if(r.ok===false&&r.msg){toast(r.msg,1);return}}toast('Kaydedildi');inpSet('a-var',$('a-var').value.trim(),1);inpSet('a-ayr',$('a-ayr').value.trim(),1);loadAyar()};
$('k-ekle').onclick=async()=>{const a=$('k-ad').value.trim(),k=$('k-ko').value.trim();if(!a||!k)return toast('Ad ve komut gerekli',1);const r=await jpost('/api/m/kisayol',{islem:'ekle',ad:a,komut:k});if(r.ok){$('k-ad').value=$('k-ko').value='';await kisayolYukle();loadAyar()}else toast('Eklenemedi',1)};
$('k-var').onclick=async()=>{if(!conf('Kısayollar varsayılana dönsün mü? (Eklediklerin kaybolur.)'))return;await jpost('/api/m/kisayol',{islem:'varsayilan'});await kisayolYukle();loadAyar()};
$('a-cik').onclick=()=>{if(!conf('Anahtar bu telefondan silinsin mi?'))return;try{localStorage.removeItem('jk')}catch(e){}K='';gate()};
// ---------- başlangıç
if(!K)gate();
try{if('serviceWorker' in navigator&&SEC)navigator.serviceWorker.register('/sw.js')}catch(e){}
const qs=new URLSearchParams(location.search);
poll();stat();tasks();kisayolYukle();
const t0=qs.get('t')||(function(){try{return sessionStorage.getItem('tab')}catch(e){return null}})();if(t0&&LOAD[t0])show(t0);
if(qs.get('c')){const c=qs.get('c');history.replaceState(null,'',location.pathname);setTimeout(()=>send(c),600)}
$('n-sohbet').addEventListener('click',()=>dot('sohbet',false));
</script></body></html>'''
