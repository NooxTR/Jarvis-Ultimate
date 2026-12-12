# ------------------------------------------------------------------
# 7. HESAP MAKİNESİ (güvenli)
# ------------------------------------------------------------------
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Mod: operator.mod, ast.Pow: operator.pow, ast.FloorDiv: operator.floordiv,
        ast.USub: operator.neg, ast.UAdd: operator.pos}
_FUNCS = {"sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan, "log": math.log,
          "abs": abs, "round": round}
_CONST = {"pi": math.pi, "e": math.e}

def safe_eval(expr):
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.Name) and n.id in _CONST:
            return _CONST[n.id]
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _FUNCS:
            return _FUNCS[n.func.id](*[ev(a) for a in n.args])
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            l, r = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and abs(r) > 1000:
                raise ValueError("çok büyük")
            return _OPS[type(n.op)](l, r)
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("güvensiz ifade")
    return ev(ast.parse(expr.strip(), mode="eval"))

def num(x):
    if isinstance(x, float):
        if x.is_integer() and abs(x) < 1e15:
            return str(int(x))
        return ("%.10f" % x).rstrip("0").rstrip(".")
    return str(x)

def fix8(x):
    return re.sub(r"\.?0+$", "", "%.8f" % x)

# ------------------------------------------------------------------
# 8. SİSTEM MONİTÖRÜ (psutil)
# ------------------------------------------------------------------
_net = {"t": 0, "ok": False, "ip": "-"}

def get_battery():
    """Dizüstüyse pil bilgisi, masaüstüyse None."""
    if psutil:
        try:
            b = psutil.sensors_battery()
            if b:
                return {"percentage": int(b.percent), "status": "CHARGING" if b.power_plugged else "DISCHARGING",
                        "temperature": None, "plugged": "PLUGGED" if b.power_plugged else "UNPLUGGED"}
        except Exception:
            pass
    return None

def net_info():
    now = time.time()
    if now - _net["t"] < 8:
        return _net
    try:
        socket.create_connection(("1.1.1.1", 53), 1.5).close()
        ok = True
    except Exception:
        ok = False
    ip = "-"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
    except Exception:
        pass
    _net.update(t=now, ok=ok, ip=ip)
    return _net

def sysmon_data():
    d = {}
    b = get_battery()
    d["bat"] = {"pct": b["percentage"], "chg": b["status"] == "CHARGING", "temp": None} if b else None
    n = net_info()
    d["net"] = {"ok": n["ok"], "ip": n["ip"]}
    try:
        du = shutil.disk_usage(HOME)
        d["disk"] = {"used": round(du.used / 2**30, 2), "total": round(du.total / 2**30, 1)}
    except Exception:
        d["disk"] = None
    d["mem"], d["cpu"], d["up"], d["load"] = None, None, None, None
    if psutil:
        try:
            vm = psutil.virtual_memory()
            d["mem"] = {"used": int((vm.total - vm.available) / 2**20), "total": int(vm.total / 2**20)}
            d["cpu"] = round(psutil.cpu_percent(interval=0.2))
            d["up"] = int(time.time() - psutil.boot_time())
        except Exception:
            pass
    d["dev"] = f"{platform.system()} {platform.release()} {platform.machine()} / {os.cpu_count()} çekirdek / Python {platform.python_version()}"
    return d

def bar(pct, w=20):
    pct = max(0, min(100, int(pct)))
    f = int(w * pct / 100)
    return "█" * f + "░" * (w - f)

def _lvl(p, inv=False):
    p = 100 - p if inv else p
    return "grn" if p < 60 else "gold" if p < 85 else "red"

def sysmon_snapshot():
    d = sysmon_data()
    L = []
    b = d["bat"]
    if b:
        L.append(col(f"PİL      %{b['pct']:<3} {bar(b['pct'])}  {'⚡ Şarj oluyor' if b['chg'] else '🔋 Şarj değil'}",
                     _lvl(b["pct"], inv=True)))
    else:
        L.append(col("PİL      yok (masaüstü bilgisayar — fişe bağlı)", "dim"))
    if d["cpu"] is not None:
        L.append(col(f"İŞLEMCİ  %{d['cpu']:<3} {bar(d['cpu'])}", _lvl(d["cpu"])))
    if d["mem"]:
        p = d["mem"]["used"] / d["mem"]["total"] * 100
        L.append(col(f"BELLEK   {d['mem']['used']} / {d['mem']['total']} MB  {bar(p)}", _lvl(p)))
    if d["disk"]:
        p = d["disk"]["used"] / d["disk"]["total"] * 100
        L.append(col(f"DEPOLAMA {d['disk']['used']} / {d['disk']['total']} GB  {bar(p)}", _lvl(p)))
    L.append(col(f"AĞ       {'Çevrimiçi' if d['net']['ok'] else 'Çevrimdışı'}  IP: {d['net']['ip']}",
                 "grn" if d["net"]["ok"] else "red"))
    if d["up"] is not None:
        u = d["up"]
        L.append(f"AÇIK     {u // 3600} sa {u % 3600 // 60} dk")
    L.append(f"CİHAZ    {d['dev']}")
    if not psutil:
        L.append(col("İPUCU    İşlemci/bellek için:  pip install psutil", "gold"))
    return L

def open_sysmon(live=True):
    if not live:
        print(col("── 📊 SİSTEM MONİTÖRÜ ──", "b"))
        print("\n".join(sysmon_snapshot()))
        return
    try:
        while True:
            lines = sysmon_snapshot()
            sys.stdout.write("\033[H\033[J" + col("── 📊 SİSTEM MONİTÖRÜ (çıkış: Ctrl+C) ──", "b") + "\n" + "\n".join(lines) + "\n")
            sys.stdout.flush()
            time.sleep(1.5)
    except KeyboardInterrupt:
        print()

_SYS_PAGE = """<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1,user-scalable=no"><title>J.A.R.V.I.S MONITOR</title>
<style>
body{margin:0;background:#000a15;color:#00d4ff;font-family:monospace;padding:12px}
h1{letter-spacing:6px;font-size:1rem;text-align:center;text-shadow:0 0 14px #0cf;margin:6px 0 14px}
.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;max-width:760px;margin:auto}
.c{border:1px solid rgba(0,210,255,.3);border-radius:10px;padding:12px;background:rgba(0,150,255,.05);box-shadow:0 0 14px rgba(0,200,255,.15)}
.t{font-size:.65rem;opacity:.65;letter-spacing:2px}.v{font-size:1.5rem;margin:6px 0;color:#fff}.s{font-size:.7rem;opacity:.75}
.b{height:6px;background:rgba(0,210,255,.15);border-radius:3px;overflow:hidden}.b i{display:block;height:100%;width:0;background:#00d4ff;transition:width .6s}
.w{grid-column:1/-1}
</style></head><body><h1>J.A.R.V.I.S — SİSTEM MONİTÖRÜ</h1><div class=g id=g></div>
<script>
const cards={bat:'PİL',cpu:'İŞLEMCİ',mem:'BELLEK',disk:'DEPOLAMA',net:'AĞ',up:'AÇIK KALMA',dev:'CİHAZ'};
const g=document.getElementById('g');
for(const k in cards){g.insertAdjacentHTML('beforeend',`<div class="c ${k=='dev'?'w':''}"><div class=t>${cards[k]}</div><div class=v id=v_${k}>-</div><div class=b><i id=b_${k}></i></div><div class=s id=s_${k}></div></div>`)}
function set(k,v,p,s){document.getElementById('v_'+k).textContent=v;const b=document.getElementById('b_'+k);
 if(p==null){b.parentNode.style.display='none'}else{b.parentNode.style.display='';b.style.width=Math.max(0,Math.min(100,p))+'%';
 const bad=(k=='bat')?(100-p):p;b.style.background=bad<60?'#00e676':bad<85?'#ffc107':'#ff3d3d'}
 document.getElementById('s_'+k).textContent=s||''}
async function tick(){try{const d=await (await fetch('/api/sys')).json();
 d.bat?set('bat','%'+d.bat.pct,d.bat.pct,d.bat.chg?'⚡ şarj oluyor':'şarj değil'):set('bat','YOK',null,'masaüstü bilgisayar');
 d.cpu!=null?set('cpu','%'+d.cpu,d.cpu,''):set('cpu','—',null,'pip install psutil');
 d.mem?set('mem',d.mem.used+' MB',d.mem.used/d.mem.total*100,'toplam '+d.mem.total+' MB'):set('mem','—',null);
 d.disk?set('disk',d.disk.used+' GB',d.disk.used/d.disk.total*100,'toplam '+d.disk.total+' GB'):set('disk','—',null);
 set('net',d.net.ok?'ÇEVRİMİÇİ':'ÇEVRİMDIŞI',null,'IP '+d.net.ip);
 d.up!=null?set('up',Math.floor(d.up/3600)+' sa '+Math.floor(d.up%3600/60)+' dk',null):set('up','—',null);
 set('dev',d.dev,null)}catch(e){}}
tick();setInterval(tick,2000);
</script></body></html>"""

class SysWeb:
    def __init__(self):
        self.httpd, self.port = None, 8767

    def start(self):
        if self.httpd:
            return self.port

        class Hd(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def do_GET(self):
                p = self.path.split("?")[0]
                if p == "/api/sys":
                    body, ct, code = json.dumps(sysmon_data()).encode(), "application/json", 200
                elif p == "/":
                    body, ct, code = _SYS_PAGE.encode("utf-8"), "text/html; charset=utf-8", 200
                else:
                    body, ct, code = b"yok", "text/plain", 404
                try:
                    self.send_response(code)
                    self.send_header("Content-Type", ct)
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    self.wfile.write(body)
                except Exception:
                    pass

        for port in range(8767, 8773):
            try:
                self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), Hd)
                self.httpd.daemon_threads = True
                self.port = port
                threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
                return port
            except OSError:
                continue
        return None

    def stop(self):
        if self.httpd:
            threading.Thread(target=self.httpd.shutdown, daemon=True).start()
            self.httpd = None
            return True
        return False

sys_web = SysWeb()

def open_sysmon_web():
    print(col("── 📊 SİSTEM MONİTÖRÜ ──", "b"))
    print("\n".join(sysmon_snapshot()))
    port = sys_web.start()
    if not port:
        print(col("✖ Monitör paneli için boş port yok.", "red"))
        return
    url = f"http://127.0.0.1:{port}"
    print(col(f"✔ Canlı panel → {url}  (kapatmak için: monitor kapat)", "grn"))
    threading.Thread(target=open_url, args=(url,), daemon=True).start()

# ------------------------------------------------------------------
# 9. UYGULAMA AÇMA (Windows)
# ------------------------------------------------------------------
# (takma adlar, Windows hedefi [exe / protokol / "cmd:komut"], web yedeği)
APP_DEFS = [
    (["whatsapp", "vatsap", "wp"], "whatsapp:", "https://web.whatsapp.com"),
    (["instagram", "insta", "ig"], None, "https://instagram.com"),
    (["youtube", "yt", "yutub"], None, "https://youtube.com"),
    (["youtube music", "yt music"], None, "https://music.youtube.com"),
    (["spotify", "muzik"], "spotify:", "https://open.spotify.com"),
    (["telegram"], "tg:", "https://web.telegram.org"),
    (["tiktok", "tik tok"], None, "https://tiktok.com"),
    (["twitter", "x", "eks"], None, "https://x.com"),
    (["facebook", "fb", "feysbuk"], None, "https://facebook.com"),
    (["discord"], "discord:", "https://discord.com/app"),
    (["reddit"], None, "https://reddit.com"),
    (["netflix"], None, "https://netflix.com"),
    (["twitch"], None, "https://twitch.tv"),
    (["linkedin"], None, "https://linkedin.com"),
    (["pinterest"], None, "https://pinterest.com"),
    (["chrome", "krom", "tarayici", "internet"], "chrome", "https://google.com"),
    (["edge", "microsoft edge"], "msedge", "https://google.com"),
    (["firefox"], "firefox", "https://google.com"),
    (["google", "gugil"], None, "https://google.com"),
    (["gmail", "eposta", "e posta", "mail"], None, "https://mail.google.com"),
    (["drive", "google drive"], None, "https://drive.google.com"),
    (["google maps", "maps"], None, "https://maps.google.com"),
    (["takvim", "calendar"], None, "https://calendar.google.com"),
    (["cevirmen", "translate", "google translate"], None, "https://translate.google.com"),
    (["hesap makinesi", "hesap makinasi", "calculator"], "calc", None),
    (["not defteri", "notepad"], "notepad", None),
    (["paint", "boya"], "mspaint", None),
    (["gorev yoneticisi", "task manager"], "taskmgr", None),
    (["dosyalar", "dosya yoneticisi", "explorer", "dosya gezgini"], "explorer", None),
    (["cmd", "komut istemi"], "cmd", None),
    (["powershell"], "powershell", None),
    (["kontrol paneli"], "control", None),
    (["vscode", "vs code", "visual studio code", "kod"], "cmd:code", None),
    (["word"], "winword", None),
    (["excel"], "excel", None),
    (["powerpoint"], "powerpnt", None),
    (["minecraft", "mc", "maynkraft"], "minecraft:", None),
    (["roblox"], "roblox:", None),
    (["steam"], "steam:", "https://store.steampowered.com"),
    (["amazon"], None, "https://amazon.com.tr"),
    (["trendyol"], None, "https://trendyol.com"),
    (["hepsiburada"], None, "https://hepsiburada.com"),
    (["e devlet", "edevlet"], None, "https://turkiye.gov.tr"),
    (["capcut"], None, "https://capcut.com"),
    # Windows yerleşik uygulamalar (URI protokolleri)
    (["saat uygulamasi", "clock", "alarmlar ve saat"], "ms-clock:", None),
    (["fotograflar", "photos", "foto uygulamasi"], "ms-photos:", None),
    (["kesme araci", "snipping tool", "ekran alintisi", "ekran alinti", "screen snip"], "ms-screenclip:", None),
    (["magaza", "microsoft store", "store"], "ms-windows-store:", None),
    (["windows guvenligi", "defender", "windows defender", "antivirus"], "windowsdefender:", None),
    (["posta", "outlook mail", "mail uygulamasi"], "outlookmail:", None),
    (["filmler ve tv", "movies"], "mswindowsvideo:", None),
    (["haberler", "news"], "bingnews:", None),
    (["bildirim merkezi", "action center"], "ms-actioncenter:", None),
    (["xbox"], "xbox:", None),
    # oyun / iletişim / üretkenlik (protokol; yüklü değilse web yedeği)
    (["epic games", "epic", "epik"], "com.epicgames.launcher:", "https://store.epicgames.com"),
    (["zoom"], "zoommtg:", "https://zoom.us"),
    (["slack"], "slack:", "https://slack.com"),
    (["teams", "microsoft teams"], "msteams:", "https://teams.microsoft.com"),
    (["skype"], "skype:", None),
    (["onenote"], "onenote:", None),
    (["obsidian"], "obsidian:", None),
    (["notion"], "notion:", "https://notion.so"),
    (["figma"], "figma:", "https://figma.com"),
    (["vlc"], "vlc", None),
    (["obs", "obs studio"], "obs64", None),
    (["terminal", "windows terminal"], "cmd:wt", None),
    # Windows araçları
    (["kayit defteri", "regedit"], "regedit", None),
    (["aygit yoneticisi", "device manager"], "devmgmt.msc", None),
    (["disk yonetimi", "disk management"], "diskmgmt.msc", None),
    (["hizmetler", "services"], "services.msc", None),
    (["kaynak izleyicisi", "resource monitor"], "resmon", None),
    (["sistem bilgisi", "system information"], "msinfo32", None),
    (["dxdiag", "directx tanilama"], "dxdiag", None),
    (["ekran klavyesi", "on screen keyboard"], "osk", None),
    (["buyutec", "magnifier"], "magnify", None),
    # web siteleri
    (["github", "git hub"], None, "https://github.com"),
    (["chatgpt", "chat gpt"], None, "https://chatgpt.com"),
    (["claude", "klod"], None, "https://claude.ai"),
    (["stackoverflow", "stack overflow"], None, "https://stackoverflow.com"),
    (["wikipedia", "vikipedi"], None, "https://tr.wikipedia.org"),
    (["google fotograflar", "google photos"], None, "https://photos.google.com"),
]
SETTINGS = [
    (["ayarlar", "ayar", "settings"], "ms-settings:"),
    (["wifi", "wi fi", "kablosuz"], "ms-settings:network-wifi"),
    (["bluetooth", "blutut"], "ms-settings:bluetooth"),
    (["ekran ayarlari", "parlaklik ayarlari"], "ms-settings:display"),
    (["ses ayarlari"], "ms-settings:sound"),
    (["pil ayarlari", "batarya ayarlari", "pil tasarrufu"], "ms-settings:batterysaver"),
    (["konum ayarlari"], "ms-settings:privacy-location"),
    (["uygulama ayarlari"], "ms-settings:appsfeatures"),
    (["depolama ayarlari"], "ms-settings:storagesense"),
    (["ucak modu", "ucus modu"], "ms-settings:network-airplanemode"),
    (["kamera ayarlari", "kamera izni"], "ms-settings:privacy-webcam"),
    (["mikrofon ayarlari", "mikrofon izni"], "ms-settings:privacy-microphone"),
    (["erisilebilirlik"], "ms-settings:easeofaccess"),
    (["gelistirici secenekleri"], "ms-settings:developers"),
    (["guncelleme ayarlari", "windows update", "guncellemeler"], "ms-settings:windowsupdate"),
    (["varsayilan uygulamalar"], "ms-settings:defaultapps"),
    (["baslangic uygulamalari", "startup apps"], "ms-settings:startupapps"),
    (["gece isigi", "night light"], "ms-settings:nightlight"),
    (["yazicilar", "yazici ayarlari"], "ms-settings:printers"),
    (["fare ayarlari", "mouse ayarlari"], "ms-settings:mousetouchpad"),
    (["kisisellestirme"], "ms-settings:personalization"),
    (["arka plan ayarlari", "duvar kagidi"], "ms-settings:personalization-background"),
    (["tema ayarlari", "temalar"], "ms-settings:themes"),
    (["hesap ayarlari", "hesabim"], "ms-settings:yourinfo"),
    (["dil ayarlari", "bolge ayarlari"], "ms-settings:regionlanguage"),
    (["tarih saat ayarlari", "saat ayarlari"], "ms-settings:dateandtime"),
    (["vpn ayarlari", "vpn"], "ms-settings:network-vpn"),
    (["mobil hotspot", "hotspot"], "ms-settings:network-mobilehotspot"),
    (["oyun modu"], "ms-settings:gaming-gamemode"),
    (["bildirim ayarlari"], "ms-settings:notifications"),
    (["guc ve uyku", "uyku ayarlari"], "ms-settings:powersleep"),
    (["hakkinda", "bilgisayar hakkinda"], "ms-settings:about"),
]

def _known_folders():
    h = HOME
    return [
        (["indirilenler", "indirmeler", "downloads"], "shell:Downloads"),
        (["belgeler", "dokumanlar", "documents"], "shell:Personal"),
        (["masaustu", "desktop"], "shell:Desktop"),
        (["resimler", "pictures", "resim klasoru"], "shell:My Pictures"),
        (["muzik klasoru", "music folder"], "shell:My Music"),
        (["videolar", "videos", "video klasoru"], "shell:My Video"),
        (["geri donusum kutusu", "cop kutusu", "recycle bin"], "shell:RecycleBinFolder"),
        (["bu bilgisayar", "this pc", "my computer"], "shell:MyComputerFolder"),
        (["baslangic klasoru", "startup folder"], "shell:Startup"),
        (["appdata", "uygulama verileri"], "shell:AppData"),
        (["temp", "gecici dosyalar"], os.environ.get("TEMP", h)),
        (["kullanici klasoru", "home folder", "ana klasor"], h),
        (["jarvis klasoru", "jarvis data"], DATA_DIR),
    ]

_ALIAS = {}
for _al, _tg, _url in APP_DEFS:
    for _a in _al:
        _ALIAS[T(_a)] = ("app", _al[0].title(), _tg, _url)
for _al, _act in SETTINGS:
    for _a in _al:
        _ALIAS[T(_a)] = ("set", _al[0].title() + (" ayarları" if "ayar" not in _al[0] else ""), _act, None)
for _al, _tg in _known_folders():
    for _a in _al:
        _ALIAS[T(_a)] = ("folder", _al[0].title(), _tg, None)

_OPEN = {"ac", "acar", "acsana", "acalim", "acin", "acarmisin", "baslat", "calistir", "open", "launch", "girelim", "gir"}
_FILL = {"uygulamasini", "uygulamayi", "uygulamasi", "uygulama", "uygulamasina", "bana", "lutfen", "jarvis", "bi", "bir",
         "su", "misin", "mi", "mu", "hadi", "ya", "sunu", "artik", "simdi", "bakalim",
         "the", "an", "my", "please", "me", "folder", "klasoru", "klasor", "klasorunu", "app", "application",
         "program", "programi", "up", "for"}
_OPEN |= {"acarsin", "acarsan", "acabilir", "acabilirmisin", "acayim", "acsin", "aciver", "acivermisin", "acmani", "acip",
          "acmak", "acma", "baslatir", "baslatsana", "baslatabilir", "calistirir", "calistirsana", "calistirabilir", "girer"}
_FILL |= {"tamam", "ok", "sey", "bunu", "acaba", "musun", "muyum", "hemen", "yani", "lutfen", "olur", "mu", "bakar"}
_SET_WORDS = ("ayarlari", "ayarlarini", "ayarlar", "ayar", "ayarini")

# ---- yüklü uygulama dizini: Başlat menüsü (.lnk) + Get-StartApps (Store dahil) ----
_DYN = {}
_DYN_LOCK = threading.Lock()
DYN_FILE = os.path.join(DATA_DIR, "apps.json")

def load_dyn_cache():
    try:
        with open(DYN_FILE, encoding="utf-8") as f:
            data = json.load(f)
        with _DYN_LOCK:
            _DYN.update({k: tuple(v) for k, v in data.items()})
    except Exception:
        pass

_DESK_REAL = []     # PowerShell'den bulunan gerçek masaüstü klasörü (OneDrive/Türkçe ad dahil)
_dyn_built = [0.0]
_SKIP_APP = re.compile(r"uninstall|kald[ıi]r|readme|license|yard[ıi]m|\bhelp\b|\bkaldırma\b", re.I)

def _desktop_dirs():
    ds = [os.path.join(HOME, "Desktop"), os.path.join(HOME, "Masaüstü"),
          os.path.join(os.environ.get("PUBLIC", r"C:\Users\Public"), "Desktop")]
    for env in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        base = os.environ.get(env)
        if base:
            ds += [os.path.join(base, "Desktop"), os.path.join(base, "Masaüstü")]
    ds += [os.path.join(HOME, "OneDrive", "Desktop"), os.path.join(HOME, "OneDrive", "Masaüstü")] + list(_DESK_REAL)
    out = []
    for d in ds:
        if d and os.path.isdir(d) and d not in out:
            out.append(d)
    return out

def _scan_dir(root, depth, found, desktop=False):
    try:
        for dp, dns, fs in os.walk(root):
            if dp[len(root):].count(os.sep) >= depth:
                dns[:] = []
            for fn in fs:
                stem, ext = os.path.splitext(fn)
                ext = ext.lower()
                if ext not in (".lnk", ".url") and not (desktop and ext == ".exe"):
                    continue
                if _SKIP_APP.search(stem):
                    continue
                found[T(stem)] = (stem, os.path.join(dp, fn))
    except Exception:
        pass

def _scan_launchers():
    """Başlat menüsü + MASAÜSTÜ kısayolları (.lnk/.url/.exe). PowerShell gerektirmez, hızlıdır."""
    found = {}
    sm = ("Microsoft", "Windows", "Start Menu", "Programs")
    for root in (os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), *sm),
                 os.path.join(os.environ.get("APPDATA", ""), *sm)):
        _scan_dir(root, 6, found)
    for d in _desktop_dirs():
        _scan_dir(d, 2, found, desktop=True)
    return found

def _dyn_save():
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with _DYN_LOCK:
            data = dict(_DYN)
        with open(DYN_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    except Exception:
        pass

def app_rescan_quick():
    """Yeni eklenen kısayolları (özellikle masaüstü) hemen görür; yeni bulunan sayısını döndürür."""
    f = _scan_launchers()
    with _DYN_LOCK:
        new = [k for k in f if k not in _DYN]
        _DYN.update(f)
    if new:
        _dyn_save()
    return len(new)

def build_dyn_apps():
    """Bilgisayarda yüklü her uygulamayı bulur: Başlat menüsü, MASAÜSTÜ, Microsoft Store (Get-StartApps)."""
    found = {}
    if IS_WIN:
        try:
            rc, out, err, to = ps_run("[Environment]::GetFolderPath('Desktop'); [Environment]::GetFolderPath('CommonDesktopDirectory')", 10)
            _DESK_REAL[:] = [x.strip() for x in (out or "").splitlines() if x.strip()]
        except Exception:
            pass
    found.update(_scan_launchers())
    if IS_WIN:
        try:
            rc, out, err, to = ps_run("Get-StartApps | ConvertTo-Json -Compress", 25)
            data = json.loads(out) if out else []
            if isinstance(data, dict):
                data = [data]
            for d in data:
                nm, aid = d.get("Name"), d.get("AppID")
                if nm and aid and T(nm) not in found:
                    found[T(nm)] = (nm, "shell:AppsFolder\\" + aid)
        except Exception:
            pass
    if found:
        with _DYN_LOCK:
            _DYN.clear()
            _DYN.update(found)
        _dyn_save()
    _dyn_built[0] = time.time()
    return len(_DYN)

# ---- esnek eşleştirme: kısmi ad, yakın yazım, Türkçe ek, noktalama ('mine' → Minecraft Launcher) ----
def _app_tokens(s):
    return re.findall(r"[a-z0-9]+", T(s))

def _tok_score(qt, kt):
    if qt == kt:
        return 1.0
    if len(qt) >= 3 and kt.startswith(qt):
        return 0.93
    if len(kt) >= 4 and qt.startswith(kt):
        return 0.9                       # discordu → discord
    if len(qt) >= 4 and len(kt) >= 4:
        r = difflib.SequenceMatcher(None, qt, kt).ratio()
        if r >= 0.75:
            return r * 0.95              # minekraft → minecraft
    return 0.0

def _app_score(q, key):
    qt, kt = _app_tokens(q), _app_tokens(key)
    if not qt or not kt:
        return 0.0
    per = []
    used = set()
    for a in qt:
        best, bi = 0.0, -1
        for i, b in enumerate(kt):
            sc = _tok_score(a, b)
            if sc > best:
                best, bi = sc, i
        per.append(best)
        if bi >= 0:
            used.add(bi)
    base = sum(per) / len(per)
    if any(x == 0 for x in per):
        base *= 0.5
    base *= 0.85 + 0.15 * (len(used) / len(kt))
    whole = difflib.SequenceMatcher(None, "".join(qt), "".join(kt)).ratio() * 0.95 if len("".join(qt)) >= 4 else 0.0
    return max(base, whole)

def app_find(c, limit=3, floor=0.45):
    """Adayları en iyiden başlayarak döndürür: [(skor, ('dyn'|...), ad, hedef, url)]"""
    res = []
    with _DYN_LOCK:
        dyn = list(_DYN.items())
    for key, (nm, tg) in dyn:
        sc = _app_score(c, key)
        if sc >= floor:
            res.append((sc, ("dyn", nm, tg, None), len(key)))
    for key, al in _ALIAS.items():
        if al[0] == "set":
            continue                 # Windows ayarları yalnızca tam adla açılır ('oyun' → Oyun Modu ayarları olmasın)
        sc = _app_score(c, key)
        if sc >= floor:
            res.append((sc + 0.02, al, len(key)))
    res.sort(key=lambda x: (-x[0], x[2]))
    out, names = [], set()
    for sc, app, _ in res:
        if T(app[1]) in names:
            continue
        names.add(T(app[1]))
        out.append((sc, app))
        if len(out) >= limit:
            break
    return out

def _dyn_lookup(c):
    if len(c) < 3 or not _DYN:
        return None
    best, bk = 0.0, None
    with _DYN_LOCK:
        items = list(_DYN.items())
    for key, v in items:
        sc = _app_score(c, key)
        if sc > best or (sc == best and bk and len(key) < len(bk)):
            best, bk = sc, key
    return _DYN[bk] if bk and best >= 0.72 else None

_CLOSE = {"kapat", "kapatir", "kapatsana", "kapatin", "sonlandir", "close", "quit"}
_PROC_DEFS = [
    (["chrome", "krom"], ["chrome"]), (["edge", "microsoft edge"], ["msedge"]), (["firefox"], ["firefox"]),
    (["discord"], ["Discord"]), (["spotify"], ["Spotify"]), (["steam"], ["steam"]),
    (["vscode", "vs code", "visual studio code", "kod"], ["Code"]), (["not defteri", "notepad"], ["notepad"]),
    (["hesap makinesi", "hesap makinasi", "calculator"], ["CalculatorApp", "Calculator", "calc"]),
    (["paint", "boya"], ["mspaint"]), (["word"], ["WINWORD"]), (["excel"], ["EXCEL"]), (["powerpoint"], ["POWERPNT"]),
    (["whatsapp"], ["WhatsApp"]), (["telegram"], ["Telegram"]), (["vlc"], ["vlc"]), (["obs", "obs studio"], ["obs64"]),
    (["zoom"], ["Zoom"]), (["teams", "microsoft teams"], ["ms-teams", "Teams"]), (["slack"], ["slack"]),
    (["gorev yoneticisi", "task manager"], ["Taskmgr"]), (["photos", "fotograflar"], ["Microsoft.Photos"]),
]
_PROC = {}
for _al, _pn in _PROC_DEFS:
    for _a in _al:
        _PROC[T(_a)] = (_al[0].title(), _pn)

def parse_close_cmd(q):
    """'chrome kapat', 'discordu kapat', 'close spotify' → (görünen ad, süreç adları) veya None."""
    tq = re.sub(r"['’]\w+", "", T(q))
    toks = re.findall(r"[a-z0-9\.]+", tq)
    if not any(t in _CLOSE for t in toks):
        return None
    rest = [t for t in toks if t not in _CLOSE and t not in _FILL and t not in ("pencereyi", "pencere", "window")]
    if not rest or len(rest) > 3:
        return None
    key = " ".join(rest)
    if key in _PROC:
        return _PROC[key]
    if len(key) >= 4:
        m = difflib.get_close_matches(key, list(_PROC), n=1, cutoff=0.8)
        if m:
            return _PROC[m[0]]
        r = _dyn_lookup(key)
        if r:
            return (r[0], [re.sub(r"[^A-Za-z0-9]", "", r[0])])
    return None

def close_app(names):
    """Pencereli süreçleri nazikçe kapatır (CloseMainWindow; kaydedilmemiş iş için sorar). Kapatılan sayıyı döner."""
    names = [re.sub(r"[^A-Za-z0-9._-]", "", n) for n in names if n]
    if not names or not IS_WIN:
        return 0
    arr = ",".join("'" + n + "'" for n in names)
    ps = ("$c=0;foreach($x in @(" + arr + ")){Get-Process -Name $x -ErrorAction SilentlyContinue|"
          "Where-Object{$_.MainWindowHandle -ne 0}|ForEach-Object{if($_.CloseMainWindow()){$c++}}};$c")
    try:
        rc, out, err, to = ps_run(ps, 15)
        return int((out or "0").strip().splitlines()[-1])
    except Exception:
        return 0

def _hotkey(*vks):
    """Windows tuş kombinasyonu gönderir (Win+D masaüstü, Alt+Tab pencere değiştir...)."""
    if not IS_WIN:
        return False
    try:
        import ctypes
        u = ctypes.windll.user32
        for v in vks:
            u.keybd_event(v, 0, 0, 0)
        for v in reversed(vks):
            u.keybd_event(v, 0, 2, 0)
        return True
    except Exception:
        return False

def take_pc_screenshot():
    """Ana ekranın görüntüsünü Resimler\\Jarvis klasörüne PNG olarak kaydeder."""
    if not IS_WIN:
        return None
    pics = os.path.join(HOME, "Pictures", "Jarvis")
    try:
        os.makedirs(pics, exist_ok=True)
    except Exception:
        return None
    path = os.path.join(pics, "ekran_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".png")
    ps = ("Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
          "$b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds;"
          "$bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height;"
          "$g=[System.Drawing.Graphics]::FromImage($bmp);"
          "$g.CopyFromScreen($b.Location,[System.Drawing.Point]::Empty,$b.Size);"
          "$bmp.Save('" + path.replace("'", "''") + "');$g.Dispose();$bmp.Dispose()")
    try:
        ps_run(ps, 20)
    except Exception:
        return None
    return path if os.path.exists(path) else None

def _news_titles(n=5):
    try:
        import xml.etree.ElementTree as ET
        req = urllib.request.Request("https://news.google.com/rss?hl=tr&gl=TR&ceid=TR:tr", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            root = ET.fromstring(r.read())
        out = []
        for it in root.iter("item"):
            t = (it.findtext("title") or "").rsplit(" - ", 1)[0].strip()
            if t:
                out.append(t)
            if len(out) >= n:
                break
        return out
    except Exception:
        return []

def _set_theme(dark):
    if not IS_WIN:
        return False
    v = "0" if dark else "1"
    base = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
    try:
        for k in ("AppsUseLightTheme", "SystemUsesLightTheme"):
            subprocess.run(["reg", "add", base, "/v", k, "/t", "REG_DWORD", "/d", v, "/f"],
                           capture_output=True, creationflags=CNW, timeout=10)
        return True
    except Exception:
        return False

def _power(action):
    """kapat / yeniden / uyut — kapat ve yeniden 30 sn gecikmeli, iptal edilebilir."""
    if not IS_WIN:
        return False
    try:
        if action == "off":
            subprocess.run(["shutdown", "/s", "/t", "30"], creationflags=CNW, timeout=10)
        elif action == "restart":
            subprocess.run(["shutdown", "/r", "/t", "30"], creationflags=CNW, timeout=10)
        elif action == "cancel":
            subprocess.run(["shutdown", "/a"], creationflags=CNW, timeout=10)
        elif action == "sleep":
            subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], creationflags=CNW)
        return True
    except Exception:
        return False

def _type_text(txt):
    """Metni panoya koyup Ctrl+V ile aktif pencereye yazar (Türkçe karakter sorunu olmaz)."""
    if not copy_clip(txt):
        return False
    time.sleep(0.3)
    return _hotkey(0x11, 0x56)

def _clip_text():
    if not IS_WIN:
        return ""
    try:
        rc, out, err, to = ps_run("Get-Clipboard -Raw", 8)
        return (out or "").strip()
    except Exception:
        return ""

def _app_rest(q):
    """Cümleden uygulama adı adaylarını (kalan sözcükler) çıkarır; açma fiili yoksa None."""
    tq = re.sub(r"['’]\w+", "", T(q))
    if "telegram" in tq and "uygulama" not in tq:
        return None            # 'telegram ac' = MC kontrol paneli
    toks = re.findall(r"[a-z0-9\.]+", tq)
    if not any(t in _OPEN for t in toks):
        return None
    rest = [t for t in toks if t not in _OPEN and t not in _FILL]
    return rest if rest and len(rest) <= 6 else None

def _app_best(rest):
    """Sözcük pencerelerini dener (fazladan söz varsa bile adı bulur) → (skor, uygulama, alternatifler)."""
    best, alts = (0.0, None), []
    for i in range(len(rest)):
        for j in range(i + 1, min(len(rest), i + 4) + 1):
            c = " ".join(rest[i:j])
            if len(c) < 2:
                continue
            f = app_find(c, 3)
            if f and f[0][0] + 0.01 * (j - i) > best[0]:
                best = (f[0][0] + 0.01 * (j - i), f[0][1])
                alts = [a for _, a in f[1:] if f[0][0] - _ < 0.05] if len(f) > 1 else []
                alts = [a for sc, a in f[1:] if f[0][0] - sc < 0.05]
    return best[0], best[1], alts

def parse_app_cmd(q):
    rest = _app_rest(q)
    if not rest:
        return None
    cands = [" ".join(rest)]
    stripped = [t for t in rest if t not in _SET_WORDS]
    if stripped and stripped != rest:
        cands.append(" ".join(stripped))
    for c in cands:
        if c in _ALIAS:
            return _ALIAS[c]
    for attempt in range(2):
        sc, app, alts = _app_best(rest)
        if app and sc >= 0.72:
            if alts:
                print(col("(benzer: " + ", ".join(a[1] for a in alts) + ")", "dim"))
            return app
        if attempt == 0 and app_rescan_quick() == 0:
            break                    # yeni kısayol yoksa tekrar deneme
    return None

def app_suggest(q):
    """Tam eşleşme yoksa 'şunlardan biri mi?' önerisi (yoksa None)."""
    rest = _app_rest(q)
    if not rest:
        return None
    seen, names = set(), []
    for i in range(len(rest)):
        for j in range(i + 1, min(len(rest), i + 3) + 1):
            for sc, app in app_find(" ".join(rest[i:j]), 3, floor=0.45):
                if sc < 0.72 and app[1] not in seen:
                    seen.add(app[1])
                    names.append((sc, app[1]))
    names.sort(reverse=True)
    return [n for _, n in names[:3]] or None

def launch_app(app, ef):
    kind, name, target, url = app
    if kind == "folder":
        try:
            os.startfile(target) if IS_WIN else subprocess.Popen(["xdg-open", target])
            return f"{name} klasörü açılıyor, {ef}."
        except Exception:
            return f"{name} klasörü açılamadı, {ef}."
    if kind == "dyn":
        try:
            if target.startswith("shell:AppsFolder"):
                subprocess.Popen(["explorer.exe", target], creationflags=CNW)
            else:
                os.startfile(target)
            return f"{name} açılıyor, {ef}."
        except Exception:
            return f"{name} açılamadı, {ef}."
    if target:
        try:
            if target.startswith("cmd:"):
                if have(target[4:].split()[0]):
                    subprocess.Popen(target[4:], shell=True, creationflags=CNW)
                    return f"{name} açılıyor, {ef}."
            elif IS_WIN:
                os.startfile(target)
                return f"{name} açılıyor, {ef}."
            else:
                subprocess.Popen(["xdg-open", target])
                return f"{name} açılıyor, {ef}."
        except Exception:
            pass
    if url:
        open_url(url)
        return f"{name} bu bilgisayarda bulunamadı, web sürümü açılıyor, {ef}." if target else f"{name} açılıyor, {ef}."
    return f"{name} açılamadı, {ef}. Yüklü olmayabilir."

def app_list():
    return ", ".join(sorted({v[1] for v in _ALIAS.values()}))

# ===================== YAZIM HATASI TOLERANSI =====================
# bilgi/sohbet sözcükleri: yazım düzeltmesinin HEDEFİ olamaz ("napıyon"→"napolyon", "naber"→"haber" gibi saçma sonuçlar çıkmasın)
_AC_YASAK = {"napolyon", "haber", "haberler", "hitler", "newton", "einstein", "tarkan", "ataturk"}
TERM_CMDS = ["yardim", "temizle", "cikis", "monitor", "sifre", "sistem", "status", "normal",
             "hesap", "calc", "oku", "alarm", "kamera", "hud", "rutin", "sablon"]
_VOCAB_ORIG, _VOCAB_N = {}, set()

def build_vocab():
    """H() çağrılarındaki tüm anahtar kelimelerden sözlük çıkarır (yazım düzeltmesi için)."""
    global _VOCAB_COLLECT
    _VOCAB_COLLECT = set()
    try:
        local_answer("xqzvk")
    except Exception:
        pass
    phrases, _VOCAB_COLLECT = _VOCAB_COLLECT, None
    phrases = list(phrases) + TERM_CMDS + [a for al, _, _ in APP_DEFS for a in al] + [a for al, _ in SETTINGS for a in al]
    for ph in phrases:
        for tok in re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]{4,}", ph):
            _VOCAB_ORIG.setdefault(T(tok), tok)
    _VOCAB_N.update(_VOCAB_ORIG)

def autocorrect(q):
    """Sözlükte olmayan kelimeleri en yakın bilinen kelimeyle değiştirir. Değişiklik yoksa None."""
    if not _VOCAB_N:
        return None
    toks = q.split()
    if len(toks) > 4:                                           # yazım hatalı KOMUT kısadır; uzun cümlede kelime değiştirmek sohbeti bozar
        return None
    out, changed = [], False
    lst = list(_VOCAB_N)
    for tok in toks:
        core = re.sub(r"^\W+|\W+$", "", tok)
        n = T(core)
        if len(n) < 5 or not n.isalpha() or n in _VOCAB_N:       # 4 harfli kelimeler ("naber"→"haber", "ben"→"ben") düzeltilmez
            out.append(tok)
            continue
        m = [x for x in difflib.get_close_matches(n, lst, n=3, cutoff=0.86)
             if x[0] == n[0] and abs(len(x) - len(n)) <= 1 and x not in _AC_YASAK
             and not x.startswith(n) and not n.startswith(x)]
        if m:
            out.append(tok.replace(core, _VOCAB_ORIG[m[0]]))
            changed = True
        else:
            out.append(tok)
    return " ".join(out) if changed else None

