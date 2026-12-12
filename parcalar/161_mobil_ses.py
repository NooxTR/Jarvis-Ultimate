# ------------------------------------------------------------------
# MOBİL SES — Jarvis'in sesi telefondan da çıksın (PC'ye bağımlı kalmasın)
#   Hedef: PC · Telefon · İkisi. Telefon seçiliyken cevaplar Edge nöral sesle üretilip telefon sayfasına mp3 olarak gider, sayfa çalar.
#   * Telefon sayfası açık değilse / ses kilidi açılmadıysa (tarayıcılar jestsiz ses çaldırmaz) PC konuşmaya devam eder → ses kaybolmaz.
#   * Ağ/edge-tts yoksa ya da üretim başarısız olursa PC yedek sesle okur.
#   Komutlar: "ses telefona" · "ses bilgisayara" · "ses ikisine" · "ses hedefi"
#   Bağlantı noktaları: 010 speak() → ms_konus ; 155 mobil_get/mobil_post/mobil_dispatch → mobil_ses_get/post/dispatch
# ------------------------------------------------------------------
MS_FILE = os.path.join(MB_DIR, "ses.json")
_ms = {"seq": 0, "kuyruk": [], "nabiz": 0.0, "son": "", "iptal": 0}
_ms_lock = threading.RLock()
_MS_HEDEFLER = ("pc", "telefon", "ikisi")


def ms_hedef():
    d = load_json(MS_FILE, {})
    h = d.get("hedef") if isinstance(d, dict) else None
    return h if h in _MS_HEDEFLER else "pc"


def ms_hedef_yaz(h):
    if h not in _MS_HEDEFLER:
        return False
    os.makedirs(MB_DIR, exist_ok=True)
    save_json(MS_FILE, {"hedef": h})
    return True


def ms_hazir():
    """Telefon sayfası açık ve sesi etkinleştirilmiş mi (son 12 sn'de haber verdi)?"""
    return time.time() - _ms["nabiz"] < 12


def _ms_edge_ok():
    try:
        import importlib.util as _iu
        if _iu.find_spec("edge_tts") is None or "_edge_uret" not in globals() or "ses_ayar" not in globals():
            return False
        if ses_ayar().get("motor") == "windows":
            return False
        if "_ses" in globals() and _ses.get("dinlen", 0) > time.time():
            return False
        return True
    except Exception:
        return False


def _ms_ekle(dosya, metin):
    with _ms_lock:
        _ms["seq"] += 1
        _ms["kuyruk"].append({"id": _ms["seq"], "f": dosya, "t": metin[:120], "ts": time.time()})
        del _ms["kuyruk"][:-30]


def _ms_uret(clean, eng, pc_yedek):
    """Cümle cümle üretir, hazır olan parçayı kuyruğa koyar; hiçbiri üretilemezse (pc_yedek) PC okur."""
    ok_any = False
    try:
        a = ses_ayar()
        for parca in _ses_bol(clean):
            yol = _ses_dosya(parca, a)
            if not (os.path.exists(yol) and os.path.getsize(yol) > 800):
                _edge_uret(parca, yol, a)
            if os.path.exists(yol) and os.path.getsize(yol) > 800:
                _ms_ekle(os.path.basename(yol), parca)
                ok_any = True
            else:
                break
    except Exception:
        pass
    if not ok_any and pc_yedek:
        try:
            _tts_run(clean, eng)
        except Exception:
            pass


def ms_konus(clean, eng=False):
    """010 speak() çağırır. True → konuşmayı telefon üstlendi, PC susar."""
    _ms["son"] = clean
    if eng or current_mode == "ultron":
        return False
    h = ms_hedef()
    if h == "pc" or not ms_hazir() or not _ms_edge_ok():
        return False
    threading.Thread(target=_ms_uret, args=(clean, eng, h == "telefon"), daemon=True).start()
    return h == "telefon"


def ms_sustur():
    with _ms_lock:
        _ms["iptal"] = _ms["seq"] + 1
        _ms["seq"] += 1
        _ms["kuyruk"].clear()


def ms_oku(metin):
    """Telefona (hedef ne olursa olsun) bir metni okutur."""
    metin = clean_speech(metin, 700) if metin else ""
    if not metin:
        return False, "Okunacak metin yok."
    if not ms_hazir():
        return False, "Telefon sayfasında sesi etkinleştirin (🔊 düğmesi)."
    if not _ms_edge_ok():
        return False, "Telefona ses için edge-tts ve internet gerekir (Ses ayarları: 'ses motoru')."
    threading.Thread(target=_ms_uret, args=(metin, False, False), daemon=True).start()
    return True, "ok"


# ---------- HTTP (155 çağırır) ----------
MOBIL_POST_YOLLARI = tuple(MOBIL_POST_YOLLARI) + ("/api/m/ses_ayar",)


def mobil_ses_get(h, p, u):
    q = urllib.parse.parse_qs(u.query)
    g = lambda k, v="": (q.get(k) or [v])[0]
    if p == "/api/m/ses":
        if g("ac") == "1":
            _ms["nabiz"] = time.time()
        try:
            since = int(g("since", "0") or 0)
        except Exception:
            since = 0
        simdi = time.time()
        with _ms_lock:
            items = [x for x in _ms["kuyruk"] if x["id"] > since and simdi - x["ts"] < 40]
            son, iptal = _ms["seq"], _ms["iptal"]
        return h._send(200, json.dumps({"items": items, "last": son, "iptal": iptal, "hedef": ms_hedef(), "edge": _ms_edge_ok(), "dil": (jarvis_dil() if "jarvis_dil" in globals() else "tr")})) or True
    if p == "/api/m/ses_dosya":
        f = g("f")
        if not re.fullmatch(r"[0-9a-f]{20}\.mp3", f):
            return h._send(400, '{"err":"ad"}') or True
        yol = os.path.join(SES_DIR, f)
        if not os.path.isfile(yol):
            return h._send(404, '{"err":"yok"}') or True
        with open(yol, "rb") as fh:
            b = fh.read()
        return h._send(200, b, "audio/mpeg") or True
    return False


def mobil_ses_post(h, path):
    try:
        d = _mb_json_oku(h)
        e = str(d.get("e") or "")
        if d.get("hedef") is not None:
            if not ms_hedef_yaz(str(d.get("hedef"))):
                return h._send(400, '{"err":"hedef"}')
            return h._send(200, json.dumps({"ok": True, "hedef": ms_hedef()}))
        if e == "sustur":
            ms_sustur()
            try:
                stop_speaking()
            except Exception:
                pass
            return h._send(200, '{"ok":true}')
        if e in ("son", "oku"):
            ok, msg = ms_oku(_ms["son"] if e == "son" else str(d.get("text") or "")[:700])
            return h._send(200 if ok else 409, json.dumps({"ok": ok, "msg": msg}))
        return h._send(400, '{"err":"bilinmeyen"}')
    except Exception as ex:
        return h._send(500, json.dumps({"err": type(ex).__name__}))


# ---------- komutlar ----------
def mobil_ses_dispatch(q, tq, ef):
    # "pc'ye" · "pc ye" · "telefon a" · "ikisi de" gibi ayrık/kesmeli ekleri birleştir
    tq = re.sub(r"[\'\u2019`\u00b4]", "", tq or "")
    tq = re.sub(r"\b(pc|telefon\w*|bilgisayar\w*)\s+(ye|ya|e|a|nin|nun)\b", r"\1\2", tq)
    tq = re.sub(r"\b(ikisi\w*|her\s*ikisi\w*)\s+d[ea]\b", r"\1", tq)
    m = re.match(r"^(?:sesi?|ses\s+hedefi|konusma\s+sesi|sesli\s+cevap)\s+(?:hedefi\s+)?(telefon\w*|pc\w*|bilgisayar\w*|ikisi\w*|her\s*ikisi\w*|hem\s+\w+)(?:\s+(?:ver|olsun|kalsin|gonder|cal|dinle))?\s*$", tq) \
        or re.match(r"^(telefon\w*|bilgisayar\w*|pc\w*)\s+(?:ses|konus)\w*(?:\s+ver)?\s*$", tq)
    if m:
        w = m.group(1)
        h = "telefon" if w.startswith("telefon") else ("ikisi" if w.startswith(("ikisi", "her", "hem")) else "pc")
        ms_hedef_yaz(h)
        ad = {"pc": "bilgisayardan", "telefon": "telefondan", "ikisi": "hem bilgisayardan hem telefondan"}[h]
        ek = ""
        if h != "pc":
            ek = (" Telefon sayfasında 🔊 düğmesine bir kez dokunup sesi etkinleştirin; sayfa kapalıysa ya da etkin değilse bilgisayar konuşmaya devam eder."
                  if not ms_hazir() else " Telefon dinliyor.")
            if not _ms_edge_ok():
                ek += " Not: telefona ses için edge-tts paketi ve internet gerekir; yoksa bilgisayar okur."
        return f"Ses artık {ad} gelecek, {ef}.{ek}"
    if re.match(r"^(?:ses\s+hedefi|ses\s+nerede|sesli\s+cevap\s+durum\w*)\s*$", tq):
        ad = {"pc": "bilgisayar", "telefon": "telefon", "ikisi": "bilgisayar + telefon"}[ms_hedef()]
        return f"Ses hedefi: {ad}, {ef}. Telefon sayfası {'dinliyor' if ms_hazir() else 'dinlemiyor (sayfa kapalı ya da ses etkinleştirilmedi)'}. Değiştirmek için: ses telefona · ses bilgisayara · ses ikisine"
    return None


# ---------- telefon sayfasına kontrol çubuğu ----------
_MS_SAYFA = r"""<style>#msBar{position:fixed;right:8px;bottom:calc(env(safe-area-inset-bottom) + 66px);z-index:58;display:flex;gap:6px;align-items:center;background:rgba(6,16,30,.88);border:1px solid rgba(0,200,255,.35);border-radius:999px;padding:4px 6px;backdrop-filter:blur(6px)}
#msBar button{background:none;border:0;color:#7fe0ff;font-size:15px;line-height:1;padding:6px 8px;border-radius:999px}
#msBar #msH{font-size:12px;font-weight:700;padding:6px 10px;border:1px solid rgba(0,200,255,.45)}
#msBar #msH.warn{border-color:#ffb020;color:#ffb020}</style>
<div id="msBar"><button id="msH">🔊 PC</button><button id="msS" title="Sustur">⏹</button><button id="msR" title="Son cevabı telefondan oku">🔁</button></div>
<script>(function(){
var SIL='data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=';
var au=new Audio(),S={h:'pc',last:-1,ac:false,q:[],cal:false,iptal:0,edge:true};
function K(){try{return localStorage.getItem('jk')||''}catch(e){return ''}}
function api(p,o){o=o||{};o.headers=Object.assign({'X-Key':K()},o.headers||{});return fetch(p,o)}
function post(b){return api('/api/m/ses_ayar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})}
var bH=document.getElementById('msH'),bS=document.getElementById('msS'),bR=document.getElementById('msR');
function ui(){var ad={pc:'🖥 PC',telefon:'📱 TEL',ikisi:'🖥📱 İKİ'}[S.h]||'🖥 PC';
 var uyar=(S.h!=='pc'&&!S.ac);bH.textContent=uyar?'🔊 Etkinleştir':'🔊 '+ad;bH.className=uyar?'warn':''}
function ac(){return new Promise(function(res){try{au.src=SIL;var p=au.play();if(p&&p.then){p.then(function(){S.ac=true;res(true)}).catch(function(){res(false)})}else{S.ac=true;res(true)}}catch(e){res(false)}})}
bH.onclick=function(){
 if(S.h!=='pc'&&!S.ac){ac().then(function(){ui();poll()});return}
 var n={pc:'telefon',telefon:'ikisi',ikisi:'pc'}[S.h]||'pc';
 post({hedef:n}).then(function(r){return r.ok?r.json():null}).then(function(d){if(d){S.h=d.hedef;if(S.h!=='pc'&&!S.ac){return ac()}}}).then(function(){ui();poll()}).catch(function(){})};
bS.onclick=function(){S.q=[];try{au.pause()}catch(e){}S.cal=false;post({e:'sustur'}).catch(function(){})};
bR.onclick=function(){if(!S.ac){ac().then(function(){ui();post({e:'son'}).catch(function(){})});return}post({e:'son'}).catch(function(){})};
function next(){if(S.cal||!S.q.length)return;var it=S.q.shift();S.cal=true;
 api('/api/m/ses_dosya?f='+encodeURIComponent(it.f)).then(function(r){return r.ok?r.blob():null}).then(function(b){
  if(!b){S.cal=false;return next()}
  var u=URL.createObjectURL(b);au.onended=au.onerror=function(){try{URL.revokeObjectURL(u)}catch(e){}S.cal=false;next()};au.src=u;
  var p=au.play();if(p&&p.catch)p.catch(function(){S.cal=false;S.ac=false;ui()})}).catch(function(){S.cal=false;next()})}
var busy=false;
function poll(){if(busy||!K())return;busy=true;
 api('/api/m/ses?since='+S.last+'&ac='+(S.ac?1:0)).then(function(r){return r.ok?r.json():null}).then(function(d){busy=false;if(!d)return;
  S.h=d.hedef;S.edge=d.edge;if(d.dil&&d.dil!==document.documentElement.lang&&!S.rl){S.rl=1;location.reload();return}
  if(d.iptal!==S.iptal){S.iptal=d.iptal;S.q=[];if(S.last>=0){try{au.pause()}catch(e){}S.cal=false}}
  if(S.last<0){S.last=d.last}else{
   d.items.forEach(function(x){if(x.id>S.last){S.last=Math.max(S.last,x.id);if(S.h!=='pc'&&S.ac)S.q.push(x)}});
   if(d.last>S.last&&!d.items.length)S.last=d.last;next()}
  ui()}).catch(function(){busy=false})}
setInterval(poll,1500);setTimeout(poll,600);ui();
})();</script>
"""
for _n in ("MOBIL_HTML", "PHONE_HTML"):
    if _n in globals() and "msBar" not in globals()[_n]:
        globals()[_n] = globals()[_n].replace("</body>", _MS_SAYFA + "</body>", 1)
