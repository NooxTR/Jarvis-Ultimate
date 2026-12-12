# ═══════════════════════════════════════════════════════════════
# HATIRLATICI + TAKVİM + RUTİNLER + ortak arka plan döngüsü (gz_loop)
#  * Hatırlatıcı: "yarın 17:30'da su iç diye hatırlat", "2 saat sonra annemi ara hatırlat", "her sabah 9'da ilaç hatırlat", "cuma 10'da toplantı hatırlat".
#    Kalıcıdır (~/.jarvis/hatirlaticilar.json); Jarvis kapalıyken zamanı geçenler açılınca "kaçırdığın hatırlatma" diye söylenir; ertele destekli.
#  * Takvim: "bu hafta ne var" → hatırlatıcılar + zamanlı görevler.
#  * Rutinler: "rutin kaydet çalışma: unity aç; sabah özeti; ..." sonra "çalışma modu" ya da "rutin çalışma". Adımlar yalnızca zaten var olan,
#    tehlikesiz komutlardır (silici/önemli komutlar ve iç içe rutin kabul edilmez), en çok 8 adım.
#  * gz_dispatch: 134-137 modüllerinin komutlarını tek yerden dağıtır (agent_dispatch en başta çağırır).
# ═══════════════════════════════════════════════════════════════
HZ_FILE = os.path.join(DATA_DIR, "hatirlaticilar.json")
RUTIN_FILE = os.path.join(DATA_DIR, "rutinler.json")
_hz_lock = threading.RLock()
_hz = {"son": None, "rutin_stop": threading.Event(), "rutin_calisan": ""}
_HZ_TR = str.maketrans("çğıöşüÇĞİÖŞÜâîûÂÎÛ", "cgiosuCGIOSUaiuAIU")
_HZ_SAYI = {"bir": 1, "iki": 2, "uc": 3, "dort": 4, "bes": 5, "alti": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10, "onbes": 15, "yirmi": 20, "otuz": 30, "kirk": 40, "elli": 50, "altmis": 60}
_HZ_GUN = {"pazartesi": 0, "sali": 1, "carsamba": 2, "persembe": 3, "cuma": 4, "cumartesi": 5, "pazar": 6}
_HZ_GUN_AD = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
_HZ_GUNRE = "|".join(_HZ_GUN)
_HZ_AY = {"ocak": 1, "subat": 2, "mart": 3, "nisan": 4, "mayis": 5, "haziran": 6, "temmuz": 7, "agustos": 8, "eylul": 9, "ekim": 10, "kasim": 11, "aralik": 12}


def _hz_n(s):
    return str(s).translate(_HZ_TR).lower()


def _hz_oku():
    d = load_json(HZ_FILE, [])
    return [x for x in d if isinstance(x, dict) and x.get("zaman") and x.get("metin")] if isinstance(d, list) else []


def _hz_yaz(d):
    save_json(HZ_FILE, d)


def hatirlatici_parse(q, now=None):
    """Serbest cümleden (zaman, metin, tekrar) çıkarır → (datetime, str, dict|None) ya da (None, hata_metni, None)."""
    now = now or datetime.now()
    n = _hz_n(q)
    kes = []                                           # (başlangıç, bitiş) — metinden çıkarılacak aralıklar
    tekrar, rel, gun_ofs, gun_hafta, saat, dk, parca = None, None, None, None, None, 0, None
    tarih = None

    def bul(rx):
        m_ = re.search(rx, n)
        if m_:
            kes.append(m_.span())
        return m_
    m = bul(r"\bher\s+(" + _HZ_GUNRE + r")\b")
    if m:
        tekrar = {"tip": "haftalik", "gun": _HZ_GUN[m.group(1)]}
    else:
        m = bul(r"\bher\s*(gun|sabah|aksam|ogle|gece)\b")
        if m:
            tekrar = {"tip": "gunluk"}
            parca = m.group(1) if m.group(1) != "gun" else None
    m = bul(r"\b(\d{1,3}|yarim|[a-z]+)\s*(bucuk\s*)?(saniye|sn|dakika|dk|saat|gun|hafta)\s*(?:sonra|icinde)\b")
    if m and not tekrar:
        v = m.group(1)
        sayi = 0.5 if v == "yarim" else (int(v) if v.isdigit() else _HZ_SAYI.get(v))
        if sayi is not None:
            if m.group(2):
                sayi += 0.5
            sec = {"saniye": 1, "sn": 1, "dakika": 60, "dk": 60, "saat": 3600, "gun": 86400, "hafta": 604800}[m.group(3)]
            rel = timedelta(seconds=sayi * sec)
        else:
            kes.pop()
    elif m:
        kes.pop()
    if rel is None:
        mt = bul(r"\b(\d{1,2})\s*(" + "|".join(_HZ_AY) + r")\w*\b")
        if mt:
            tarih = (int(mt.group(1)), _HZ_AY[mt.group(2)])
            m = None
        else:
            m = bul(r"\b(bugun|yarin|obur\s*gun|ertesi\s*gun|haftaya)\b")
        if m:
            gun_ofs = {"bugun": 0, "yarin": 1, "haftaya": 7}.get(m.group(1), 2 if m.group(1).startswith("obur") else 1)
        elif not tekrar and not tarih:
            m = bul(r"\b(" + _HZ_GUNRE + r")\s*(?:gunu|gun)?\b")
            if m:
                gun_hafta = _HZ_GUN[m.group(1)]
        pd = re.search(r"\b(sabah|ogleden\s*sonra|ogle|ikindi|aksam|gece)\b", n)
        if pd and not parca:
            parca = pd.group(1).replace(" ", "")
            kes.append(pd.span())
        for rx in (r"\bsaat\s*(\d{1,2})(?:[:.](\d{2}))?(?:\s*['’]?\s*(?:te|de|ta|da)\b)?", r"\b(\d{1,2})[:.](\d{2})(?:\s*['’]?\s*(?:te|de|ta|da)\b)?", r"\b(\d{1,2})\s*(?:'|’)?\s*(?:te|de|ta|da)\b", r"\b(\d{1,2})\s*(?:buçuk|bucuk)\b"):
            m = bul(rx)
            if m:
                saat = int(m.group(1))
                dk = int(m.group(2)) if m.lastindex and m.lastindex >= 2 and m.group(2) else (30 if "bucuk" in m.group(0) else 0)
                break
        if saat is None and parca is None and not tekrar and gun_ofs is None and gun_hafta is None and not tarih:
            return None, "Ne zaman hatırlatayım? Örnek: 'yarın 17:30'da su iç diye hatırlat' ya da '20 dakika sonra ara diye hatırlat'", None
        if saat is None:
            saat, dk = {"sabah": (9, 0), "ogle": (12, 0), "ikindi": (16, 0), "ogleden sonra": (15, 0), "ogledensonra": (15, 0), "aksam": (19, 0), "gece": (23, 0)}.get(parca or "sabah", (9, 0))
        elif parca in ("aksam", "ogledensonra", "ikindi") and saat < 12:
            saat += 12
        elif parca == "gece" and 6 <= saat < 12:
            saat += 12
        if not (0 <= saat <= 23 and 0 <= dk <= 59):
            return None, "Saat anlaşılamadı", None
    # metin
    metin = str(q)
    for a, b in sorted(set(kes), reverse=True):
        metin = metin[:a] + " " + metin[b:]
    mn = _hz_n(metin)
    for rx in (r"\bhatirlat\w*", r"\bhatirlatici\s*(kur|ekle|olustur)?", r"\balarm\s*kur\w*", r"\b(bana|beni|lutfen|diye|uyar\w*|haber\s*ver\w*|not\s*al)\b", r"\b(saat|de|da|te|ta|icin)\s*$", r"\bki\b[,:]?"):
        for mm in reversed(list(re.finditer(rx, mn))):
            metin = metin[:mm.start()] + " " + metin[mm.end():]
            mn = mn[:mm.start()] + " " * (mm.end() - mm.start()) + mn[mm.end():]
    metin = re.sub(r"\s+", " ", metin).strip(" ,.:;-'\"’")
    metin = metin or "Hatırlatma"
    if rel is not None:
        return now + rel, metin, None
    base = now.replace(hour=saat, minute=dk, second=0, microsecond=0)
    if tarih:
        try:
            when = base.replace(month=tarih[1], day=tarih[0])
            if when <= now:
                when = when.replace(year=when.year + 1)
        except ValueError:
            return None, "Bu tarih geçerli değil", None
    elif gun_ofs is not None:
        when = base + timedelta(days=gun_ofs)
        if gun_ofs == 0 and when <= now:
            return None, "Bugün bu saat geçti — yarın için söyler misiniz", None
    elif gun_hafta is not None:
        when = base + timedelta(days=(gun_hafta - now.weekday()) % 7)
        if when <= now:
            when += timedelta(days=7)
    else:
        when = base
        if tekrar and tekrar["tip"] == "haftalik":
            when = base + timedelta(days=(tekrar["gun"] - now.weekday()) % 7)
        if when <= now:
            when += timedelta(days=7 if (tekrar and tekrar["tip"] == "haftalik") else 1)
    return when, metin, tekrar


def hatirlatici_ekle(when, metin, tekrar=None):
    with _hz_lock:
        d = _hz_oku()
        nid = max([x.get("id", 0) for x in d] + [0]) + 1
        r = {"id": nid, "zaman": when.isoformat(timespec="seconds"), "metin": _clip(re.sub(r"\s+", " ", str(metin)), 200), "tekrar": tekrar, "durum": "bekliyor",
             "olusturma": datetime.now().isoformat(timespec="seconds")}
        d.append(r)
        _hz_yaz(d)
    return r


def _hz_acikla(r):
    try:
        w = datetime.fromisoformat(r["zaman"])
    except Exception:
        return "?"
    t = r.get("tekrar")
    if t and t.get("tip") == "gunluk":
        return f"her gün {w:%H:%M}"
    if t and t.get("tip") == "haftalik":
        return f"her {_HZ_GUN_AD[t.get('gun', 0)]} {w:%H:%M}"
    gun = (w.date() - datetime.now().date()).days
    ad = "bugün" if gun == 0 else "yarın" if gun == 1 else f"{w:%d.%m} {_HZ_GUN_AD[w.weekday()]}"
    return f"{ad} {w:%H:%M}"


def _hz_sonraki(r, now):
    t = r.get("tekrar") or {}
    w = datetime.fromisoformat(r["zaman"])
    adim = timedelta(days=7 if t.get("tip") == "haftalik" else 1)
    while w <= now:
        w += adim
    return w


def hatirlatici_tick(now=None):
    """Zamanı gelen hatırlatıcıları söyler (≈20 sn'de bir). Kaçırılanlar (Jarvis kapalıydı) açılışta bir kez söylenir."""
    now = now or datetime.now()
    due = []
    with _hz_lock:
        d = _hz_oku()
        ch = False
        for r in d:
            if r.get("durum") != "bekliyor":
                continue
            try:
                w = datetime.fromisoformat(r["zaman"])
            except Exception:
                continue
            if w > now:
                continue
            due.append((dict(r), (now - w) > timedelta(minutes=30)))
            ch = True
            if r.get("tekrar"):
                r["zaman"] = _hz_sonraki(r, now).isoformat(timespec="seconds")
            else:
                r["durum"] = "tamam"
                r["tamam_zaman"] = now.isoformat(timespec="seconds")
        if ch:
            _hz_yaz(d)
    for r, gec in due:
        try:
            ef = f"efendim {mem['isim']}" if mem.get("isim") else "efendim"
            txt = (f"Siz yokken kaçırdığınız hatırlatma, {ef}: {r['metin']}" if gec else f"Hatırlatma, {ef}: {r['metin']}")
            _hz["son"] = {"id": r["id"], "metin": r["metin"], "ts": time.time()}
            print(col("⏰ " + txt, "gold"))
            respond(txt + ("" if gec else " (ertelemek için: ertele 10 dakika)"))
            try:
                send_notif("J.A.R.V.I.S · Hatırlatma", _clip(r["metin"], 140))
                _feed_push("jv", "⏰ " + txt, "info")
            except Exception:
                pass
            if "esp_olay_gonder" in globals():
                esp_olay_gonder("hatirlatma", r["metin"])
        except Exception:
            pass
    return len(due)


def _hz_ertele(dk):
    s = _hz["son"]
    if not s or time.time() - s["ts"] > 1800:
        return None
    r = hatirlatici_ekle(datetime.now() + timedelta(minutes=dk), s["metin"])
    return r


def hatirlatici_dispatch(q, tq, ef):
    if re.match(r"^(hatirlaticilar\w*|hatirlatmalar\w*|bekleyen\s+hatirlat\w*|takvim\w*|bu\s+hafta\s+ne\s+var|haftalik\s+program\w*|yaklasan\s+\w+)\b", tq):
        yakin = bool(re.match(r"^(takvim|bu\s+hafta|haftalik|yaklasan)", tq))
        d = [r for r in _hz_oku() if r.get("durum") == "bekliyor"]
        d.sort(key=lambda r: r["zaman"])
        satir = [f"#{r['id']} — {_hz_acikla(r)} — {r['metin']}" for r in d if (not yakin or (datetime.fromisoformat(r["zaman"]) - datetime.now()) <= timedelta(days=7))]
        zs = []
        if yakin:
            try:
                zs = [f"#{j['id']} (zamanlı görev) — {_zam_acikla(j)} — {_clip(j['text'], 60)}" for j in zamanli_yukle()]
            except Exception:
                zs = []
        if not satir and not zs:
            return f"Bekleyen hatırlatıcı yok, {ef}. Örnek: yarın 17:30'da su iç diye hatırlat"
        return (f"{'Önümüzdeki 7 gün' if yakin else 'Hatırlatıcılar'}, {ef}:\n" + "\n".join(satir + zs) + "\n(silmek için: hatırlatıcı sil <no>)")
    m = re.match(r"^(?:hatirlatici|hatirlatma)\s+(?:sil|iptal|kaldir)\w*\s*#?(\d+)", tq)
    if m:
        with _hz_lock:
            d = _hz_oku()
            hedef = [r for r in d if r["id"] == int(m.group(1))]
            if not hedef:
                return f"#{m.group(1)} numaralı hatırlatıcı yok, {ef}."
            _hz_yaz([r for r in d if r["id"] != int(m.group(1))])
        return f"Hatırlatıcı #{m.group(1)} silindi, {ef}: {hedef[0]['metin']}"
    m = re.match(r"^(?:ertele|biraz\s+sonra\s+(?:tekrar\s+)?hatirlat|tekrar\s+hatirlat|sonra\s+hatirlat)\w*\s*(?:(\d{1,3})\s*(dakika|dk|saat))?", tq)
    if m:
        dk = 10
        if m.group(1):
            dk = int(m.group(1)) * (60 if m.group(2) == "saat" else 1)
        r = _hz_ertele(max(1, min(dk, 1440)))
        return (f"Tamam {ef}, {dk} dakika sonra tekrar hatırlatacağım: {r['metin']}" if r else f"Ertelenecek yeni bir hatırlatma yok, {ef}.")
    if re.search(r"\bhatirlat", tq) and not re.match(r"^(hatirlatici|hatirlatma)\s+(sil|iptal)", tq) and not re.match(r"^(hatirlaticilar|hatirlatmalar)", tq):
        when, metin, tekrar = hatirlatici_parse(q)
        if when is None:
            return (metin + f", {ef}.") if metin else None
        r = hatirlatici_ekle(when, metin, tekrar)
        return f"Tamam {ef}: #{r['id']} — {_hz_acikla(r)}: {r['metin']}. Jarvis kapalıysa açıldığında söylerim."
    return None


# ---------- rutinler ----------
def _rutin_oku():
    d = load_json(RUTIN_FILE, {})
    return d if isinstance(d, dict) else {}


def _rutin_tehlikeli(adim):
    t = T(adim)
    if re.match(r"^(rutin\w*|hata\w*\s+(onayla|uygula|geri|sil)|unity\s+(sil|not\s+sil))\b", t):
        return "iç içe rutin ve silici/onay isteyen hata komutları kabul edilmez"
    try:
        if dd_riskli(adim):
            return "silici/önemli bir komut"
    except Exception:
        pass
    if re.search(r"\b(format\w*|bilgisayari\s+kapat|kapat\w*\s+bilgisayar|sifre\w*)\b", t):
        return "tehlikeli bir komut"
    return ""


def rutin_kaydet(ad, adimlar):
    ad = re.sub(r"\s+", " ", ad).strip()[:30]
    if not re.fullmatch(r"[\wçğıöşüÇĞİÖŞÜ ]{2,30}", ad):
        return False, "Rutin adı 2-30 harf/rakam olmalı."
    adimlar = [re.sub(r"\s+", " ", a).strip() for a in adimlar if a.strip()]
    if not (1 <= len(adimlar) <= 8):
        return False, "Rutinde 1-8 adım olmalı."
    for a in adimlar:
        if len(a) > 200:
            return False, "Bir adım çok uzun."
        neden = _rutin_tehlikeli(a)
        if neden:
            return False, f"'{_clip(a, 50)}' adımı olmaz: {neden}."
    d = _rutin_oku()
    yeni = T(ad) not in {T(k) for k in d}
    d[ad] = {"adimlar": adimlar, "ts": int(time.time())}
    save_json(RUTIN_FILE, d)
    return True, ("Rutin kaydedildi" if yeni else "Rutin güncellendi")


def rutin_calistir(ad, ef):
    d = _rutin_oku()
    k = next((x for x in d if T(x) == T(ad)), None)
    if not k:
        return f"'{ad}' adında bir rutin yok, {ef}. 'rutinler' ile bakın."
    if _hz["rutin_calisan"]:
        return f"Zaten '{_hz['rutin_calisan']}' rutini çalışıyor, {ef}. Durdurmak için: rutin dur"
    adimlar = d[k]["adimlar"]
    _hz["rutin_stop"].clear()
    _hz["rutin_calisan"] = k

    def _is():
        try:
            for i, a in enumerate(adimlar, 1):
                if _hz["rutin_stop"].is_set():
                    print(col("(rutin durduruldu)", "dim"))
                    break
                if _rutin_tehlikeli(a):                 # kayıttan sonra yasaklar sıkılaşmış olabilir
                    print(col(f"(rutin adımı atlandı, güvenli değil: {a})", "dim"))
                    continue
                print(col(f"▶ {k} · adım {i}/{len(adimlar)}: {a}", "b"))
                try:
                    process_cmd(a)
                except Exception as e:
                    print(col(f"(adım hatası: {type(e).__name__})", "dim"))
                time.sleep(1.5)
        finally:
            _hz["rutin_calisan"] = ""
    threading.Thread(target=_is, daemon=True).start()
    return f"'{k}' rutini başladı, {ef} ({len(adimlar)} adım): " + " → ".join(_clip(a, 30) for a in adimlar)


def rutin_dispatch(q, tq, ef):
    m = re.match(r"^rutin\s+(?:kaydet|ekle|olustur|tanimla|yaz)\s+([^:=]{2,30})\s*[:=]\s*(.+)$", q.strip(), re.I | re.S)
    if m:
        adimlar = re.split(r"\s*;\s*|\s+ardindan\s+|\s+ardından\s+|\s+sonra\s+", m.group(2))
        ok, msg = rutin_kaydet(m.group(1), adimlar)
        return (f"{msg}, {ef}: '{m.group(1).strip()}'. Çalıştırmak için '{m.group(1).strip()} modu' ya da 'rutin {m.group(1).strip()}' deyin." if ok else f"{msg} {ef}.")
    if re.match(r"^rutin\w*\s+(kaydet|ekle|olustur|tanimla)\b", tq):
        return f"Biçim: rutin kaydet <ad>: <komut1>; <komut2>; ... — örnek: rutin kaydet çalışma: sabah özeti; unity hata, {ef}."
    if re.match(r"^(rutinler|rutinlerim|rutin\s+listesi)\b", tq):
        d = _rutin_oku()
        if not d:
            return f"Kayıtlı rutin yok, {ef}. Örnek: rutin kaydet çalışma: sabah özeti; unity hata"
        return f"Rutinler, {ef}:\n" + "\n".join(f"• {k}: " + " → ".join(_clip(a, 28) for a in v["adimlar"]) for k, v in d.items())
    m = re.match(r"^rutin\s+(?:sil|kaldir)\s+(.+?)(\s+onay)?$", tq)
    if m:
        d = _rutin_oku()
        k = next((x for x in d if T(x) == m.group(1).strip()), None)
        if not k:
            return f"'{m.group(1)}' adında rutin yok, {ef}."
        if not m.group(2):
            return f"'{k}' rutinini silmek geri alınamaz, {ef}. Emin olduğunuzda: rutin sil {m.group(1).strip()} onay"
        d.pop(k)
        save_json(RUTIN_FILE, d)
        return f"'{k}' rutini silindi, {ef}."
    if re.match(r"^rutin\w*\s+(dur|durdur|iptal|bitir)\b", tq):
        if _hz["rutin_calisan"]:
            _hz["rutin_stop"].set()
            return f"Rutin durduruluyor, {ef}."
        return f"Çalışan rutin yok, {ef}."
    d = _rutin_oku()
    if d:
        for k in d:
            kn = re.escape(T(k))
            if re.match(rf"^(?:rutin(?:i|ini)?\s+(?:calistir\s+|baslat\s+)?{kn}|{kn}\s+(?:modu|rutini|modunu|rutinini)(?:\s+(?:calistir|baslat|ac|ac|gec|aktif\s+et))?|{kn}\s+moduna\s+gec)$", tq):
                return rutin_calistir(k, ef)
    return None


# ---------- dağıtıcı + arka plan döngüsü ----------
def gz_dispatch(q, tq, ef):
    for ad in ("hatirlatici_dispatch", "rutin_dispatch", "kontrol_dispatch", "ekran_dispatch", "esp_dispatch", "mobil_dispatch", "ses_dispatch", "gv_dispatch", "hd_dispatch", "gy_dispatch", "tl_dispatch", "ogren2_dispatch"):
        fn = globals().get(ad)
        if fn:
            r = fn(q, tq, ef)
            if r:
                return r
    return None


def gz_loop():
    """Tek arka plan döngüsü (20 sn): hatırlatıcılar, Unity konsolu, günlük kontrol, ESP32 durumu, alışkanlık önerileri."""
    time.sleep(10)
    while True:
        for ad in ("hatirlatici_tick", "unity_hata_tick", "kontrol_tick", "esp_tick", "ogren2_tick", "hd_tick", "gy_tick", "tl_tick"):
            fn = globals().get(ad)
            if fn:
                try:
                    fn()
                except Exception:
                    pass
        time.sleep(20)
