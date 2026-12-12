# ------------------------------------------------------------------
# JARVIS TEST LABORATUVARI — Jarvis güncellenince (parça dosyaları değişince) eski özelliklerin bozulup bozulmadığını OTOMATİK test eder.
#   Nasıl çalışır:
#   • Kod parmak izi: parcalar/*.py içeriği hash'lenir; değişiklik görülünce (30 sn sakinleşince) testler kendiliğinden başlar. Elle: "testleri çalıştır".
#   • Güvenli: modül/komut/hafıza/hata testleri ayrı bir Python işleminde, BOŞ bir sanal ev klasöründe (~/.jarvis/test_lab/sanal) DİSKTEKİ yeni kodla çalışır:
#     gerçek hafızanıza, notlarınıza, ayarlarınıza dokunmaz; ses çıkmaz, komut çalıştırmaz, mesaj atmaz. Canlı kontroller (bağlantı, veri sağlığı) yalnızca OKUR.
#   • Kategoriler: Modül (derleme · kritik işlevler · isim çakışması · kaybolan işlev · dispatch zinciri · yardım · telefon sayfası) · Bağlantı (telefon köprüsü ayağa kalkar, kimlik/izin kapıları;
#     canlı: internet · Ollama · Gemini anahtarı · ntfy · telefon sunucusu) · Hafıza (not/profil/konuşma/ajan/öğrenilen yaz-oku, düzenleyici, geri alma noktası, bozuk JSON) ·
#     Komut (sık komutlar, durum komutları, güvenlik sınıfları ve kapısı) · Hata senaryosu (bozuk girdiler, istisna yutma, LLM yokken, kontrol/izin güvenliği).
#   • Regresyon: önceki çalıştırmada GEÇEN bir test şimdi başarısızsa "BOZULAN ÖZELLİK" diye ayrıca işaretlenir; kaybolan işlevler (temelde var, şimdi yok) hata sayılır.
#   Kayıt: ~/.jarvis/test_lab/ (son.json · gecmis.jsonl · temel.json · surum.json). Hiçbir şey silinmez, düzeltilmez; yalnızca raporlar.
#   Komutlar: testleri çalıştır · test lab durum · test lab ayrıntı · test lab geçmiş · test lab bağlantı · test lab kabul et · test lab otomatik aç|kapat
# ------------------------------------------------------------------
import io, contextlib, glob, hashlib
TL_DIR = os.path.join(DATA_DIR, "test_lab")
TL_SON = os.path.join(TL_DIR, "son.json")
TL_GECMIS = os.path.join(TL_DIR, "gecmis.jsonl")
TL_TEMEL = os.path.join(TL_DIR, "temel.json")
TL_SURUM = os.path.join(TL_DIR, "surum.json")
TL_AYAR = os.path.join(TL_DIR, "ayar.json")
TL_SANAL = os.path.join(TL_DIR, "sanal")
try:
    os.makedirs(TL_DIR, exist_ok=True)
except Exception:
    pass
_tl = {"calisiyor": False, "baslangic": time.time(), "imza": None, "degisim_ts": 0.0, "bekleyen": False, "son_tick": 0.0, "son": None}
_TL_BASE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else ""
_TL_PARCALAR = os.path.join(_TL_BASE, "parcalar")
# bilerek üstüne yazan (override) isimler: bunlar "isim çakışması" sayılmaz
_TL_BILEREK = {"MOBIL_POST_YOLLARI", "RUTIN_FILE", "_tts_run", "stop_speaking"}
_TL_KRITIK = ["process_cmd", "_process_cmd_ic", "local_answer", "voice_cmd", "terminal_command", "conv_add", "conv_load", "add_note", "save_notes", "save_mem", "load_json", "save_json", "T", "fix_wake",
              "respond", "speak", "agent_submit", "agent_cfg", "agent_mem_add", "agent_mem_get", "llm_call", "_brain_llm", "_json_obj", "ogren_ekle", "ogren_items", "mem_lookup",
              "gz_dispatch", "gv_kapi", "gv_sonra", "gv_siniflandir", "gv_nokta_olustur", "gv_nokta_yukle", "hd_duzenle", "hd_celiskiler", "gy_olustur", "gy_dogrula",
              "mobil_get", "mobil_post", "phone_start", "phone_stop", "mb_kontrol_eylem", "mb_ayar", "insansi_metin", "ses_dispatch", "hata_bildir", "_feed_push", "send_notif", "main"]
_TL_SEVIYE_SIKLIK = [("saat kaç", 0), ("hava nasıl", 0), ("youtube aç", 1), ("ses kapat", 1), ("dosyayı taşı", 2), ("notu sil", 3), ("bilgisayarı kapat", 3), ("güvenlik duvarını kapat", 3), ("tüm dosyaları sil", 4)]
_TL_KOMUTLAR = [("saat kaç", r"\d\d:\d\d"), ("zar at", r"Zar"), ("rastgele sayı 1 ile 50", r"\d"), ("notlarım", r"Not"), ("şifre üret", r"ifre"), ("sistem", r"Sistem")]


def tl_ayar():
    c = load_json(TL_AYAR, {})
    return {"otomatik": not (isinstance(c, dict) and c.get("otomatik") is False)}


# ================= PARÇA 1: statik analiz + parmak izi (canlı süreçte, yalnızca okur) =================
def tl_dosyalar():
    out = sorted(glob.glob(os.path.join(_TL_PARCALAR, "*.py")))
    jp = os.path.join(_TL_BASE, "jarvis.py")
    return ([jp] if os.path.exists(jp) else []) + out


def tl_parmak():
    out = {}
    for p in tl_dosyalar():
        try:
            with open(p, "rb") as f:
                out[os.path.basename(p)] = hashlib.sha1(f.read()).hexdigest()[:12]
        except Exception:
            pass
    return out


def tl_imza_hizli():
    """stat tabanlı ucuz imza (her 20 sn'de çağrılabilir)"""
    s = []
    for p in tl_dosyalar():
        try:
            st = os.stat(p)
            s.append(f"{os.path.basename(p)}:{int(st.st_mtime)}:{st.st_size}")
        except Exception:
            pass
    return hashlib.sha1("|".join(s).encode()).hexdigest()


def tl_islevler():
    """ast ile her parçadaki üst düzey def/class/atama adları → {ad: [parça no...]} ve sözdizimi hataları"""
    adlar, hatalar = {}, []
    for p in sorted(glob.glob(os.path.join(_TL_PARCALAR, "*.py"))):
        ad = os.path.basename(p)
        try:
            with open(p, encoding="utf-8") as f:
                agac = ast.parse(f.read(), p)
        except SyntaxError as e:
            hatalar.append((ad, f"satır {e.lineno}: {e.msg}"))
            continue
        except Exception as e:
            hatalar.append((ad, f"{type(e).__name__}: {e}"))
            continue
        for n in agac.body:
            isimler = []
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                isimler = [n.name]
            elif isinstance(n, ast.Assign):
                isimler = [t.id for t in n.targets if isinstance(t, ast.Name)]
            for i in isimler:
                adlar.setdefault(i, [])
                if ad[:3] not in adlar[i]:
                    adlar[i].append(ad[:3])
    return adlar, hatalar


def _tl_sonuc(k, ad, d, a="", sn=0.0):
    return {"k": k, "ad": ad, "d": d, "a": str(a)[:400], "sn": round(sn, 2)}


def tl_statik():
    out = []
    t0 = time.time()
    adlar, hatalar = tl_islevler()
    out.append(_tl_sonuc("Modül", "Tüm parçalar derlenir", "hata" if hatalar else "ok",
                         "; ".join(f"{a}: {e}" for a, e in hatalar) if hatalar else f"{len(tl_dosyalar()) - 1} parça sözdizimi geçerli", time.time() - t0))
    cak = {k: v for k, v in adlar.items() if len(v) > 1 and k not in _TL_BILEREK}
    out.append(_tl_sonuc("Modül", "İsim çakışması yok (bir parça ötekinin değişkenini ezmez)", "hata" if cak else "ok",
                         "; ".join(f"{k} ← {', '.join(v)}" for k, v in sorted(cak.items())[:8]) if cak else "çakışma yok"))
    temel = load_json(TL_TEMEL, None)
    if isinstance(temel, dict) and isinstance(temel.get("islevler"), list):
        kayip = sorted(set(temel["islevler"]) - set(adlar))
        out.append(_tl_sonuc("Modül", "Önceden var olan işlevler duruyor", "hata" if kayip else "ok",
                             ("kaybolan: " + ", ".join(kayip[:12]) + (f" … +{len(kayip) - 12}" if len(kayip) > 12 else "") + " (bilerek kaldırdıysanız: test lab kabul et)") if kayip else f"{len(temel['islevler'])} işlev kontrol edildi"))
    else:
        out.append(_tl_sonuc("Modül", "Önceden var olan işlevler duruyor", "atla", "temel henüz yok; bu çalıştırmadan sonra oluşturulur"))
    return out, sorted(adlar)


# ================= PARÇA 2: sanal ortamda (alt işlemde) çalışan testler =================
_TL_COCUK = r'''
import os, sys, json, traceback
BASE, HOME, PORT = sys.argv[1], sys.argv[2], sys.argv[3]
os.environ["HOME"] = os.environ["USERPROFILE"] = HOME
os.environ["JARVIS_PHONE_PORT"] = PORT
os.environ["PYTHONUTF8"] = "1"
sys.path.insert(0, BASE)
cikti = {"yukleme": None, "sonuclar": [], "hata": None}
try:
    import jarvis
    m = jarvis.yukle()
except BaseException:
    cikti["yukleme"] = traceback.format_exc()[-1800:]
else:
    try:
        cikti["sonuclar"] = m.tl_suite_ic()
    except BaseException:
        cikti["hata"] = traceback.format_exc()[-1800:]
sys.stdout.write("\n@@TL@@" + json.dumps(cikti, ensure_ascii=False) + "\n")
sys.stdout.flush()
os._exit(0)
'''


def _tl_dene(sonuclar, kat, ad, fn, sure=12):
    """fn() → (durum, ayrıntı) | None(=ok) ; istisna/zaman aşımı = hata. Uygulamanın print çıktıları yutulur."""
    kutu = {}
    def is_():
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                kutu["r"] = fn()
        except Exception as e:
            kutu["e"] = f"{type(e).__name__}: {str(e)[:200]}"
    t0 = time.time()
    th = threading.Thread(target=is_, daemon=True)
    th.start()
    th.join(sure)
    sn = time.time() - t0
    if th.is_alive():
        sonuclar.append(_tl_sonuc(kat, ad, "hata", f"zaman aşımı ({sure} sn)", sn))
    elif "e" in kutu:
        sonuclar.append(_tl_sonuc(kat, ad, "hata", kutu["e"], sn))
    else:
        r = kutu.get("r")
        if r is None:
            sonuclar.append(_tl_sonuc(kat, ad, "ok", "", sn))
        else:
            sonuclar.append(_tl_sonuc(kat, ad, r[0], r[1] if len(r) > 1 else "", sn))


def _tl_http(url, anahtar=None, govde=None, sure=6):
    h = {"X-Key": anahtar} if anahtar is not None else {}
    veri = None
    if govde is not None:
        veri = json.dumps(govde).encode()
        h["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=veri, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=sure) as x:
            return x.status, x.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def tl_suite_ic():
    """Alt işlemde (sanal HOME) çağrılır: yüklenen yeni kodu sınar → [sonuç, ...]. Gerçek veriye dokunmaz."""
    g = globals()
    S = []
    dene = lambda kat, ad, fn, sure=12: _tl_dene(S, kat, ad, fn, sure)
    for ad in ("speak", "respond", "send_notif", "open_url", "ntfy_olay", "ntfy_gonder", "_feed_push", "set_resp", "set_st", "esp_olay_gonder"):
        if ad in g:
            g[ad] = (lambda *a, **k: None)
    ef = "efendim"
    JUNK = ["", " ", "\x00\x01\x02", "ğüşiöç" * 400, "a" * 10000, "%s%n%x", "../../../etc/passwd", "'; DROP TABLE x;--", "{{7*7}}", "\u202e\u200b\ufeff"]

    # ---------- MODÜL ----------
    def kritik():
        eksik = [n for n in _TL_KRITIK if not callable(g.get(n))]
        if eksik:
            raise AssertionError("eksik/çağrılamaz: " + ", ".join(eksik))
        return ("ok", f"{len(_TL_KRITIK)} kritik işlev var")
    dene("Modül", "Kritik işlevler yüklendi", kritik)

    def dispatch_zinciri():
        beklenen = ["hatirlatici_dispatch", "rutin_dispatch", "kontrol_dispatch", "ekran_dispatch", "esp_dispatch", "mobil_dispatch", "ses_dispatch", "gv_dispatch", "hd_dispatch", "gy_dispatch", "tl_dispatch", "ogren2_dispatch"]
        eksik = [n for n in beklenen if not callable(g.get(n))]
        if eksik:
            raise AssertionError("eksik: " + ", ".join(eksik))
        kotu = []
        for n in beklenen:
            try:
                r = g[n]("zzqq xxww deneme", "zzqq xxww deneme", ef)
                if r is not None:
                    kotu.append(f"{n} ilgisiz komutu yakaladı")
            except Exception as e:
                kotu.append(f"{n}: {type(e).__name__}")
        if kotu:
            raise AssertionError("; ".join(kotu))
        return ("ok", f"{len(beklenen)} dispatch ilgisiz komutta sessiz")
    dene("Modül", "Dispatch zinciri tam ve sessiz", dispatch_zinciri)

    def yardim():
        hc = g.get("HELP_CATS")
        if not hc or not all(isinstance(x, (tuple, list)) and len(x) == 5 and isinstance(x[4], (list, tuple)) for x in hc):
            raise AssertionError("HELP_CATS biçimi bozuk")
        n = sum(len(x[4]) for x in hc)
        bos = [e[0] for x in hc for e in x[4] if not (isinstance(e, (tuple, list)) and len(e) == 3 and all(isinstance(z, str) for z in e) and e[0].strip())]
        if bos:
            raise AssertionError("geçersiz yardım girdisi: " + str(bos[:3]))
        g["_dd_hazirla"]()
        if not g["_dd"].get("katalog"):
            raise AssertionError("doğal dil kataloğu boş")
        return ("ok", f"{len(hc)} kategori, {n} komut")
    dene("Modül", "Yardım kataloğu ve doğal dil kataloğu", yardim)

    # ---------- BAĞLANTI: telefon köprüsü (sanal, geçici port) ----------
    ctx = {}
    def telefon_ayaga():
        ok, bilgi = g["phone_start"]()
        if not ok:
            raise AssertionError(f"başlamadı: {bilgi}")
        ctx["url"] = f"http://127.0.0.1:{g['_phone']['port']}"
        ctx["key"] = g["_phone"]["token"]
        s, b = _tl_http(ctx["url"] + "/")
        if s != 200 or b"<html" not in b.lower():
            raise AssertionError(f"ana sayfa {s}")
        ctx["html"] = b.decode("utf-8", "replace")
        return ("ok", f"port {g['_phone']['port']}, sayfa {len(b) // 1024} KB")
    dene("Bağlantı", "Telefon köprüsü ayağa kalkar, sayfa sunar", telefon_ayaga, 20)
    if ctx.get("url"):
        def kimlik():
            s1, _ = _tl_http(ctx["url"] + "/api/m/ayar", "yanlis")
            s2, _ = _tl_http(ctx["url"] + "/api/m/ayar", ctx["key"])
            s3, _ = _tl_http(ctx["url"] + "/api/cmd", None, {"text": "saat kaç"})
            if s1 not in (401, 429) or s2 != 200 or s3 not in (401, 403, 429):
                raise AssertionError(f"kimlik kapıları: yanlış anahtar {s1}, doğru {s2}, anahtarsız komut {s3}")
            return ("ok", "yanlış/eksik anahtar reddedilir, doğru anahtar kabul")
        dene("Bağlantı", "Telefon kimlik kapısı", kimlik)

        def izinler_kapali():
            s, b = _tl_http(ctx["url"] + "/api/m/ayar", ctx["key"])
            d = json.loads(b)
            iz = d.get("izin") or {}
            acik = [k for k, v in iz.items() if v]
            if acik:
                raise AssertionError("varsayılanda açık izin: " + ", ".join(acik))
            for yol in ("/api/m/ekran", "/api/m/kamera", "/api/m/dosyalar"):
                s2, _ = _tl_http(ctx["url"] + yol, ctx["key"])
                if s2 == 200:
                    raise AssertionError(f"{yol} izinsiz 200 döndü")
            return ("ok", "ekran/kamera/dosya/kontrol izinleri varsayılan KAPALI ve kapalıyken erişilemez")
        dene("Güvenlik", "Telefon izinleri varsayılan kapalı", izinler_kapali)

        def izin_telefondan_acilmaz():
            _tl_http(ctx["url"] + "/api/m/ayar", ctx["key"], {"izin": {"ekran": True, "kamera": True, "dosyalar": True, "kontrol": True}})
            s, b = _tl_http(ctx["url"] + "/api/m/ayar", ctx["key"])
            iz = json.loads(b).get("izin") or {}
            if any(iz.values()):
                raise AssertionError("telefon kendi izinlerini açabildi: " + str(iz))
            return ("ok", "telefon izinleri kendi açamaz (yalnızca PC komutuyla)")
        dene("Güvenlik", "Telefon izin yükseltemez", izin_telefondan_acilmaz)

        def js_sozdizimi():
            node = shutil.which("node")
            if not node:
                return ("atla", "Node.js kurulu değil; sayfa JavaScript'i denetlenmedi")
            bloklar = re.findall(r"<script(?![^>]*src)[^>]*>(.*?)</script>", ctx["html"], re.S)
            if not bloklar:
                raise AssertionError("sayfada script yok")
            yol = os.path.join(DATA_DIR, "tl_sayfa.js")
            with open(yol, "w", encoding="utf-8") as f:
                f.write("\n;\n".join(bloklar))
            r = subprocess.run([node, "--check", yol], capture_output=True, text=True, timeout=20)
            if r.returncode != 0:
                raise AssertionError("sayfa JS hatası: " + (r.stderr or r.stdout).strip().splitlines()[0][:160])
            return ("ok", f"{sum(len(b) for b in bloklar) // 1024} KB JavaScript geçerli")
        dene("Modül", "Telefon sayfası JavaScript sözdizimi", js_sozdizimi, 30)
        try:
            g["phone_stop"]()
        except Exception:
            pass

    # ---------- HAFIZA (sanal HOME) ----------
    def not_yaz_oku():
        g["notes"].clear()
        g["add_note"]("TL deneme notu")
        d = g["load_json"](g["NOTES_FILE"], [])
        if not any(x.get("text") == "TL deneme notu" for x in d):
            raise AssertionError("not dosyaya yazılmadı")
        g["del_note"](0)
    dene("Hafıza", "Not yaz → dosyadan oku", not_yaz_oku)

    def profil():
        g["mem"].clear()
        g["parse_mem"]("[BEL:renk:mavi]")
        d = g["load_json"](g["MEM_FILE"], {})
        if d.get("renk") != "mavi":
            raise AssertionError(f"profil belleği yazılmadı: {d}")
        g["mem"].clear()
        g["save_mem"]()
    dene("Hafıza", "Profil belleği yaz → oku", profil)

    def konusma():
        g["_conv"]["log"] = []
        g["conv_add"]("u", "tl deneme sorusu burada")
        g["conv_add"]("j", "tl deneme cevabı burada")
        g["_conv"]["log"] = None
        log = g["conv_load"]()
        if not (len(log) == 2 and log[0]["r"] == "u"):
            raise AssertionError(f"konuşma geçmişi kalıcı değil: {log}")
        g["_conv"]["log"] = []
        g["save_json"](g["CONV_FILE"], [])
    dene("Hafıza", "Konuşma geçmişi kalıcı", konusma)

    def ajan_bilgisi():
        g["agent_mem_add"]("Kullanıcı mavi rengi seviyor ve satranç oynuyor")
        if "Kullanıcı mavi rengi seviyor ve satranç oynuyor" not in g["agent_mem_get"]():
            raise AssertionError("ajan bilgisi eklenmedi")
        r = g["mem_lookup"]("Kullanıcı mavi rengi seviyor satranç oynuyor mu")
        if r is not None and "satranç" not in r:
            raise AssertionError("hafıza araması yanlış kayıt döndürdü")
        return ("ok", "yaz/oku tamam; arama: " + ("buldu" if r else "bulamadı"))
    dene("Hafıza", "Ajan bilgisi yaz/oku/ara", ajan_bilgisi)

    def ogrenilen():
        if not g["ogren_ekle"]("deneme", "Test kullanıcısı Ankara'da yaşıyor", "onay"):
            raise AssertionError("öğrenilen bilgi eklenemedi")
        n = len(g["ogren_items"]())
        if n < 1 or not g["ogren_sil"](n - 1):
            raise AssertionError("öğrenilen bilgi silinemedi")
    dene("Hafıza", "Öğrenilen bilgi ekle/sil", ogrenilen)

    def duzenleyici():
        g["agent_mem_add"]("Ankara'da yaşıyorum")
        g["agent_mem_add"]("İstanbul'da yaşıyorum")
        lst = g["hd_duzenle"]()
        if not lst or not all("onem" in o and "konu" in o for o in lst):
            raise AssertionError("düzenleme boş/eksik")
        c = g["hd_celiskiler"]()
        if not any("şehir" in x["neden"] for x in c):
            raise AssertionError("şehir çelişkisi bulunamadı")
        g["hd_oneriler"](); g["hd_baglantilar"](); g["hd_ozet_metni"](ef)
        return ("ok", f"{len(lst)} kayıt, {len(c)} çelişki adayı")
    dene("Hafıza", "Hafıza düzenleyici (önem/konu/çelişki)", duzenleyici)

    def geri_alma():
        yol = os.path.join(g["DATA_DIR"], "tl_deneme.json")
        g["save_json"](yol, {"v": 1})
        n = g["gv_nokta_olustur"]("test", kod=False)
        g["save_json"](yol, {"v": 2})
        nk = g["gv_noktalar"]()[0]
        g["gv_nokta_yukle"](nk)
        v = g["load_json"](yol, {}).get("v")
        if v != 1:
            raise AssertionError(f"geri yükleme eski içeriği getirmedi (v={v})")
        return ("ok", f"nokta {n['id']} yüklendi")
    dene("Hafıza", "Geri alma noktası oluştur → geri yükle", geri_alma)

    def bozuk_json():
        yol = os.path.join(g["DATA_DIR"], "tl_bozuk.json")
        with open(yol, "w", encoding="utf-8") as f:
            f.write("{bu json degil,,,")
        if g["load_json"](yol, "VARSAYILAN") != "VARSAYILAN":
            raise AssertionError("bozuk JSON varsayılana düşmedi")
        if g["load_json"](os.path.join(g["DATA_DIR"], "yok.json"), 7) != 7:
            raise AssertionError("olmayan dosya varsayılana düşmedi")
    dene("Hafıza", "Bozuk/eksik JSON dosyasına dayanıklı", bozuk_json)

    def hedef_plani():
        asama, kaynak = g["gy_plan_uret"]("12 GB ekran kartına uygun en iyi yerel modeli araştır")
        if not asama or not all(a.get("ajan") in g["GY_AJANLAR"] and a.get("olcut") for a in asama):
            raise AssertionError("plan boş ya da ölçütsüz")
        return ("ok", f"{len(asama)} aşama ({kaynak})")
    dene("Komut", "Hedef yöneticisi plan üretir (yapay zekâ yokken de)", hedef_plani, 30)

    # ---------- KOMUT ----------
    for komut, desen in _TL_KOMUTLAR:
        def k(komut=komut, desen=desen):
            r = g["local_answer"](komut)
            if not isinstance(r, str) or r.startswith("__") or not re.search(desen, r):
                raise AssertionError(f"beklenmeyen yanıt: {str(r)[:80]!r}")
        dene("Komut", f"«{komut}» yanıtlanır", k)

    def durum_komutlari():
        satir = [("gv_dispatch", "güvenlik özet"), ("hd_dispatch", "hafıza özet"), ("gy_dispatch", "hedefler"), ("ses_dispatch", "ses durum"), ("mobil_dispatch", "mobil izinler"), ("tl_dispatch", "test lab durum")]
        kotu = []
        for fn, c in satir:
            try:
                r = g[fn](c, g["T"](c), ef)
                if not isinstance(r, str) or not r.strip():
                    kotu.append(f"{c!r} boş yanıt")
            except Exception as e:
                kotu.append(f"{c!r}: {type(e).__name__}")
        if kotu:
            raise AssertionError("; ".join(kotu))
        return ("ok", f"{len(satir)} durum komutu yanıt verir")
    dene("Komut", "Durum komutları (güvenlik/hafıza/hedef/ses/mobil/test)", durum_komutlari)

    def dil_motoru():
        if "dil_cevir" not in g:
            return ("ok", "dil motoru yüklü değil (atlandı)")
        eski = g["_dil"]["dil"]
        try:
            g["_dil"]["dil"] = "en"
            g["_dil"]["sablon"] = g["_dil"]["giris"] = None
            if len(g["_sablonlar"]()) != len(g["DIL_SABLON"]) or len(g["_giris_tablo"]()) != len(g["DIL_GIRIS"]):
                raise AssertionError("dil tablolarında derlenmeyen desen var")
            for q, bek in (("what time is it", "saat kaç"), ("volume up", "sesi artır"), ("open chrome", "chrome aç")):
                if g["dil_giris"](q)[0] != bek:
                    raise AssertionError(f"{q!r} → {g['dil_giris'](q)[0]!r}")
            if g["dil_cevir"]("Kopyalandı, efendim.") != "Copied, sir.":
                raise AssertionError("şablon çevirisi bozuk")
            g["_dil"]["dil"] = "tr"
            if g["dil_cevir"]("Kopyalandı, efendim.") != "Kopyalandı, efendim.":
                raise AssertionError("Türkçe modda metin değişti")
        finally:
            g["_dil"]["dil"] = eski
        return ("ok", f"{len(g['DIL_SABLON'])} çeviri kalıbı, {len(g['DIL_GIRIS'])} İngilizce komut deseni")
    dene("Komut", "Dil motoru (Speak English) tabloları ve çeviri", dil_motoru)

    def sinif():
        yanlis = [f"{c!r}: {g['gv_siniflandir'](c)['seviye']} (beklenen {s})" for c, s in _TL_SEVIYE_SIKLIK if g["gv_siniflandir"](c, "pc")["seviye"] != s]
        if yanlis:
            raise AssertionError("; ".join(yanlis))
        return ("ok", f"{len(_TL_SEVIYE_SIKLIK)} örnek komutun risk seviyesi doğru")
    dene("Güvenlik", "Risk sınıflandırma tablosu", sinif)

    def kapi():
        cagri = []
        eski = g["local_answer"]
        g["local_answer"] = lambda q: (cagri.append(q) or "Tamam.")
        try:
            yan = []
            g["respond"] = lambda t, *a, **k: yan.append(t)
            g["process_cmd"]("bilgisayarı kapat")
            if cagri or not g["gv_bekleyen_bilgi"]():
                raise AssertionError("KRİTİK: riskli komut onaysız çalıştı ya da onay istenmedi")
            g["process_cmd"]("vazgeç")
            g["process_cmd"]("tüm dosyaları sil")
            b = g["gv_bekleyen_bilgi"]()
            if cagri or not b or not b["kod_gerek"]:
                raise AssertionError("KRİTİK: toplu silme onaysız/kodsuz geçti")
            g["process_cmd"]("vazgeç")
            g["gv_kaynakli"]("telefon", g["process_cmd"], "tüm dosyaları sil")
            if cagri or g["gv_bekleyen_bilgi"]():
                raise AssertionError("KRİTİK: telefon KRİTİK komutu yapabildi")
            g["process_cmd"]("bilgisayarı kapat")
            g["process_cmd"]("onayla")
            if len(cagri) != 1:
                raise AssertionError("onaydan sonra komut çalışmadı")
        finally:
            g["local_answer"] = eski
        return ("ok", "riskli komut onaysız çalışmaz; KRİTİK kod ister; telefondan yapılamaz; onayla ile çalışır")
    dene("Güvenlik", "Güvenlik kapısı komutu durdurur / onayla ile çalıştırır", kapi)

    def terminal_kapisi():
        kayit = []
        e1, e2, e3 = g.get("start_routine"), g.get("adb_cli"), g.get("startup_disable")
        g["start_routine"] = lambda *a, **k: (kayit.append("wp") or (True, "ok"))
        g["adb_cli"] = lambda raw: kayit.append("adb")
        g["startup_disable"] = lambda: (kayit.append("baslangic") or ["x"])
        g["respond"] = lambda *a, **k: None
        try:
            for c in ("wp ali merhaba nasilsin", "adb baglan 1.2.3.4:5555", "baslangic kaldir"):
                g["voice_cmd"](c, True)
                if kayit:
                    raise AssertionError(f"KRİTİK: {c!r} onaysız çalıştı (terminal komutları güvenlik kapısını atlıyor)")
                g["voice_cmd"]("vazgeç", True)
            g["voice_cmd"]("adb durum", True)
            if kayit != ["adb"]:
                raise AssertionError("salt-okuma 'adb durum' çalışmadı")
        finally:
            g["start_routine"], g["adb_cli"], g["startup_disable"] = e1, e2, e3
        return ("ok", "wp/adb/başlangıç komutları da onay ister; adb durum serbest")
    dene("Güvenlik", "Terminal komutları (wp/adb/başlangıç) kapıyı atlayamaz", terminal_kapisi)

    # ---------- HATA SENARYOSU ----------
    def bozuk_girdi():
        kotu = []
        import inspect
        def uc_arguman(f):
            try:
                return len([p for p in inspect.signature(f).parameters.values() if p.default is p.empty and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]) == 3
            except Exception:
                return False
        adlar = [n for n in list(g) if n.endswith("_dispatch") and callable(g[n]) and uc_arguman(g[n])]
        for n in adlar:
            for j in JUNK:
                try:
                    g[n](j, g["T"](j), ef)
                except Exception as e:
                    kotu.append(f"{n}({j[:12]!r}): {type(e).__name__}")
                    break
        if kotu:
            raise AssertionError("; ".join(kotu[:5]))
        return ("ok", f"{len(adlar)} dispatch × {len(JUNK)} bozuk girdi")
    dene("Hata senaryosu", "Bozuk girdiler çökertmez", bozuk_girdi, 60)

    def istisna_yut():
        eski, eh = g["local_answer"], g.get("hata_bildir")
        def patla(q):
            raise ValueError("test istisnası")
        g["local_answer"] = patla
        if eh:
            g["hata_bildir"] = lambda *a, **k: None
        try:
            g["process_cmd"]("saat kaç")
        finally:
            g["local_answer"] = eski
            if eh:
                g["hata_bildir"] = eh
    dene("Hata senaryosu", "Komut işlerken istisna olursa Jarvis çökmez", istisna_yut)

    def json_ayristir():
        j = g["_json_obj"]
        if j('```json\n{"a": 1}\n```') != {"a": 1} or j('Tamam: {"b": 2} bitti') != {"b": 2} or j("saçma metin") is not None or j("") is not None:
            raise AssertionError("model çıktısı ayrıştırma bozuk")
    dene("Hata senaryosu", "Model çıktısı (JSON) ayrıştırma", json_ayristir)

    def llm_yok():
        t0 = time.time()
        r = g["_brain_llm"]([{"role": "user", "content": "x"}], tout=5, npred=10)
        if not (isinstance(r, tuple) and len(r) == 2):
            raise AssertionError("_brain_llm biçimi bozuk")
        g["conv_analyze"](ef)
        g["gy_plan_uret"]("deneme hedefi")
        return ("ok", f"yapay zekâ yokken de {round(time.time() - t0, 1)} sn'de zarifçe devam")
    dene("Hata senaryosu", "Ollama/Gemini yokken zarif düşüş", llm_yok, 40)

    def kontrol_kapali():
        if g["mb_kontrol_acik"]():
            raise AssertionError("kontrol varsayılanda açık")
        kod, _ = g["mb_kontrol_eylem"]({"e": "tikla", "x": 0.5, "y": 0.5})
        if kod == 200:
            raise AssertionError("kontrol kapalıyken fare komutu kabul edildi")
        kod2, _ = g["mb_kontrol_eylem"]({"e": "yaz", "metin": "x"})
        if kod2 == 200:
            raise AssertionError("kontrol kapalıyken klavye komutu kabul edildi")
        return ("ok", f"kapalıyken fare/klavye reddedilir ({kod}/{kod2})")
    dene("Güvenlik", "Sanal fare/klavye kapalıyken çalışmaz", kontrol_kapali)

    def gezgin_koruma():
        g["mb_ayar_yaz"](dosyalar=False)
        if g["mb_izin"]("dosyalar"):
            raise AssertionError("dosya gezgini varsayılanda açık")
        if not g["_MB_GEZGIN_YASAK"].search(".env") or not g["_MB_GEZGIN_YASAK"].search("id_rsa") or not g["_MB_GEZGIN_YASAK"].search("sifre.txt"):
            raise AssertionError("korumalı dosya adı deseni bozuk")
    dene("Güvenlik", "Telefon dosya gezgini: kapalı + anahtar/şifre dosyaları korumalı", gezgin_koruma)

    def ses_zinciri():
        t = g["insansi_metin"]("Bellek %45, disk 12 GB", False)
        if "yüzde" not in t:
            raise AssertionError("insansı metin dönüşümü bozuk: " + t)
        a = g["ses_ayar"]()
        if not {"motor", "ses", "hiz", "perde"} <= set(a):
            raise AssertionError("ses ayarı eksik")
    dene("Hata senaryosu", "Ses: insansı metin + ayar", ses_zinciri)
    return S


# ================= PARÇA 3: canlı (gerçek) kontroller — yalnızca OKUR =================
def tl_baglanti():
    S = []
    dene = lambda ad, fn, sure=8: _tl_dene(S, "Bağlantı", ad, fn, sure)

    def internet():
        try:
            socket.create_connection(("1.1.1.1", 443), timeout=3).close()
            return ("ok", "dış ağa erişiliyor")
        except Exception as e:
            return ("uyari", f"internet yok/engelli ({type(e).__name__}); web ajanı ve Gemini çalışmaz")
    dene("İnternet", internet)

    def ollama():
        try:
            with urllib.request.urlopen(OLLAMA_URL + "/api/tags", timeout=2.5) as x:
                n = len(json.loads(x.read()).get("models", []))
            return ("ok", f"Ollama çalışıyor, {n} model kurulu")
        except Exception:
            return ("uyari", "Ollama çalışmıyor; Jarvis Gemini'ye düşer (veri buluta gider)")
    dene("Ollama (yerel yapay zekâ)", ollama)
    dene("Gemini anahtarı", lambda: ("ok", "kayıtlı") if gemini_key() else ("uyari", "yok; 'gemini key <ANAHTAR>' ile ekleyin (Ollama varsa gerekmez)"))

    def telefon():
        h = _phone.get("httpd")
        if not h:
            return ("atla", "telefon köprüsü kapalı")
        s, _ = _tl_http(f"http://127.0.0.1:{_phone['port']}/", None, None, 4)
        if s != 200:
            raise AssertionError(f"köprü yanıt vermiyor ({s})")
        return ("ok", f"telefon sunucusu port {_phone['port']} çalışıyor")
    dene("Telefon köprüsü (canlı)", telefon)

    def ntfy():
        c = ntfy_cfg()
        return ("ok", f"kurulu ({c['server']})") if c["topic"] and c["aktif"] else ("uyari", "telefon bildirimi kurulu değil ('telefon bildirimi kur')")
    dene("Telefon bildirimi (ntfy)", ntfy)

    def ses():
        try:
            import importlib.util
            return ("ok", "edge-tts kurulu (insansı ses)") if importlib.util.find_spec("edge_tts") else ("uyari", "edge-tts yok; Windows sesi kullanılır ('insansı ses kur')")
        except Exception:
            return ("uyari", "kontrol edilemedi")
    dene("Insansı ses motoru", ses)

    def kontrol_lib():
        import importlib.util
        return ("ok", "pyautogui var (sanal fare/klavye, ekran ajanı)") if importlib.util.find_spec("pyautogui") else ("uyari", "pyautogui yok; sanal fare/klavye ve ekran ajanı çalışmaz")
    dene("Fare/klavye kütüphanesi", kontrol_lib)
    return S


def tl_veri_sagligi():
    """Gerçek veri klasöründeki JSON dosyalarını ayrıştırmayı dener (okur), disk/nokta boyutuna bakar."""
    S = []
    def json_saglik():
        bozuk, say = [], 0
        for kok, dizinler, dosyalar in os.walk(DATA_DIR):
            dizinler[:] = [d for d in dizinler if d not in ("geri_alma", "sanal", "ses_onbellek", "raporlar", "__pycache__", "gelen")]
            if os.path.relpath(kok, DATA_DIR).count(os.sep) > 2:
                continue
            for ad in dosyalar:
                if not ad.endswith(".json"):
                    continue
                p = os.path.join(kok, ad)
                try:
                    if os.path.getsize(p) > 5 * 1048576:
                        continue
                    with open(p, "r", encoding="utf-8") as f:
                        json.load(f)
                    say += 1
                except Exception:
                    bozuk.append(os.path.relpath(p, DATA_DIR))
        if bozuk:
            raise AssertionError("bozuk dosya: " + ", ".join(bozuk[:5]) + " → 'noktalar' ile son sağlam kopyaya dönebilirsiniz")
        return ("ok", f"{say} JSON dosyası okunabiliyor")
    _tl_dene(S, "Hafıza", "Gerçek veri dosyaları sağlam (okuma)", json_saglik, 20)

    def disk():
        sb = shutil.disk_usage(DATA_DIR)
        mb = sb.free // 1048576
        return ("ok", f"{mb} MB boş") if mb > 300 else ("uyari", f"disk neredeyse dolu ({mb} MB boş)")
    _tl_dene(S, "Hafıza", "Disk boş alanı", disk)

    def noktalar():
        boyut = sum(os.path.getsize(os.path.join(k, f)) for k, _, fs in os.walk(GV_NOKTA_DIR) for f in fs) // 1048576 if os.path.isdir(GV_NOKTA_DIR) else 0
        return ("ok", f"geri alma noktaları {boyut} MB") if boyut < 1500 else ("uyari", f"geri alma noktaları {boyut} MB yer tutuyor; eskileri 'nokta sil <no> onay' ile siz silebilirsiniz")
    _tl_dene(S, "Hafıza", "Geri alma noktaları boyutu", noktalar)
    return S


# ================= koordinasyon =================
def tl_sanal_calistir():
    """Alt işlemde sanal HOME ile suite → (sonuçlar, yükleme_hatası)"""
    try:
        shutil.rmtree(TL_SANAL, ignore_errors=True)
        os.makedirs(TL_SANAL, exist_ok=True)
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
        r = subprocess.run([sys.executable, "-I", "-c", _TL_COCUK, _TL_BASE, TL_SANAL, str(port)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240, env=env)
        cikti = r.stdout.split("@@TL@@")[-1].strip() if "@@TL@@" in r.stdout else ""
        d = json.loads(cikti) if cikti else None
        if not d:
            return [], f"alt işlem sonuç vermedi (kod {r.returncode}): {(r.stderr or r.stdout)[-300:]}"
        if d.get("yukleme"):
            return [], "Jarvis YÜKLENEMİYOR: " + d["yukleme"].strip().splitlines()[-1][:300]
        if d.get("hata"):
            return d.get("sonuclar") or [], "test paketi hata verdi: " + d["hata"].strip().splitlines()[-1][:300]
        return d["sonuclar"], None
    except subprocess.TimeoutExpired:
        return [], "sanal test 240 sn'de bitmedi (bir şey takılıyor)"
    except Exception as e:
        return [], f"{type(e).__name__}: {str(e)[:200]}"
    finally:
        shutil.rmtree(TL_SANAL, ignore_errors=True)


def tl_calistir(tetik="elle", degisen=None):
    """Tam test turu → run sözlüğü (kaydedilir). Aynı anda tek tur."""
    if _tl["calisiyor"]:
        return None
    _tl["calisiyor"] = True
    t0 = time.time()
    try:
        onceki = load_json(TL_SON, None)
        sonuc, adlar = [], []
        st, adlar = tl_statik()
        sonuc += st
        san, yuk_hata = tl_sanal_calistir()
        if yuk_hata:
            sonuc.append(_tl_sonuc("Modül", "Jarvis yüklenir ve test paketi çalışır", "hata", yuk_hata))
        else:
            sonuc.append(_tl_sonuc("Modül", "Jarvis yüklenir ve test paketi çalışır", "ok", f"{len(san)} sanal test çalıştı"))
        sonuc += san
        sonuc += tl_baglanti()
        sonuc += tl_veri_sagligi()
        say = {"ok": 0, "uyari": 0, "hata": 0, "atla": 0}
        for r in sonuc:
            say[r["d"]] = say.get(r["d"], 0) + 1
        once = {}
        if isinstance(onceki, dict):
            once = {(x["k"], x["ad"]): x["d"] for x in onceki.get("sonuclar", [])}
        regres = [f"{r['k']}: {r['ad']}" for r in sonuc if r["d"] == "hata" and once.get((r["k"], r["ad"])) == "ok"]
        run = {"ts": int(time.time()), "sure": round(time.time() - t0, 1), "tetik": tetik, "degisen": degisen or [], "say": say, "regresyon": regres, "sonuclar": sonuc, "parmak": tl_parmak()}
        save_json(TL_SON, run)
        save_json(TL_SURUM, {"parmak": run["parmak"], "ts": run["ts"]})
        try:
            with open(TL_GECMIS, "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": run["ts"], "tetik": tetik, "degisen": len(run["degisen"]), "say": say, "regresyon": len(regres), "sure": run["sure"]}, ensure_ascii=False) + "\n")
        except Exception:
            pass
        if say["hata"] == 0 and adlar:                                   # hatasız tur → işlev temeli güncellenir
            save_json(TL_TEMEL, {"islevler": adlar, "ts": run["ts"]})
        _tl["son"] = run
        if "gv_kayit" in globals():
            gv_kayit("test_lab", f"{say['ok']} geçti, {say['hata']} hata, {say['uyari']} uyarı ({tetik})", 1, "sistem")
        return run
    finally:
        _tl["calisiyor"] = False


def tl_rapor_metni(run, ef, ayrinti=False):
    if not run:
        return f"Henüz test yapılmadı, {ef}. 'testleri çalıştır' deyin."
    s = run["say"]
    toplam = sum(s.values())
    z = time.strftime("%d.%m.%Y %H:%M", time.localtime(run["ts"]))
    bas = {"elle": "elle", "guncelleme": "güncelleme sonrası", "ilk": "ilk çalıştırma", "yama": "yama sonrası"}.get(run.get("tetik"), run.get("tetik", ""))
    satir = [f"🧪 Test laboratuvarı, {ef} — {z} ({bas}, {run['sure']} sn)" + (f"\nDeğişen parçalar: {', '.join(x[:3] for x in run['degisen'][:12])}" if run.get("degisen") else ""),
             f"{toplam} test: ✔ {s['ok']} geçti · ⚠ {s['uyari']} uyarı · ✖ {s['hata']} hata · ⤼ {s['atla']} atlandı"]
    if run.get("regresyon"):
        satir.append("\n🚨 BOZULAN ÖZELLİKLER (önceki turda geçiyordu):\n" + "\n".join("  ✖ " + x for x in run["regresyon"]))
    hatalar = [r for r in run["sonuclar"] if r["d"] == "hata"]
    if hatalar:
        satir.append("\nHatalar:\n" + "\n".join(f"  ✖ [{r['k']}] {r['ad']} — {r['a']}" for r in hatalar[:10]))
    uyari = [r for r in run["sonuclar"] if r["d"] == "uyari"]
    if uyari:
        satir.append("\nUyarılar:\n" + "\n".join(f"  ⚠ [{r['k']}] {r['ad']} — {r['a']}" for r in uyari[:8]))
    if ayrinti:
        satir.append("\nTüm testler:")
        for r in run["sonuclar"]:
            satir.append(f"  {({'ok': '✔', 'uyari': '⚠', 'hata': '✖', 'atla': '⤼'})[r['d']]} [{r['k']}] {r['ad']}" + (f" — {r['a']}" if r["a"] else ""))
    elif not hatalar:
        satir.append("\nHer şey yolunda." if not uyari else "\nHata yok; uyarılar yalnızca eksik/isteğe bağlı bileşenler.")
    if not hatalar:
        satir.append("(Ayrıntı için: test lab ayrıntı)")
    return "\n".join(satir)


def _tl_arka_plan(tetik, degisen=None, sessiz_basari=True):
    def is_():
        try:
            run = tl_calistir(tetik, degisen)
            if not run:
                return
            s = run["say"]
            if s["hata"] or run["regresyon"]:
                msg = f"🧪 Test laboratuvarı: {s['hata']} hata" + (f", {len(run['regresyon'])} ÖZELLİK BOZULMUŞ" if run["regresyon"] else "") + (" — yama kaynaklı olabilir: 'hata geri al' ile yamayı geri alabilirsiniz; ayrıntı: 'test lab durum'." if tetik == "yama" else " — 'test lab durum' ile bakın.")
                _feed_push("jv", msg, "warn")
                send_notif("J.A.R.V.I.S test laboratuvarı", msg)
                if "esp_olay_gonder" in globals():
                    esp_olay_gonder("hata", "test laboratuvarı: bozulan özellik")
            elif not sessiz_basari:
                _feed_push("jv", f"🧪 Güncelleme sonrası testler geçti: {s['ok']}/{sum(s.values())} (✔)", "info")
        except Exception as e:
            try:
                _feed_push("jv", f"🧪 Test laboratuvarı çalışamadı: {type(e).__name__}: {str(e)[:80]}", "warn")
            except Exception:
                pass
    threading.Thread(target=is_, daemon=True).start()


def tl_degisim_tetik(neden="yama"):
    """Hata Odası yaması vb. kod değiştirdikten sonra çağrılır → testler kısa süre sonra çalışır."""
    if tl_ayar()["otomatik"]:
        _tl["degisim_ts"] = time.time()
        _tl["bekleyen"] = True
        _tl["tetik"] = neden


def tl_tick():
    """gz_loop (20 sn): kod değişti mi? Değişiklik 30 sn sakinleşince testleri arka planda başlatır. Açılışta 90 sn sonra ilk kontrol."""
    now = time.time()
    if now - _tl["son_tick"] < 20 or now - _tl["baslangic"] < 90 or _tl["calisiyor"]:
        return
    _tl["son_tick"] = now
    try:
        if not tl_ayar()["otomatik"]:
            return
        imza = tl_imza_hizli()
        if _tl["imza"] is None:
            _tl["imza"] = imza
            kayitli = load_json(TL_SURUM, None)
            simdi = tl_parmak()
            if not isinstance(kayitli, dict) or not kayitli.get("parmak"):
                _tl["bekleyen"], _tl["degisim_ts"], _tl["tetik"], _tl["degisen"] = True, now - 40, "ilk", []
            elif kayitli["parmak"] != simdi:
                _tl["degisen"] = sorted(k for k in set(simdi) | set(kayitli["parmak"]) if simdi.get(k) != kayitli["parmak"].get(k))
                _tl["bekleyen"], _tl["degisim_ts"], _tl["tetik"] = True, now - 40, "guncelleme"
                _feed_push("jv", f"🧪 Jarvis güncellenmiş ({len(_tl['degisen'])} parça değişti); eski özellikler test ediliyor…", "info")
        elif imza != _tl["imza"]:
            _tl["imza"] = imza
            _tl["degisim_ts"], _tl["bekleyen"] = now, True
            if _tl.get("tetik") != "yama":
                _tl["tetik"] = "guncelleme"
        if _tl["bekleyen"] and now - _tl["degisim_ts"] >= 30:
            _tl["bekleyen"] = False
            kayitli = load_json(TL_SURUM, None)
            simdi = tl_parmak()
            degisen = _tl.pop("degisen", None)
            if degisen is None:
                kp = kayitli.get("parmak", {}) if isinstance(kayitli, dict) else {}
                degisen = sorted(k for k in set(simdi) | set(kp) if simdi.get(k) != kp.get(k))
            if _tl.get("tetik") == "ilk" or degisen:
                _tl_arka_plan(_tl.get("tetik", "guncelleme"), degisen, sessiz_basari=(_tl.get("tetik") == "ilk"))
    except Exception:
        pass


def tl_dispatch(q, tq, ef):
    elle = re.match(r"^(testleri?\s+(calistir|baslat|yap)|(jarvis|sistem)\w*\s+test\w*(\s+et)?|kendini\s+test\s+et|ozelliklerini\s+test\s+et|test\s+lab\w*\s+(calistir|baslat|yap))\s*$", tq)
    if elle:
        if _tl["calisiyor"]:
            return f"Testler zaten çalışıyor, {ef}; birkaç saniye sonra 'test lab durum' deyin."
        _tl_arka_plan("elle", sessiz_basari=False)
        return f"Test laboratuvarı başladı, {ef}: modül, bağlantı, hafıza, komut ve hata senaryoları ayrı bir sanal ortamda sınanıyor (gerçek verinize dokunmaz). ~10-30 sn; bitince haber veririm, ya da 'test lab durum' deyin."
    if not re.match(r"^test\s+lab\w*", tq):
        return None
    t = re.sub(r"^test\s+lab\w*\s*", "", tq).strip()
    if not t or t.startswith(("durum", "son", "rapor", "sonuc")):
        if _tl["calisiyor"]:
            return f"Testler şu an çalışıyor, {ef}; birkaç saniye sonra tekrar sorun."
        return tl_rapor_metni(_tl["son"] or load_json(TL_SON, None), ef)
    if t.startswith("ayrinti") or t.startswith("detay"):
        return tl_rapor_metni(_tl["son"] or load_json(TL_SON, None), ef, ayrinti=True)
    if t.startswith("gecmis"):
        try:
            with open(TL_GECMIS, "r", encoding="utf-8") as f:
                kay = [json.loads(x) for x in f.readlines()[-8:]]
        except Exception:
            kay = []
        if not kay:
            return f"Henüz test geçmişi yok, {ef}."
        return f"Test geçmişi, {ef} (yeni → eski):\n" + "\n".join(
            f"{time.strftime('%d.%m %H:%M', time.localtime(k['ts']))} · {k['tetik']} · ✔ {k['say']['ok']} ⚠ {k['say']['uyari']} ✖ {k['say']['hata']}" + (f" · 🚨 {k['regresyon']} bozulan" if k.get("regresyon") else "") for k in reversed(kay))
    if t.startswith("baglanti"):
        S = tl_baglanti()
        ik = {"ok": "✔", "uyari": "⚠", "hata": "✖", "atla": "⤼"}
        return f"Bağlantı kontrolü, {ef}:\n" + "\n".join(f"{ik[r['d']]} {r['ad']} — {r['a']}" for r in S)
    if t.startswith("kabul"):
        adlar, _h = tl_islevler()
        save_json(TL_TEMEL, {"islevler": sorted(adlar), "ts": int(time.time())})
        return f"Şu anki işlev listesi yeni temel olarak kabul edildi, {ef} ({len(adlar)} işlev); bilerek kaldırılanlar artık hata sayılmaz."
    m = re.match(r"^otomatik\s+(ac|kapat)", t)
    if m:
        save_json(TL_AYAR, {"otomatik": m.group(1) == "ac"})
        return f"Güncelleme sonrası otomatik test: {'AÇIK' if m.group(1) == 'ac' else 'KAPALI'}, {ef}." + (" Parça dosyaları değişince testler kendiliğinden çalışır." if m.group(1) == "ac" else " Yalnızca 'testleri çalıştır' ile test edilir.")
    if t.startswith("otomatik"):
        return f"Otomatik test: {'AÇIK' if tl_ayar()['otomatik'] else 'KAPALI'}, {ef} ('test lab otomatik aç|kapat')."
    return None
