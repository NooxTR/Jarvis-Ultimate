# ------------------------------------------------------------------
# DİL MOTORU — "Speak English" / "Türkçe konuş"
#  * Tüm komut işleyicileri Türkçe kalır (kanonik dil). İngilizce modda:
#      - ÇIKIŞ : Türkçe cevaplar İngilizceye çevrilir (önce elle yazılmış tablo 163, kalanı Gemini/Groq + kalıcı önbellek)
#      - GİRİŞ : İngilizce komutlar Türkçe karşılığına eşlenir (163), serbest İngilizce sohbet yapay zekâya gider
#      - SES   : İngilizce nöral ses, mikrofon dili en-US, yapay zekâ sistem talimatı İngilizce
#  * Anahtar (Gemini/Groq) yoksa tabloda olmayan cevaplar Türkçe kalır; bu bilerek dürüst bir sınırdır.
#  * Seçim DATA_DIR/dil.json içinde saklanır; Ultron modu ayrı bir şeydir (kendi İngilizcesi vardır).
# ------------------------------------------------------------------
DIL_FILE = os.path.join(DATA_DIR, "dil.json")
DIL_ONBELLEK_FILE = os.path.join(DATA_DIR, "ceviri_onbellek.json")
DIL_ONBELLEK_MAX = 2500
_dil = {"dil": None, "onb": None, "kilit": threading.RLock(), "llm_bekle": 0.0, "mesgul": False,
        "llm_sayac": 0, "llm_hata": 0, "sablon": None, "giris": None}


def jarvis_dil():
    if _dil["dil"] is None:
        c = load_json(DIL_FILE, {})
        _dil["dil"] = "en" if isinstance(c, dict) and c.get("dil") == "en" else "tr"
    return _dil["dil"]


def en_mod():
    return jarvis_dil() == "en"


def dil_yaz(d):
    d = "en" if d == "en" else "tr"
    _dil["dil"] = d
    try:
        save_json(DIL_FILE, {"dil": d})
    except Exception:
        pass
    return d


# ---------- Türkçe mi İngilizce mi? ----------
_DIL_TR_HARF = re.compile("[çğıöşüÇĞİÖŞÜ]")
_DIL_FOLD = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
_DIL_TR_KEL = set("""efendim tamam bir ve ile icin bu şu degil mi mı mu mü ama veya daha cok evet hayir lutfen simdi acik kapali acildi aciliyor
kaydedildi bulunamadi yapildi hazir iptal edildi edilemedi baslatildi dakika saat saniye gun yarin bugun nasil nerede neden iyi tesekkurler merhaba
selam komut yardim sesi ses sustum dinliyorum yok olarak sonra once kadar gibi cok az hangi kim nedir ayarlandi acin yazin deyin derseniz
gerekli bulamadim anlayamadim calistirin kapandi acilamadi basarisiz hata olustu sen ben biz siz onu bunu sunu icinde uzerinde tarafindan""".split())
_DIL_EN_KEL = set("""the is are you your to of and for with it its i a in on not can this that will have has be was were sir what how please
here there at as by or from my me we they them do does did no yes ok opening playing set done sorry could would should""".split())


def _tr_mi(t):
    """Satır Türkçe mi? (İngilizce/rakam/yol ise False → dokunulmaz)"""
    t = str(t or "")
    kel = re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü']+", t)
    if not kel:
        return False
    harf = len(_DIL_TR_HARF.findall(t))
    tr = sum(1 for k in kel if k.lower().translate(_DIL_FOLD) in _DIL_TR_KEL)
    en = sum(1 for k in kel if k.lower() in _DIL_EN_KEL)
    skor = (2 if harf else 0) + tr
    return skor > 0 and skor >= en


# ---------- kalıcı çeviri önbelleği ----------
def _onb():
    if _dil["onb"] is None:
        c = load_json(DIL_ONBELLEK_FILE, {})
        _dil["onb"] = c if isinstance(c, dict) else {}
    return _dil["onb"]


def _onb_kaydet():
    try:
        o = _onb()
        while len(o) > DIL_ONBELLEK_MAX:
            o.pop(next(iter(o)))
        save_json(DIL_ONBELLEK_FILE, o)
    except Exception:
        pass


# ---------- elle yazılmış tablo (163) ----------
def _sablonlar():
    if _dil["sablon"] is None:
        out = []
        for tr, en in (globals().get("DIL_SABLON") or []):
            parts, pat = re.split(r"(\{[A-Za-z0-9#]+\})", tr), ""
            for p in parts:
                if p == "{ef}":
                    pat += r"(?:efendim(?: [^\s,.!?:;]+)?)"
                elif re.fullmatch(r"\{#\d+\}", p):                    # yalnızca sayı
                    pat += r"(?P<g%s>[-+]?\d+(?:[.,]\d+)?)" % p[2:-1]
                elif re.fullmatch(r"\{\d+\}", p):
                    pat += "(?P<g%s>.+?)" % p[1:-1]
                else:
                    pat += re.escape(p)
            try:
                out.append((re.compile("^" + pat + "$", re.I | re.S), en))
            except re.error:
                pass
        _dil["sablon"] = out
    return _dil["sablon"]


def _statik(satir):
    s = satir.strip()
    tam = (globals().get("DIL_TAM") or {})
    k = s.lower()
    if k in tam:
        return tam[k]
    for rx, en in _sablonlar():
        m = rx.match(s)
        if m:
            g = m.groupdict()
            r = en
            grp = globals().get("DIL_GRUP") or {}
            for kk, v in g.items():
                r = r.replace("{" + kk[1:] + "}", grp.get(v, v))
            r = r.replace("{ef}", "sir")
            return ("S" + r[1:]) if r.startswith("sir") else r
    return None


# ---------- yapay zekâ ile çeviri (Gemini → Groq) ----------
_DIL_SISTEM = ("You are a translation engine inside JARVIS, a polite AI butler. Translate every Turkish string in the JSON array "
               "into natural, concise English. Rules: 'efendim' means 'sir'; keep numbers, file paths, URLs, code, IP addresses, "
               "app names and anything in backticks unchanged; keep text inside single quotes that looks like a typed command "
               "exactly as written; keep markdown markers (**), leading emoji, bullets and line structure; do not add or drop "
               "information. Strings that are already English stay as they are. "
               'Return ONLY a JSON object {"t":[...]} with the same number of strings in the same order.')


def _llm_ceviri_yap(satirlar):
    cfg = dict(agent_cfg())
    cfg["backend"] = "gemini"
    cfg["json"] = True
    cfg["num_predict"] = 2400
    msgs = [{"role": "system", "content": _DIL_SISTEM},
            {"role": "user", "content": json.dumps(satirlar, ensure_ascii=False)}]
    raw = llm_call(msgs, cfg)
    raw = re.sub(r"^```(?:json)?|```$", "", str(raw or "").strip(), flags=re.M).strip()
    d = json.loads(raw)
    if isinstance(d, dict):
        d = d.get("t") or (list(d.values())[0] if d else None)
    if not isinstance(d, list) or len(d) != len(satirlar):
        raise ValueError("satır sayısı tutmadı")
    return [str(x) for x in d]


def _llm_ceviri(satirlar, bekle=True):
    """satırlar → İngilizce satırlar (yoksa None). 14 sn'de dönmezse Türkçe bırakılır, arka plan bitirince önbelleğe yazar."""
    if time.time() < _dil["llm_bekle"] or not _llm_hazir():
        return None
    with _dil["kilit"]:
        if _dil["mesgul"]:
            return None
        _dil["mesgul"] = True
    kap = {}

    def is_():
        try:
            kap["s"] = _llm_ceviri_yap(satirlar)
            _dil["llm_sayac"] += 1
            with _dil["kilit"]:
                o = _onb()
                for a, b in zip(satirlar, kap["s"]):
                    o[a] = b
            _onb_kaydet()
        except Exception as e:
            _dil["llm_hata"] += 1
            _dil["llm_bekle"] = time.time() + 90
            kap["e"] = e
        finally:
            _dil["mesgul"] = False
    t = threading.Thread(target=is_, daemon=True)
    t.start()
    t.join(14 if bekle else 0)
    return kap.get("s")


def dil_cevir(txt, bekle=True):
    """İngilizce moddaysa Türkçe metni İngilizceye çevirir; değilse ya da zaten İngilizceyse aynen döndürür."""
    try:
        if not en_mod() or not isinstance(txt, str) or not txt.strip() or txt.startswith("__ENG__"):
            return txt
        o = _onb()
        if txt in o:
            return o[txt]
        satirlar = txt.split("\n")
        sonuc, eksik = list(satirlar), []
        for i, l in enumerate(satirlar):
            if not l.strip():
                continue
            if l in o:
                sonuc[i] = o[l]
                continue
            e = _statik(l)                                    # elle tablo önce: Türkçe olduğu belli olmayan satırları da yakalar
            if e is not None:
                sonuc[i] = e
            elif _tr_mi(l):
                eksik.append(i)
        tam = True
        if eksik:
            ceviri = _llm_ceviri([satirlar[i] for i in eksik], bekle)
            if ceviri:
                for i, c in zip(eksik, ceviri):
                    sonuc[i] = c
            else:
                tam = False
        out = "\n".join(sonuc)
        if tam and out != txt and len(txt) < 1500:
            with _dil["kilit"]:
                o[txt] = out
            if len(o) % 20 == 0:
                _onb_kaydet()
        return out
    except Exception:
        return txt


def dil_sistem_ek():
    """Yapay zekâ sistem talimatlarına eklenir: İngilizce modda cevaplar İngilizce olur."""
    if not en_mod():
        return ""
    return ("\n\nIMPORTANT — LANGUAGE OVERRIDE: the user has switched Jarvis to English. Ignore any instruction above to speak Turkish. "
            "Write every user-facing text (answers, reports, confirmations, and the text fields of any JSON you return) in natural English "
            "and address the user as 'sir' instead of 'efendim'. Keep JSON keys, tool names and action names exactly as specified.")


def dil_durum_yazi(t):
    """Durum çubuğu kısa etiketleri."""
    if not en_mod():
        return t
    return (globals().get("DIL_DURUM") or {}).get(str(t), t)


# ---------- dil değiştirme komutları ----------
_DIL_NEZ = re.compile(r"\b(please|pls|jarvis|hey|ok|okay|now|for me|could you|can you|would you|i want you to|i would like you to|lütfen|hadi|şimdi|bana)\b", re.I)


def _dil_norm(q):
    s = str(q or "").replace("İ", "i").lower().replace("’", "'")
    s = re.sub(r"[.,!?;:\"]+", " ", s)
    s = _DIL_NEZ.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


_RX_EN_AC = re.compile(r"^(?:speak|talk|answer|reply|respond|chat)(?: to me)?(?: in)? english$|^(?:switch|change|go|set(?: language)?)(?: to| into)? english(?: language| mode)?$|"
                       r"^english(?: mode| language)?(?: on)?$|^(?:ingilizce|ingilizceye)(?: konuş| konus| geç| gec| mod| moduna geç| moduna gec)?$|^ingilizce konuşalım$")
_RX_TR_AC = re.compile(r"^(?:speak|talk|answer|reply|respond)(?: to me)?(?: in)? turkish$|^(?:switch|change|go|set(?: language)?)(?: to| into)? turkish(?: language| mode)?$|"
                       r"^turkish(?: mode| language)?(?: on)?$|^(?:türkçe|turkce|türkçeye|turkceye)(?: konuş| konus| geç| gec| mod| moduna geç| cevap ver| konuşalım)?$|^normal dil$")


def dil_degistir_mi(q):
    s = _dil_norm(q)
    if _RX_EN_AC.match(s) or s in ("speak english", "english"):
        return "en"
    if _RX_TR_AC.match(s):
        return "tr"
    return None


def _dil_ses_gecis(yeni):
    """Ses/mikrofon hemen yeni dile uysun: sayfa dil bilgisini yoklamada alır, ses önbelleği anahtara dil girer."""
    try:
        stop_speaking()
    except Exception:
        pass


def dil_komut(q):
    """Dil değiştirme komutuysa uygular ve cevabı yazar (True), değilse False."""
    if _dil_norm(q) in ("dil durum", "dil durumu", "language", "language status", "which language", "dil"):
        r = dil_durum_metin()
        conv_add("j", r)
        set_resp(r)
        return True
    yeni = dil_degistir_mi(q)
    if not yeni:
        return False
    eski = jarvis_dil()
    ef = f"efendim {mem['isim']}" if mem.get("isim") else "efendim"
    ad = mem.get("isim")
    dil_yaz(yeni)
    _dil_ses_gecis(yeni)
    if yeni == "en":
        nk = ("" if _llm_hazir() else " Note: without a Gemini or Groq key only the built-in phrases are translated; "
              "other replies may stay Turkish. Add a free key with 'gemini key <KEY>'.")
        r = (f"Understood, sir{(' ' + ad) if ad else ''}. I will speak English from now on, including the interface and my voice." if eski == "tr"
             else "Already in English, sir.") + (nk if eski == "tr" else "")
        conv_add("j", r)
        set_resp(r)
        speak(r.split(" Note:")[0])
    else:
        r = (f"Anlaşıldı, {ef}. Bundan sonra Türkçe konuşacağım." if eski == "en" else f"Zaten Türkçe konuşuyorum, {ef}.")
        conv_add("j", r)
        set_resp(r)
        speak(r)
    return True


# ---------- İngilizce komut → Türkçe kanonik komut ----------
def _giris_tablo():
    if _dil["giris"] is None:
        out = []
        for pat, tr in (globals().get("DIL_GIRIS") or []):
            try:
                out.append((re.compile("^(?:" + pat + ")$", re.I), tr))
            except re.error:
                pass
        _dil["giris"] = out
    return _dil["giris"]


_DIL_SON = re.compile(r"\s+(?:please|for me|now|thanks|thank you|right now)$", re.I)


def dil_giris(q):
    """İngilizce moddaysa İngilizce komutu Türkçeye çevirir.  → (yeni_q, durum)  durum: 'eslesti' | 'ing' (serbest İngilizce) | 'tr'"""
    if not en_mod():
        return q, "tr"
    s = str(q or "").strip()
    n = re.sub(r"[.!?]+$", "", s).strip()
    n = re.sub(r"^(?:(?:hey |ok |okay )?jarvis[, ]+)", "", n, flags=re.I)
    n = re.sub(r"^(?:please|could you|can you|would you|will you|i want you to|i would like you to|i'd like you to|go ahead and)\s+", "", n, flags=re.I)
    n = _DIL_SON.sub("", n).strip()
    nl = n.lower().replace("’", "'")
    for rx, tr in _giris_tablo():
        m = rx.match(nl)
        if m:
            try:
                return m.expand(tr), "eslesti"
            except Exception:
                return tr, "eslesti"
    if _DIL_TR_HARF.search(s) or _tr_mi(s):
        return q, "tr"                          # Türkçe komut da çalışmaya devam eder
    if re.search(r"[A-Za-z]{2,}", s):
        return q, "ing"
    return q, "tr"


# ---------- ses seçimi ----------
DIL_SES_EN = {"ahmet": "en-GB-RyanNeural", "emel": "en-GB-SoniaNeural"}


def dil_metin_en(txt):
    """Bu metin İngilizce seslendirilsin mi? (mod İngilizce ve metin Türkçe değilse)"""
    return en_mod() and not _tr_mi(txt)


def dil_ses(voice, ses_adi, metin):
    return DIL_SES_EN.get(ses_adi, voice) if dil_metin_en(metin) else voice


def dil_insansi(txt):
    """İngilizce seslendirme için metin temizliği (Türkçe okunuş değişimleri uygulanmaz)."""
    s = str(txt or "")
    s = re.sub(r"https?://\S+", "link", s)
    s = re.sub(r"[A-Za-z]:\\[^\s,;]+|(?:~|\.{1,2})?/[\w.\-]+(?:/[\w.\-]+){2,}", "file path", s)
    s = _SES_EMOJI.sub(" ", s) if "_SES_EMOJI" in globals() else s
    s = re.sub(r"\*\*|__|`|#{1,6}\s*", "", s)
    s = re.sub(r"\s*[•·▪►▶→]\s*", ", ", s)
    s = re.sub(r"(\d+(?:[.,]\d+)?)\s*%", r"\1 percent", s)
    s = re.sub(r"°C", " degrees", s)
    s = re.sub(r"\bJ\.A\.R\.V\.I\.S\.?|\bJARVIS\b", "Jarvis", s)
    s = re.sub(r"\bESP32\b", "E S P thirty-two", s)
    s = re.sub(r"\s*\n+\s*", ". ", s)
    return re.sub(r"\s{2,}", " ", s).strip()


# ---------- web sayfaları (telefon / yardım) ----------
def dil_sayfa(html):
    """İngilizce moddaysa sayfadaki Türkçe etiketleri tablo (DIL_SAYFA) ile değiştirir; yalnızca sınırlayıcılı tam metinler (>x<, "x", 'x') değişir, kod bozulmaz."""
    if not en_mod() or not html:
        return html
    tab = globals().get("DIL_SAYFA") or {}
    html = html.replace('<html lang="tr"', '<html lang="en"')
    for tr in sorted(tab, key=len, reverse=True):
        if tr not in html:
            continue
        en = tab[tr]
        html = re.sub(r"(>\s*)" + re.escape(tr) + r"(\s*<)", lambda mm: mm.group(1) + en + mm.group(2), html)
        html = html.replace('"' + tr + '"', '"' + en.replace('"', "&quot;") + '"')
        html = html.replace("'" + tr + "'", "'" + en.replace("'", "\\'") + "'")
    return html


def dil_durum_metin():
    d = jarvis_dil()
    o = len(_onb())
    anahtar = "var" if _llm_hazir() else "yok"
    if d == "en":
        return (f"Language: English. Built-in phrases: {len(globals().get('DIL_SABLON') or [])} templates, {len(globals().get('DIL_TAM') or {})} exact lines · "
                f"cached translations: {o} · AI translation key: {'present' if anahtar == 'var' else 'missing (untranslated replies stay Turkish)'}.")
    return (f"Dil: Türkçe. İngilizce için 'speak english' deyin. Çeviri önbelleği: {o} kayıt · yapay zekâ anahtarı: {anahtar}.")
