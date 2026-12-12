# ------------------------------------------------------------------
# MOBİL JARVİS — PC'yi telefondan görme/yönetme (155/156 ile birlikte; 160 köprüsü bunları çağırır)
#  * PC ekranını canlı izleme (JPEG anlık görüntü akışı; tüm ekranlar seçeneği)
#  * PC kamerası anlık görüntü
#  * Kumanda: ses/medya tuşları, kilitle, ekranı kapat, masaüstüne dön, uygulama aç, ekranı kaydet
#  * Dosya gezgini (SALT OKUNUR; yalnızca Masaüstü/İndirilenler/Belgeler/Resimler/Videolar/Müzik + telefondan gelenler)
#  * Sistem paneli (CPU/RAM/disk/pil/ağ, aktif pencere, en çok bellek kullananlar)
#  * "Telefonumu bul" (ntfy ile en yüksek öncelikli bildirim)
# GİZLİLİK: ekran, kamera ve dosya gezgini varsayılan KAPALI; yalnızca PC'den şu komutlarla açılır:
#   mobil ekran aç · mobil kamera aç · mobil dosyalar aç   (telefondan açılamaz → anahtar çalınsa bile kendiliğinden açılmaz)
# Telefon bakmaya başlayınca PC'de bildirim düşer.
# ------------------------------------------------------------------
_MB_IZIN = {"ekran": "ekran_izle", "kamera": "kamera_izle", "dosyalar": "dosya_gezgin"}
_mbp = {"kare": None, "kare_ts": 0.0, "kare_anahtar": None, "izle": {}, "ag": None, "cpu_gecmis": []}
_mbp_lock = threading.Lock()
_MB_GEZGIN_YASAK = re.compile(r"(^\.env|id_rsa|id_ed25519|\.pem$|\.key$|\.pfx$|\.p12$|\.ppk$|\.kdbx?$|\.keystore$|passw|parola|şifre|sifre|secret|credential|wallet|seed ?phrase|token|\.jarvis)", re.I)
_MB_VK = {"ses_art": (0xAF, 2), "ses_azalt": (0xAE, 2), "sessiz": (0xAD, 1), "sonraki": (0xB0, 1), "onceki": (0xB1, 1), "oynat": (0xB3, 1)}


def mb_izin(ad):
    return bool(mb_ayar().get(_MB_IZIN[ad]))


def _mb_izleyen(ad, mesaj):
    """Telefon bir şeye ilk baktığında (ya da 60 sn ara verip döndüğünde) PC'de görünür bildirim."""
    now = time.time()
    if now - _mbp["izle"].get(ad, 0) > 60:
        _feed_push("jv", mesaj, "warn")
        try:
            send_notif("Jarvis", mesaj)
        except Exception:
            pass
    _mbp["izle"][ad] = now


# ---------- ekran / kamera ----------
def _mb_ham_goruntu(tum=False):
    """PC ekranı → PIL.Image (RGB). Test için kolayca taklit edilebilir."""
    if tum and IS_WIN:
        from PIL import ImageGrab
        return ImageGrab.grab(all_screens=True).convert("RGB")
    pg = _scr_libs()
    return pg.screenshot().convert("RGB")


def mb_ekran_kare(w=720, q=55, tum=False):
    """→ JPEG baytları. 0.6 sn içindeki istekler aynı kareyi paylaşır (birden çok izleyici işlemciyi yormaz)."""
    w = max(320, min(1600, int(w)))
    q = max(30, min(90, int(q)))
    anahtar = (w, q, bool(tum))
    with _mbp_lock:
        if _mbp["kare"] is not None and _mbp["kare_anahtar"] == anahtar and time.time() - _mbp["kare_ts"] < 0.6:
            return _mbp["kare"]
        im = _mb_ham_goruntu(tum)
        W, H = im.size
        if W > w:
            im = im.resize((w, max(1, int(H * w / W))))
        b = io.BytesIO()
        im.save(b, "JPEG", quality=q, optimize=False)
        _mbp.update(kare=b.getvalue(), kare_ts=time.time(), kare_anahtar=anahtar)
        return _mbp["kare"]


def _mb_kamera_ham():
    """PC kamerasından tek kare (BGR numpy) ya da None. Jarvis kamerası açıksa onun son karesini kullanır."""
    if not HAVE_CV:
        return None
    try:
        if cam_hud.run and cam_hud.raw is not None:
            return cam_hud.raw.copy()
    except Exception:
        pass
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) if IS_WIN else cv2.VideoCapture(0)
    try:
        if not cap.isOpened():
            return None
        fr = None
        for _ in range(4):                      # ilk kareler karanlık olabilir
            ok, f = cap.read()
            if ok:
                fr = f
        return fr
    finally:
        cap.release()


def mb_kamera_kare(w=640, q=70):
    fr = _mb_kamera_ham()
    if fr is None:
        return None
    h0, w0 = fr.shape[:2]
    if w0 > w:
        fr = cv2.resize(fr, (w, max(1, int(h0 * w / w0))))
    ok, buf = cv2.imencode(".jpg", fr, [cv2.IMWRITE_JPEG_QUALITY, int(q)])
    return bytes(buf) if ok else None


def _mb_aktif_pencere():
    if not IS_WIN:
        return None
    try:
        import ctypes
        u = ctypes.windll.user32
        h = u.GetForegroundWindow()
        n = u.GetWindowTextLengthW(h)
        b = ctypes.create_unicode_buffer(n + 1)
        u.GetWindowTextW(h, b, n + 1)
        return b.value[:120] or None
    except Exception:
        return None


# ---------- sistem ----------
def mb_pc_durum():
    d = {"izin": {**{k: mb_izin(k) for k in _MB_IZIN}, "kontrol": bool("mb_kontrol_acik" in globals() and mb_kontrol_acik())},
         "kontrol_kalan_sn": (mb_kontrol_kalan() if "mb_kontrol_kalan" in globals() else 0), "pencere": _mb_aktif_pencere(), "kamera_var": bool(HAVE_CV), "host": platform.node()}
    try:
        import psutil
        cpu = psutil.cpu_percent(interval=None)
        _mbp["cpu_gecmis"].append(round(cpu))
        del _mbp["cpu_gecmis"][:-40]
        vm = psutil.virtual_memory()
        try:
            du = psutil.disk_usage(os.path.abspath(os.sep) if not IS_WIN else "C:\\")
            disk = {"yuzde": round(du.percent), "bos_gb": round(du.free / 1e9, 1)}
        except Exception:
            disk = None
        bat = psutil.sensors_battery()
        nio = psutil.net_io_counters()
        now = time.time()
        ag = None
        if _mbp["ag"]:
            dt = max(0.5, now - _mbp["ag"][0])
            ag = {"indir_kbps": round((nio.bytes_recv - _mbp["ag"][1]) / dt / 1024), "yukle_kbps": round((nio.bytes_sent - _mbp["ag"][2]) / dt / 1024)}
        _mbp["ag"] = (now, nio.bytes_recv, nio.bytes_sent)
        toplam = {}
        for p in psutil.process_iter(["name", "memory_info"]):
            try:
                toplam[p.info["name"] or "?"] = toplam.get(p.info["name"] or "?", 0) + (p.info["memory_info"].rss if p.info["memory_info"] else 0)
            except Exception:
                pass
        d.update(cpu=round(cpu), cpu_gecmis=list(_mbp["cpu_gecmis"]), ram={"yuzde": round(vm.percent), "kullanilan_gb": round(vm.used / 1e9, 1), "toplam_gb": round(vm.total / 1e9, 1)},
                 disk=disk, pil=({"yuzde": round(bat.percent), "sarjda": bool(bat.power_plugged)} if bat else None), ag=ag,
                 acik_sn=int(now - psutil.boot_time()),
                 islemler=[{"ad": k, "mb": round(v / 1048576)} for k, v in sorted(toplam.items(), key=lambda kv: -kv[1])[:6]])
    except Exception:
        d.update(cpu=None, hata="psutil yok (pip install psutil)")
    return d


# ---------- kumanda ----------
def mb_pc_eylem(d):
    """→ (ok, msg)"""
    e = str(d.get("e") or "")
    if e in _MB_VK:
        vk, n = _MB_VK[e]
        ok = _media_key(vk, n)
        return ok, ("Gönderildi." if ok else "Olmadı (yalnızca Windows'ta çalışır).")
    if e == "kilitle":
        ok = _lock_pc()
        return ok, ("Bilgisayar kilitleniyor." if ok else "Olmadı (yalnızca Windows'ta çalışır).")
    if e == "ekran_kapat":
        if not IS_WIN:
            return False, "Yalnızca Windows'ta çalışır."
        ps = "(Add-Type '[DllImport(\"user32.dll\")]public static extern int SendMessage(int h,int m,int w,int l);' -Name a -Pas)::SendMessage(-1,0x0112,0xF170,2)"
        try:
            ps_run(ps, 10)
            return True, "Monitör kapatıldı (fareyi oynatınca açılır)."
        except Exception as ex:
            return False, f"Olmadı: {type(ex).__name__}"
    if e == "masaustu":
        ok = _hotkey(0x5B, 0x44)
        return ok, ("Masaüstü gösterildi." if ok else "Olmadı (yalnızca Windows'ta çalışır).")
    if e == "ekran_kaydet":
        try:
            p = take_pc_screenshot()
            return bool(p), (f"Kaydedildi: {p}" if p else "Kaydedilemedi.")
        except Exception as ex:
            return False, f"Olmadı: {type(ex).__name__}"
    if e == "uygulama":
        ad = re.sub(r"\s+", " ", str(d.get("ad") or "")).strip()
        if not re.fullmatch(r"[\w .\-çğıöşüÇĞİÖŞÜ]{2,40}", ad):
            return False, "Geçersiz uygulama adı."
        cmd = ad + " aç"
        ok, neden = _mb_otomatik_guvenli(cmd)
        if not ok:
            return False, neden
        threading.Thread(target=(gv_telefon_komut if "gv_telefon_komut" in globals() else voice_cmd), args=((cmd,) if "gv_telefon_komut" in globals() else (cmd, True)), daemon=True).start()
        return True, f"'{cmd}' komutu gönderildi (sonucu Sohbet'te gör)."
    return False, "Bilinmeyen işlem."


# ---------- dosya gezgini (salt okunur) ----------
def _mb_gezgin_kokler():
    ev = os.path.expanduser("~")
    adaylar = [("Masaüstü", ["Desktop", os.path.join("OneDrive", "Desktop"), os.path.join("OneDrive", "Masaüstü")]), ("İndirilenler", ["Downloads"]),
               ("Belgeler", ["Documents", os.path.join("OneDrive", "Documents"), os.path.join("OneDrive", "Belgeler")]),
               ("Resimler", ["Pictures", os.path.join("OneDrive", "Pictures")]), ("Videolar", ["Videos"]), ("Müzik", ["Music"])]
    out = []
    for ad, yollar in adaylar:
        for y in yollar:
            p = os.path.join(ev, y)
            if os.path.isdir(p):
                out.append((ad, os.path.realpath(p)))
                break
    if os.path.isdir(MB_GELEN):
        out.append(("Telefondan gelenler", os.path.realpath(MB_GELEN)))
    veri = os.path.realpath(DATA_DIR)
    return [(a, p) for a, p in out if not (p == veri or p.startswith(veri + os.sep)) or p.startswith(os.path.realpath(MB_DIR) + os.sep)]


def _mb_gezgin_coz(kok_ad, rel):
    """→ (gerçek yol, kök yolu) ya da (None, hata)"""
    kokler = dict(_mb_gezgin_kokler())
    if kok_ad not in kokler:
        return None, "Klasör bulunamadı."
    kok = kokler[kok_ad]
    rel = str(rel or "").replace("\\", "/").strip("/")
    if any(p == ".." for p in rel.split("/")):
        return None, "Geçersiz yol."
    yol = os.path.realpath(os.path.join(kok, *[p for p in rel.split("/") if p]))
    if yol != kok and not yol.startswith(kok + os.sep):
        return None, "Geçersiz yol."
    return yol, kok


def mb_gezgin_liste(kok_ad, rel):
    yol, kok = _mb_gezgin_coz(kok_ad, rel)
    if yol is None:
        return {"ok": False, "err": kok}
    if not os.path.isdir(yol):
        return {"ok": False, "err": "Klasör değil."}
    dirs, files = [], []
    try:
        for ad in os.listdir(yol):
            if ad.startswith(".") or ad.startswith("$") or ad.lower() in ("desktop.ini", "thumbs.db"):
                continue
            p = os.path.join(yol, ad)
            try:
                rp = os.path.realpath(p)
                if rp != kok and not rp.startswith(kok + os.sep):
                    continue                          # kökün dışına giden kısayol/symlink gösterilmez
                st = os.stat(p)
            except Exception:
                continue
            if os.path.isdir(p):
                dirs.append({"ad": ad, "ts": int(st.st_mtime)})
            else:
                files.append({"ad": ad, "boyut": st.st_size, "ts": int(st.st_mtime), "koruma": bool(_MB_GEZGIN_YASAK.search(ad))})
    except Exception as ex:
        return {"ok": False, "err": f"Okunamadı: {type(ex).__name__}"}
    dirs.sort(key=lambda x: x["ad"].lower())
    files.sort(key=lambda x: -x["ts"])
    rel_t = os.path.relpath(yol, kok).replace("\\", "/")
    return {"ok": True, "kok": kok_ad, "yol": "" if rel_t == "." else rel_t, "klasorler": dirs[:300], "dosyalar": files[:300], "kisaltildi": len(dirs) > 300 or len(files) > 300,
            "kokler": [a for a, _ in _mb_gezgin_kokler()]}


# ---------- HTTP kancaları (155'teki mobil_get / mobil_post çağırır) ----------
def mobil_pc_get(h, p, u):
    q = urllib.parse.parse_qs(u.query)
    g = lambda k, v="": (q.get(k) or [v])[0]
    try:
        if p == "/api/m/pc_durum":
            return h._send(200, json.dumps(mb_pc_durum())) or True
        if p == "/api/m/pc_ekran":
            if not mb_izin("ekran"):
                return h._send(403, json.dumps({"err": "kapali", "msg": "PC'de 'mobil ekran aç' deyin."})) or True
            _mb_izleyen("ekran", "📱 Telefon PC ekranını izliyor.")
            try:
                b = mb_ekran_kare(int(g("w", "720") or 720), int(g("q", "55") or 55), g("tum") == "1")
            except AgentError as ex:
                return h._send(503, json.dumps({"err": "yakalanamadi", "msg": str(ex)})) or True
            except Exception as ex:
                return h._send(503, json.dumps({"err": "yakalanamadi", "msg": f"{type(ex).__name__}: {_clip(str(ex), 100)}"})) or True
            return h._send(200, b, "image/jpeg") or True
        if p == "/api/m/pc_kamera":
            if not mb_izin("kamera"):
                return h._send(403, json.dumps({"err": "kapali", "msg": "PC'de 'mobil kamera aç' deyin."})) or True
            _mb_izleyen("kamera", "📱 Telefon PC kamerasına baktı.")
            b = mb_kamera_kare()
            if b is None:
                return h._send(503, json.dumps({"err": "yakalanamadi", "msg": "Kamera açılamadı (başka uygulama kullanıyor olabilir ya da OpenCV yok)."})) or True
            return h._send(200, b, "image/jpeg") or True
        if p == "/api/m/gezgin":
            if not mb_izin("dosyalar"):
                return h._send(403, json.dumps({"err": "kapali", "msg": "PC'de 'mobil dosyalar aç' deyin."})) or True
            d = mb_gezgin_liste(g("r"), g("y"))
            d.setdefault("kokler", [a for a, _ in _mb_gezgin_kokler()])
            return h._send(200, json.dumps(d)) or True
        if p == "/api/m/gezgin_indir":
            if not mb_izin("dosyalar"):
                return h._send(403, json.dumps({"err": "kapali"})) or True
            yol, kok = _mb_gezgin_coz(g("r"), g("y"))
            if yol is None or not os.path.isfile(yol):
                return h._send(404, '{"err":"yok"}') or True
            ad = os.path.basename(yol)
            if _MB_GEZGIN_YASAK.search(ad) or _MB_GEZGIN_YASAK.search(os.path.relpath(yol, kok)):
                return h._send(403, json.dumps({"err": "korumali", "msg": "Anahtar/şifre benzeri dosyalar telefona verilmez."})) or True
            if os.path.getsize(yol) > MB_MAX:
                return h._send(413, json.dumps({"err": "buyuk", "msg": "Dosya 25 MB'tan büyük."})) or True
            with open(yol, "rb") as f:
                b = f.read()
            _feed_push("jv", f"📂 Telefon PC'den dosya indirdi: {ad}", "warn")
            h.send_response(200)
            h.send_header("Content-Type", "application/octet-stream")
            h.send_header("Content-Length", str(len(b)))
            h.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + urllib.parse.quote(ad))
            h.send_header("Cache-Control", "no-store")
            h.end_headers()
            h.wfile.write(b)
            return True
    except Exception as ex:
        h._send(500, json.dumps({"err": type(ex).__name__}))
        return True
    return False


def mobil_pc_post(h, path):
    try:
        d = _mb_json_oku(h)
        ok, msg = mb_pc_eylem(d)
        return h._send(200 if ok else 400, json.dumps({"ok": bool(ok), "msg": _clip(str(msg), 300)}))
    except Exception as ex:
        return h._send(500, json.dumps({"err": type(ex).__name__}))


MOBIL_POST_YOLLARI = tuple(MOBIL_POST_YOLLARI) + ("/api/m/pc",)


# ---------- komutlar ----------
def mobil_pc_dispatch(q, tq, ef):
    m = re.match(r"^mobil\s+(ekran|kamera|dosyalar?|dosya\s+gezgini)\w*\s+(ac|kapat|durum)\s*$", tq)
    if m:
        ad = "dosyalar" if m.group(1).startswith("dosya") else m.group(1)
        k = m.group(2)
        anahtar = _MB_IZIN[ad]
        if k == "durum":
            return f"Telefondan {ad} erişimi {'AÇIK' if mb_izin(ad) else 'kapalı'}, {ef}."
        mb_ayar_yaz(**{anahtar: k == "ac"})
        if k == "kapat":
            return f"Telefondan {ad} erişimi kapatıldı, {ef}."
        nota = {"ekran": "Telefon bakmaya başlayınca burada bildirim görürsünüz. Ekran görüntüsü yerel ağ/Tailscale üzerinden gider; düz http'de şifresiz olduğunu unutmayın (Tailscale HTTPS önerilir).",
                "kamera": "Telefon bakınca burada bildirim görürsünüz.",
                "dosyalar": "Yalnızca okuma: Masaüstü, İndirilenler, Belgeler, Resimler, Videolar, Müzik ve telefondan gelenler. Anahtar/şifre benzeri dosyalar verilmez; her indirme burada bildirilir."}[ad]
        return f"Telefondan {ad} erişimi AÇILDI, {ef}. {nota} Kapatmak için: mobil {ad if ad != 'dosyalar' else 'dosyalar'} kapat"
    if re.match(r"^mobil\s+izin\w*\s*$", tq):
        kk = mb_kontrol_kalan() if "mb_kontrol_kalan" in globals() else 0
        return (f"Telefon izinleri, {ef}: ekran {'AÇIK' if mb_izin('ekran') else 'kapalı'} · kamera {'AÇIK' if mb_izin('kamera') else 'kapalı'} · dosya gezgini {'AÇIK' if mb_izin('dosyalar') else 'kapalı'}"
                f" · fare/klavye kontrolü {'AÇIK (' + str(kk // 60) + ' dk ' + str(kk % 60) + ' sn kaldı)' if kk else 'kapalı'}")
    if re.match(r"^mobil\s+(cal|bul|telefonumu\s+bul|telefonu\s+bul)\b", tq):
        a = mb_ayar()
        _feed_push("jv", "📱 Telefonunu bul: bu sayfa açıksa ses/titreşim verir.", "bad")
        if a["ntfy_acik"] and a["ntfy_konu"]:
            ok, err = mb_ntfy_gonder("Jarvis — Buradayım", "Telefonunu bulman için çaldırıldı.", 5, ["loudspeaker"])
            return f"Telefona en yüksek öncelikli bildirim gönderildi, {ef}." if ok else f"Bildirim gönderilemedi, {ef}: {err}"
        return f"Telefondaki Jarvis sayfası açıksa çalar, {ef}. Kapalıyken çalması için 'mobil bildirim aç' ile ntfy'yi kurun."
    return None
