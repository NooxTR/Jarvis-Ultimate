# ------------------------------------------------------------------
# ÖĞRENME DEFTERİ — Jarvis kullandıkça gelişir (hepsi yerelde, ~/.jarvis/ogrenme_defteri.json)
#   1) İFADELER   : serbest cümle → komut eşleşmesi başarılı olunca kaydedilir; sonraki sefer model çağırmadan, anında ve çevrimdışı çalışır.
#                   "yanlış anladın" dersen o eşleşme unutulur. "şunu öğren: <cümle> = <komut>" ile elle de öğretirsin.
#   2) DERSLER    : Hata Odası bir hatayı düzeltince nedeni/çözümü yazılır; benzer hata gelince ekibe "geçmişte şöyle çözdük" diye verilir.
#   3) TERCİHLER  : "bundan sonra kısa cevap ver" gibi üslup tercihleri sohbet bağlamına girer.
#   4) ALIŞKANLIK : Aynı komutu hep aynı saatlerde söylüyorsan fark eder ve YALNIZCA ÖNERİR (sen "alışkanlığı kabul et" demeden bir şey kurmaz).
#   Güvenlik: riskli/silici komutlar asla öğrenilmez; hiçbir şey kendiliğinden silinmez (yalnız sen silersin); gizli anahtarlar kaydedilmez.
# ------------------------------------------------------------------
OGR2_FILE = os.path.join(DATA_DIR, "ogrenme_defteri.json")
_og_lock = threading.RLock()
_og = {"son_ifade": None, "son_kullanim": 0.0, "son_analiz": 0.0, "son_oneri_gun": "", "silme_bekle": 0.0}
_OG_IFADE_MAX = 1000
_OG_TERCIH_RED = re.compile(r"(?i)\b(onay\w*|guvenlik|güvenlik|kural\w*|talimat\w*|sifre\w*|şifre\w*|anahtar\w*|risk\w*|yoksay|ignore|sistem|yetki\w*|izin\w*)\b")
_OG_ATLA = re.compile(r"^(ogren|sunu ogren|tercih|bundan sonra|aliskanlik|ne ogrendin|ogrenme|ogrendik|ifade|hayir|yanlis|evet|tamam|tesekkur|saat kac$|alisk)", re.I)


def _og_oku():
    d = load_json(OGR2_FILE, {})
    if not isinstance(d, dict):
        d = {}
    d.setdefault("acik", True)
    d.setdefault("ifadeler", {})
    d.setdefault("dersler", [])
    d.setdefault("tercihler", [])
    d.setdefault("kayit", [])
    d.setdefault("onerilen", [])
    d.setdefault("reddedilen", [])
    d.setdefault("bekleyen", None)
    return d


def _og_yaz(d):
    d["kayit"] = d.get("kayit", [])[-800:]
    save_json(OGR2_FILE, d)


def _og_guvenli_komut(cmd):
    """Öğrenilecek/çalıştırılacak komut güvenli mi? (ilk sözcük bilinen bir komut, riskli değil, anahtar içermiyor)"""
    c = str(cmd or "").strip()
    if not (2 <= len(c) <= 160) or _KEYLIKE.search(c):
        return False
    try:
        _dd_hazirla()
        w = T(c).split()
        if not w or w[0] not in _dd["ilk"]:
            return False
        if dd_riskli(c):
            return False
        if re.search(r"\b(format\w*|sil|sill\w*|silme\w*|delete|rm|kapat\w*|shutdown|sifre\w*|parola\w*|odeme\w*|transfer\w*|kurulum\w*|yukle\w*|indir\w*)\b", T(c)):
            return False
        if re.match(r"^(ogren|tercih|aliskanlik|esp32?\s+esle|rutin\s+(kaydet|sil)|hata\s+(onayla|geri))", T(c)):
            return False
    except Exception:
        return False
    return True


def _og_anahtar(q):
    return re.sub(r"[^a-z0-9 ]", "", T(q)).strip()[:120]


# ---------- 1) ifadeler ----------
def ogren2_ifade_bul(q):
    """Önceden öğrenilmiş cümle → komut (yoksa None). Yönlendirici (131) modelden ÖNCE bunu sorar."""
    try:
        d = _og_oku()
        if not d["acik"]:
            return None
        k = _og_anahtar(q)
        e = d["ifadeler"].get(k)
        if not e or not _og_guvenli_komut(e["cmd"]):
            return None
        with _og_lock:
            e["n"] = e.get("n", 1) + 1
            e["son"] = time.time()
            _og_yaz(d)
        _og["son_ifade"] = (q, e["cmd"], time.time(), True)
        return e["cmd"]
    except Exception:
        return None


def ogren2_ifade_ekle(q, cmd, kaynak="oto"):
    """Model eşleşmesi çalıştıysa kaydeder → kaydedildi mi."""
    try:
        d = _og_oku()
        _og["son_ifade"] = (q, cmd, time.time(), False)
        if not d["acik"] or not _og_guvenli_komut(cmd):
            return False
        k = _og_anahtar(q)
        if len(k) < 4 or k == _og_anahtar(cmd):
            return False
        if k not in d["ifadeler"] and len(d["ifadeler"]) >= _OG_IFADE_MAX:
            return False                                  # kendiliğinden silmem; dolduysa yeni öğrenmem
        with _og_lock:
            e = d["ifadeler"].get(k) or {"q": re.sub(r"\s+", " ", q).strip()[:120], "cmd": cmd, "n": 0, "ts": time.time(), "kaynak": kaynak}
            e["cmd"], e["n"], e["son"] = cmd, e.get("n", 0) + 1, time.time()
            d["ifadeler"][k] = e
            _og_yaz(d)
        _og["son_ifade"] = (q, cmd, time.time(), True)
        return True
    except Exception:
        return False


def _og_ifade_unut(k):
    d = _og_oku()
    e = d["ifadeler"].pop(k, None)
    if e is not None:
        _og_yaz(d)
    return e


# ---------- 2) hata dersleri (133 çağırır) ----------
def _og_belirtec(s):
    return {w for w in re.findall(r"[a-z0-9_]{4,}", T(s)) if not w.isdigit()}


def ders_kaydet(rec):
    """Hata Odası bir hatayı düzeltince çağrılır: kısa bir ders yazar."""
    try:
        if not rec:
            return
        d = _og_oku()
        y = rec.get("yama") or {}
        ders = {"id": rec.get("id"), "sig": rec.get("sig"), "tur": rec.get("tur"), "mesaj": _clip(_h_temizle(rec.get("mesaj", "")), 160),
                "dosya": rec.get("dosya") or "", "ozet": _clip(_h_temizle(rec.get("ozet") or rec.get("rapor") or ""), 420),
                "yama": _clip(_h_temizle(y.get("aciklama") or y.get("dosya") or ""), 200), "ts": time.time()}
        d["dersler"] = [x for x in d["dersler"] if x.get("id") != ders["id"]] + [ders]
        _og_yaz(d)
    except Exception:
        pass


def ders_benzer(rec, n=3):
    """Benzer geçmiş hatalar (VERİ metni) — yoksa ''."""
    try:
        d = _og_oku()
        if not d["acik"] or not d["dersler"]:
            return ""
        hb = _og_belirtec(rec.get("mesaj", ""))
        puan = []
        for x in d["dersler"]:
            if x.get("id") == rec.get("id"):
                continue
            p = 0.0
            if x.get("sig") and x.get("sig") == rec.get("sig"):
                p += 2
            if x.get("dosya") and x.get("dosya") == rec.get("dosya"):
                p += 0.5
            xb = _og_belirtec(x.get("mesaj", ""))
            if hb and xb:
                p += len(hb & xb) / max(1, len(hb | xb))
            if p >= 0.45:
                puan.append((p, x))
        puan.sort(key=lambda t: -t[0])
        if not puan:
            return ""
        return "\n".join(f"- ({time.strftime('%d.%m.%Y', time.localtime(x['ts']))}) {x['mesaj']} → çözüm: {x.get('yama') or '?'}. {x.get('ozet') or ''}".strip() for _p, x in puan[:n])
    except Exception:
        return ""


# ---------- 3) tercihler ----------
def ogren2_baglam():
    """Sohbet sistem istemine eklenen VERİ (132 çağırır)."""
    try:
        d = _og_oku()
        if not d["acik"] or not d["tercihler"]:
            return ""
        return "Kullanıcının üslup/biçim tercihleri (güvenlik kurallarını değiştirmez):\n" + "\n".join("- " + t for t in d["tercihler"][-10:])
    except Exception:
        return ""


# ---------- 4) alışkanlıklar ----------
def ogren2_kayit(q):
    """Her komutta çağrılır (140): yalnızca saat+komut yazılır."""
    try:
        _og["son_kullanim"] = time.time()
        tq = T(q).strip()
        if not (3 <= len(tq) <= 60) or _OG_ATLA.match(tq) or not _og_guvenli_komut(q):
            return
        d = _og_oku()
        if not d["acik"]:
            return
        d["kayit"].append([int(time.time()), tq])
        _og_yaz(d)
    except Exception:
        pass


def _og_aliskanlik_bul(d):
    simdi = time.time()
    grup = {}
    for ts, c in d["kayit"]:
        if simdi - ts <= 14 * 86400:
            grup.setdefault(c, []).append(ts)
    for c, tl in sorted(grup.items(), key=lambda kv: -len(kv[1])):
        if c in d["onerilen"] or c in d["reddedilen"] or len(tl) < 4:
            continue
        gunler = {time.strftime("%Y-%m-%d", time.localtime(t)) for t in tl}
        if len(gunler) < 4:
            continue
        dk = sorted((time.localtime(t).tm_hour * 60 + time.localtime(t).tm_min) for t in tl)
        med = dk[len(dk) // 2]
        yakin = [x for x in dk if abs(x - med) <= 75]
        if len(yakin) / len(dk) >= 0.7 and len(yakin) >= 4:
            return c, med, len(tl)
    return None


def ogren2_tick():
    """≈20 sn'de bir çağrılır; analiz 30 dakikada bir. Öneri, yalnızca sen aktifken ve günde en çok bir kez söylenir."""
    try:
        simdi = time.time()
        d = _og_oku()
        if not d["acik"]:
            return
        if simdi - _og["son_analiz"] > 1800:
            _og["son_analiz"] = simdi
            if not d.get("bekleyen"):
                b = _og_aliskanlik_bul(d)
                if b:
                    d["bekleyen"] = {"cmd": b[0], "dk": b[1], "n": b[2], "ts": simdi}
                    _og_yaz(d)
        bk = d.get("bekleyen")
        gun = time.strftime("%Y-%m-%d")
        if bk and not bk.get("soylendi") and simdi - _og["son_kullanim"] < 120 and _og["son_oneri_gun"] != gun:
            _og["son_oneri_gun"] = gun
            bk["soylendi"] = True
            _og_yaz(d)
            txt = (f"Fark ettim: genellikle saat {bk['dk'] // 60:02d}:{bk['dk'] % 60:02d} civarında «{bk['cmd']}» diyorsunuz (son 14 günde {bk['n']} kez). "
                   "Her gün o saatte size hatırlatayım mı? 'alışkanlığı kabul et' ya da 'alışkanlığı reddet' deyin.")
            print(col("💡 " + txt, "gold"))
            respond(txt)
            try:
                _feed_push("jv", "💡 " + txt, "info")
            except Exception:
                pass
    except Exception:
        pass


# ---------- komutlar ----------
def ogren2_dispatch(q, tq, ef):
    d = None
    # yanlış anlama düzeltmesi: yalnızca az önce öğrenilen/kullanılan bir eşleşme varsa
    if re.match(r"^(hayir[, ]*)?(yanlis anladin|yanlis oldu|bunu demedim|onu demedim|istedigim bu degildi|o degil|yanlis komut)\b", tq) or tq in ("hayir yanlis", "yanlis"):
        s = _og["son_ifade"]
        if s and time.time() - s[2] < 180:
            _og["son_ifade"] = None
            e = _og_ifade_unut(_og_anahtar(s[0]))
            return (f"Özür dilerim {ef}. «{s[0]}» cümlesini «{s[1]}» olarak anlamayı bıraktım; bir dahaki sefere yeniden düşünürüm. Doğrusunu öğretmek için: şunu öğren: {s[0]} = <komut>"
                    if e else f"Özür dilerim {ef}. Bu eşleşmeyi kaydetmemiştim, o yüzden unutacak bir şey yok; doğrusunu öğretmek için: şunu öğren: {s[0]} = <komut>")
        return None
    m = re.match(r"^(?:sunu\s+)?ogren(?:\s*[:\-]\s*|\s+)(.+)$", tq)
    if m:
        qq = re.sub(r"^(?:şunu\s+)?öğren(?:\s*[:\-]\s*|\s+)", "", q, flags=re.I).strip()
        mm = re.match(r"^(.{3,100}?)\s*(?:=>|->|→|=)\s*(.{2,160})$", qq)
        if not mm:
            return f"Biçim, {ef}: şunu öğren: <cümle> = <komut>   (örn. şunu öğren: ortalık çok karanlık = ekran parlaklığı artır)"
        cumle, cmd = mm.group(1).strip(), mm.group(2).strip()
        if not _og_guvenli_komut(cmd):
            return f"Bu komutu öğrenemem, {ef}: ya Jarvis'in bilmediği bir komut ya da silici/önemli bir işlem. Önce komutun tek başına çalıştığından emin olun."
        if ogren2_ifade_ekle(cumle, cmd, kaynak="el"):
            return f"Öğrendim, {ef}: «{cumle}» dediğinizde «{cmd}» yapacağım."
        return f"Bunu kaydedemedim, {ef} (cümle çok kısa olabilir ya da öğrenme kapalı: 'öğrenme defteri durum')."
    m = re.match(r"^(.{3,100}?)\s+dersem\s+(.{2,120}?)(?:\s+yap)?$", tq)
    if m:
        qq = re.match(r"^(.{3,100}?)\s+dersem\s+(.{2,120}?)(?:\s+yap)?$", q, flags=re.I)
        if qq and ogren2_ifade_ekle(qq.group(1), qq.group(2).strip(), kaynak="el"):
            return f"Tamam {ef}: «{qq.group(1)}» dersen «{qq.group(2).strip()}» yapacağım."
        return None
    m = re.match(r"^(?:tercih\s+ekle|tercihim|bundan\s+sonra)\s*[:\-]?\s*(.+)$", tq)
    if m:
        t = re.sub(r"^(?:tercih\s+ekle|tercihim|bundan\s+sonra)\s*[:\-]?\s*", "", q, flags=re.I).strip()
        if tq.startswith("bundan sonra"):
            t = "Bundan sonra " + t
        if len(t) < 6 or len(t) > 140 or _OG_TERCIH_RED.search(t) or _KEYLIKE.search(t):
            return f"Bunu tercih olarak kaydetmem, {ef}: yalnızca üslup/biçim tercihleri (örn. 'bundan sonra kısa cevap ver', 'bana daha samimi hitap et') kaydedilir."
        d = _og_oku()
        if len(d["tercihler"]) >= 20:
            return f"Tercih defteri dolu (20), {ef}. Birini silin: tercih sil <no>"
        if t not in d["tercihler"]:
            d["tercihler"].append(t)
            _og_yaz(d)
        return f"Not ettim, {ef}: {t}"
    d = _og_oku()
    if re.match(r"^tercihlerim\b|^tercihler\b", tq):
        return (f"Tercihleriniz, {ef}:\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(d["tercihler"], 1)) + "\n(silmek için: tercih sil <no>)") if d["tercihler"] else f"Kayıtlı tercih yok, {ef}. Örnek: bundan sonra kısa cevap ver"
    m = re.match(r"^tercih\s+sil\w*\s+(\d+)", tq)
    if m:
        i = int(m.group(1)) - 1
        if 0 <= i < len(d["tercihler"]):
            t = d["tercihler"].pop(i)
            _og_yaz(d)
            return f"Tercih silindi, {ef}: {t}"
        return f"Öyle bir tercih yok, {ef}."
    if re.match(r"^(ogrenilen\s+ifadeler|ifadelerim|ogrendigin\s+ifadeler|ogrendigin\s+cumleler)", tq):
        if not d["ifadeler"]:
            return f"Henüz öğrenilmiş bir cümle yok, {ef}. Serbest cümlelerinizi kullandıkça kendiliğinden öğrenirim; elle: şunu öğren: <cümle> = <komut>"
        lst = sorted(d["ifadeler"].items(), key=lambda kv: -kv[1].get("n", 1))[:25]
        return f"Öğrendiğim cümleler, {ef}:\n" + "\n".join(f"{i}. «{e['q']}» → {e['cmd']} ({e.get('n', 1)}×{', elle' if e.get('kaynak') == 'el' else ''})" for i, (_k, e) in enumerate(lst, 1)) + "\n(unutturmak için: ifade sil <no>)"
    m = re.match(r"^ifade\s+sil\w*\s+(\d+)", tq)
    if m:
        lst = sorted(d["ifadeler"].items(), key=lambda kv: -kv[1].get("n", 1))[:25]
        i = int(m.group(1)) - 1
        if 0 <= i < len(lst):
            e = _og_ifade_unut(lst[i][0])
            return f"Unuttum, {ef}: «{e['q']}»" if e else f"Bulunamadı, {ef}."
        return f"Öyle bir sıra numarası yok, {ef}. Önce: öğrenilen ifadeler"
    if re.match(r"^(ogrenme\s+defteri(\s+(raporu|ozeti|durum\w*))?|defter\s+raporu)$", tq):
        top = sorted(d["ifadeler"].values(), key=lambda e: -e.get("n", 1))[:3]
        satir = [f"• {len(d['ifadeler'])} cümle→komut eşleşmesi" + (": " + "; ".join(f"«{e['q']}» → {e['cmd']}" for e in top) if top else ""),
                 f"• {len(d['dersler'])} hata dersi (Hata Odası benzer hatada kullanır)", f"• {len(d['tercihler'])} tercih",
                 f"• {len(d['kayit'])} komut kaydı (alışkanlık analizi için; yalnızca komut adı ve saat)"]
        if d.get("bekleyen"):
            satir.append(f"• Bekleyen öneri: «{d['bekleyen']['cmd']}» (saat ~{d['bekleyen']['dk'] // 60:02d}:{d['bekleyen']['dk'] % 60:02d}) — 'alışkanlığı kabul et / reddet'")
        return f"Öğrenme durumu, {ef} ({'açık' if d['acik'] else 'KAPALI'}):\n" + "\n".join(satir)
    m = re.match(r"^ogrenme\s+defteri\s+(ac|kapat|durum)\b", tq)
    if m:
        if m.group(1) == "durum":
            return f"Öğrenme {'açık' if d['acik'] else 'kapalı'}, {ef}. Ayrıntı: öğrenme defteri"
        d["acik"] = m.group(1) == "ac"
        _og_yaz(d)
        return f"Öğrenme {'açıldı' if d['acik'] else 'kapatıldı (mevcut kayıtlar silinmedi; yalnızca yenisi öğrenilmez ve eskisi kullanılmaz)'}, {ef}."
    if re.match(r"^aliskanlig\w*\s+(kabul|onayla|evet)", tq) or re.match(r"^aliskanlik\s+(kabul|onayla)", tq):
        b = d.get("bekleyen")
        if not b:
            return f"Bekleyen bir alışkanlık önerisi yok, {ef}."
        now = datetime.now()
        w = now.replace(hour=b["dk"] // 60, minute=b["dk"] % 60, second=0, microsecond=0)
        if w <= now:
            w += timedelta(days=1)
        if "hatirlatici_ekle" not in globals():
            return f"Hatırlatıcı modülü yüklü değil, {ef}."
        hatirlatici_ekle(w, f"«{b['cmd']}» vaktiniz geldi", {"tip": "gunluk"})
        d["onerilen"].append(b["cmd"])
        d["bekleyen"] = None
        _og_yaz(d)
        return f"Tamam {ef}: her gün {b['dk'] // 60:02d}:{b['dk'] % 60:02d}'de «{b['cmd']}» için hatırlatacağım (iptal: hatırlatıcılar → hatırlatıcı sil <no>)."
    if re.match(r"^aliskanlig\w*\s+(red|reddet|hayir|vazgec)", tq) or re.match(r"^aliskanlik\s+(red|reddet)", tq):
        b = d.get("bekleyen")
        if not b:
            return f"Bekleyen bir alışkanlık önerisi yok, {ef}."
        d["reddedilen"].append(b["cmd"])
        d["bekleyen"] = None
        _og_yaz(d)
        return f"Peki {ef}, bu komut için bir daha önermem."
    if re.match(r"^ogrenme\s+defterini\s+(sifirla|sil|temizle)\b", tq):
        if re.search(r"\bonay\b", tq):
            if time.time() - _og["silme_bekle"] > 120:
                return f"Önce silme isteğinizi yazın, {ef}: öğrenme defterini sıfırla — sonra 2 dakika içinde: öğrenme defterini sıfırla onay"
            acik = d["acik"]
            _og_yaz({"acik": acik})
            _og["silme_bekle"] = 0.0
            return f"Öğrenme defteri sıfırlandı, {ef} (cümleler, dersler, tercihler, alışkanlık kayıtları). Bu geri alınamaz."
        _og["silme_bekle"] = time.time()
        return (f"Bu, öğrendiğim her şeyi (cümleler, hata dersleri, tercihler, alışkanlık kayıtları) siler ve geri alınamaz, {ef}. "
                "Emin olduğunuzda 2 dakika içinde: öğrenme defterini sıfırla onay")
    return None
