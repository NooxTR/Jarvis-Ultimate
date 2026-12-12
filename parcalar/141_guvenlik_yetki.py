# ------------------------------------------------------------------
# YETKİ VE GÜVENLİK SİSTEMİ — her komut risk seviyesine göre sınıflanır; önemli işlemlerde onay istenir; öncesi/sonrası kayıt tutulur; geri alma noktası oluşturulur
#   Seviyeler: 0 GÜVENLİ (sorgu, sohbet) · 1 DÜŞÜK (uygulama aç, medya, ses) · 2 ORTA (dosya yaz/taşı, kurulum, ayar, ekran/PC kontrolü)
#              3 YÜKSEK (silme, kapatma/uyutma, sistem ayarı, kod değiştirme, mesaj/ödeme) · 4 KRİTİK (biçimlendirme, toplu silme, kayıt defteri)
#   Politika (güvenlik mod): standart = 3 ve üstü onay ister · sıkı = 2 ve üstü · gevşek = yalnızca 4 (yalnızca PC'den ayarlanır).
#   Onay: "onayla" / "vazgeç" (90 sn). KRİTİK için "onayla <kod>" (ekranda gösterilen kod). Telefon/Telegram'dan gelen 3+ işlemler her zaman onay ister, 4 ise uzaktan yapılmaz.
#   Kayıt: ~/.jarvis/guvenlik/denetim.jsonl (komut · seviye · karar · sonuç · süre; anahtar/şifre gizlenir; hiçbir şey silinmez, büyüyünce arşivlenir).
#   Geri alma noktası: ~/.jarvis/geri_alma/<no>/ — Jarvis verisi (ayar/hafıza/not dosyaları) + komutta geçen dosya/klasörler (+ kod değişikliğinde parçalar). Yalnızca sen silersin.
# ------------------------------------------------------------------
GV_DIR = os.path.join(DATA_DIR, "guvenlik")
GV_LOG = os.path.join(GV_DIR, "denetim.jsonl")
GV_AYAR = os.path.join(GV_DIR, "ayar.json")
GV_NOKTA_DIR = os.path.join(DATA_DIR, "geri_alma")
_GV_PARCA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parcalar") if "__file__" in globals() else ""
for _d in (GV_DIR, GV_NOKTA_DIR):
    try:
        os.makedirs(_d, exist_ok=True)
    except Exception:
        pass
_gv = {"bekleyen": None, "gecis": None, "seq": 0, "sayac": {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}, "son_nokta": 0.0}
_gv_tl = threading.local()
_gv_lock = threading.RLock()
GV_SEV = {0: "GÜVENLİ", 1: "DÜŞÜK", 2: "ORTA", 3: "YÜKSEK", 4: "KRİTİK"}
GV_ONAY_SURE = 90
_GV_UZAK = ("telefon", "telegram")

# (seviye, kategori, açıklama, desen)  — desen T() ile ASCII'ye çevrilmiş metne uygulanır
_GV_KURAL = [
    (4, "yok etme", "biçimlendirme / disk bölümleme / toplu silme / kayıt defteri",
     r"\b(format\w*|diskpart|fabrika\s+ayar\w*|rm\s+-rf|del\s+/[fsq])\b|\b(tum|hepsini|butun)\s+(\w+\s+)?(dosya\w*|klasor\w*|veri\w*|not\w*|hafiza\w*|gecmis\w*)\s+(sil|kaldir|temizle)\w*|kayit\s+defter\w*\s+(sil|duzenle|degistir)"),
    (3, "güç", "bilgisayarı kapatma / yeniden başlatma / uyutma",
     r"\b(bilgisayar\w*|pc|sistem\w*|windows)\s+(kapat\w*|yeniden\s+baslat\w*|uyut\w*|uykuya)|\b(kapat\w*|yeniden\s+baslat\w*|uyut\w*)\s+(bilgisayar\w*|pc)\b|\bshutdown\b|\brestart\b"),
    (3, "silme", "dosya / not / kayıt silme",
     r"\b(sil\w*|kaldir\w*|temizle\w*|bosalt\w*|delete|remove)\b"),
    (3, "sistem ayarı", "güvenlik duvarı, Defender, başlangıç, hosts, kayıt defteri, servis, ağ, sürücü",
     r"\b(guvenlik\s+duvar\w*|firewall|defender|antivirus|hosts|registry|ortam\s+degisken\w*|baslangic\w*|dns|proxy|surucu\w*|bios|uac|uzak\s*masaustu|rdp)\b|\bservis\w*\s+(durdur|baslat|devre)"),
    (3, "kod değiştirme", "Jarvis kodu / proje dosyası / yama / script",
     r"\b(yama\s+uygula\w*|yamayi\s+uygula\w*|script\s+(ekle|onayla|yaz)\w*|kodu\s+(degistir|duzenle|guncelle|yaz)\w*|dosyayi\s+(degistir|duzenle|yaz)\w*|kendini\s+guncelle|parca\w*\s+(ekle|degistir|duzenle)|unity\s+kur\w*)\b"),
    (3, "iletişim / para", "mesaj, e-posta, ödeme, konum paylaşma",
     r"\b(mesaj|sms|whatsapp|telegram|eposta|e-posta|mail)\w*\s+(gonder|at|yaz)\w*|\bgonder\w*\s+(mesaj|sms|mail|eposta)|\b(odeme|satin\s*al|havale|transfer|fatura\s*ode)\w*|\bkonum\w*\s+(paylas|gonder)\w*"),
    (3, "telefon kontrolü", "ADB ile telefonu yönetme / WhatsApp mesajı", r"\badb\b|\btelefon\w*\s+(sifirla|format)\w*|^wp\s+\S+\s+\S+"),
    (3, "geri yükleme", "geri alma noktasına dönme (mevcut dosyaların üzerine yazar)", r"\bnoktaya\s+don\b"),
    (2, "uzaktan kontrol", "fare/klavye ile bilgisayar kullanma, tarayıcı görevi, otonom hedef",
     r"\b(ekran\s+(gorevi|ajani)|pc\s+gorevi|bilgisayari\s+kullan|web\s+gorevi|tarayicida|oyun\s+oyna|oyunu\s+oyna)\b|^oyun\s*:|^(hedef|otonom)\b|\bmobil\s+kontrol\w*\s+ac\b"),
    (2, "kurulum / indirme", "yazılım kurma, dosya indirme", r"\b(kurulum\w*|yukle\w*|indir\w*|install|pip)\b"),
    (2, "dosya yazma", "dosya oluşturma / taşıma / adlandırma", r"\b(tasi|tasin|yeniden\s+adlandir|adini\s+degistir|olustur\w*|dosya\s+yaz\w*)\b"),
    (2, "ayar değişikliği", "Jarvis/PC ayarı değiştirme",
     r"\b(ayar\w*\s+(degistir|kaydet|yap)|ses\s+(kadin|erkek|motoru|hizi|perde\w*)|ajan\s+(gemini|ollama|yerel|otomatik|model)|dogal\s+dil\s+(ac|kapat)|rutin\w*\s+(ekle|kur)|esp32?\s+esle|kisayol\s+(ekle|sil)|mobil\s+(ekran|kamera|dosyalar)\w*\s+(ac|kapat))\b"),
    (1, "günlük kullanım", "uygulama açma, medya, ses, parlaklık", r"\b(ac|baslat|kapat|durdur|oynat|ses|parlaklik|kamera|qr|medya|sustur)\w*\b"),
]
_GV_KURAL = [(s, k, a, re.compile(d)) for s, k, a, d in _GV_KURAL]
# meta/yönetim komutları ve zararsız bilinen kalıplar: kendi sözcükleri (sil/kapat…) seviyeyi yükseltmesin
_GV_GUVENLI = re.compile(r"^((?:benim\s+)?(?:adim|ismim|adi)\w*\s+(?:sil|unut|kaldir|temizle|sifirla)\w*|adb\s+(durum|liste\w*)|baslangic\s+durum|guvenlik\s+(?!duvar|yazilim)|denetim\s|islem\s+kaydi|noktalar\b|nokta\s+(listele|bilgi|olustur)|hafiza\w*\s+(duzenle|celiski|temizlik|temizle\w*|baglanti|ara|ozet|rapor|konular|onemli|durum|arsiv|sabit\w*|geri)|hafiza\w*$|test\s+lab|testleri?\s|hedefler\b|hedef\s+(durum|sonuc|plan\b)|"
                         r"mobil\s+(gonder|dosya\s+gonder|gelenler|izinler|bildirim\s+durum)|ekrani\s+temizle|terminali\s+temizle|notlarimi\s+goster|gorevler\b|ses\s+(durum|dene)|hatirlatici\w*\s+(goster|listele))")
# "onay" verme komutları: komutun kendisi kullanıcının onayıdır (Hata Odası yaması, Unity script, görev onayı) → ayrıca sorulmaz, ama kayda ve geri alma noktasına girer
_GV_ONAY_KOMUTU = re.compile(r"^(hata\s+(yama\s+)?(uygula|onayla)|yamayi\s+(uygula|onayla)|unity\s+script\s+(onayla|ekle)|hedef\s+(onayla|devam))\b")
_GV_SIR = re.compile(r"(?i)(AIza[\w\-]{10,}|AQ\.[\w\-]{20,}|gsk_\w{20,}|figd_[\w\-]{20,}|(sifre|parola|password|token|anahtar|key)\s*[:=]?\s*\S+)")


def gv_ayar():
    c = load_json(GV_AYAR, {})
    c = c if isinstance(c, dict) else {}
    return {"mod": c.get("mod") if c.get("mod") in ("standart", "siki", "gevsek") else "standart"}


def gv_kaynak():
    return getattr(_gv_tl, "kaynak", "pc")


def gv_kaynakli(kaynak, fn, *a, **k):
    """fn'yi komut kaynağı etiketiyle çalıştırır (telefon / telegram / rutin / pc)."""
    eski = getattr(_gv_tl, "kaynak", None)
    _gv_tl.kaynak = kaynak
    try:
        return fn(*a, **k)
    finally:
        _gv_tl.kaynak = eski or "pc"


def gv_telefon_komut(text):
    return gv_kaynakli("telefon", voice_cmd, text, True)


def _gv_temiz(s, n=300):
    return _GV_SIR.sub("[gizli]", re.sub(r"\s+", " ", str(s or "")))[:n]


def gv_siniflandir(cmd, kaynak=None):
    """Komutu risk seviyesine göre sınıflar → {seviye, ad, kategori, aciklama, onayli, onay_gerek, kod_gerek, uzak}"""
    kaynak = kaynak or gv_kaynak()
    try:
        tc = T(fix_wake(str(cmd or "")))[:600]
    except Exception:
        tc = T(str(cmd or ""))[:600]
    sev, kat, acik = 0, "sorgu / sohbet", "bilgi alma, sohbet"
    if tc and not _GV_GUVENLI.match(tc):
        for s, k, a, rx in _GV_KURAL:
            if s > sev and rx.search(tc):
                sev, kat, acik = s, k, a
        if sev < 3:
            try:
                _dd_hazirla()
                if " ".join(tc.split()[:2]) in _dd["tehlike"] and not re.search(r"\b(durum|goster|listele)\b", tc):
                    sev, kat, acik = 3, "yardımda tehlikeli işaretli", "yardım menüsünde 'tehlikeli' (d) olarak işaretli komut"
            except Exception:
                pass
    if sev >= 2 and sev < 4:
        try:                                                 # emir değil, anlatı cümlesi ("dün dosyayı sildim") → onay sorma
            if "sohbet_mi" in globals() and sohbet_mi(str(cmd or "")):
                sev, kat, acik = 0, "sohbet (anlatı)", "komut değil, sohbet cümlesi"
        except Exception:
            pass
    onayli = bool(re.search(r"\bonay\b", tc)) or bool(_GV_ONAY_KOMUTU.match(tc))
    uzak = kaynak in _GV_UZAK
    esik = {"standart": 3, "siki": 2, "gevsek": 4}[gv_ayar()["mod"]]
    if uzak:
        esik = min(esik, 3)                                  # uzaktan gelen 3+ işlem her zaman onay ister
    return {"seviye": sev, "ad": GV_SEV[sev], "kategori": kat, "aciklama": acik, "onayli": onayli, "uzak": uzak, "kaynak": kaynak,
            "onay_gerek": sev >= esik and not onayli, "kod_gerek": sev >= 4 and not onayli, "uzak_yasak": uzak and sev >= 4}


# ---------- denetim kaydı ----------
def _gv_yaz(rec):
    with _gv_lock:
        try:
            os.makedirs(GV_DIR, exist_ok=True)
            if os.path.exists(GV_LOG) and os.path.getsize(GV_LOG) > 3 * 1024 * 1024:       # arşivle (silme yok)
                os.replace(GV_LOG, os.path.join(GV_DIR, "denetim_" + time.strftime("%Y%m%d_%H%M%S") + ".jsonl"))
            with open(GV_LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except Exception:
            pass


def gv_kayit(ad, metin, seviye=0, kaynak="", **ek):
    """Diğer modüllerin işlem kaydı yazması için genel kapı."""
    _gv["seq"] += 1
    rec = {"id": "g%06d" % _gv["seq"], "t": int(time.time()), "faz": "olay", "kaynak": kaynak or gv_kaynak(), "komut": _gv_temiz(f"{ad}: {metin}"), "seviye": int(seviye), "kategori": ad}
    rec.update({k: v for k, v in ek.items() if isinstance(v, (str, int, float, bool)) or v is None})
    _gv_yaz(rec)
    return rec["id"]


def gv_kayitlar(n=10):
    try:
        with open(GV_LOG, "r", encoding="utf-8") as f:
            satir = f.readlines()[-max(1, n) * 4:]
    except Exception:
        return []
    out = []
    for s in satir:
        try:
            out.append(json.loads(s))
        except Exception:
            pass
    return out[-n:]


# ---------- geri alma noktaları ----------
_GV_VERI_ATLA = {"geri_alma", "sesli_notlar", "ses_onbellek", "raporlar", "gelen", "verilen", "test_lab", "hedefler", "__pycache__"}


def _gv_veri_dosyalari(limit_mb=40):
    out, toplam = [], 0
    for kok, dizinler, dosyalar in os.walk(DATA_DIR):
        dizinler[:] = [d for d in dizinler if d not in _GV_VERI_ATLA and os.path.relpath(os.path.join(kok, d), DATA_DIR).count(os.sep) < 2]
        for ad in dosyalar:
            if not ad.endswith((".json", ".txt", ".md")) or ad.startswith("_"):
                continue
            p = os.path.join(kok, ad)
            try:
                b = os.path.getsize(p)
            except Exception:
                continue
            if b > 1_500_000 or toplam + b > limit_mb * 1048576 or "denetim" in ad:
                continue
            toplam += b
            out.append(p)
    return out


def _gv_yol_adaylari(cmd):
    """Komutta geçen (var olan) dosya/klasör yolları — ev klasörünün içinde olanlar."""
    ev = os.path.realpath(os.path.expanduser("~"))
    adaylar = re.findall(r'"([^"]{3,260})"|\'([^\']{3,260})\'|((?:[A-Za-z]:[\\/]|~[\\/]|/)[^\s,;"\']{2,260})', str(cmd or ""))
    out = []
    for a in adaylar:
        s = next((x for x in a if x), "")
        p = os.path.realpath(os.path.expanduser(s))
        if (p == ev or p.startswith(ev + os.sep)) and os.path.exists(p) and p not in out and not p.startswith(os.path.realpath(DATA_DIR) + os.sep):
            out.append(p)
    return out[:5]


def _gv_kopya(kaynak, hedef_kok, ogeler, tur, sinir_mb=100, sinir_dosya=300):
    """kaynak (dosya/klasör) → hedef_kok altına kopyalar; manifeste ekler."""
    n = len(ogeler)
    ad = f"{n:03d}_" + re.sub(r"[^\w.\-]", "_", os.path.basename(kaynak.rstrip("\\/")) or "kok")[:60]
    hedef = os.path.join(hedef_kok, ad)
    try:
        if os.path.isdir(kaynak):
            say = boyut = 0
            for k, _, ds in os.walk(kaynak):
                for d in ds:
                    say += 1
                    try:
                        boyut += os.path.getsize(os.path.join(k, d))
                    except Exception:
                        pass
                if say > sinir_dosya or boyut > sinir_mb * 1048576:
                    return False
            shutil.copytree(kaynak, hedef)
        else:
            if os.path.getsize(kaynak) > 50 * 1048576:
                return False
            os.makedirs(hedef_kok, exist_ok=True)
            shutil.copy2(kaynak, hedef)
        ogeler.append({"tur": tur, "kaynak": kaynak, "saklanan": ad, "dizin": os.path.isdir(kaynak)})
        return True
    except Exception:
        return False


def gv_nokta_olustur(etiket="elle", yollar=None, kod=False, veri=True):
    """Geri alma noktası → {id, oge, boyut_kb}"""
    with _gv_lock:
        nid = time.strftime("%Y%m%d-%H%M%S")
        kok = os.path.join(GV_NOKTA_DIR, nid)
        k = 1
        while os.path.exists(kok):
            k += 1
            kok = os.path.join(GV_NOKTA_DIR, f"{nid}-{k}")
        nid = os.path.basename(kok)
        dosya_kok = os.path.join(kok, "dosyalar")
        os.makedirs(dosya_kok, exist_ok=True)
        ogeler = []
        if veri:
            for p in _gv_veri_dosyalari():
                rel = os.path.relpath(p, DATA_DIR)
                hedef = os.path.join(dosya_kok, "veri", rel)
                try:
                    os.makedirs(os.path.dirname(hedef), exist_ok=True)
                    shutil.copy2(p, hedef)
                    ogeler.append({"tur": "veri", "kaynak": p, "saklanan": os.path.join("veri", rel), "dizin": False})
                except Exception:
                    pass
        if kod and _GV_PARCA_DIR and os.path.isdir(_GV_PARCA_DIR):
            for p in sorted(glob.glob(os.path.join(_GV_PARCA_DIR, "*.py"))):
                hedef = os.path.join(dosya_kok, "kod", os.path.basename(p))
                try:
                    os.makedirs(os.path.dirname(hedef), exist_ok=True)
                    shutil.copy2(p, hedef)
                    ogeler.append({"tur": "kod", "kaynak": p, "saklanan": os.path.join("kod", os.path.basename(p)), "dizin": False})
                except Exception:
                    pass
        for y in (yollar or []):
            _gv_kopya(y, os.path.join(dosya_kok, "yol"), ogeler, "yol")
        boyut = sum(os.path.getsize(os.path.join(k_, f)) for k_, _, fs in os.walk(kok) for f in fs)
        meta = {"id": nid, "t": int(time.time()), "etiket": _gv_temiz(etiket, 120), "ogeler": ogeler, "boyut": boyut}
        save_json(os.path.join(kok, "manifest.json"), meta)
        _gv["son_nokta"] = time.time()
        return {"id": nid, "oge": len(ogeler), "boyut_kb": boyut // 1024}


def gv_noktalar():
    out = []
    try:
        for ad in sorted(os.listdir(GV_NOKTA_DIR), reverse=True):
            m_ = load_json(os.path.join(GV_NOKTA_DIR, ad, "manifest.json"), None)
            if isinstance(m_, dict):
                out.append(m_)
    except Exception:
        pass
    return out


def _gv_nokta_bul(ref):
    liste = gv_noktalar()
    ref = str(ref or "").strip().lower()
    if not liste:
        return None
    if ref in ("son", "sonuncu", ""):
        return liste[0]
    if ref.isdigit() and 1 <= int(ref) <= len(liste):
        return liste[int(ref) - 1]
    return next((x for x in liste if x["id"].lower().startswith(ref)), None)


def gv_nokta_yukle(nokta):
    """Noktayı geri yükler. Önce MEVCUT durumun yeni bir noktasını alır (geri yükleme de geri alınabilir). → (yüklenen, atlanan, kod_var)"""
    yollar = [o["kaynak"] for o in nokta["ogeler"] if o["tur"] == "yol"]
    gv_nokta_olustur("geri yükleme öncesi · " + nokta["id"], yollar=[y for y in yollar if os.path.exists(y)], kod=any(o["tur"] == "kod" for o in nokta["ogeler"]))
    kok = os.path.join(GV_NOKTA_DIR, nokta["id"], "dosyalar")
    ok = atla = 0
    kod = False
    for o in nokta["ogeler"]:
        src = os.path.join(kok, o["saklanan"]) if o["tur"] != "yol" else os.path.join(kok, "yol", o["saklanan"])
        try:
            if o.get("dizin"):
                if os.path.exists(o["kaynak"]):
                    shutil.copytree(src, o["kaynak"], dirs_exist_ok=True)
                else:
                    shutil.copytree(src, o["kaynak"])
            else:
                os.makedirs(os.path.dirname(o["kaynak"]), exist_ok=True)
                shutil.copy2(src, o["kaynak"])
            ok += 1
            kod = kod or o["tur"] == "kod"
        except Exception:
            atla += 1
    return ok, atla, kod


def gv_nokta_sil(nokta):
    shutil.rmtree(os.path.join(GV_NOKTA_DIR, nokta["id"]), ignore_errors=True)


# ---------- kapı ----------
def _gv_kod():
    return "".join(random.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(4))


def _gv_onay_metni(c, cmd, ef, kod=None):
    s = (f"Bu işlem {c['ad']} riskli, {ef}: {c['kategori']} ({c['aciklama']}).\n«{_gv_temiz(cmd, 120)}»\n")
    if c["kod_gerek"]:
        return s + f"KRİTİK olduğu için kod gerekiyor. Yapmamı istiyorsanız şunu yazın: onayla {kod}  — vazgeçmek için: vazgeç. ({GV_ONAY_SURE} sn)"
    return s + f"Yapmamı istiyorsanız 'onayla', vazgeçmek için 'vazgeç' deyin. ({GV_ONAY_SURE} sn)"


def gv_bekleyen_bilgi():
    b = _gv["bekleyen"]
    if not b or time.time() - b["ts"] > GV_ONAY_SURE:
        return None
    return {"komut": b["cmd"], "seviye": b["sev"], "ad": GV_SEV[b["sev"]], "kalan": int(GV_ONAY_SURE - (time.time() - b["ts"])), "kod_gerek": b["kod"] is not None, "kaynak": b["kaynak"]}


def gv_onay_ver(evet, kaynak="pc", kod=None):
    """Bekleyen onayı verir/reddeder (telefon düğmeleri de bunu çağırır) → (ok, mesaj, çalıştırılacak_komut|None)"""
    with _gv_lock:
        b = _gv["bekleyen"]
        if not b:
            return False, "Bekleyen bir onay yok.", None
        if time.time() - b["ts"] > GV_ONAY_SURE:
            _gv["bekleyen"] = None
            _gv_yaz({"id": b["id"], "t": int(time.time()), "faz": "zaman_asimi", "kaynak": b["kaynak"], "komut": _gv_temiz(b["cmd"]), "seviye": b["sev"]})
            return False, "Onay süresi doldu; işlem yapılmadı.", None
        if not evet:
            _gv["bekleyen"] = None
            _gv_yaz({"id": b["id"], "t": int(time.time()), "faz": "reddedildi", "kaynak": kaynak, "komut": _gv_temiz(b["cmd"]), "seviye": b["sev"]})
            return True, "Vazgeçildi, işlem yapılmadı.", None
        if b["kod"] is not None and str(kod or "").lower() != b["kod"]:
            return False, "KRİTİK işlem için kod gerekli: onayla " + b["kod"], None
        if kaynak in _GV_UZAK and b["kod"] is not None:
            return False, "KRİTİK işlemler uzaktan onaylanamaz; PC'den yapın.", None
        _gv["bekleyen"] = None
        _gv["gecis"] = (T(fix_wake(b["cmd"])), time.time())
        _gv_yaz({"id": b["id"], "t": int(time.time()), "faz": "onaylandi", "kaynak": kaynak, "komut": _gv_temiz(b["cmd"]), "seviye": b["sev"]})
        return True, "Onaylandı.", b["cmd"]


def _gv_gecis_var(tc):
    g = _gv["gecis"]
    return bool(g) and g[0] == tc and time.time() - g[1] < 30


def _gv_onay_iste(c, q, ef, kaynak):
    kod = _gv_kod() if c["kod_gerek"] else None
    _gv["seq"] += 1
    gid = "g%06d" % _gv["seq"]
    _gv["bekleyen"] = {"cmd": q, "sev": c["seviye"], "kod": kod, "ts": time.time(), "id": gid, "kaynak": kaynak}
    _gv_yaz({"id": gid, "t": int(time.time()), "faz": "onay_istendi", "kaynak": kaynak, "komut": _gv_temiz(q), "seviye": c["seviye"], "kategori": c["kategori"]})
    try:
        _feed_push("jv", f"⚠ Onay bekleniyor ({c['ad']}): {_clip(_gv_temiz(q), 90)}", "warn")
        send_notif("J.A.R.V.I.S onay", f"{c['ad']}: {_clip(q, 80)}")
        if "esp_olay_gonder" in globals():
            esp_olay_gonder("onay", f"{c['kategori']}: {_clip(q, 100)}")
    except Exception:
        pass
    return _gv_onay_metni(c, q, ef, kod)


def gv_terminal_kapi(raw):
    """terminal_command (adb/rutin/wp/başlangıç/kısayol) komutları process_cmd'yi atlar; burada aynı kapıdan geçirilir. True → durduruldu/onay istendi."""
    q = fix_wake(raw)
    tc = T(q)
    kaynak = gv_kaynak()
    if _gv_gecis_var(tc):
        return False
    c = gv_siniflandir(q, kaynak)
    ef = f"efendim {mem['isim']}" if mem.get("isim") else "efendim"
    if c["uzak_yasak"]:
        gv_kayit("engellendi", q, c["seviye"], kaynak)
        respond(f"Bu işlem KRİTİK ({c['kategori']}); {kaynak} üzerinden yapılamaz, {ef}.")
        return True
    if c["onay_gerek"]:
        _gv["sayac"][c["seviye"]] += 1
        conv_add("u", q)
        respond(_gv_onay_iste(c, q, ef, kaynak))
        return True
    if c["seviye"] >= 1:
        gv_kayit("terminal_komut", q, c["seviye"], kaynak)
    return False


def gv_kapi(q):
    """Komut hattının girişi. None → devam; str → bu yanıtı ver, komutu çalıştırma; True → tamamen işlendi."""
    q = fix_wake(q)
    tc = T(q)
    ef = f"efendim {mem['isim']}" if mem.get("isim") else "efendim"
    kaynak = gv_kaynak()
    b = _gv["bekleyen"]
    if b and time.time() - b["ts"] > GV_ONAY_SURE:
        msg_ = gv_onay_ver(True, kaynak)[1]                 # süre dolduysa zaman aşımı kaydı + temizlik
        b = None
        if re.match(r"^(?:onayla|onayliyorum|onay veriyorum|vazgec|reddet|iptal|hayir)(?:\s+[a-z0-9]{3,6})?\s*[.!]?$", tc):
            return msg_
    if b:
        m = re.match(r"^(?:onayla|onayliyorum|onay veriyorum)(?:\s+([a-z0-9]{3,6}))?\s*[.!]?$", tc)
        if m:
            ok, msg, cmd = gv_onay_ver(True, kaynak, m.group(1))
            if cmd:
                respond(f"{msg} Yapıyorum, {ef}.")
                if not terminal_command(cmd):                      # adb/wp/başlangıç gibi terminal komutları da onaydan sonra çalışır
                    _process_cmd_ic(cmd)
                return True
            return msg
        if re.match(r"^(vazgec|reddet|iptal|hayir)\s*[.!]?$", tc):
            return gv_onay_ver(False, kaynak)[1]
    c = gv_siniflandir(q, kaynak)
    _gv["sayac"][c["seviye"]] += 1
    gecis = _gv_gecis_var(tc)
    if gecis:
        _gv["gecis"] = None
    if c["uzak_yasak"]:
        _gv_yaz({"id": gv_kayit("engellendi", q, c["seviye"], kaynak), "t": int(time.time()), "faz": "engellendi"})
        return f"Bu işlem KRİTİK ({c['kategori']}); {kaynak} üzerinden yapılamaz, {ef}. Gerekirse bilgisayarın başından yapın."
    if c["onay_gerek"] and not gecis:
        return _gv_onay_iste(c, q, ef, kaynak)
    # çalışacak: kayıt (öncesi) + gerekirse geri alma noktası
    nokta = None
    if c["seviye"] >= 3 or (c["seviye"] == 2 and c["kategori"] in ("dosya yazma", "ayar değişikliği")):
        try:
            yollar = _gv_yol_adaylari(q) if c["seviye"] >= 3 else []
            nokta = gv_nokta_olustur(f"{c['ad']} · {_gv_temiz(q, 80)}", yollar=yollar, kod=(c["kategori"] == "kod değiştirme"))["id"]
        except Exception:
            nokta = None
    if c["seviye"] >= 1:
        _gv["seq"] += 1
        gid = "g%06d" % _gv["seq"]
        _gv_yaz({"id": gid, "t": int(time.time()), "faz": "once", "kaynak": kaynak, "komut": _gv_temiz(q), "seviye": c["seviye"], "kategori": c["kategori"],
                 "onay": "onaylı" if (gecis or c["onayli"]) else "otomatik", "nokta": nokta})
        _gv_tl.acik = {"id": gid, "t0": time.time(), "sev": c["seviye"], "nokta": nokta}
    return None


def gv_sonra(hata=None):
    """process_cmd bitince: sonuç kaydı."""
    a = getattr(_gv_tl, "acik", None)
    if not a:
        return
    _gv_tl.acik = None
    sonuc = ""
    try:
        for x in reversed(conv_load()[-6:]):
            if x.get("r") == "j" and x.get("t", 0) >= int(a["t0"]) - 1:
                sonuc = x.get("x", "")
                break
    except Exception:
        pass
    _gv_yaz({"id": a["id"], "t": int(time.time()), "faz": "sonra", "ok": hata is None, "sonuc": _gv_temiz(("HATA: " + str(hata)) if hata else sonuc, 160), "sn": round(time.time() - a["t0"], 1), "nokta": a["nokta"]})


# ---------- komutlar ----------
def _gv_satir(r):
    z = time.strftime("%d.%m %H:%M", time.localtime(r.get("t", 0)))
    faz = {"once": "→", "sonra": "✔" if r.get("ok", True) else "✖", "onay_istendi": "⏳ onay istendi", "onaylandi": "👍 onaylandı", "reddedildi": "🚫 reddedildi",
           "zaman_asimi": "⌛ zaman aşımı", "engellendi": "⛔ engellendi", "olay": "•"}.get(r.get("faz"), r.get("faz", ""))
    govde = r.get("komut") or r.get("sonuc") or ""
    if r.get("faz") == "sonra":
        govde = f"{r.get('sonuc', '')} ({r.get('sn', 0)} sn)"
    return f"{z} {GV_SEV.get(r.get('seviye'), ''):7s} {faz} {_clip(govde, 90)}".replace("  ", " ")


def gv_dispatch(q, tq, ef):
    if re.match(r"^(guvenlik\s+)?bekleyen\s+onay", tq):
        b = gv_bekleyen_bilgi()
        return (f"Bekleyen onay, {ef}: «{_clip(_gv_temiz(b['komut']), 100)}» ({b['ad']}) — {b['kalan']} sn kaldı. 'onayla' ya da 'vazgeç' deyin." if b else f"Bekleyen onay yok, {ef}.")
    m = re.match(r"^(?:guvenlik|denetim|islem)\s+(?:kayit\w*|kaydi|gunlugu)(?:\s+(\d{1,2}))?\s*$", tq) or re.match(r"^islem\s+kaydi(?:\s+(\d{1,2}))?\s*$", tq)
    if m:
        n = int(m.group(1) or 10)
        r = gv_kayitlar(n)
        return (f"Son {len(r)} işlem kaydı, {ef}:\n" + "\n".join(_gv_satir(x) for x in r)) if r else f"Henüz kayıt yok, {ef}."
    if re.match(r"^guvenlik\s+(ozet|durum|rapor)\b", tq):
        say = _gv["sayac"]
        liste = gv_noktalar()
        kb = sum(x.get("boyut", 0) for x in liste) // 1024
        b = gv_bekleyen_bilgi()
        return (f"Güvenlik özeti, {ef}:\n• Mod: {gv_ayar()['mod']} (standart: YÜKSEK ve üstü onay ister)\n• Bu oturumda komutlar: " + " · ".join(f"{GV_SEV[k]} {say[k]}" for k in range(5)) +
                f"\n• Geri alma noktaları: {len(liste)} ({kb // 1024 if kb > 2048 else kb} {'MB' if kb > 2048 else 'KB'})" + (" — çok yer tutuyor, eskileri 'nokta sil <no> onay' ile silebilirsiniz" if kb > 512 * 1024 else "") +
                (f"\n• Bekleyen onay: «{_clip(b['komut'], 60)}»" if b else "") + "\n• Kayıt: 'güvenlik kayıt' · Seviye sorgusu: 'güvenlik seviye <komut>' · Noktalar: 'noktalar'")
    kalan = q.strip().split(None, 2)[2] if len(q.split()) >= 3 else ""
    if tq.startswith("guvenlik seviye") and kalan:
        c = gv_siniflandir(kalan)
        return (f"«{_clip(kalan, 80)}» → seviye {c['seviye']} {c['ad']} ({c['kategori']}: {c['aciklama']}). " +
                ("Onay ister." + (" KRİTİK: kod da ister." if c["kod_gerek"] else "") if c["onay_gerek"] else "Onay istemeden çalışır.") +
                (" Çalışmadan önce geri alma noktası alınır." if c["seviye"] >= 3 else ""))
    if re.match(r"^guvenlik\s+kural", tq):
        return (f"Risk seviyeleri, {ef}:\n• 0 GÜVENLİ: sorular, sohbet, bilgi\n• 1 DÜŞÜK: uygulama aç, medya, ses, parlaklık\n• 2 ORTA: dosya yaz/taşı, kurulum, ayar, ekran/PC kontrolü, hedef görevleri\n"
                "• 3 YÜKSEK: silme, kapatma/uyutma, sistem ayarı, kod değiştirme, mesaj/ödeme → onay + geri alma noktası\n• 4 KRİTİK: biçimlendirme, toplu silme, kayıt defteri → kodlu onay (uzaktan yapılamaz)\n"
                "Mod: güvenlik mod standart|sıkı|gevşek (yalnızca PC'den)")
    m = re.match(r"^guvenlik\s+mod\w*\s+(standart|siki|gevsek)\b(\s+onay)?\s*$", tq)
    if m:
        if gv_kaynak() in _GV_UZAK:
            return f"Güvenlik modu yalnızca bilgisayardan değiştirilir, {ef}."
        if m.group(1) == "gevsek" and not m.group(2):
            return f"Gevşek modda yalnızca KRİTİK işlemler onay ister, {ef}. Gerçekten istiyorsanız: güvenlik mod gevşek onay"
        save_json(GV_AYAR, {"mod": m.group(1)})
        return f"Güvenlik modu: {m.group(1)}, {ef}. " + {"standart": "YÜKSEK ve KRİTİK işlemler onay ister.", "siki": "ORTA ve üstü her işlem onay ister.", "gevsek": "yalnızca KRİTİK işlemler onay ister."}[m.group(1)]
    # geri alma noktaları
    if re.match(r"^nokta\s+olustur", tq):
        r = gv_nokta_olustur(kalan or "elle", kod=True)
        return f"Geri alma noktası oluşturuldu, {ef}: {r['id']} ({r['oge']} öğe, {r['boyut_kb']} KB; Jarvis verisi + kod). Dönmek için: noktaya dön {r['id']}"
    if re.match(r"^(geri alma\s+)?noktalar(i)?(\s+listele)?\s*$", tq) or re.match(r"^geri alma noktalar", tq):
        liste = gv_noktalar()
        if not liste:
            return f"Henüz geri alma noktası yok, {ef}. Riskli bir işlem öncesinde otomatik oluşur; elle: nokta oluştur [ad]"
        return f"Geri alma noktaları, {ef} (yeni → eski):\n" + "\n".join(
            f"{i}. {x['id']} · {time.strftime('%d.%m %H:%M', time.localtime(x['t']))} · {x['etiket']} ({len(x['ogeler'])} öğe, {x.get('boyut', 0) // 1024} KB)" for i, x in enumerate(liste[:15], 1)) + \
            ("\n… daha fazlası var" if len(liste) > 15 else "") + "\nDönmek: noktaya dön <no|son> · Ayrıntı: nokta bilgi <no> · Silmek (yalnızca siz): nokta sil <no> onay"
    m = re.match(r"^nokta\s+bilgi\s*(\S*)\s*$", tq)
    if m:
        n = _gv_nokta_bul(m.group(1))
        if not n:
            return f"Böyle bir nokta yok, {ef} ('noktalar' ile numaralara bakın)."
        tur = {}
        for o in n["ogeler"]:
            tur[o["tur"]] = tur.get(o["tur"], 0) + 1
        yol = [o["kaynak"] for o in n["ogeler"] if o["tur"] == "yol"]
        return f"Nokta {n['id']}, {ef}: {n['etiket']}\n• Veri dosyası: {tur.get('veri', 0)} · Kod parçası: {tur.get('kod', 0)} · Dosya/klasör: {tur.get('yol', 0)}" + (("\n• " + "\n• ".join(_clip(y, 100) for y in yol)) if yol else "")
    m = re.match(r"^noktaya\s+don\s*(\S*)(\s+onay)?\s*$", tq)
    if m:
        n = _gv_nokta_bul(m.group(1))
        if not n:
            return f"Böyle bir nokta yok, {ef} ('noktalar' ile numaralara bakın)."
        ok, atla, kod = gv_nokta_yukle(n)
        return (f"Nokta {n['id']} geri yüklendi, {ef}: {ok} öğe" + (f", {atla} öğe yüklenemedi" if atla else "") + ". Öncesindeki durum da yeni bir noktaya alındı (geri dönülebilir)." +
                (" Kod parçaları değiştiği için Jarvis'i yeniden başlatın." if kod else " Ayar/hafıza değişiklikleri için Jarvis'i yeniden başlatmanız gerekebilir."))
    m = re.match(r"^nokta\s+sil\w*\s*(\S*)\s+onay\s*$", tq)
    if m:
        if gv_kaynak() in _GV_UZAK:
            return f"Geri alma noktaları yalnızca bilgisayardan silinir, {ef}."
        n = _gv_nokta_bul(m.group(1))
        if not n or not m.group(1):
            return f"Hangi nokta, {ef}? 'noktalar' ile numaraya bakın: nokta sil <no> onay"
        gv_nokta_sil(n)
        gv_kayit("nokta_silindi", n["id"], 3, gv_kaynak())
        return f"{n['id']} noktası silindi, {ef}."
    return None
