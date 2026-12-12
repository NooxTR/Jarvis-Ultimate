# ------------------------------------------------------------------
# TELEFON ARAÇLARI (ADB): telefonun konumu, konum gönderme, kontrol, ekran yansıtma
#  * Telefon ADB ile bağlı olmalı ('adb durum'); konum telefonun son bilinen konumudur
# ------------------------------------------------------------------
KISI_FILE = os.path.join(DATA_DIR, "kisiler.json")
PHONE_APPS = {"whatsapp": "com.whatsapp", "youtube": "com.google.android.youtube", "instagram": "com.instagram.android",
              "spotify": "com.spotify.music", "chrome": "com.android.chrome", "harita": "com.google.android.apps.maps",
              "maps": "com.google.android.apps.maps", "telegram": "org.telegram.messenger", "tiktok": "com.zhiliaoapp.musically",
              "netflix": "com.netflix.mediaclient", "gmail": "com.google.android.gm"}


def _norm_num(n):
    d = re.sub(r"[^\d+]", "", n or "")
    if d.startswith("+"):
        d = d
    elif d.startswith("00"):
        d = "+" + d[2:]
    elif d.startswith("0") and len(d) == 11:
        d = "+90" + d[1:]
    elif d.startswith("5") and len(d) == 10:
        d = "+90" + d
    elif d.startswith("90") and len(d) == 12:
        d = "+" + d
    return d if re.fullmatch(r"\+?\d{7,15}", d) else ""


def kisi_bul(word):
    """Ad ('brom', "brom'a", 'broma') veya ham numara → (ad, numara, kayıtlı_mı) ya da None."""
    w = T(word or "").strip()
    n = _norm_num(w)
    if n:
        return (w, n, False)
    k = load_json(KISI_FILE, {})
    cands = []
    if re.search(r"['’]", w):
        cands.append(re.split(r"['’]", w)[0])
    w = re.sub(r"['’`]", "", w)
    cands.append(w)
    for suf in ("ya", "ye", "na", "ne", "a", "e"):
        if w.endswith(suf) and len(w) > len(suf) + 1:
            cands.append(w[:-len(suf)])
    for c in cands:
        if c in k:
            return (c, k[c], True)
    return None


def _adres(la, lo):
    try:
        req = urllib.request.Request(
            f"https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat={la}&lon={lo}&zoom=18&accept-language=tr",
            headers={"User-Agent": "JarvisPC/1.0 (kisisel kullanim)"})
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read().decode("utf-8")).get("display_name")
    except Exception:
        return None


def phone_location(retry=True):
    """Telefonun son bilinen konumu (ADB / dumpsys) → ({lat, lon, acc, prov}, hata)."""
    if not adb_ready(False):
        return None, "Telefon ADB'ye bağlı değil ('adb durum' yazın)."

    def dump():
        rc, out, err, to = _adb(["shell", "dumpsys", "location"], 20)
        c = []
        for m in re.finditer(r"Location\[(\w+)\s+(-?\d+\.\d+),\s*(-?\d+\.\d+)([^\]]*)\]", out or ""):
            prov, la, lo, rest = m.groups()
            la, lo = float(la), float(lo)
            if abs(la) < 0.01 and abs(lo) < 0.01:
                continue
            acc = re.search(r"h?Acc=([\d.]+)", rest)
            c.append((prov, la, lo, float(acc.group(1)) if acc else None))
        return c

    c = dump()
    if not c and retry:   # konum önbelleği boşsa Haritalar'ı açıp yeni bir konum al
        _adb(["shell", "monkey", "-p", "com.google.android.apps.maps", "-c", "android.intent.category.LAUNCHER", "1"], 10)
        time.sleep(8)
        c = dump()
    if not c:
        return None, "Telefonun konumunu alamadım. Telefonda Konum açık mı? Haritalar'ı açıp tekrar deneyin."
    order = {"fused": 0, "gps": 1, "network": 2}
    c.sort(key=lambda x: (order.get(x[0], 9), x[3] if x[3] is not None else 9e9))
    prov, la, lo, acc = c[0]
    return {"lat": la, "lon": lo, "acc": acc, "prov": prov}, None


def _maps_link(loc):
    return f"https://maps.google.com/?q={loc['lat']:.6f},{loc['lon']:.6f}"


def phone_location_cmd(ef):
    print(col("📍 Telefonun konumu alınıyor...", "b"))
    loc, err = phone_location()
    if not loc:
        return err
    threading.Thread(target=open_url, args=(_maps_link(loc),), daemon=True).start()
    ad = _adres(loc["lat"], loc["lon"])
    s = f"Telefonunuzun son bilinen konumu, {ef}: {loc['lat']:.5f}, {loc['lon']:.5f}"
    if loc["acc"]:
        s += f" (yaklaşık ±{int(loc['acc'])} m)"
    if ad:
        s += f"\nAdres: {ad}"
    return s + "\nHaritada açıyorum. (Telefon şu an başka yerdeyse ve konum eskiyse hata payı olabilir.)"


def _wake_phone():
    _adb(["shell", "input", "keyevent", "224"])
    _adb(["shell", "wm", "dismiss-keyguard"])
    time.sleep(0.8)


def _ui_tap(labels, timeout=14):
    """Telefon ekranında bu yazıya/açıklamaya sahip düğmeyi bulup dokunur (uiautomator)."""
    import xml.etree.ElementTree as ET
    want = {T(x) for x in labels}
    end = time.time() + timeout
    while time.time() < end:
        time.sleep(1.6)
        _adb(["shell", "uiautomator", "dump", "/sdcard/jv_ui.xml"], 15)
        try:
            r = subprocess.run(ADB + ["exec-out", "cat", "/sdcard/jv_ui.xml"], capture_output=True, timeout=15, creationflags=CNW)
            root = ET.fromstring(r.stdout)
        except Exception:
            continue
        for n in root.iter("node"):
            if T((n.get("content-desc") or n.get("text") or "")).strip() in want:
                b = re.findall(r"\d+", n.get("bounds", ""))
                if len(b) == 4:
                    click_coord((int(b[0]) + int(b[2])) // 2, (int(b[1]) + int(b[3])) // 2)
                    return True
    return False


def phone_send_location(kisi_word, via_sms, ef):
    k = kisi_bul(kisi_word)
    if not k:
        nm = re.split(r"['’]", kisi_word)[0]
        return f"'{nm}' kayıtlı değil, {ef}. Önce ekleyin:  kişi ekle {nm} 05xx xxx xx xx"
    ad, num, known = k
    print(col(f"📍 Konum alınıyor, {ad} kişisine gönderilecek...", "b"))
    loc, err = phone_location()
    if not loc:
        return err
    link = _maps_link(loc)
    _wake_phone()
    if via_sms:
        rc, o, e, to = _adb(["shell", "am", "start", "-a", "android.intent.action.SENDTO", "-d", shlex.quote("sms:" + num),
                             "--es", "sms_body", shlex.quote("Konumum: " + link)], 15)
        sends = ("gönder", "send", "sms gönder", "send sms")
    else:
        url = "https://wa.me/" + num.lstrip("+") + "?text=" + urllib.parse.quote("📍 Konumum: " + link)
        rc, o, e, to = _adb(["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", shlex.quote(url)], 15)
        sends = ("gönder", "send")
    if rc != 0:
        return f"Telefonda mesaj ekranı açılamadı, {ef}: {e or o or 'zaman aşımı'}"
    via = "SMS" if via_sms else "WhatsApp"
    if not known:
        return (f"{via} mesajı hazırlandı, {ef}, ama bu numara kayıtlı kişilerde olmadığı için kendiliğinden göndermedim. "
                f"Telefonda Gönder'e dokunun. (Kaydetmek için: kişi ekle ad numara)")
    if _ui_tap(sends, 14):
        return f"Konumunuz {ad} kişisine {via} ile gönderildi, {ef}. {link}"
    return f"{via} mesajı hazır, {ef}, ama Gönder düğmesini bulamadım. Telefonda Gönder'e dokunun (ekran kilitli olabilir)."


def phone_control(t, ef):
    """'telefonda ...' komutları. Eşleşme yoksa None."""
    def anyw(*ws):
        return any(w in t for w in ws)

    def need_adb():
        return None if adb_ready(False) else f"Telefon ADB'ye bağlı değil, {ef}. 'adb durum' yazın."

    if anyw("yansit", "scrcpy") or (anyw("ekran") and anyw("goster", "kontrol")):
        if not have("scrcpy"):
            return f"Ekran yansıtma için scrcpy gerekli, {ef}. Kurulum: winget install Genymobile.scrcpy (sonra terminali kapatıp açın)."
        e = need_adb()
        if e:
            return e
        subprocess.Popen(["scrcpy", "--stay-awake"] + (["-s", ADB[2]] if len(ADB) > 2 else []), creationflags=CNW)
        return f"Telefon ekranı bilgisayara yansıtılıyor, {ef}. Pencerede fareyle ve klavyeyle telefonu kontrol edebilirsiniz."
    if anyw("bul", "kayip", "caldi") and not anyw("konum"):
        threading.Thread(target=open_url, args=("https://www.google.com/android/find",), daemon=True).start()
        return (f"Google 'Cihazımı Bul' sayfasını açıyorum, {ef}. Telefonunuz internetteyse nerede olursa olsun "
                f"konumunu gösterir, sesli çaldırır ve kilitleyebilirsiniz (Google hesabınızla giriş gerekir).")
    if anyw("konum", "nerede", "neredesin"):
        return phone_location_cmd(ef)
    e = need_adb()
    if e:
        return e
    if anyw("pil", "sarj", "batarya", "bilgi", "model"):
        rc, out, err, to = _adb(["shell", "dumpsys", "battery"], 10)
        lv = re.search(r"level:\s*(\d+)", out or "")
        ch = re.search(r"status:\s*(\d+)", out or "")
        model = run(ADB + ["shell", "getprop", "ro.product.model"]) or "?"
        andr = run(ADB + ["shell", "getprop", "ro.build.version.release"]) or "?"
        s = f"Telefon: {model}, Android {andr}"
        if lv:
            s += f", pil %{lv.group(1)}" + (" (şarj oluyor)" if ch and ch.group(1) == "2" else "")
        return s + f", {ef}."
    if anyw("kilidi ac", "uyandir", "ekrani ac", "ekrani yak"):
        _wake_phone()
        rc, out, err, to = _adb(["shell", "wm", "size"], 8)
        m = re.search(r"(\d+)x(\d+)", out or "")
        if m:
            w, h = int(m.group(1)), int(m.group(2))
            _adb(["shell", "input", "swipe", str(w // 2), str(int(h * .8)), str(w // 2), str(int(h * .25)), "300"])
        return f"Telefonun ekranı açıldı, {ef}. PIN/desen/parmak izi varsa elle açmanız gerekir."
    for words, key, msg in (
            (("kilitle", "ekrani kapat"), 26, "Telefon kilitlendi"), (("ana ekran",), 3, "Ana ekrana dönüldü"),
            (("geri",), 4, "Geri gidildi"), (("son uygulama",), 187, "Son uygulamalar açıldı"),
            (("ses artir", "sesi artir", "sesi ac", "sesi yukselt"), 24, "Ses artırıldı"),
            (("ses azalt", "sesi azalt", "sesi kis"), 25, "Ses azaltıldı"), (("sessize", "sesi kapat"), 164, "Telefon sessize alındı"),
            (("duraklat", "oynat", "muzigi durdur"), 85, "Oynat/duraklat gönderildi"), (("sonraki sarki", "sonraki"), 87, "Sonraki parça"),
            (("onceki sarki", "onceki"), 88, "Önceki parça"), (("aramayi kapat", "aramayi bitir", "telefonu kapat"), 6, "Arama sonlandırıldı")):
        if anyw(*words):
            _adb(["shell", "input", "keyevent", str(key)])
            return f"{msg}, {ef}."
    if anyw("kamera"):
        _wake_phone()
        _adb(["shell", "am", "start", "-a", "android.media.action.STILL_IMAGE_CAMERA"])
        return f"Telefonda kamera açıldı, {ef}."
    if anyw("ayarlar"):
        _wake_phone()
        _adb(["shell", "am", "start", "-a", "android.settings.SETTINGS"])
        return f"Telefonda ayarlar açıldı, {ef}."
    if re.search(r"\b(ara|arayin|araya)\b", t):
        for tok in t.split():
            k = kisi_bul(tok) if tok not in ("telefondan", "telefonu", "telefon", "ara", "arayin") else None
            if k:
                _wake_phone()
                _adb(["shell", "am", "start", "-a", "android.intent.action.CALL", "-d", "tel:" + k[1]])
                return f"{k[0]} aranıyor, {ef}."
        return f"Aranacak kişiyi bulamadım, {ef}. Kayıtlı bir ad ya da numara söyleyin (kişi ekle ad numara)."
    if anyw("ac", "baslat"):
        for name, pkg in PHONE_APPS.items():
            if name in t:
                _wake_phone()
                _adb(["shell", "monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1"], 10)
                return f"Telefonda {name} açıldı, {ef}."
    return None


def phone_tools_dispatch(q, tq, ef):
    """Kişi yönetimi, konum gönderme ve 'telefon ...' komutları. Eşleşme yoksa None."""
    t = tq
    m = re.match(r"^kisi\w*\s+ekle\s+(\S+)\s+(.+)$", t)
    if m:
        num = _norm_num(m.group(2))
        if not num:
            return f"Numara anlaşılamadı, {ef}. Örnek: kişi ekle brom 0532 123 45 67"
        k = load_json(KISI_FILE, {})
        k[re.sub(r"['’`]", "", m.group(1))] = num
        save_json(KISI_FILE, k)
        return f"{m.group(1)} kaydedildi, {ef}: {num}"
    if re.match(r"^kisi\w*\s+(goster|listele|liste)\b", t) or t in ("kisilerim", "kisi listesi"):
        k = load_json(KISI_FILE, {})
        return ("Kayıtlı kişiler:\n" + "\n".join(f"• {a}: {n}" for a, n in k.items())) if k else f"Kayıtlı kişi yok, {ef}. 'kişi ekle ad numara' ile ekleyin."
    m = re.match(r"^kisi\w*\s+sil\s+(\S+)$", t)
    if m:
        k = load_json(KISI_FILE, {})
        if k.pop(m.group(1), None) is None:
            return f"'{m.group(1)}' kayıtlı değil, {ef}."
        save_json(KISI_FILE, k)
        return f"{m.group(1)} silindi, {ef}."
    verbs = r"(?:gonder|at|yolla|paylas)\w*"
    sms = bool(re.search(r"\bsms\b", t))
    t2 = re.sub(r"^(?:whatsapp\w*|wp|sms)\s+", "", t)
    m = re.match(r"^(\S+)\s+(?:su anki\s+|guncel\s+)?konum\w*\s+(?:sms\s+)?" + verbs, t2) \
        or re.match(r"^(?:su anki\s+)?konum\w*\s+" + verbs + r"\s+(?:sms\s+)?(\S+)", t2)
    if m and not m.group(1).startswith(("telefon", "bana", "benim", "konum")):
        return phone_send_location(m.group(1), sms, ef)
    if re.search(r"\btelefon\w*", t) or "scrcpy" in t:
        return phone_control(t, ef)
    return None


