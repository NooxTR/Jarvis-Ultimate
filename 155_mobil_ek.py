# ------------------------------------------------------------------
# MOBİL JARVİS — EK ÖZELLİKLER (160_telefon_koprusu.py bu parçadaki mobil_get / mobil_post'u çağırır)
#  * Paneller: Unity odası (ekran görüntüsü, görev/plan, script onayı), Hata Odası (teşhis/onay/geri al),
#    hatırlatıcılar, ESP32
#  * Paylaş: telefon→PC pano, PC→telefon metin/dosya, telefondan dosya/fotoğraf (yerel görüntü modeliyle analiz)
#  * Konum: ev konumu + eve varınca/ayrılınca olay (yalnızca sayfa açıkken; tarayıcı HTTPS ister)
#  * Bildirim: ntfy (uygulama kapalıyken de gelir; varsayılan KAPALI, içerik varsayılan gizli)
#  * Kısayollar: telefondaki düğmeler kullanıcıya göre düzenlenir
#  * Riskli komutlar otomatiğe bağlanmaz (eve varış eşlemesi dd_riskli + ESP kuralıyla denetlenir)
# ------------------------------------------------------------------
import io, base64
MB_DIR = os.path.join(DATA_DIR, "mobil")
MB_AYAR_FILE = os.path.join(MB_DIR, "ayar.json")
MB_KISAYOL_FILE = os.path.join(MB_DIR, "kisayol.json")
MB_GELEN = os.path.join(MB_DIR, "gelen")
MB_VERILEN = os.path.join(MB_DIR, "verilen")
MB_MAX = 25 * 1024 * 1024
MB_MAX_JSON = 20000
_MB_VARSAYILAN = {"ntfy_acik": False, "ntfy_sunucu": "https://ntfy.sh", "ntfy_konu": "", "ntfy_icerik": "gizli", "ev": None, "esleme": {}, "sadece_guvenli": False}
_MB_KISAYOL0 = [["📊 Durum", "sistem durumu"], ["🛡 Güvenlik", "güvenlik taraması"], ["🔒 Safe Mod", "safe mod aç"], ["↩ Normal", "normale dön"],
                ["🌦 Hava", "hava durumu"], ["🕒 Saat", "saat kaç"], ["💻 Monitör", "sistem monitörü"], ["🧠 Görevler", "görevler"],
                ["☀ Özet", "sabah özeti"], ["📄 Son rapor", "son rapor"], ["⏰ Zamanlı", "zamanlı görevler"], ["🧹 İndirilenler", "indirilenleri düzenle"]]
_MB_TEHLIKELI_UZANTI = (".exe", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".msi", ".scr", ".lnk", ".hta", ".jar", ".com", ".reg", ".dll", ".pif", ".wsf")
_MB_BASLIK = {"onay": "Onayın gerekiyor", "gorev_bitti": "Görev bitti", "hata": "Hata", "hatirlatma": "Hatırlatıcı", "eve_varis": "Eve varıldı", "evden_ayrilis": "Evden çıkıldı"}
_mb = {"konum": None, "ev_durum": None, "pano": [], "verilen": {}, "ntfy_son": {}, "ntfy_hata": ""}
_mb_lock = threading.Lock()


# ---------- ayar / kısayol ----------
def mb_ayar():
    d = load_json(MB_AYAR_FILE, {})
    return {**_MB_VARSAYILAN, **(d if isinstance(d, dict) else {})}


def mb_sadece_guvenli():
    """True → telefon köprüsü yalnızca loopback (tailscale serve / HTTPS) ve Tailscale adreslerinden bağlantı kabul eder."""
    return bool(mb_ayar().get("sadece_guvenli"))


def mb_ayar_yaz(**kw):
    with _mb_lock:
        d = mb_ayar()
        d.update(kw)
        os.makedirs(MB_DIR, exist_ok=True)
        save_json(MB_AYAR_FILE, d)
        return d


def mb_kisayollar():
    d = load_json(MB_KISAYOL_FILE, None)
    if isinstance(d, list) and d and all(isinstance(x, list) and len(x) == 2 for x in d):
        return d
    return [list(x) for x in _MB_KISAYOL0]


def mb_kisayol_yaz(lst):
    os.makedirs(MB_DIR, exist_ok=True)
    save_json(MB_KISAYOL_FILE, lst[:24])


def _mb_komut_temiz(c):
    c = re.sub(r"\s+", " ", str(c or "")).strip()[:200]
    kl = globals().get("_KEYLIKE")
    if kl is not None and kl.search(c):
        return ""
    return c


def _mb_otomatik_guvenli(cmd):
    """Eve varış/ayrılış gibi kullanıcı onayı olmadan tetiklenen komutlar için (rutin/ESP ile aynı kurallar)."""
    if "dd_riskli" in globals() and dd_riskli(cmd):
        return False, "riskli/silici bir komut kendiliğinden çalışacak bir olaya bağlanmaz"
    if "_esp_komut_guvenli" in globals():
        ok, neden = _esp_komut_guvenli(cmd)
        if not ok:
            return False, neden
    return True, ""


# ---------- ntfy bildirimi ----------
def _mb_sunucu_ok(url):
    try:
        u = urllib.parse.urlparse(url)
        if u.scheme == "https" and u.hostname:
            return True
        if u.scheme == "http" and u.hostname:
            a = ipaddress.ip_address(u.hostname) if re.fullmatch(r"[\d.]+", u.hostname) else None
            return bool(u.hostname == "localhost" or (a and (a.is_private or a.is_loopback)))
    except Exception:
        pass
    return False


def mb_ntfy_gonder(baslik, mesaj, oncelik=3, tags=None):
    """→ (başarılı mı, hata)"""
    a = mb_ayar()
    if not a["ntfy_konu"]:
        return False, "Konu yok."
    if not _mb_sunucu_ok(a["ntfy_sunucu"]):
        return False, "Sunucu adresi geçersiz (https:// olmalı)."
    body = json.dumps({"topic": a["ntfy_konu"], "title": baslik[:80], "message": mesaj[:300], "priority": int(oncelik), "tags": tags or []}).encode("utf-8")
    try:
        rq = urllib.request.Request(a["ntfy_sunucu"].rstrip("/") + "/", data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(rq, timeout=8) as r:
            r.read(2000)
        _mb["ntfy_hata"] = ""
        return True, ""
    except Exception as e:
        _mb["ntfy_hata"] = f"{type(e).__name__}: {_clip(str(e), 100)}"
        return False, _mb["ntfy_hata"]


def mobil_olay(tur, metin=""):
    """Jarvis olayları (esp_olay_gonder üzerinden): onay, görev bitti, hata, hatırlatma, eve varış… → telefona bildirim."""
    a = mb_ayar()
    if not (a["ntfy_acik"] and a["ntfy_konu"]):
        return
    now = time.time()
    if now - _mb["ntfy_son"].get(tur, 0) < 4:
        return
    _mb["ntfy_son"][tur] = now
    baslik = "Jarvis — " + _MB_BASLIK.get(tur, "Bildirim")
    mesaj = _clip(re.sub(r"\s+", " ", str(metin)), 160) if a["ntfy_icerik"] == "tam" and metin else "Uygulamayı açıp bakın."
    pr = 5 if tur in ("onay", "hata") else 3
    tg = {"onay": ["warning"], "hata": ["rotating_light"], "gorev_bitti": ["white_check_mark"], "hatirlatma": ["alarm_clock"]}.get(tur, [])
    threading.Thread(target=mb_ntfy_gonder, args=(baslik, mesaj, pr, tg), daemon=True).start()


# ---------- konum / ev ----------
def _mb_mesafe(a, b):
    r = 6371000.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(h)))


def mb_konum_al(lat, lon, acc=None):
    """Telefondan gelen konum → ev'e uzaklık; eşiği geçince (150 m içi / 400 m dışı) olay üretir. → (uzaklık m | None, durum)"""
    lat, lon = float(lat), float(lon)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("konum")
    _mb["konum"] = {"lat": lat, "lon": lon, "acc": acc, "ts": time.time()}
    a = mb_ayar()
    ev = a.get("ev")
    if not ev:
        return None, None
    d = _mb_mesafe((lat, lon), (ev["lat"], ev["lon"]))
    if acc and acc > 300:
        return d, _mb["ev_durum"]                       # kaba konumda geçiş üretme
    onceki, yeni = _mb["ev_durum"], _mb["ev_durum"]
    if d <= 150:
        yeni = "evde"
    elif d >= 400:
        yeni = "disarida"
    _mb["ev_durum"] = yeni
    if onceki is not None and yeni != onceki:
        _mb_gecis("eve_varis" if yeni == "evde" else "evden_ayrilis")
    return d, yeni


def _mb_gecis(tur):
    _feed_push("jv", "🏠 Eve vardınız." if tur == "eve_varis" else "🚪 Evden çıktınız.", "info")
    mobil_olay(tur, "")
    cmd = (mb_ayar().get("esleme") or {}).get(tur)
    if cmd:
        ok, neden = _mb_otomatik_guvenli(cmd)
        if ok:
            threading.Thread(target=(gv_telefon_komut if "gv_telefon_komut" in globals() else voice_cmd), args=((cmd,) if "gv_telefon_komut" in globals() else (cmd, True)), daemon=True).start()
        else:
            _feed_push("jv", f"'{cmd}' komutu çalıştırılmadı: {neden}.", "warn")


# ---------- dosya / pano ----------
def _mb_guvenli_ad(ad):
    ad = os.path.basename(urllib.parse.unquote(str(ad or "")).replace("\\", "/"))
    ad = re.sub(r"[^\w.\- ()çğıöşüÇĞİÖŞÜ]", "_", ad).strip(" .")[:80] or "dosya"
    if ad.lower().endswith(_MB_TEHLIKELI_UZANTI):
        ad += ".engelli"                                  # yanlışlıkla çift tıklanıp çalışmasın
    return ad


def mb_dosya_kaydet(ad, veri):
    """Telefondan gelen dosyayı kaydeder (asla üzerine yazmaz). → yol"""
    os.makedirs(MB_GELEN, exist_ok=True)
    ad = _mb_guvenli_ad(ad)
    on = time.strftime("%Y%m%d_%H%M%S")
    yol, n = os.path.join(MB_GELEN, f"{on}_{ad}"), 1
    while os.path.exists(yol):
        n += 1
        yol = os.path.join(MB_GELEN, f"{on}_{n}_{ad}")
    with open(yol, "xb") as f:
        f.write(veri)
    return yol


def mb_gelenler(n=12):
    try:
        fs = sorted(os.listdir(MB_GELEN), reverse=True)[:n]
    except Exception:
        return []
    out = []
    for f in fs:
        try:
            out.append({"ad": f, "boyut": os.path.getsize(os.path.join(MB_GELEN, f))})
        except Exception:
            pass
    return out


def mb_pano_yaz(metin):
    metin = str(metin)[:MB_MAX_JSON]
    ok = copy_clip(metin)
    _feed_push("jv", f"📋 Telefondan PC panosuna {len(metin)} karakter geldi." if ok else "📋 Telefondan metin geldi ama PC panosuna yazılamadı.", "info" if ok else "warn")
    return ok


def mb_pano_oku():
    if not have("powershell"):
        return None
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8;Get-Clipboard -Raw"],
                           capture_output=True, timeout=8, creationflags=CNW)
        return r.stdout.decode("utf-8", "replace").strip()[:4000] if r.returncode == 0 else None
    except Exception:
        return None


def mb_telefona_gonder(metin):
    metin = str(metin).strip()[:4000]
    _mb["pano"].append({"ts": int(time.time()), "t": metin})
    del _mb["pano"][:-10]
    _feed_push("pano", metin, "info")
    return True


def mb_telefona_dosya(yol):
    """PC'deki bir dosyayı telefonun indirebileceği listeye koyar (kopyalanır; Jarvis'in kendi anahtar klasörü hariç). → (ok, msg)"""
    yol = os.path.abspath(os.path.expanduser(str(yol).strip().strip('"')))
    if not os.path.isfile(yol):
        return False, "Dosya bulunamadı."
    gerc = os.path.realpath(yol)
    veri_k = os.path.realpath(DATA_DIR)
    if gerc.startswith(veri_k + os.sep) and not gerc.startswith(os.path.realpath(MB_DIR) + os.sep):
        return False, "Jarvis'in kendi veri klasöründeki (anahtarlar, ayarlar) dosyalar telefona verilmez."
    if os.path.getsize(yol) > MB_MAX:
        return False, "Dosya 25 MB'tan büyük."
    os.makedirs(MB_VERILEN, exist_ok=True)
    kid = secrets.token_hex(6)
    hedef = os.path.join(MB_VERILEN, kid + "_" + _mb_guvenli_ad(os.path.basename(yol)))
    shutil.copy2(yol, hedef)
    with _mb_lock:
        _mb["verilen"][kid] = {"ad": os.path.basename(yol), "yol": hedef, "boyut": os.path.getsize(hedef), "ts": int(time.time())}
        for k in sorted(_mb["verilen"], key=lambda x: _mb["verilen"][x]["ts"])[:-10]:
            _mb["verilen"].pop(k, None)
    _feed_push("jv", f"📤 Telefona dosya hazır: {os.path.basename(yol)} (Paylaş sekmesinden indirin).", "info")
    return True, kid


def _mb_foto_acikla(veri, soru, bulut):
    """Telefon fotoğrafını yerel görüntü modeliyle (ya da — yalnızca izinle — Gemini ile) açıklar."""
    img = None
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(veri))
        im = im.convert("RGB")
        im.thumbnail((1280, 1280))
        b = io.BytesIO()
        im.save(b, "JPEG", quality=85)
        img = base64.b64encode(b.getvalue()).decode("ascii")
    except Exception:
        if len(veri) <= 6 * 1024 * 1024:
            img = base64.b64encode(veri).decode("ascii")
    if not img:
        return "Fotoğraf okunamadı."
    cfg = agent_cfg()
    msgs = [{"role": "system", "content": "Sen Jarvis'sin. Kullanıcının telefonla çektiği fotoğrafı Türkçe, kısa ve net açıkla; metin varsa oku."},
            {"role": "user", "content": "Soru: " + (soru or "Bu fotoğrafta ne var?"), "images": [img]}]
    inst = ollama_models() or []
    vm = _pick_vision(inst, cfg["vision_model"])
    if vm and not bulut:
        m2 = [dict(msgs[0]), dict(msgs[1], content=msgs[1]["content"] + "\n/no_think")]
        out = _llm_ollama(m2, dict(cfg, ollama_model=vm, ctx=8192, timeout=240, num_predict=600, keep_alive="10m", json=False))
        return (_temiz(out) if "_temiz" in globals() else out).strip() or "Model boş yanıt verdi."
    if bulut and gemini_key():
        out = _llm_gemini(msgs, dict(cfg, json=False, num_predict=700))
        try:
            _gemini_say()
        except Exception:
            pass
        return (out or "").strip() + " (Gemini ile baktım.)"
    return "Yerel görüntü modeli yok (ollama pull qwen3-vl:8b-instruct). Gemini ile bakmamı istiyorsanız fotoğraf Google'a gider; 'Gemini ile bak' kutusunu işaretleyip tekrar gönderin."


# ---------- panel verileri ----------
def _mb_unity():
    try:
        bagli = _top_un_bagli() if _top["mod"] == "unity" else None
    except Exception:
        bagli = None
    sc = _top.get("script") or {}
    ep = 0
    try:
        ep = int(os.path.getmtime(UN_EKRAN)) if os.path.exists(UN_EKRAN) else 0
    except Exception:
        pass
    with _top_lock:
        log = [{"w": x.get("w", ""), "t": _clip(str(x.get("t", "")), 500)} for x in _top["log"][-12:]]
    return {"mod": _top["mod"], "busy": bool(_top["busy"]), "faz": _top["faz"], "gorev": _clip(_top["gorev"] or "", 200), "sahne": _top.get("sahne_ad"),
            "un": dict(_top["un"], bagli=bagli), "oto": bool(_top["oto"]), "ekran": ep, "log": log,
            "script": ({"ad": sc.get("ad"), "aciklama": _clip(sc.get("aciklama", ""), 400), "kod": (sc.get("kod") or "")[:6000], "sorun": sc.get("sorun", [])[:6],
                        "kuruldu": sc.get("kuruldu", "")} if sc else None),
            "oz": (_ek_ayar().get("unity_oz_kontrol") is not False), "sdog": (_ek_ayar().get("unity_script_dogrula") is not False)}


def _mb_hata():
    lst = hata_liste(25)
    sec = _h_oku(_ha["id"]) if _ha["id"] else None
    d = _h_ozet(sec) if sec else None
    if d:
        d = dict(d, rapor=_clip(d.get("rapor", ""), 2500), tb=_clip(d.get("tb", ""), 1500))
        if d.get("yama"):
            d["yama"] = dict(d["yama"], diff=_clip(d["yama"].get("diff", ""), 4000))
    return {"busy": bool(_ha["busy"]), "faz": _ha["faz"], "secili": _ha["id"], "detay": d,
            "liste": [{"id": r["id"], "ts": r.get("ts", 0), "tur": r.get("tur", ""), "mesaj": _clip(r.get("mesaj", ""), 90), "durum": r.get("durum", "yeni"), "adet": r.get("adet", 1)} for r in lst]}


def _mb_hz():
    d = sorted((r for r in _hz_oku() if r.get("durum") == "bekliyor"), key=lambda r: r["zaman"])
    return {"liste": [{"id": r["id"], "ne_zaman": _hz_acikla(r), "metin": r["metin"]} for r in d[:30]]}


def _mb_esp():
    if "_esp" not in globals():
        return {"kurulu": False}
    g = time.time() - _esp["gorulme"] if _esp["gorulme"] else None
    return {"kurulu": True, "acik": bool(_esp["httpd"]), "ozet": esp_durum_ozet() or "ESP32 köprüsü kapalı (PC'de: esp32 aç).",
            "kart_sn": (int(g) if g is not None else None), "mesafe": _esp["mesafe"] if (_esp["mesafe"] is not None and time.time() - _esp["mesafe_ts"] < 60) else None,
            "olaylar": [{"t": time.strftime("%H:%M:%S", time.localtime(t)), "o": o} for t, o in reversed(_esp["son_olaylar"][-8:])],
            "eslemeler": _esp_eslemeler(), "irler": sorted(_esp_ir_kodlar())}


def _mb_paylas():
    return {"gelen": mb_gelenler(), "verilen": [{"id": k, "ad": v["ad"], "boyut": v["boyut"]} for k, v in sorted(_mb["verilen"].items(), key=lambda kv: -kv[1]["ts"])],
            "pano": list(reversed(_mb["pano"])), "konum": ({"lat": _mb["konum"]["lat"], "lon": _mb["konum"]["lon"], "sn": int(time.time() - _mb["konum"]["ts"])} if _mb["konum"] else None)}


def _mb_ayar_public():
    a = mb_ayar()
    return {"ntfy": {"acik": bool(a["ntfy_acik"]), "sunucu": a["ntfy_sunucu"], "konu": a["ntfy_konu"], "icerik": a["ntfy_icerik"], "hata": _mb["ntfy_hata"]},
            "izin": {**{k: bool(a.get(v)) for k, v in {"ekran": "ekran_izle", "kamera": "kamera_izle", "dosyalar": "dosya_gezgin"}.items()}, "kontrol": bool("mb_kontrol_acik" in globals() and mb_kontrol_acik())}, "kontrol_kalan": (mb_kontrol_kalan() if "mb_kontrol_kalan" in globals() else 0), "ev": bool(a.get("ev")), "esleme": a.get("esleme") or {}, "kisayol": mb_kisayollar(), "ev_durum": _mb["ev_durum"]}


# ---------- HTTP (160'taki _PhoneHandler çağırır) ----------
MOBIL_POST_YOLLARI = ("/api/m/unity", "/api/m/hata", "/api/m/hz", "/api/m/pano", "/api/m/yukle", "/api/m/konum", "/api/m/ayar", "/api/m/kisayol", "/api/m/ntfy_test")


def mobil_get(h, p, u):
    q = urllib.parse.parse_qs(u.query)
    try:
        if p == "/api/m/unity":
            return h._send(200, json.dumps(_mb_unity())) or True
        if p == "/api/m/hata":
            return h._send(200, json.dumps(_mb_hata())) or True
        if p == "/api/m/hz":
            return h._send(200, json.dumps(_mb_hz())) or True
        if p == "/api/m/esp":
            return h._send(200, json.dumps(_mb_esp())) or True
        if p == "/api/m/paylas":
            return h._send(200, json.dumps(_mb_paylas())) or True
        if p == "/api/m/ayar":
            return h._send(200, json.dumps(_mb_ayar_public())) or True
        if p == "/api/m/pano_al":
            t = mb_pano_oku()
            return h._send(200, json.dumps({"ok": t is not None, "text": t or ""})) or True
        if p == "/api/m/ekran":
            if not os.path.exists(UN_EKRAN):
                return h._send(404, '{"err":"yok"}') or True
            with open(UN_EKRAN, "rb") as f:
                b = f.read()
            return h._send(200, b, "image/jpeg" if b[:2] == b"\xff\xd8" else "image/png") or True
        if p == "/api/m/dosya":
            k = (q.get("id") or [""])[0]
            v = _mb["verilen"].get(k)
            if not v or not os.path.isfile(v["yol"]):
                return h._send(404, '{"err":"yok"}') or True
            with open(v["yol"], "rb") as f:
                b = f.read()
            h.send_response(200)
            h.send_header("Content-Type", "application/octet-stream")
            h.send_header("Content-Length", str(len(b)))
            h.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + urllib.parse.quote(v["ad"]))
            h.send_header("Cache-Control", "no-store")
            h.end_headers()
            h.wfile.write(b)
            return True
    except Exception as e:
        h._send(500, json.dumps({"err": type(e).__name__}))
        return True
    if "mobil_ses_get" in globals() and p in ("/api/m/ses", "/api/m/ses_dosya"):     # 161: telefona ses
        return mobil_ses_get(h, p, u)
    if "mobil_pc_get" in globals():           # 157: PC ekranı / kamera / dosya gezgini / sistem
        return mobil_pc_get(h, p, u)
    return False


def _mb_json_oku(h):
    n = int(h.headers.get("Content-Length") or 0)
    if n > MB_MAX_JSON + 2000:
        raise ValueError("buyuk")
    d = json.loads(h.rfile.read(n).decode("utf-8") or "{}")
    return d if isinstance(d, dict) else {}


def mobil_post(h, path):
    try:
        if path == "/api/m/ses_ayar" and "mobil_ses_post" in globals():
            return mobil_ses_post(h, path)
        if path == "/api/m/pc" and "mobil_pc_post" in globals():
            return mobil_pc_post(h, path)
        if path == "/api/m/kontrol" and "mobil_kontrol_post" in globals():
            return mobil_kontrol_post(h, path)
        if path == "/api/m/yukle":
            n = int(h.headers.get("Content-Length") or 0)
            if n <= 0 or n > MB_MAX:
                return h._send(413, '{"err":"boyut"}')
            veri = h.rfile.read(n)
            ad = h.headers.get("X-Ad", "dosya")
            yol = mb_dosya_kaydet(ad, veri)
            ct = (h.headers.get("Content-Type") or "").lower()
            _feed_push("jv", f"📥 Telefondan geldi: {os.path.basename(yol)} ({n // 1024} KB) → {MB_GELEN}", "info")
            cevap = ""
            if h.headers.get("X-Analiz") == "1" and ct.startswith("image/"):
                bulut = h.headers.get("X-Bulut") == "1"
                soru = urllib.parse.unquote(h.headers.get("X-Soru", ""))[:300]

                def _is():
                    try:
                        o = _mb_foto_acikla(veri, soru, bulut)
                    except Exception as e:
                        o = f"Fotoğraf yorumlanamadı: {type(e).__name__}"
                    _feed_push("jv", "🖼 " + o, "info")
                threading.Thread(target=_is, daemon=True).start()
                cevap = "analiz"
            return h._send(200, json.dumps({"ok": True, "ad": os.path.basename(yol), "analiz": bool(cevap)}))
        d = _mb_json_oku(h)
        if path == "/api/m/unity":
            e = str(d.get("e") or "")
            t = str(d.get("text") or "").strip()
            if e == "gonder":
                ok, msg = top_gonder(t, "", "unity", True)
            elif e == "iyilestir":
                ok, msg = un_iyilestir()
            elif e == "script":
                ok, msg = top_script(t)
            elif e == "script_onay" and d.get("onay") is True:
                ok, msg = unity_script_kur()
            elif e == "dur":
                top_dur()
                ok, msg = True, "Durduruldu."
            else:
                ok, msg = False, "bilinmeyen işlem"
            return h._send(200 if ok else 400, json.dumps({"ok": bool(ok), "msg": _clip(str(msg), 400)}))
        if path == "/api/m/hata":
            isl, rid, onay = str(d.get("islem") or ""), (d.get("id") if isinstance(d.get("id"), str) else _ha["id"]), d.get("onay") is True
            if isl == "sec":
                ok, msg = hata_sec(rid), "ok"
            elif isl == "teshis":
                ok, msg = hata_teshis(rid, "") if rid else (False, "Hata seçilmedi.")
            elif isl == "onayla" and onay:
                ok, msg = hata_duzelt(rid)
            elif isl == "reddet":
                ok = hata_reddet(rid)
                msg = "ok" if ok else "Bu aşamada reddedilecek bir yama yok."
            elif isl == "geri" and onay:
                ok, msg = hata_geri_al(rid)
            elif isl == "dur":
                _ha["stop"].set()
                ok, msg = True, "ok"
            else:
                ok, msg = False, "bilinmeyen işlem ya da onay yok"
            return h._send(200 if ok else 400, json.dumps({"ok": bool(ok), "msg": _clip(str(msg), 400)}))
        if path == "/api/m/hz":
            t = str(d.get("text") or "").strip()[:300]
            if not t:
                return h._send(400, '{"err":"bos"}')
            if not re.search(r"hat[iı]rlat|sil|ertele", t, re.I):
                t += " diye hatırlat"
            r = hatirlatici_dispatch(t, T(t), "efendim")
            return h._send(200, json.dumps({"ok": bool(r), "msg": _clip(r or "Anlayamadım.", 300)}))
        if path == "/api/m/pano":
            t = str(d.get("text") or "")
            if not t.strip():
                return h._send(400, '{"err":"bos"}')
            return h._send(200, json.dumps({"ok": mb_pano_yaz(t)}))
        if path == "/api/m/konum":
            try:
                dist, durum = mb_konum_al(d.get("lat"), d.get("lon"), d.get("acc"))
            except Exception:
                return h._send(400, '{"err":"konum"}')
            return h._send(200, json.dumps({"ok": True, "ev_m": (int(dist) if dist is not None else None), "durum": durum}))
        if path == "/api/m/kisayol":
            lst = mb_kisayollar()
            if d.get("islem") == "ekle":
                ad = re.sub(r"\s+", " ", str(d.get("ad") or "")).strip()[:22]
                kom = _mb_komut_temiz(d.get("komut"))
                if not ad or not kom:
                    return h._send(400, '{"err":"eksik"}')
                lst = [x for x in lst if x[0] != ad] + [[ad, kom]]
            elif d.get("islem") == "sil":
                lst = [x for x in lst if x[0] != str(d.get("ad"))]
            elif d.get("islem") == "varsayilan":
                lst = [list(x) for x in _MB_KISAYOL0]
            else:
                return h._send(400, '{"err":"islem"}')
            mb_kisayol_yaz(lst)
            return h._send(200, json.dumps({"ok": True, "kisayol": lst}))
        if path == "/api/m/ayar":
            kw, msg = {}, ""
            if "ntfy_acik" in d:
                kw["ntfy_acik"] = bool(d["ntfy_acik"])
                if kw["ntfy_acik"] and not mb_ayar()["ntfy_konu"]:
                    kw["ntfy_konu"] = "jarvis-" + secrets.token_hex(10)
            if d.get("ntfy_icerik") in ("gizli", "tam"):
                kw["ntfy_icerik"] = d["ntfy_icerik"]
            if "ntfy_sunucu" in d:
                s = str(d["ntfy_sunucu"]).strip()[:120]
                if not _mb_sunucu_ok(s):
                    return h._send(400, '{"err":"sunucu"}')
                kw["ntfy_sunucu"] = s
            if d.get("ntfy_yeni_konu"):
                kw["ntfy_konu"] = "jarvis-" + secrets.token_hex(10)
            if d.get("ev") == "buraya" and _mb["konum"]:
                kw["ev"] = {"lat": _mb["konum"]["lat"], "lon": _mb["konum"]["lon"]}
                _mb["ev_durum"] = "evde"
            if d.get("ev") == "kaldir":
                kw["ev"] = None
                _mb["ev_durum"] = None
            if d.get("esleme") in ("eve_varis", "evden_ayrilis"):
                em = dict(mb_ayar().get("esleme") or {})
                kom = _mb_komut_temiz(d.get("komut"))
                if not kom:
                    em.pop(d["esleme"], None)
                else:
                    ok, neden = _mb_otomatik_guvenli(kom)
                    if not ok:
                        return h._send(400, json.dumps({"ok": False, "msg": neden}))
                    em[d["esleme"]] = kom
                kw["esleme"] = em
            if kw:
                mb_ayar_yaz(**kw)
            return h._send(200, json.dumps(dict(_mb_ayar_public(), ok=True, msg=msg)))
        if path == "/api/m/ntfy_test":
            ok, err = mb_ntfy_gonder("Jarvis — Deneme", "Bildirimler çalışıyor.", 3, ["white_check_mark"])
            return h._send(200, json.dumps({"ok": ok, "msg": err}))
    except ValueError:
        return h._send(413, '{"err":"buyuk"}')
    except Exception as e:
        return h._send(500, json.dumps({"err": type(e).__name__, "msg": _clip(str(e), 120)}))
    return h._send(404, '{"err":"yok"}')


# ---------- HTTPS rehberi ----------
def mb_tailscale_adres():
    """Tailscale kuruluysa bu PC'nin ts.net adresini bulur (https://<ad>.<tailnet>.ts.net) → str | None"""
    if not have("tailscale"):
        return None
    try:
        r = subprocess.run(["tailscale", "status", "--json"], capture_output=True, timeout=8, creationflags=CNW)
        dns = (json.loads(r.stdout.decode("utf-8", "replace")).get("Self") or {}).get("DNSName", "").rstrip(".")
        return ("https://" + dns) if dns else None
    except Exception:
        return None


def mb_https_rehber(ef):
    port = _phone["port"] or PHONE_PORT
    ts = mb_tailscale_adres()
    s = (f"Evin dışından erişim + mikrofon/bildirim/konum için HTTPS gerekir, {ef}. Ücretsiz yol: Tailscale (Personal plan).\n"
         "1) PC'ye ve telefona Tailscale kurun, ikisinde de AYNI hesapla giriş yapın.\n"
         "2) tailscale.com yönetim paneli → DNS: MagicDNS ve HTTPS Certificates açık olsun.\n"
         f"3) PC'de bir terminalde:  tailscale serve --bg {port}   (eski sürümde --bg yoksa: tailscale serve {port} ve pencereyi açık bırakın)\n"
         "4) Jarvis'te 'mobil jarvis' deyip anahtarı alın; telefonda  https://<pc-adı>.<tailnet>.ts.net/#k=<anahtar>  adresini açın.\n"
         "   (Adres: 'mobil https' komutu Tailscale kuruluysa sizin için bulur.)  Bu adrese yalnızca Tailscale hesabınızdaki cihazlar girebilir; yine de anahtar sorulur.")
    if ts:
        s += f"\nBu PC'nin Tailscale adresi: {ts}/   (serve açıksa telefonda: {ts}/#k=…)"
    elif have("tailscale"):
        s += "\nTailscale kurulu ama adres okunamadı; giriş yaptığınızdan emin olun."
    else:
        s += "\nBu PC'de 'tailscale' komutu bulunamadı."
    return s


# ---------- komutlar (gz_dispatch içinden) ----------
def mobil_dispatch(q, tq, ef):
    for _ad in ("mobil_pc_dispatch", "mobil_kontrol_dispatch", "mobil_holo_dispatch", "mobil_ses_dispatch"):
        if _ad in globals():
            r = globals()[_ad](q, tq, ef)
            if r:
                return r
    m = re.match(r"^mobil\s+bildirim\w*\s*(ac|kapat|durum|test|yeni\s+konu|konu|icerik\s+(?:gizli|tam))?\s*$", tq)
    if m:
        k = (m.group(1) or "durum").strip()
        a = mb_ayar()
        if k == "ac":
            kw = {"ntfy_acik": True}
            if not a["ntfy_konu"]:
                kw["ntfy_konu"] = "jarvis-" + secrets.token_hex(10)
            a = mb_ayar_yaz(**kw)
            return (f"Telefon bildirimi açıldı, {ef}. Telefona ücretsiz 'ntfy' uygulamasını kurun → '+' → konu adı:  {a['ntfy_konu']}  (sunucu: {a['ntfy_sunucu']}). "
                    "Konu adı bir şifre gibidir, paylaşmayın. Bildirimde içerik varsayılan olarak gizlidir (sadece 'Hatırlatıcı/Hata/Görev bitti' başlığı); metni de görmek için: mobil bildirim içerik tam. Deneme: mobil bildirim test")
        if k == "kapat":
            mb_ayar_yaz(ntfy_acik=False)
            return f"Telefon bildirimi kapatıldı, {ef}."
        if k == "test":
            if not a["ntfy_konu"]:
                return f"Önce 'mobil bildirim aç' deyin, {ef}."
            ok, err = mb_ntfy_gonder("Jarvis — Deneme", "Bildirimler çalışıyor.", 3, ["white_check_mark"])
            return f"Deneme bildirimi gönderildi, {ef}." if ok else f"Gönderilemedi, {ef}: {err}"
        if k in ("konu", "yeni konu"):
            if k == "yeni konu":
                a = mb_ayar_yaz(ntfy_konu="jarvis-" + secrets.token_hex(10))
            return f"Bildirim konusu, {ef}: {a['ntfy_konu'] or '(yok — mobil bildirim aç)'}" + (" (eskisini telefondan çıkarıp bunu ekleyin)" if k == "yeni konu" else "")
        if k.startswith("icerik"):
            v = k.split()[-1]
            mb_ayar_yaz(ntfy_icerik=v)
            return f"Bildirim içeriği: {v}, {ef}." + (" Hatırlatıcı/hata metinleri ntfy sunucusundan geçer." if v == "tam" else "")
        return (f"Telefon bildirimi {'açık' if a['ntfy_acik'] else 'kapalı'}, {ef}. Konu: {a['ntfy_konu'] or '-'} · içerik: {a['ntfy_icerik']}"
                + (f" · son hata: {_mb['ntfy_hata']}" if _mb["ntfy_hata"] else ""))
    m = re.match(r"^mobil\s+(?:sadece\s+(https|guvenli|tailscale)|(lan|duz\s+http)\s+(ac|izin)\w*|guvenlik|baglanti\s+guvenli\w*)\s*$", tq)
    if m:
        if m.group(1):
            mb_ayar_yaz(sadece_guvenli=True)
            return (f"Tamam, {ef}: telefon köprüsü artık yalnızca Tailscale/HTTPS (tailscale serve) üzerinden bağlanır; ev ağından düz HTTP kapandı. "
                    "Önce 'mobil https' rehberiyle Tailscale'i kurduysanız telefondan https://<pc-adı>.<tailnet>.ts.net adresini kullanın. Geri almak: 'mobil lan aç'.")
        if m.group(2):
            mb_ayar_yaz(sadece_guvenli=False)
            return f"Ev ağından (düz HTTP) bağlantı yeniden açıldı, {ef}. Ortak Wi-Fi'de kullanmayın."
        sg = mb_sadece_guvenli()
        return (f"Mobil bağlantı: {'yalnızca Tailscale/HTTPS (güvenli mod)' if sg else 'ev ağı düz HTTP + Tailscale'}, {ef}. "
                + ("" if sg else (phone_http_uyari() if "phone_http_uyari" in globals() else "")))
    if re.match(r"^mobil\s+(https|uzaktan|tailscale)\b", tq):
        return mb_https_rehber(ef)
    m = re.match(r"^mobil\s+kisayol\w*\s*(.*)$", tq)
    if m:
        kalan = m.group(1).strip()
        mm = re.match(r"^ekle\s+(.+?)\s*(?:=|->|→)\s*(.+)$", q.split(None, 2)[2] if len(q.split(None, 2)) > 2 else "", re.I)
        if re.match(r"^ekle\b", kalan):
            if not mm:
                return f"Örnek: mobil kısayol ekle 🎵 Müzik = müzik aç, {ef}."
            ad, kom = mm.group(1).strip()[:22], _mb_komut_temiz(mm.group(2))
            if not kom:
                return f"Komut boş ya da anahtar benzeri bir şey içeriyor, {ef}."
            lst = [x for x in mb_kisayollar() if x[0] != ad] + [[ad, kom]]
            mb_kisayol_yaz(lst)
            return f"Kısayol eklendi, {ef}: {ad} → {kom}"
        if re.match(r"^sil\b", kalan):
            ad = re.sub(r"^sil\s+", "", (q.split(None, 3)[3] if len(q.split(None, 3)) > 3 else ""), flags=re.I).strip()
            lst = mb_kisayollar()
            yeni = [x for x in lst if T(x[0]) != T(ad) and T(x[0]).strip() != T(ad)]
            if len(yeni) == len(lst):
                return f"'{ad}' adında kısayol yok, {ef}."
            mb_kisayol_yaz(yeni)
            return f"Kısayol silindi, {ef}: {ad}"
        return f"Telefon kısayolları, {ef}: " + " · ".join(f"{a} → {k}" for a, k in mb_kisayollar()) + "\n(ekle: mobil kısayol ekle <ad> = <komut> · sil: mobil kısayol sil <ad>)"
    m = re.match(r"^mobil\s+(eve\s+varinca|evden\s+cikinca|eve\s+varis|evden\s+ayrilis)\s*(.*)$", tq)
    if m:
        tur = "eve_varis" if m.group(1).startswith("eve") else "evden_ayrilis"
        kom = re.sub(r"^mobil\s+\S+\s+\S+\s*", "", q, flags=re.I).strip()
        em = dict(mb_ayar().get("esleme") or {})
        if not kom:
            return f"{tur}: {em.get(tur) or '(boş)'} , {ef}. Örnek: mobil eve varınca günaydın  ·  kaldırmak için: mobil eve varınca yok"
        if T(kom) in ("yok", "sil", "kaldir"):
            em.pop(tur, None)
            mb_ayar_yaz(esleme=em)
            return f"Eşleme kaldırıldı, {ef}."
        ok, neden = _mb_otomatik_guvenli(kom)
        if not ok:
            return f"Bunu bağlamam, {ef}: {neden}."
        em[tur] = kom
        mb_ayar_yaz(esleme=em)
        return f"Tamam {ef}: {'eve varınca' if tur == 'eve_varis' else 'evden çıkınca'} → {kom}. (Telefondaki Jarvis sayfası açıkken ve konum paylaşımı açıkken çalışır; ev konumunu telefondan 'Burayı ev yap' ile belirleyin.)"
    if re.match(r"^mobil\s+konum\w*\b", tq):
        k = _mb["konum"]
        if not k:
            return f"Telefondan henüz konum gelmedi, {ef}. Telefonda Jarvis sayfası → Paylaş → Konum."
        ev = mb_ayar().get("ev")
        s = f"Telefonun son konumu, {ef}: {k['lat']:.5f}, {k['lon']:.5f} ({int((time.time() - k['ts']) // 60)} dk önce) — https://maps.google.com/?q={k['lat']:.5f},{k['lon']:.5f}"
        if ev:
            s += f"\nEve uzaklık: {int(_mb_mesafe((k['lat'], k['lon']), (ev['lat'], ev['lon'])))} m"
        return s
    m = re.match(r"^mobil\s+dosya\s+gonder\s+(.+)$", tq)
    if m:
        yol = q.split(None, 3)[3] if len(q.split(None, 3)) > 3 else ""
        ok, r = mb_telefona_dosya(yol)
        return f"Telefona hazırlandı, {ef}: Paylaş sekmesinden indirebilirsiniz." if ok else f"Gönderemedim, {ef}: {r}"
    m = re.match(r"^mobil\s+gonder\s+(.+)$", tq)
    if m:
        metin = q.split(None, 2)[2] if len(q.split(None, 2)) > 2 else ""
        mb_telefona_gonder(metin)
        return f"Telefona gönderildi, {ef}."
    if re.match(r"^mobil\s+gelen\w*\b", tq):
        g = mb_gelenler()
        if not g:
            return f"Telefondan gelen dosya yok, {ef}."
        return f"Telefondan gelenler, {ef} ({MB_GELEN}):\n" + "\n".join(f"• {x['ad']} ({x['boyut'] // 1024} KB)" for x in g)
    return None
