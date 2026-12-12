# ------------------------------------------------------------------
# İNSANSI SES — Jarvis'in ana sesi: nöral Türkçe ses (Microsoft Edge TTS: Ahmet / Emel) + doğal konuşma metni
#  * Cümle cümle üretir, biri çalarken sonrakini hazırlar → gecikme az, konuşma akıcı
#  * İnternet/paket yoksa kendiliğinden eski Windows sesine (System.Speech → pyttsx3) düşer; Ultron/İngilizce yol aynen kalır
#  * Metni konuşma diline çevirir: emoji, işaretler, bağlantılar atılır; "GB, %, PC, Unity" gibi kısaltmalar okunur hale gelir;
#    "efendim" her cümlenin sonunda söylenmez (yazıda kalır, seste seyrekleşir) — "ses resmi" ile eski kalıba dönersin
#  * Kurulum: pip install edge-tts  (ya da komut: insansı ses kur). Hiçbir şey kendiliğinden silinmez; yalnızca üretilen ses önbelleği döner.
# ------------------------------------------------------------------
import hashlib as _hl

SES_AYAR_FILE = os.path.join(DATA_DIR, "ses_ayar.json")
SES_DIR = os.path.join(DATA_DIR, "ses_onbellek")
SES_SESLER = {"ahmet": ("tr-TR-AhmetNeural", "erkek"), "emel": ("tr-TR-EmelNeural", "kadın")}
_ses = {"edge": None, "hata": 0, "dinlen": 0.0, "sayac": 0, "alias": None, "kaynak": "", "uyari": False, "n": 0}
_tts_iptal = threading.Event()
try:
    os.makedirs(SES_DIR, exist_ok=True)
except Exception:
    pass


def ses_ayar():
    c = load_json(SES_AYAR_FILE, {})
    c = c if isinstance(c, dict) else {}

    def _i(k, lo, hi, d):
        try:
            return max(lo, min(hi, int(c.get(k, d))))
        except Exception:
            return d
    return {"motor": c.get("motor") if c.get("motor") in ("otomatik", "edge", "windows") else "otomatik",
            "ses": c.get("ses") if c.get("ses") in SES_SESLER else "ahmet",
            "hiz": _i("hiz", -40, 40, 0), "perde": _i("perde", -30, 30, 0),
            "samimi": c.get("samimi") is not False}


def ses_ayar_yaz(**kw):
    c = ses_ayar()
    c.update({k: v for k, v in kw.items() if v is not None})
    save_json(SES_AYAR_FILE, c)
    return ses_ayar()


def _edge_var():
    if _ses["edge"] is None:
        try:
            import edge_tts  # noqa: F401
            _ses["edge"] = True
        except Exception:
            _ses["edge"] = False
    return _ses["edge"]


# ---------- konuşma metni ----------
_SES_KISA = [(r"J\.A\.R\.V\.I\.S\.?", "Jarvis"), (r"\bJARVIS\b", "Jarvis"), (r"\bESP32\b", "E S P otuz iki"), (r"\bHC-?SR04\b", "mesafe sensörü"),
             (r"\bCPU\b", "işlemci"), (r"\bGPU\b", "ekran kartı"), (r"\bRAM\b", "ram"), (r"\bPC\b", "pe ce"), (r"\bUSB\b", "yu es be"),
             (r"\bGB\b", "gigabayt"), (r"\bMB\b", "megabayt"), (r"\bKB\b", "kilobayt"), (r"\bWi-?Fi\b", "vayfay"), (r"\bUnity\b", "Yunity"),
             (r"\bGemini\b", "Cemini"), (r"\bOllama\b", "Olama"), (r"\bGroq\b", "Grok"), (r"\bAPI\b", "a pi ay"), (r"\bURL\b", "adres"),
             (r"\bkm/s\b", "kilometre bölü saat"), (r"°C", " derece"), (r"\bTL\b", "lira")]
_SES_EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿️‍←-⇿⬀-⯿]")


def insansi_metin(txt, sade=None):
    """Yazılı yanıtı konuşma diline çevirir (yalnızca ses için; ekrandaki yazı değişmez)."""
    if "dil_metin_en" in globals() and dil_metin_en(txt):          # İngilizce mod (162_dil.py): Türkçe okunuş değişimleri uygulanmaz
        return dil_insansi(txt)
    s = str(txt or "")
    s = re.sub(r"https?://\S+", "bağlantı", s)
    s = re.sub(r"[A-Za-z]:\\[^\s,;]+|(?:~|\.{1,2})?/[\w.\-]+(?:/[\w.\-]+){2,}", "dosya yolu", s)
    s = _SES_EMOJI.sub(" ", s)
    s = re.sub(r"\*\*|__|`|#{1,6}\s*", "", s)
    s = re.sub(r"\s*[•·▪►▶→]\s*", ", ", s)
    s = re.sub(r"%\s*(\d+(?:[.,]\d+)?)", r"yüzde \1", s)
    s = re.sub(r"(\d+(?:[.,]\d+)?)\s*%", r"yüzde \1", s)
    for pat, yer in _SES_KISA:
        s = re.sub(pat, yer, s)
    s = re.sub(r"\s*\n+\s*", ". ", s)
    s = re.sub(r"\s*[|<>\[\]{}]+\s*", " ", s)
    s = re.sub(r"([.!?])\s*\.+", r"\1", s)
    s = re.sub(r"\.\s*,", ".", s)
    s = re.sub(r"\s{2,}", " ", s).strip(" ,;")
    ayar_sade = ses_ayar()["samimi"] if sade is None else sade
    if ayar_sade and s:
        _ses["sayac"] += 1
        if _ses["sayac"] % 3 != 0:                                   # her 3 yanıttan 2'sinde "efendim" seste söylenmez
            t = re.sub(r",?\s*\befendim(\s+[A-ZÇĞİÖŞÜ]\w+)?(?=\s*[.!?]|\s*$)", "", s, flags=re.I)
            t = re.sub(r"^\s*efendim\s*,?\s*", "", t, flags=re.I)
            t = t.strip(" ,")
            if len(t) >= 3:
                s = t
    if s and s[-1] not in ".!?…":
        s += "."
    return s


def _ses_bol(s, maks=230):
    parca, cur = [], ""
    for c in re.split(r"(?<=[.!?…])\s+", s):
        if not c:
            continue
        if len(cur) + len(c) + 1 > maks and cur:
            parca.append(cur.strip())
            cur = ""
        while len(c) > maks:                                          # çok uzun cümle: virgülden kır
            k = c.rfind(",", 0, maks)
            k = k if k > 40 else maks
            parca.append(c[:k + 1].strip())
            c = c[k + 1:]
        cur += c + " "
    if cur.strip():
        parca.append(cur.strip())
    return parca


# ---------- üretim + çalma ----------
def _edge_uret(metin, dosya, a):
    import asyncio
    import edge_tts

    async def _git():
        _ses_adi = dil_ses(SES_SESLER[a["ses"]][0], a["ses"], metin) if "dil_ses" in globals() else SES_SESLER[a["ses"]][0]
        c = edge_tts.Communicate(metin, _ses_adi, rate=f"{a['hiz']:+d}%", pitch=f"{a['perde']:+d}Hz")
        await asyncio.wait_for(c.save(dosya), timeout=14)
    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(_git())
    finally:
        loop.close()
    return os.path.exists(dosya) and os.path.getsize(dosya) > 800


def _ses_dosya(metin, a):
    _dl = "|en" if ("dil_metin_en" in globals() and dil_metin_en(metin)) else ""
    h = _hl.sha1(f"{a['ses']}|{a['hiz']}|{a['perde']}|{metin}{_dl}".encode("utf-8")).hexdigest()[:20]
    return os.path.join(SES_DIR, h + ".mp3")


def _mp3_cal(yol):
    """Dosyayı çalar (bitene kadar bekler). Windows: yerleşik MCI — ek paket gerekmez."""
    if IS_WIN:
        import ctypes
        mci = ctypes.windll.winmm.mciSendStringW
        _ses["n"] += 1
        al = "jvses%d" % (_ses["n"] % 1000)
        buf = ctypes.create_unicode_buffer(256)
        if mci(f'open "{yol}" type mpegvideo alias {al}', buf, 255, 0):
            return False
        try:
            _ses["alias"] = al
            return mci(f"play {al} wait", buf, 255, 0) == 0
        finally:
            _ses["alias"] = None
            mci(f"close {al}", buf, 255, 0)
    for arac, args in (("ffplay", ["-nodisp", "-autoexit", "-loglevel", "quiet"]), ("mpg123", ["-q"]), ("afplay", [])):
        if have(arac):
            try:
                return subprocess.run([arac] + args + [yol], timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
            except Exception:
                return False
    return False


def _insansi_konus(metin, a):
    """Cümle cümle üret + çal. İlk parça üretilemezse False (yedek ses devralır)."""
    parcalar = _ses_bol(metin)
    if not parcalar:
        return True
    _tts_iptal.clear()
    slotlar = [{"ev": threading.Event(), "yol": None, "metin": p} for p in parcalar]

    def uretici():
        for s in slotlar:
            if _tts_iptal.is_set():
                break
            yol = _ses_dosya(s["metin"], a)
            try:
                if not (os.path.exists(yol) and os.path.getsize(yol) > 800):
                    _edge_uret(s["metin"], yol, a)
                s["yol"] = yol if os.path.exists(yol) else None
                _ses["hata"] = 0
            except Exception:
                s["yol"] = None
                _ses["hata"] += 1
                if _ses["hata"] >= 2:
                    _ses["dinlen"] = time.time() + 300           # ağ/servis yok: 5 dk edge'i deneme
            finally:
                s["ev"].set()
            if _ses["hata"] >= 2:
                for k in slotlar:
                    k["ev"].set()
                break
    threading.Thread(target=uretici, daemon=True).start()
    ilk_ok = False
    for i, s in enumerate(slotlar):
        if _tts_iptal.is_set():
            return True
        s["ev"].wait(30)
        if s["yol"] and _mp3_cal(s["yol"]):
            ilk_ok = True
            _ses["kaynak"] = "Edge · " + SES_SESLER[a["ses"]][0]
            continue
        if i == 0:
            return False                                           # hiç çalmadan düştü → tüm metni yedek ses okusun
        if _tts_iptal.is_set():
            return True
        try:
            _ps_speak(s["metin"], False) or _py_speak(s["metin"])   # ortadaki parça: yedek sesle devam
        except Exception:
            pass
    _ses_onbellek_sinirla()
    return ilk_ok


def _ses_onbellek_sinirla(maks=150):
    try:
        f = sorted((os.path.join(SES_DIR, x) for x in os.listdir(SES_DIR) if x.endswith(".mp3")), key=os.path.getmtime)
        for x in f[:-maks]:
            os.remove(x)                                           # yalnızca yeniden üretilebilir önbellek
    except Exception:
        pass


_tts_run_eski = _tts_run
_stop_speaking_eski = stop_speaking


def _tts_run(clean, eng):                                           # noqa: F811 — 010'daki sürümün yerine geçer
    a = ses_ayar()
    if eng or current_mode == "ultron" or a["motor"] == "windows":
        return _tts_run_eski(clean, eng)
    with _tts_lock:
        speaking.set()
        set_st("KONUŞUYOR", "gold")
        try:
            done = False
            if a["motor"] in ("otomatik", "edge") and time.time() >= _ses["dinlen"]:
                if _edge_var():
                    try:
                        done = _insansi_konus(insansi_metin(clean, a["samimi"]), a)
                    except Exception:
                        done = False
                elif not _ses["uyari"]:
                    _ses["uyari"] = True
                    print(col("ℹ İnsansı ses için bir kez: pip install edge-tts  (ya da 'insansı ses kur' yaz). Şimdilik Windows sesi.", "dim"))
            if not done:
                _ses["kaynak"] = "Windows sesi"
                done = _ps_speak(clean, False) or _py_speak(clean)
                if not done and not getattr(_tts_run_eski, "warned", False):
                    _tts_run_eski.warned = True
                    print(col("✖ Ses çıkışı yok. 'ses test' yaz (tanılama) veya 'ses' yaz (Chrome sesi).", "red"))
        finally:
            speaking.clear()
            set_st("AKTİF", "grn")


def stop_speaking():                                               # noqa: F811
    _tts_iptal.set()
    if IS_WIN and _ses.get("alias"):
        try:
            import ctypes
            ctypes.windll.winmm.mciSendStringW(f"stop {_ses['alias']}", None, 0, 0)
        except Exception:
            pass
    return _stop_speaking_eski()


# ---------- komutlar ----------
def _ses_ornek(ef=""):
    try:
        speak("Merhaba, ben Jarvis. Sesim böyle; beğenmezseniz değiştirebiliriz.", wait=False)
    except Exception:
        pass


def ses_durum_metni(ef):
    a = ses_ayar()
    motor = "Edge nöral ses KURULU" if _edge_var() else "Edge nöral ses kurulu DEĞİL (pip install edge-tts)"
    dinlen = max(0, int(_ses["dinlen"] - time.time()))
    return (f"Ses ayarları, {ef}:\n• Motor: {a['motor']} · {motor}" + (f" · internet sorunu: {dinlen} sn sonra yeniden denenecek" if dinlen else "") +
            f"\n• Ses: {a['ses'].title()} ({SES_SESLER[a['ses']][1]})\n• Hız: {a['hiz']:+d}% · Perde: {a['perde']:+d} Hz\n"
            f"• Konuşma tarzı: {'samimi (efendim seyrek)' if a['samimi'] else 'resmi (her yanıtta efendim)'}\n• Son kullanılan: {_ses['kaynak'] or '—'}\n"
            "Değiştirmek: ses kadın|erkek · ses hızı <-40..40> · ses perdesi <-30..30> · ses samimi|resmi · ses motoru edge|windows|otomatik · ses dene")


def ses_dispatch(q, tq, ef):
    if re.match(r"^insansi\s+ses\s+(kur|yukle|guncelle)", tq):
        def _kur():
            try:
                r = subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "edge-tts"], capture_output=True, text=True, timeout=240, creationflags=CNW)
                _ses.update(edge=None, hata=0, dinlen=0.0)
                if r.returncode == 0 and _edge_var():
                    ses_ayar_yaz(motor="otomatik")
                    respond(f"İnsansı ses kuruldu, {ef}. Artık bu sesle konuşuyorum.")
                else:
                    respond(f"İnsansı ses kurulamadı, {ef}. Terminale şunu yazın: pip install edge-tts")
            except Exception as e:
                respond(f"Kurulum olmadı ({type(e).__name__}), {ef}. Terminale şunu yazın: pip install edge-tts")
        threading.Thread(target=_kur, daemon=True).start()
        return f"İnsansı ses (edge-tts) kuruluyor, {ef}; internet gerekir, bir dakika sürebilir."
    m = re.match(r"^(?:ses|konusma|jarvis)\s+(kadin|erkek|emel|ahmet|degistir|degis)\b", tq)
    if m:
        k = m.group(1)
        yeni = {"kadin": "emel", "emel": "emel", "erkek": "ahmet", "ahmet": "ahmet"}.get(k) or ("emel" if ses_ayar()["ses"] == "ahmet" else "ahmet")
        ses_ayar_yaz(ses=yeni)
        _ses_ornek()
        return f"Ses {yeni.title()} ({SES_SESLER[yeni][1]}) olarak ayarlandı, {ef}." + ("" if _edge_var() else " (Nöral ses için önce: insansı ses kur)")
    m = re.match(r"^(?:ses|konusma)\s+(?:hizi|hiz|hizli|yavas|normal)\s*([+-]?\d{1,2})?", tq)
    if m:
        w = tq.split()[1]
        deger = int(m.group(1)) if m.group(1) else {"hizli": 12, "yavas": -12, "normal": 0}.get(w)
        if deger is None:
            return f"Hız için bir sayı söyleyin, {ef} (-40 ile 40 arası yüzde): ses hızı 10"
        a = ses_ayar_yaz(hiz=max(-40, min(40, deger)))
        _ses_ornek()
        return f"Konuşma hızı {a['hiz']:+d}% oldu, {ef}."
    m = re.match(r"^(?:ses|konusma)\s+(?:perdesi|perde|kalin|ince)\s*([+-]?\d{1,2})?", tq)
    if m:
        w = tq.split()[1]
        deger = int(m.group(1)) if m.group(1) else {"kalin": -8, "ince": 8}.get(w)
        if deger is None:
            return f"Perde için bir sayı söyleyin, {ef} (-30 ile 30 arası): ses perdesi -5"
        a = ses_ayar_yaz(perde=max(-30, min(30, deger)))
        _ses_ornek()
        return f"Ses perdesi {a['perde']:+d} Hz oldu, {ef}."
    m = re.match(r"^(?:ses|konusma)\s+(samimi|resmi)\b", tq)
    if m:
        ses_ayar_yaz(samimi=m.group(1) == "samimi")
        return (f"Konuşma tarzı samimi: 'efendim' yazıda kalır, seste seyrek söylerim, {ef}." if m.group(1) == "samimi"
                else f"Konuşma tarzı resmi: her yanıtta 'efendim' derim, {ef}.")
    m = re.match(r"^ses\s+motor\w*\s+(edge|windows|otomatik)\b", tq)
    if m:
        ses_ayar_yaz(motor=m.group(1))
        _ses.update(hata=0, dinlen=0.0)
        return f"Ses motoru: {m.group(1)}, {ef}."
    if re.match(r"^ses\s+(durum|ayar\w*|bilgi)\b", tq):
        return ses_durum_metni(ef)
    if re.match(r"^ses\s+dene\w*\b", tq):
        _ses_ornek()
        return f"Deniyorum, {ef}."
    return None
