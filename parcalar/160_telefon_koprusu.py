# ------------------------------------------------------------------
# TELEFON KÖPRÜSÜ (mobil Jarvis) — aynı Wi-Fi'deki telefon PC'deki Jarvis'e bağlanır
#  * Telefonda uygulama gibi açılan web sayfası (PWA) sunar, kurulum gerekmez
#  * Anahtar (token) ister; sadece yerel ağ / Tailscale adreslerinden bağlanılır
#  * Jarvis'in tüm yanıtları ve Safe mod güvenlik uyarıları telefonda canlı görünür
# ------------------------------------------------------------------
PHONE_PORT = int(os.environ.get("JARVIS_PHONE_PORT", "8780"))
PHONE_TOKEN_FILE = os.path.join(DATA_DIR, "phone_token.txt")
_phone = {"httpd": None, "port": 0, "token": "", "fails": {}}


def _phone_token():
    try:
        with open(PHONE_TOKEN_FILE, encoding="utf-8") as f:
            t = f.read().strip()
        if len(t) >= 20:
            return t
    except Exception:
        pass
    t = secrets.token_urlsafe(24)
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(PHONE_TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(t)
    except Exception:
        pass
    return t


def _lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def _phone_ip_ok(ip):
    """Sadece yerel ağ, loopback ve Tailscale (100.64.0.0/10) adreslerine izin verir; internetten gelen reddedilir.
    'mobil sadece https' açıksa yalnızca loopback (tailscale serve) + Tailscale adresleri kabul edilir → LAN'dan düz HTTP kapanır."""
    try:
        a = ipaddress.ip_address(ip.split("%")[0])
        ts = a in ipaddress.ip_network("100.64.0.0/10")
        if "mb_sadece_guvenli" in globals() and mb_sadece_guvenli():
            return a.is_loopback or ts
        return a.is_loopback or a.is_private or a.is_link_local or ts
    except Exception:
        return False


def _phone_status():
    d = {"mode": current_mode, "st": status["txt"], "c": status["c"], "host": platform.node(),
         "guard": bool(guard and guard.thread and guard.thread.is_alive())}
    if "holo_durum" in globals():
        d["holo"] = holo_durum()
    try:
        if psutil:
            d["cpu"] = psutil.cpu_percent()
            d["ram"] = psutil.virtual_memory().percent
            b = psutil.sensors_battery()
            if b:
                d["bat"] = int(b.percent)
                d["plug"] = bool(b.power_plugged)
    except Exception:
        pass
    return d


class _PhoneHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        b = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def _auth(self):
        ip = self.client_address[0]
        if not _phone_ip_ok(ip):
            self._send(403, '{"err":"ag"}')
            return False
        n, t0 = _phone["fails"].get(ip, (0, 0))
        if n >= 8 and time.time() - t0 < 60:
            self._send(429, '{"err":"cok-deneme"}')
            return False
        if n >= 8:
            n = 0
        k = self.headers.get("X-Key", "")
        if secrets.compare_digest(k.encode("utf-8"), _phone["token"].encode("utf-8")):
            _phone["fails"].pop(ip, None)
            return True
        _phone["fails"][ip] = (n + 1, time.time())
        self._send(401, '{"err":"anahtar"}')
        return False

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        p = u.path
        if p == "/":
            if not _phone_ip_ok(self.client_address[0]):
                return self._send(403, "yerel ag disi", "text/plain")
            return self._send(200, dil_sayfa(globals().get("MOBIL_HTML") or PHONE_HTML) if "dil_sayfa" in globals() else (globals().get("MOBIL_HTML") or PHONE_HTML), "text/html; charset=utf-8")
        if p == "/holo" and "HOLO_HTML" in globals():
            if not _phone_ip_ok(self.client_address[0]):
                return self._send(403, "yerel ag disi", "text/plain")
            return holo_sayfa_gonder(self)
        if p == "/sw.js":
            return self._send(200, PHONE_SW, "text/javascript; charset=utf-8")
        if p == "/manifest.json":
            return self._send(200, PHONE_MANIFEST, "application/manifest+json")
        if p == "/icon.svg":
            return self._send(200, PHONE_ICON, "image/svg+xml")
        if not self._auth():
            return
        if p == "/api/status":
            return self._send(200, json.dumps(_phone_status()))
        if p == "/api/gorevler":
            out = []
            for tid in reversed(_agent["order"][-12:]):
                t = _agent["tasks"].get(tid)
                if not t:
                    continue
                ap = t.approval
                out.append({"id": t.id, "text": _clip(t.text, 110), "kind": t.kind, "status": t.status, "cur": t.cur,
                            "ap": {"id": ap["id"], "why": _clip(ap["why"], 300)} if ap else None,
                            "rapor": _clip(re.sub(r"[#*]", "", t.report), 1200) if t.report else ""})
            gb = gv_bekleyen_bilgi() if "gv_bekleyen_bilgi" in globals() else None
            if gb:                                              # Yetki ve Güvenlik onayı (141): telefondan da onaylanır; KRİTİK olanlar yalnızca PC'den
                out.insert(0, {"id": -1, "text": "Onay bekleyen komut: " + _clip(gb["komut"], 90), "kind": "guvenlik", "status": "onay bekliyor", "cur": f"{gb['ad']} · {gb['kalan']} sn",
                               "ap": {"id": -1, "why": f"{gb['ad']} riskli komut: «{_clip(gb['komut'], 120)}»" + (" — KRİTİK: yalnızca bilgisayardan onaylanır." if gb["kod_gerek"] else "")}, "rapor": ""})
            return self._send(200, json.dumps({"tasks": out}))
        if p == "/api/feed":
            try:
                since = int(urllib.parse.parse_qs(u.query).get("since", ["0"])[0])
            except Exception:
                since = 0
            items = [x for x in list(_feed) if x["id"] > since]
            return self._send(200, json.dumps({"items": items, "last": _feed_seq[0]}))
        if "mobil_get" in globals() and p.startswith("/api/m/") and mobil_get(self, p, u):
            return
        self._send(404, '{"err":"yok"}')

    def do_POST(self):
        if "mobil_post" in globals() and self.path.split("?")[0] in MOBIL_POST_YOLLARI:
            if not self._auth():
                return
            return mobil_post(self, self.path.split("?")[0])
        if self.path not in ("/api/cmd", "/api/onay", "/api/durdur"):
            return self._send(404, '{"err":"yok"}')
        if not self._auth():
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 4000:
                return self._send(413, '{"err":"buyuk"}')
            body = json.loads(self.rfile.read(n).decode("utf-8"))
            text = str(body.get("text", "")).strip()
        except Exception:
            return self._send(400, '{"err":"istek"}')
        if self.path == "/api/onay" and int(body.get("id", 0) or 0) == -1 and "gv_onay_ver" in globals():     # güvenlik kapısı onayı
            ok, msg, cmd = gv_onay_ver(body.get("ok") is True, "telefon")
            _feed_push("jv", ("Onaylandı" if cmd else "Reddedildi/yapılmadı") + " (telefondan): " + _clip(msg, 80), "info")
            if cmd:
                threading.Thread(target=gv_kaynakli, args=("telefon", voice_cmd, cmd, True), daemon=True).start()
            return self._send(200 if ok else 403, json.dumps({"ok": ok, "msg": msg}))
        if self.path == "/api/onay":                         # telefondan görev onayı / reddi
            for t in list(_agent["tasks"].values()):
                ap = t.approval
                if ap and ap["id"] == int(body.get("id", 0) or 0):
                    ap["ok"] = body.get("ok") is True
                    ap["event"].set()
                    _feed_push("jv", ("Onaylandı" if ap["ok"] else "Reddedildi") + " (telefondan): " + _clip(ap["why"], 80), "info")
                    return self._send(200, '{"ok":true}')
            return self._send(404, '{"err":"yok"}')
        if self.path == "/api/durdur":
            t = _agent["tasks"].get(int(body.get("id", 0) or 0))
            if t:
                t.stop.set()
                if t.status == "kuyrukta":
                    t.status = "durduruldu"
            return self._send(200, '{"ok":true}')
        if not text:
            return self._send(400, '{"err":"bos"}')
        _feed_push("me", text)
        threading.Thread(target=(gv_telefon_komut if "gv_telefon_komut" in globals() else voice_cmd), args=(text, True) if "gv_telefon_komut" not in globals() else (text,), daemon=True).start()
        self._send(200, '{"ok":true}')


def phone_url():
    return f"http://{_lan_ip()}:{_phone['port']}/#k={_phone['token']}"


def phone_http_uyari():
    """Düz HTTP (LAN) açıkken kullanıcıya gösterilecek kısa güvenlik notu; güvenli moddaysa boş."""
    if "mb_sadece_guvenli" in globals() and mb_sadece_guvenli():
        return ""
    return ("⚠ Bu adres düz HTTP: anahtar (X-Key) ve içerik şifrelenmeden gider. Ev Wi-Fi'sinde makul, ortak/halka açık Wi-Fi'de KULLANMAYIN. "
            "Şifreli kullanım: 'mobil https' (Tailscale) → ardından 'mobil sadece https' ile LAN'dan düz HTTP'yi kapatın.")


def phone_start():
    """Telefon köprüsünü başlatır → (başarılı mı, adres/hata)."""
    if _phone["httpd"]:
        return True, phone_url()
    _phone["token"] = _phone_token()
    for port in range(PHONE_PORT, PHONE_PORT + 10):
        try:
            h = http.server.ThreadingHTTPServer(("0.0.0.0", port), _PhoneHandler)
        except OSError:
            continue
        _phone["httpd"], _phone["port"] = h, port
        threading.Thread(target=h.serve_forever, daemon=True).start()
        return True, phone_url()
    return False, "Boş port bulunamadı."


def phone_stop():
    h = _phone["httpd"]
    if not h:
        return False
    try:
        h.shutdown()
        h.server_close()
    except Exception:
        pass
    _phone["httpd"] = None
    return True


def phone_show_qr(url):
    try:
        import qrcode
        q = qrcode.QRCode(border=1)
        q.add_data(url)
        q.print_ascii(invert=True)
    except Exception:
        print(col("(Terminalde QR görmek için: pip install qrcode)", "dim"))


PHONE_MANIFEST = json.dumps({"name": "J.A.R.V.I.S", "short_name": "JARVIS", "start_url": "/", "display": "standalone",
                             "background_color": "#050b14", "theme_color": "#050b14",
                             "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml"}],
                             "shortcuts": [{"name": "Durum", "url": "/?c=sistem%20durumu"}, {"name": "Hatırlatıcılar", "url": "/?c=hat%C4%B1rlat%C4%B1c%C4%B1lar"}, {"name": "PC ekranı", "url": "/?t=pc"},
                                           {"name": "Unity", "url": "/?t=unity"}, {"name": "Hata Odası", "url": "/?t=hata"}]})

PHONE_SW = ("self.addEventListener('install',e=>self.skipWaiting());self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));"
            "self.addEventListener('fetch',()=>{});"
            "self.addEventListener('notificationclick',e=>{e.notification.close();e.waitUntil(self.clients.matchAll({type:'window'}).then(c=>c.length?c[0].focus():self.clients.openWindow('/')))});")

PHONE_ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="110" fill="#050b14"/>'
              '<circle cx="256" cy="256" r="150" fill="none" stroke="#00d4ff" stroke-width="18"/>'
              '<circle cx="256" cy="256" r="95" fill="none" stroke="#00d4ff" stroke-width="6" opacity=".5"/>'
              '<text x="256" y="300" font-size="130" text-anchor="middle" fill="#00d4ff" font-family="Arial" font-weight="700">J</text></svg>')

PHONE_HTML = r'''<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#050b14"><link rel="manifest" href="/manifest.json"><link rel="icon" href="/icon.svg">
<title>J.A.R.V.I.S</title>
<style>
:root{--bg:#050b14;--pn:#0b1626;--ln:#16324d;--ac:#00d4ff;--tx:#d7ecf7;--dm:#6f8da3;--bad:#ff4d5e;--wn:#ffc247;--ok:#3ddc97}
*{box-sizing:border-box}html,body{height:100%;margin:0}
body{background:var(--bg);color:var(--tx);font:16px/1.45 system-ui,Segoe UI,Roboto,sans-serif;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
header{display:flex;align-items:center;justify-content:space-between;padding:12px 16px;border-bottom:1px solid var(--ln)}
.logo{font-weight:700;letter-spacing:.25em;color:var(--ac)}
#st{font-size:12px;padding:3px 10px;border:1px solid var(--ln);border-radius:99px;color:var(--dm)}
#st.on{color:var(--ok);border-color:var(--ok)}#st.off{color:var(--bad);border-color:var(--bad)}
#stats{display:flex;gap:14px;padding:8px 16px;font-size:12px;color:var(--dm);border-bottom:1px solid var(--ln);flex-wrap:wrap}
#stats b{color:var(--tx);font-weight:600}
#chips{display:flex;gap:8px;padding:10px 16px;overflow-x:auto;scrollbar-width:none}
#chips button{flex:none;background:var(--pn);color:var(--ac);border:1px solid var(--ln);border-radius:99px;padding:8px 14px;font-size:14px}
main{flex:1;overflow-y:auto;padding:8px 16px;display:flex;flex-direction:column;gap:8px}
.m{max-width:88%;padding:9px 13px;border-radius:14px;white-space:pre-wrap;word-break:break-word;border:1px solid var(--ln);background:var(--pn)}
.m.me{align-self:flex-end;background:#0a3a52;border-color:#0d5b7d}
.m.jv.warn{border-color:var(--wn);color:var(--wn)}.m.jv.bad{border-color:var(--bad);color:var(--bad);background:#2a0d12}
form{display:flex;gap:8px;padding:10px 16px;border-top:1px solid var(--ln)}
#ti{flex:1;min-width:0;background:var(--pn);color:var(--tx);border:1px solid var(--ln);border-radius:12px;padding:12px;font-size:16px}
#ti:focus{outline:1px solid var(--ac)}
form button{background:var(--ac);color:#031018;border:0;border-radius:12px;padding:0 18px;font-size:18px;font-weight:700}
#vb{background:var(--pn)!important;color:var(--dm)!important;border:1px solid var(--ln)!important}#vb.on{color:var(--ok)!important;border-color:var(--ok)!important}
#tasks{display:none;flex-direction:column;gap:6px;padding:6px 16px;border-bottom:1px solid var(--ln);max-height:34vh;overflow-y:auto}
.t{border:1px solid var(--ln);background:var(--pn);border-radius:12px;padding:8px 12px;font-size:14px}
.t small{color:var(--dm)}.t.onay{border-color:var(--wn)}.t.bitti small.s{color:var(--ok)}.t.hata small.s{color:var(--bad)}
.t .r{display:flex;gap:8px;margin-top:6px}.t button{background:var(--bg);color:var(--ac);border:1px solid var(--ln);border-radius:10px;padding:6px 12px;font-size:13px}
.t button.y{background:var(--ok);color:#031018;border:0;font-weight:700}.t button.n{color:var(--bad)}
#gate{position:fixed;inset:0;background:var(--bg);display:none;flex-direction:column;gap:12px;align-items:center;justify-content:center;padding:24px;text-align:center}
#gate input{width:100%;max-width:360px;background:var(--pn);color:var(--tx);border:1px solid var(--ln);border-radius:12px;padding:12px}
#gate button{background:var(--ac);color:#031018;border:0;border-radius:12px;padding:12px 24px;font-weight:700}
</style></head><body>
<header><div class="logo">J.A.R.V.I.S</div><div id="st">bağlanıyor…</div></header>
<div id="stats"></div>
<div id="tasks"></div>
<div id="chips"></div>
<main id="log"></main>
<form id="f"><button type="button" id="vb" title="Sesli yanıt">🔈</button><input id="ti" placeholder="Komut yaz (klavyedeki 🎤 ile konuşabilirsin)" autocomplete="off" enterkeyhint="send"><button>➤</button></form>
<div id="gate"><div class="logo">J.A.R.V.I.S</div><div>PC'deki Jarvis'in verdiği bağlantıyı aç ya da anahtarı yapıştır.<br><small style="color:var(--dm)">PC'de "mobil jarvis" yaz.</small></div><input id="gk" placeholder="Anahtar"><button id="gb">Bağlan</button></div>
<script>
const $=id=>document.getElementById(id);
let K='';
try{
  if(location.hash.indexOf('#k=')===0){K=decodeURIComponent(location.hash.slice(3));localStorage.setItem('jk',K);history.replaceState(null,'',location.pathname)}
  else K=localStorage.getItem('jk')||'';
}catch(e){}
let last=0,first=true,voice=false,actx=null;
const CH=[['📊 Durum','sistem durumu'],['🛡 Güvenlik','güvenlik taraması'],['🔒 Safe Mod','safe mod aç'],['↩ Normal','normale dön'],['🌦 Hava','hava durumu'],['🕒 Saat','saat kaç'],['💻 Monitör','sistem monitörü'],['✍ Görev yaz','@g'],['🧠 Görevler','görevler'],['☀ Özet','sabah özeti'],['📄 Son rapor','son rapor'],['⏰ Zamanlı','zamanlı görevler'],['🧹 İndirilenler','indirilenleri düzenle']];
CH.forEach(c=>{const b=document.createElement('button');b.textContent=c[0];b.onclick=()=>{if(c[1]==='@g'){$('ti').value='görev ';$('ti').focus()}else send(c[1])};$('chips').appendChild(b)});
function api(p,o){o=o||{};o.headers=Object.assign({'X-Key':K},o.headers||{});return fetch(p,o)}
function add(kind,text,level){const d=document.createElement('div');d.className='m '+kind+(level?' '+level:'');d.textContent=text;const l=$('log');l.appendChild(d);l.scrollTop=l.scrollHeight}
function online(v){const s=$('st');s.textContent=v?'çevrimiçi':'bağlantı yok';s.className=v?'on':'off'}
function gate(){$('gate').style.display='flex'}
$('gb').onclick=()=>{const v=$('gk').value.trim();if(!v)return;K=v;try{localStorage.setItem('jk',K)}catch(e){}$('gate').style.display='none';first=true;last=0;$('log').innerHTML=''};
function beep(){try{actx=actx||new (window.AudioContext||window.webkitAudioContext)();const o=actx.createOscillator(),g=actx.createGain();o.frequency.value=880;g.gain.value=.2;o.connect(g);g.connect(actx.destination);o.start();o.stop(actx.currentTime+.35)}catch(e){}}
function alarm(){try{navigator.vibrate&&navigator.vibrate([300,150,300,150,300])}catch(e){}beep()}
function say(t){try{if(!voice||!window.speechSynthesis)return;const u=new SpeechSynthesisUtterance(t.replace(/[*_`#]/g,'').slice(0,400));u.lang='tr-TR';speechSynthesis.cancel();speechSynthesis.speak(u)}catch(e){}}
$('vb').onclick=()=>{voice=!voice;$('vb').className=voice?'on':'';$('vb').textContent=voice?'🔊':'🔈';if(voice){beep();say('Sesli yanıt açık')}else{try{speechSynthesis.cancel()}catch(e){}}};
async function send(t){t=(t||'').trim();if(!t)return;try{const r=await api('/api/cmd',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})});if(r.status===401)gate()}catch(e){online(false)}}
$('f').onsubmit=e=>{e.preventDefault();const v=$('ti').value;$('ti').value='';send(v)};
async function poll(){
  try{
    const r=await api('/api/feed?since='+last);
    if(r.status===401){gate();online(false);return setTimeout(poll,3000)}
    const d=await r.json();
    if(d.last<last){last=0;first=true;$('log').innerHTML='';return setTimeout(poll,200)}
    for(const it of d.items){
      last=Math.max(last,it.id);
      if(it.kind==='me'){add('me',it.text)}
      else{add('jv',it.text,it.level);
        if(!first){if(it.level==='bad'||it.level==='warn')alarm();else say(it.text)}}
    }
    first=false;online(true);
  }catch(e){online(false)}
  setTimeout(poll,1500);
}
async function stat(){
  try{
    const r=await api('/api/status');if(!r.ok)throw 0;const d=await r.json();
    let h='<span>Mod <b>'+({normal:'Normal',ultron:'Ultron',safe:'Safe'}[d.mode]||d.mode)+'</b></span>';
    if(d.cpu!=null)h+='<span>CPU <b>%'+Math.round(d.cpu)+'</b></span><span>RAM <b>%'+Math.round(d.ram)+'</b></span>';
    if(d.bat!=null)h+='<span>Pil <b>%'+d.bat+(d.plug?' ⚡':'')+'</b></span>';
    h+='<span>Koruma <b>'+(d.guard?(d.mode==='safe'?'izliyor':'hazır'):'yok')+'</b></span><span><b>'+d.host+'</b></span>';
    $('stats').innerHTML=h;
  }catch(e){}
  setTimeout(stat,5000);
}
async function tpost(p,b){try{await api(p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})}catch(e){}tasks(true)}
let tmr=0;
async function tasks(once){
  clearTimeout(tmr);
  try{
    const r=await api('/api/gorevler');if(!r.ok)throw 0;const d=await r.json();
    const box=$('tasks');box.textContent='';
    const act=d.tasks.filter(t=>t.ap||['çalışıyor','kuyrukta','onay bekliyor'].includes(t.status)||t===d.tasks[0]);
    act.slice(0,5).forEach(t=>{
      const c=document.createElement('div');c.className='t '+(t.ap?'onay':t.status==='bitti'?'bitti':t.status==='hata'?'hata':'');
      const h=document.createElement('div');h.textContent='#'+t.id+' '+t.text;c.appendChild(h);
      const s=document.createElement('small');s.className='s';s.textContent=t.status+(t.cur?' · '+t.cur:'');c.appendChild(s);
      if(t.ap){const w=document.createElement('div');w.textContent='⏳ '+t.ap.why;w.style.marginTop='4px';c.appendChild(w);
        const r=document.createElement('div');r.className='r';const y=document.createElement('button');y.className='y';y.textContent='✔ Onayla';y.onclick=()=>tpost('/api/onay',{id:t.ap.id,ok:true});
        const n=document.createElement('button');n.className='n';n.textContent='✖ Reddet';n.onclick=()=>tpost('/api/onay',{id:t.ap.id,ok:false});r.append(y,n);c.appendChild(r)}
      else if(['çalışıyor','kuyrukta'].includes(t.status)){const r=document.createElement('div');r.className='r';const b=document.createElement('button');b.className='n';b.textContent='■ Durdur';b.onclick=()=>tpost('/api/durdur',{id:t.id});r.appendChild(b);c.appendChild(r)}
      else if(t.rapor){const r=document.createElement('div');r.className='r';const b=document.createElement('button');b.textContent='📄 Raporu göster';b.onclick=()=>add('jv',t.rapor);r.appendChild(b);c.appendChild(r)}
      box.appendChild(c)});
    box.style.display=act.length?'flex':'none';
  }catch(e){}
  if(!once)tmr=setTimeout(tasks,3000);
}
if(!K)gate();
poll();stat();tasks();
</script></body></html>'''


def main():
    global mem, notes, vm_list
    mem = load_json(MEM_FILE, {})
    notes = load_json(NOTES_FILE, [])
    vm_list = load_json(VM_FILE, [])
    load_dyn_cache()
    threading.Thread(target=build_dyn_apps, daemon=True).start()
    build_vocab()
    if SHOW_INTRO:
        intro()
    if STARTUP:
        def _auto():
            time.sleep(6)
            voice_web_open()
        threading.Thread(target=_auto, daemon=True).start()
    if "oto_acilis" in globals():                          # 168_oto_ses.py: BASLAT ile açılışta ses sayfası kendiliğinden açılır
        threading.Thread(target=oto_acilis, args=(bool(STARTUP),), daemon=True).start()
    threading.Thread(target=weather_loop, daemon=True).start()
    threading.Thread(target=sleep_watcher, daemon=True).start()
    threading.Thread(target=zamanli_loop, daemon=True).start()
    if "gz_loop" in globals():
        threading.Thread(target=gz_loop, daemon=True).start()
    if guard is not None:
        guard.start()          # yalnızca Safe mod açıkken aktif izler
    if mem.get('mobil'):
        ok, info = phone_start()
        print(col('📱 Mobil Jarvis: ' + (info if ok else 'başlatılamadı — ' + info), 'grn' if ok else 'red'))
        if ok and phone_http_uyari():
            print(col(phone_http_uyari(), 'gold'))
    name = mem.get("isim")
    gr = (f"Tüm sistemler operasyonel, efendim {name}. Komut yazın veya Enter'a basıp konuşun."
          if name else "Sistemler aktive edildi, efendim. Komut yazın veya Enter'a basıp konuşun.")
    set_resp(gr)
    speak(gr)
    hud()
    if not HAVE_CV:
        print(col("⚠ OpenCV yok → kamera/ADB rutinleri çalışmaz:  pip install opencv-python numpy", "gold"))
    print(col("İpucu: 'yardim' komut merkezini açar, 'q' hızlı komut paletini açar.\n", "dim"))
    while True:
        try:
            raw = input(prompt()).strip()
        except EOFError:
            do_exit()
        except KeyboardInterrupt:
            print()
            do_exit()
        touch()
        try:
            if raw == "":
                manual_listen()
            elif raw.lower() == "q":
                quick_commands()
            elif tg_mode and raw.startswith("/"):
                tg_q(raw)
            elif terminal_command(raw):
                pass
            else:
                process_cmd(raw)
        except KeyboardInterrupt:
            print(col("\n(iptal edildi)", "dim"))
        except SystemExit:
            raise
        except Exception as e:
            print(col(f"Hata: {e}", "red"))
