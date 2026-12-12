# ------------------------------------------------------------------
# 10. ADB — TELEFONU BİLGİSAYARDAN KONTROL (görüntü eşleştirme ile tıkla / yaz)
# ------------------------------------------------------------------
TEMPLATE_DIR = os.path.join(DATA_DIR, "sablonlar")
RUTIN_FILE = os.path.join(DATA_DIR, "rutinler.json")
os.makedirs(TEMPLATE_DIR, exist_ok=True)
MATCH_THRESHOLD = float(os.environ.get("JARVIS_THRESHOLD", "0.8"))
ADB = ["adb"]
_auto_lock = threading.Lock()
_auto_cancel = threading.Event()
_TR_ASCII = str.maketrans({"ğ": "g", "Ğ": "G", "ü": "u", "Ü": "U", "ş": "s", "Ş": "S",
                           "ö": "o", "Ö": "O", "ç": "c", "Ç": "C", "ı": "i", "İ": "I"})

ADB_HELP = """ADB bağlı değil. Telefonu bilgisayara bağla:
  A) USB: telefonda Geliştirici seçenekleri → USB hata ayıklama AÇ, kabloyu tak, telefondaki izni onayla.
  B) Kablosuz (aynı Wi-Fi, Android 11+):
     1) Telefon: Geliştirici seçenekleri → Kablosuz hata ayıklama: AÇ
     2) 'Eşleştirme koduyla cihaz eşleştir' → ekrandaki IP:PORT ve KOD ile:   adb eslestir IP:PORT KOD
     3) Kablosuz hata ayıklama ana ekranındaki IP:PORT ile:                    adb baglan IP:PORT
  Sonra 'adb durum' yaz."""

def adb_devices():
    if not have("adb"):
        return None
    rc, out, err, to = run_ex(["adb", "devices"], 12)
    res = []
    for l in out.splitlines()[1:]:
        p = l.split()
        if len(p) >= 2:
            res.append((p[0], p[1]))
    return res

def adb_ready(verbose=True):
    global ADB
    devs = adb_devices()
    if devs is None:
        if verbose:
            print(col("✖ adb yok →  winget install Google.PlatformTools  (sonra PowerShell'i kapatıp aç)", "red"))
        return False
    ok = [d for d, s in devs if s == "device"]
    if ok:
        ADB = ["adb", "-s", ok[0]]
        return True
    if verbose:
        if any(s == "unauthorized" for _, s in devs):
            print(col("✖ ADB yetkisiz: telefondaki 'Hata ayıklamaya izin ver' penceresine İZİN VER de.", "red"))
        else:
            print(col(ADB_HELP, "gold"))
    return False

def _adb(args, timeout=10):
    return run_ex(ADB + args, timeout)

def adb_cli(raw):
    parts = raw.strip().split()
    sub = T(parts[1]) if len(parts) > 1 else "durum"
    if sub in ("eslestir", "pair"):
        if len(parts) < 4 or ":" not in parts[2]:
            print(col("Kullanım: adb eslestir IP:PORT KOD   (örn: adb eslestir 192.168.1.X:37123 123456)", "red"))
            return
        rc, out, err, to = run_ex(["adb", "pair", parts[2], parts[3]], 25)
        print(out or err or ("zaman aşımı" if to else f"rc={rc}"))
    elif sub in ("baglan", "connect"):
        if len(parts) < 3 or ":" not in parts[2]:
            print(col("Kullanım: adb baglan IP:PORT   (örn: adb baglan 192.168.1.X:38951)", "red"))
            return
        rc, out, err, to = run_ex(["adb", "connect", parts[2]], 20)
        print(out or err or ("zaman aşımı" if to else f"rc={rc}"))
    elif sub in ("kes", "disconnect"):
        print(run_ex(["adb", "disconnect"], 10)[1] or "ADB bağlantısı kesildi.")
    else:
        devs = adb_devices()
        if devs is None:
            print(col("✖ adb yok →  winget install Google.PlatformTools  (sonra PowerShell'i kapatıp aç)", "red"))
        elif not devs:
            print(col(ADB_HELP, "gold"))
        else:
            for d, s in devs:
                print(col(f"{'✔' if s == 'device' else '✖'} {d}  [{s}]", "grn" if s == "device" else "red"))
            if not any(s == "device" for _, s in devs):
                adb_ready(True)

def capture_screen():
    if not HAVE_CV:
        return None
    for _ in range(3):
        try:
            r = subprocess.run(ADB + ["exec-out", "screencap", "-p"], capture_output=True, timeout=15, creationflags=CNW)
            if r.stdout and len(r.stdout) > 100:
                img = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)
                if img is not None:
                    return img
        except Exception:
            pass
        time.sleep(0.5)
    return None

def click_coord(x, y):
    rc, out, err, to = _adb(["shell", "input", "tap", str(int(x)), str(int(y))])
    if rc == 0:
        print(col(f"[✓] Tıklandı: X={int(x)}, Y={int(y)}", "grn"))
    else:
        print(col("[!] Tıklama başarısız: " + (err or out or "zaman aşımı"), "red"))
    return rc == 0

def type_text(text):
    clean = text.translate(_TR_ASCII)
    if clean.encode("ascii", "ignore").decode() != clean:
        print(col("[!] Uyarı: ASCII olmayan karakterler (emoji vb.) 'input text' ile yazılamaz, atlandı.", "gold"))
        clean = clean.encode("ascii", "ignore").decode()
    if clean != text:
        print(col(f"[i] Türkçe karakterler sadeleştirildi: '{clean}'", "dim"))
    rc, out, err, to = _adb(["shell", "input", "text", shlex.quote(clean.replace(" ", "%s"))])
    print(col(f"[✓] Yazıldı: {clean}", "grn") if rc == 0 else col("[!] Yazma başarısız: " + (err or out), "red"))
    return rc == 0

def press_key(name):
    k = str(name).upper()
    k = k if k.isdigit() or k.startswith("KEYCODE_") else "KEYCODE_" + k
    rc, *_ = _adb(["shell", "input", "keyevent", k])
    print(col(f"[✓] Tuş: {k}", "grn") if rc == 0 else col(f"[!] Tuş gönderilemedi: {k}", "red"))

def swipe(x1, y1, x2, y2, ms=300):
    _adb(["shell", "input", "swipe"] + [str(int(v)) for v in (x1, y1, x2, y2, ms)])
    print(col(f"[✓] Kaydırıldı: ({x1},{y1}) → ({x2},{y2})", "grn"))

def _sleep(sec):
    end = time.time() + sec
    while time.time() < end and not _auto_cancel.is_set():
        time.sleep(0.1)

def _tpl_path(name):
    for d in (TEMPLATE_DIR, os.getcwd(), os.path.dirname(os.path.abspath(__file__))):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None

_screen_size = [1080, 2460]

def go_to_home():
    """Telefonda bulunduğu klasörden/uygulamadan çıkıp ana ekrana döner (2x HOME)."""
    _adb(["shell", "input", "keyevent", "KEYCODE_HOME"])
    _sleep(0.5)
    _adb(["shell", "input", "keyevent", "KEYCODE_HOME"])
    print(col("[✓] Ana ekrana geçildi.", "grn"))
    _sleep(1)

def swipe_page(direction="L"):
    """L = sonraki sayfa (parmak sola), R = önceki sayfa (parmak sağa)."""
    w, h = _screen_size
    x1, x2 = int(w * 0.833), int(w * 0.185)
    if direction == "R":
        x1, x2 = x2, x1
    _adb(["shell", "input", "touchscreen", "swipe", str(x1), str(int(h * 0.488)), str(x2), str(int(h * 0.488)), "300"])

def _scan_plan(n):
    return [("L", True)] * n + [("R", False)] * n + [("R", True)] * n

def find_and_swipe_until_found(name, action, sayfa=2, kaydir=True, sure=1.5):
    """İkonu mevcut sayfada arar; yoksa sayfaları tarar; bulunca tıklar."""
    print(col(f"[*] '{action}' aranıyor...", "dim"))
    p = _tpl_path(name)
    if not p:
        print(col(f"[!] HATA: '{name}' dosyası bulunamadı! Klasör: {TEMPLATE_DIR}", "red"))
        return False
    tpl = cv2.imread(p, cv2.IMREAD_COLOR)
    if tpl is None:
        print(col(f"[!] HATA: '{p}' okunamadı.", "red"))
        return False
    th, tw = tpl.shape[:2]
    best = [0.0]

    def look(poll):
        end = time.time() + poll
        while not _auto_cancel.is_set():
            screen = capture_screen()
            if screen is None:
                print(col("[!] Ekran görüntüsü alınamadı (ADB bağlı mı?).", "red"))
                return "fail"
            _screen_size[0], _screen_size[1] = screen.shape[1], screen.shape[0]
            if th > screen.shape[0] or tw > screen.shape[1]:
                print(col(f"[!] '{name}' ekrandan büyük — şablonu bu telefonda yeniden kes.", "red"))
                return "fail"
            _, mv, _, ml = cv2.minMaxLoc(cv2.matchTemplate(screen, tpl, cv2.TM_CCOEFF_NORMED))
            best[0] = max(best[0], mv)
            print(col(f"[*] {action} - Eşleşme Oranı: {mv:.2f}", "dim"))
            if mv >= MATCH_THRESHOLD:
                return "ok" if click_coord(ml[0] + tw // 2, ml[1] + th // 2) else "fail"
            if time.time() >= end:
                return "no"
            time.sleep(0.5)
        return "fail"

    r = look(sure if kaydir else max(sure, 6.0))
    if r == "ok":
        return True
    if r == "no" and kaydir:
        plan = _scan_plan(max(1, int(sayfa)))
        for i, (d, chk) in enumerate(plan, 1):
            if _auto_cancel.is_set():
                return False
            print(col(f"[-] {action} ekranda yok, sayfa {'sola' if d == 'L' else 'sağa'} kaydırılıyor... ({i}/{len(plan)})", "dim"))
            swipe_page(d)
            _sleep(1.0)
            if chk:
                r = look(0.0)
                if r == "ok":
                    return True
                if r == "fail":
                    break
    if not _auto_cancel.is_set() and r != "fail":
        print(col(f"[!] {action} hiçbir sayfada bulunamadı (en iyi eşleşme {best[0]:.2f}, eşik {MATCH_THRESHOLD:.2f}).", "red"))
    return False

# ---------- RUTİN MOTORU ----------
BUILTIN_RUTIN = {
    "muzik": {"ad": "Müzik Açma", "adimlar": [
        {"ana_ekran": True},
        {"tikla": "sistem_klasor.png", "ad": "Sistem Klasörü"}, {"bekle": 1},
        {"tikla": "visha_player.png", "ad": "Visha Player"}, {"bekle": 2},
        {"tikla": "muzik_sekmesi.png", "ad": "Müzik Sekmesi", "zorunlu": False}]},
    "whatsapp": {"ad": "WhatsApp Mesaj", "adimlar": [
        {"ana_ekran": True},
        {"tikla": "whatsapp_ikon.png", "ad": "WhatsApp İkonu"}, {"bekle": 2},
        {"tikla": "whatsapp_arama.png", "ad": "Arama Butonu"}, {"bekle": 1},
        {"yaz": "{kisi}"}, {"bekle": 1.5},
        {"tikla": "{kisi_t}_kisi.png", "ad": "Kişi Profili"}, {"bekle": 1},
        {"yaz": "{mesaj}"}, {"bekle": 1},
        {"tikla": "gonder_buton.png", "ad": "Gönder Butonu"}]},
}
RUTIN_ORNEK = {"ornek": {"ad": "Örnek rutin", "adimlar": [
    {"ana_ekran": True},
    {"tikla": "ikon.png", "ad": "Uygulama ikonu", "sayfa": 2, "kaydir": True, "sure": 1.5, "zorunlu": True},
    {"yaz": "{tum}"}, {"tus": "ENTER"},
    {"koordinat": [540, 1200]}, {"kaydir": [540, 1600, 540, 600, 300]}]}}

def load_rutinler():
    r = dict(BUILTIN_RUTIN)
    r.update(load_json(RUTIN_FILE, {}) or {})
    return r

def _fmt(v, ctx):
    if not isinstance(v, str):
        return v
    try:
        return v.format(**ctx)
    except KeyError as e:
        raise RuntimeError(f"rutinde eksik değişken: {e}")

def run_steps(steps, ctx):
    for i, st in enumerate(steps, 1):
        if _auto_cancel.is_set():
            print(col("[!] Rutin iptal edildi.", "gold"))
            return False
        try:
            if "tikla" in st:
                ok = find_and_swipe_until_found(_fmt(st["tikla"], ctx), _fmt(st.get("ad", st["tikla"]), ctx),
                                                int(st.get("sayfa", 2)), bool(st.get("kaydir", True)), float(st.get("sure", 1.5)))
                if not ok and st.get("zorunlu", True):
                    print(col(f"[!] {i}. adım başarısız, rutin durduruldu.", "red"))
                    return False
            elif "ana_ekran" in st:
                go_to_home()
            elif "yaz" in st:
                type_text(_fmt(st["yaz"], ctx))
            elif "bekle" in st:
                _sleep(float(st["bekle"]))
            elif "tus" in st:
                press_key(_fmt(st["tus"], ctx))
            elif "koordinat" in st:
                click_coord(*st["koordinat"])
            elif "kaydir" in st:
                swipe(*st["kaydir"])
        except RuntimeError as e:
            print(col("[!] " + str(e), "red"))
            return False
    return True

def start_routine(key, ctx=None):
    """(başarılı_mı, mesaj). Rutin arka planda çalışır; bitince sesli bildirir."""
    rut = load_rutinler().get(key)
    if not rut:
        return False, f"'{key}' adında rutin yok ('rutin' yazarak listeyi gör)"
    if not HAVE_CV:
        return False, "OpenCV kurulu değil (pip install opencv-python numpy)"
    if _auto_lock.locked():
        return False, "Zaten bir rutin çalışıyor ('rutin iptal' ile durdur)"
    if not adb_ready(True):
        return False, "ADB bağlı değil, kurulum adımları yukarıda"
    _auto_cancel.clear()

    def work():
        with _auto_lock:
            print(col(f"\n--- Jarvis: {rut.get('ad', key)} rutini başlatıldı ---", "b"))
            ok = run_steps(rut["adimlar"], ctx or {})
            msg = f"{rut.get('ad', key)} rutini tamamlandı, efendim." if ok else f"{rut.get('ad', key)} rutini tamamlanamadı, efendim."
            set_resp(msg)
            speak(msg)
    threading.Thread(target=work, daemon=True).start()
    return True, "başlatıldı"

def parse_wp_cmd(q):
    """'brom'a poyro mesaj at' | 'mesaj at brom poyro' | 'whatsapp mesaj brom poyro' -> (kişi, mesaj)"""
    s = q.strip()
    verbs = r"(?:at|gönder|gonder|yolla|yaz)\w*"
    m = re.match(r"^(?:whatsapp\w*\s+)?([^\s'’]+)[’']?(?:ya|ye|na|ne|a|e)\s+(.+?)\s+(?:diye\s+)?mesaj\w*\s+" + verbs + r"\s*$", s, re.I)
    if not m:
        m = re.match(r"^(?:whatsapp\w*\s+)?mesaj\w*\s+" + verbs + r"\s+(\S+)\s+(.+)$", s, re.I)
    if not m:
        m = re.match(r"^whatsapp\w*\s+mesaj\w*\s+(\S+)\s+(.+)$", s, re.I)
    if m:
        return m.group(1).strip(), m.group(2).strip(' "\'')
    return None

def wp_ctx(kisi, mesaj):
    return {"kisi": kisi, "kisi_t": re.sub(r"\W+", "_", T(kisi)), "mesaj": mesaj, "tum": mesaj}

def screenshot_to_templates():
    if not HAVE_CV or not adb_ready(True):
        return None
    img = capture_screen()
    if img is None:
        return None
    p = os.path.join(TEMPLATE_DIR, f"ekran_{int(time.time())}.png")
    cv2.imwrite(p, img)
    return p

def sablon_list():
    names = set()
    for r in load_rutinler().values():
        for st in r["adimlar"]:
            if "tikla" in st and "{" not in st["tikla"]:
                names.add(st["tikla"])
    names.add("{kisi}_kisi.png  (örn. brom_kisi.png)")
    print(col(f"Şablon klasörü: {TEMPLATE_DIR}", "b"))
    for n in sorted(names):
        have_it = "{" in n or _tpl_path(n)
        print(col(f"  {'✔' if have_it else '✖'} {n}", "grn" if have_it else "red"))

def rutin_cli(raw):
    parts = raw.strip().split()
    sub = T(parts[1]) if len(parts) > 1 else ""
    if sub in ("iptal", "dur", "durdur"):
        _auto_cancel.set()
        print(col("Rutin iptal sinyali gönderildi.", "gold"))
    elif sub == "ornek":
        if os.path.exists(RUTIN_FILE):
            print(col(f"Zaten var: {RUTIN_FILE}", "gold"))
        else:
            save_json(RUTIN_FILE, RUTIN_ORNEK)
            print(col(f"Örnek yazıldı: {RUTIN_FILE} — düzenleyip kendi adınla çalıştır.", "grn"))
    elif not sub:
        print(col("── Rutinler ──", "b"))
        for k, r in load_rutinler().items():
            print(f"  {k:<10} {r.get('ad', '')}")
        print(col("Kullanım: rutin <ad> [argümanlar] | rutin whatsapp <kisi> <mesaj> | rutin iptal | rutin ornek", "dim"))
    else:
        key, args = parts[1].lower(), parts[2:]
        if key not in load_rutinler():
            key = T(parts[1])
        ctx = {f"a{i+1}": v for i, v in enumerate(args)}
        ctx["tum"] = " ".join(args)
        if key == "whatsapp":
            if len(args) < 2:
                print(col("Kullanım: rutin whatsapp <kisi> <mesaj>", "red"))
                return
            ctx = wp_ctx(args[0], " ".join(args[1:]))
        ok, msg = start_routine(key, ctx)
        print(col(("✔ " if ok else "✖ ") + msg, "grn" if ok else "red"))

