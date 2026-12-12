# ------------------------------------------------------------------
# ZAMANLANMIŞ GÖREVLER + SABAH ÖZETİ
#  * "her sabah 9'da yapay zekâ haberlerini araştır", "her pazartesi 10:00 rapor hazırla", "yarın 14:00'te ...",
#    "zamanla: 2 saatte bir dolar kaç", "45 dakika sonra ..." gibi cümleleri anlar. Jarvis AÇIKKEN çalışır.
#  * Jarvis kapalıyken kaçan görev, 3 saat içinde açılırsa tek sefer yakalanır.
#  * Sabah özeti: tarih, hava, notlar, biten görevler, bugünkü zamanlı görevler.
# ------------------------------------------------------------------
ZAMAN_FILE = os.path.join(DATA_DIR, "zamanli.json")
_zam_lock = threading.Lock()
_ZGUN = {"pazartesi": 0, "sali": 1, "carsamba": 2, "persembe": 3, "cuma": 4, "cumartesi": 5, "pazar": 6}
_ZGUN_AD = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
_ZAY_AD = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
_ZPOD = {"sabah": (9, 0), "ogle": (12, 0), "oglen": (12, 0), "aksam": (19, 0), "gece": (23, 0)}
_ZOZET = re.compile(r"^(?:sabah\s+|gunluk\s+|gunun\s+)?(?:ozet|ozeti)\b")


def zamanli_yukle():
    d = load_json(ZAMAN_FILE, [])
    return [j for j in d if isinstance(j, dict) and j.get("id") and j.get("text")] if isinstance(d, list) else []


def _zam_kaydet(jobs):
    save_json(ZAMAN_FILE, jobs)


def _zam_acikla(j):
    t = j.get("tip")
    if t == "gunluk":
        return f"her gün {j['saat']}"
    if t == "haftalik":
        g = j.get("gunler") or []
        if g == [0, 1, 2, 3, 4]:
            return f"hafta içi her gün {j['saat']}"
        return "her " + ", ".join(_ZGUN_AD[x] for x in g) + f" {j['saat']}"
    if t == "aralik":
        dk = j["dk"]
        return f"her {dk // 60} saatte bir" if dk % 60 == 0 and dk >= 60 else f"her {dk} dakikada bir"
    if t == "bir_kez":
        try:
            return datetime.fromisoformat(j["zaman"]).strftime("%d.%m.%Y %H:%M") + " (bir kez)"
        except Exception:
            return "bir kez"
    return "?"


def zamanli_parse(q, now=None):
    """Cümleden (zamanlama sözlüğü, görev metni) çıkarır; anlaşılmazsa (None, hata/None)."""
    now = now or datetime.now()
    tq = T(q)
    src = q if len(q) == len(tq) else tq
    s = tq
    off = 0
    m0 = re.match(r"^\s*(?:zamanli\s+gorev|zamanla|planla)\b\s*[:,\-]?\s*", s)
    explicit = bool(m0)
    if m0:
        off = m0.end()
    rest = s[off:]
    sch = {}
    pod = None
    mdays = re.match(r"^(hafta\s+ici\s+her\s+gun|her\s+hafta\s+ici)\b\s*", rest)
    mweek = re.match(r"^her\s+(pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar)\b\s*", rest)
    mint = re.match(r"^(?:her\s+)?(\d{1,3})\s*(dakika|dk|saat)(?:da|de|te|ta)?\s+bir\b\s*", rest)
    mday = re.match(r"^her\s+(gun|sabah|aksam|ogle|oglen|gece)\b\s*", rest)
    monce = re.match(r"^(yarin|bugun)\b\s*", rest)
    mafter = re.match(r"^(\d{1,3})\s*(dakika|dk|saat)\s+sonra\b\s*", rest)
    if mdays:
        sch = {"tip": "haftalik", "gunler": [0, 1, 2, 3, 4]}
        rest = rest[mdays.end():]
    elif mweek:
        sch = {"tip": "haftalik", "gunler": [_ZGUN[mweek.group(1)]]}
        rest = rest[mweek.end():]
    elif mint and (explicit or rest.startswith("her")):
        n = int(mint.group(1)) * (60 if mint.group(2) == "saat" else 1)
        if n < 5:
            return None, "En sık 5 dakikada bir zamanlayabilirim."
        sch = {"tip": "aralik", "dk": min(n, 7 * 24 * 60)}
        rest = rest[mint.end():]
    elif mday:
        sch = {"tip": "gunluk"}
        if mday.group(1) in _ZPOD:
            pod = mday.group(1)
        rest = rest[mday.end():]
    elif monce:
        sch = {"tip": "bir_kez", "_gun": monce.group(1)}
        rest = rest[monce.end():]
    elif mafter and explicit:
        n = int(mafter.group(1)) * (60 if mafter.group(2) == "saat" else 1)
        sch = {"tip": "bir_kez", "zaman": (now + timedelta(minutes=max(1, n))).replace(second=0, microsecond=0).isoformat(timespec="minutes")}
        rest = rest[mafter.end():]
    elif explicit:
        return None, "Zamanı anlayamadım. Örnek: zamanla: her sabah 9'da yapay zeka haberlerini araştır"
    else:
        return None, None
    hh = mm = None
    for _ in range(4):
        mp = re.match(r"^(sabah|aksam|ogle|oglen|gece)\b\s*", rest)
        if mp:
            pod = mp.group(1)
            rest = rest[mp.end():]
            continue
        mt = re.match(r"^saat\b\s*", rest)
        if mt:
            rest = rest[mt.end():]
            continue
        mt = re.match(r"^(\d{1,2})\s*[:.]\s*(\d{2})\s*(?:'|’)?(?:da|de|ta|te)?\b\s*", rest)
        if mt:
            hh, mm = int(mt.group(1)), int(mt.group(2))
            rest = rest[mt.end():]
            continue
        mt = re.match(r"^(\d{1,2})\s*(?:'|’)?(?:da|de|ta|te)\b\s*", rest)
        if mt:
            hh, mm = int(mt.group(1)), 0
            rest = rest[mt.end():]
            continue
        break
    if sch["tip"] in ("gunluk", "haftalik", "bir_kez") and sch.get("zaman") is None:
        if hh is None:
            hh, mm = _ZPOD.get(pod, (9, 0))
        elif pod in ("aksam", "gece") and hh < 12:
            hh += 12
        if not (0 <= hh <= 23 and 0 <= mm <= 59):
            return None, "Saat geçersiz görünüyor (00:00–23:59)."
        sch["saat"] = f"{hh:02d}:{mm:02d}"
        if sch["tip"] == "bir_kez":
            base = now + (timedelta(days=1) if sch.pop("_gun") == "yarin" else timedelta())
            when = base.replace(hour=hh, minute=mm, second=0, microsecond=0)
            if when <= now:
                when += timedelta(days=1)
            sch["zaman"] = when.isoformat(timespec="minutes")
    off2 = len(tq) - len(rest)
    text = re.sub(r"^[\s,:;\-]+|(?<=\s)(?:ve|ile)\s*$", "", src[off2:]).strip(" ,:;-")
    text = re.sub(r"^(?:bana\s+)?(?:su|şu)\s+", "", text, flags=re.I) if False else text
    if len(text) < 3:
        return None, "Ne yapılacağını da söyleyin. Örnek: her sabah 9'da yapay zeka haberlerini araştır"
    return sch, text


def zamanli_ekle(sch, text):
    with _zam_lock:
        jobs = zamanli_yukle()
        nid = max([j["id"] for j in jobs] + [0]) + 1
        job = dict(sch, id=nid, text=text[:1500], olusturma=datetime.now().isoformat(timespec="seconds"),
                   son=datetime.now().isoformat(timespec="seconds"), ozet=bool(_ZOZET.match(T(text))))
        jobs.append(job)
        _zam_kaydet(jobs)
    return job


def _zam_slot(j, now):
    h, m_ = map(int, j["saat"].split(":"))
    return now.replace(hour=h, minute=m_, second=0, microsecond=0)


def zamanli_due(j, now):
    """İş şimdi çalışmalı mı → 'calistir' | 'atla' | None (atla = kaçırıldı, çalıştırmadan işaretle)."""
    try:
        son = datetime.fromisoformat(j.get("son") or j["olusturma"])
        t = j["tip"]
        if t in ("gunluk", "haftalik"):
            if t == "haftalik" and now.weekday() not in j.get("gunler", []):
                return None
            slot = _zam_slot(j, now)
            if now >= slot and son < slot:
                return "calistir" if (now - slot) <= timedelta(hours=3) else "atla"
            return None
        if t == "aralik":
            return "calistir" if now - son >= timedelta(minutes=j["dk"]) else None
        if t == "bir_kez":
            when = datetime.fromisoformat(j["zaman"])
            if now >= when:
                return "calistir" if now - when <= timedelta(hours=6) else "atla"
    except Exception:
        return None
    return None


def zamanli_calistir(j):
    _feed_push("jv", f"Zamanlı görev başladı: {_clip(j['text'], 80)}", "info")
    if j.get("ozet"):
        full, spoken = sabah_ozeti()
        _feed_push("jv", full, "info")
        try:
            respond(spoken)
        except Exception:
            pass
        ntfy_olay("ozet", spoken)
        return
    _task_start(j["text"], "efendim", None, open_page=False)


def zamanli_tick(now=None):
    now = now or datetime.now()
    with _zam_lock:
        jobs = zamanli_yukle()
        torun, changed = [], False
        for j in list(jobs):
            d = zamanli_due(j, now)
            if d is None:
                continue
            changed = True
            j["son"] = now.isoformat(timespec="seconds")
            if d == "calistir":
                torun.append(dict(j))
            if j["tip"] == "bir_kez":
                jobs.remove(j)
        if changed:
            _zam_kaydet(jobs)
    for j in torun:
        try:
            zamanli_calistir(j)
        except Exception as e:
            print(col(f"(zamanlı görev hatası: {type(e).__name__}: {e})", "dim"))
    return len(torun)


def zamanli_loop():
    time.sleep(8)
    while True:
        try:
            zamanli_tick()
        except Exception:
            pass
        time.sleep(20)


def sabah_ozeti(now=None):
    """→ (tam metin, konuşulacak kısa metin)"""
    now = now or datetime.now()
    sel = "Günaydın" if now.hour < 12 else ("İyi günler" if now.hour < 18 else "İyi akşamlar")
    name = mem.get("isim")
    ef = f"efendim {name}" if name else "efendim"
    L = [f"{sel}, {ef}. Bugün {now.day} {_ZAY_AD[now.month]} {now.year}, {_ZGUN_AD[now.weekday()]}."]
    hv = wx.get("text") if isinstance(wx, dict) else None
    if hv and hv not in ("bilinmiyor", "N/A"):
        L.append(f"🌡 Hava: {hv}.")
    if notes:
        L.append(f"📝 {len(notes)} notunuz var:")
        L += [f"   • {_clip(n.get('text', ''), 90)}" for n in notes[:5]]
    since = time.time() - 24 * 3600
    done = [t for t in _agent["tasks"].values() if t.status in ("bitti", "hata") and t.created >= since]
    run = [t for t in _agent["tasks"].values() if t.status in ("çalışıyor", "onay bekliyor", "kuyrukta")]
    if done:
        L.append(f"🧠 Son 24 saatte {len(done)} görev bitti:")
        L += [f"   • #{t.id} {_clip(t.text, 70)} — {t.status}" for t in done[:5]]
    if run:
        L.append(f"⏳ {len(run)} görev hâlâ çalışıyor/bekliyor.")
    todays = []
    for j in zamanli_yukle():
        try:
            if j["tip"] in ("gunluk", "haftalik") and (j["tip"] == "gunluk" or now.weekday() in j.get("gunler", [])):
                if _zam_slot(j, now) > now:
                    todays.append((j["saat"], j["text"]))
            elif j["tip"] == "bir_kez" and datetime.fromisoformat(j["zaman"]).date() == now.date() and datetime.fromisoformat(j["zaman"]) > now:
                todays.append((datetime.fromisoformat(j["zaman"]).strftime("%H:%M"), j["text"]))
        except Exception:
            pass
    if todays:
        L.append("⏰ Bugünkü zamanlı görevler:")
        L += [f"   • {h} — {_clip(t, 70)}" for h, t in sorted(todays)[:6]]
    if "ekstra_sabah" in globals():
        L += ekstra_sabah()
    spoken = L[0] + (f" Hava {hv}." if hv and hv not in ("bilinmiyor", "N/A") else "") + \
        (f" {len(notes)} notunuz var." if notes else "") + (f" Son 24 saatte {len(done)} görev tamamlandı." if done else "") + \
        (f" Bugün {len(todays)} zamanlı göreviniz var." if todays else "")
    return "\n".join(L), spoken


def zamanli_dispatch(q, tq, ef):
    if re.match(r"^(zamanli|zamanlanmis|planlanmis|planlanan)\s+gorevler\w*\b|^(zamanlamalar|zamanlayici)\b", tq):
        jobs = zamanli_yukle()
        if not jobs:
            return f"Zamanlı görev yok, {ef}. Örnek: her sabah 9'da yapay zeka haberlerini araştır"
        return f"Zamanlı görevler, {ef}:\n" + "\n".join(f"#{j['id']} — {_zam_acikla(j)} — {_clip(j['text'], 70)}" for j in jobs)
    m = re.match(r"^(?:zamanli\s+gorev|zamanlama)\s+(?:sil|iptal|kaldir)\s*#?(\d+)", tq)
    if m:
        with _zam_lock:
            jobs = zamanli_yukle()
            new = [j for j in jobs if j["id"] != int(m.group(1))]
            if len(new) == len(jobs):
                return f"#{m.group(1)} numaralı zamanlı görev yok, {ef}."
            _zam_kaydet(new)
        return f"Zamanlı görev #{m.group(1)} silindi, {ef}."
    if re.match(r"^(tum\s+)?zamanli\s+gorevleri\s+(sil|iptal|kaldir)", tq):
        with _zam_lock:
            n = len(zamanli_yukle())
            _zam_kaydet([])
        return f"{n} zamanlı görev silindi, {ef}."
    if re.match(r"^(sabah\s+ozeti|gunun\s+ozeti|gunluk\s+ozet|ozet\s+ver|bugun\s+ne\s+var)\b", tq):
        return sabah_ozeti()[0]
    if re.match(r"^(zamanla|planla|zamanli\s+gorev|her\s|yarin\s+(saat\s+)?\d|bugun\s+(saat\s+)?\d|hafta\s+ici\s+her)", tq):
        sch, text = zamanli_parse(q)
        if sch is None:
            return (text + f", {ef}.") if text else None
        job = zamanli_ekle(sch, text)
        return f"Tamam {ef}: #{job['id']} — {_zam_acikla(job)}: {_clip(text, 90)}" + (" (sabah özeti)" if job["ozet"] else "") + \
               " Jarvis açıkken çalışır; kapalıysa 3 saat içinde açılırsa tek sefer yakalanır."
    return None

