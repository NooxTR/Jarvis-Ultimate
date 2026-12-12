# ------------------------------------------------------------------
# ESP32 KÖPRÜSÜ — Jarvis'in gerçek dünyayla bağlantısı (lehimsiz, breadboard'la)
#   ESP32 aynı Wi-Fi'de Jarvis'e bağlanır (telefon köprüsü gibi: yalnızca yerel ağ + anahtar).
#   ESP32 → Jarvis : buton / joystick / IR uzaktan kumanda / mesafe sensörü olayları
#   Jarvis → ESP32 : LED, pasif buzzer melodisi, IR verici (TV vb. kumanda)
#   Olay → komut eşlemesi sende: "esp32 eşle buton1 saat kaç". Riskli komutlar eşlenmez/çalıştırılmaz.
#   Arduino kodu: jarvis/esp32/jarvis_esp32.ino  ("esp32 kurulum" anahtarla doldurulmuş kopyasını yazar)
# ------------------------------------------------------------------
ESP_PORT = int(os.environ.get("JARVIS_ESP_PORT", "8790"))
ESP_TOKEN_FILE = os.path.join(DATA_DIR, "esp_token.txt")
ESP_AYAR_FILE = os.path.join(DATA_DIR, "esp_ayar.json")
ESP_ESLEME_FILE = os.path.join(DATA_DIR, "esp_esleme.json")
ESP_IR_FILE = os.path.join(DATA_DIR, "esp_ir.json")
_esp_lock = threading.RLock()
_esp = {"httpd": None, "port": 0, "token": "", "fails": {}, "cikti": [], "seq": 0, "gorulme": 0.0, "mesafe": None, "mesafe_ts": 0.0,
        "ir_ogren": None, "son_olaylar": [], "olay_ts": {}, "dk": [], "yakin": False, "yakin_say": 0, "baslatma_denendi": False,
        "fw": "", "rssi": None, "ip": ""}

_ESP_VARSAYILAN = {   # ilk açılışta yazılır; sonra sen değiştirirsin ("esp32 eşle …")
    "joy1_yukari": "sesi artır", "joy1_asagi": "sesi kıs", "joy1_sag": "sonraki şarkı", "joy1_sol": "önceki şarkı",
    "joy1_buton": "şarkıyı duraklat", "buton1": "sabah özeti", "buton2": "hatırlatıcılar", "buton2_uzun": "sustur", "engel": "şarkıyı duraklat",
}
_ESP_MELODI = ("bip", "bip2", "onay", "hata", "alarm", "sirena")
_ESP_LED = ("kirmizi", "sari", "yesil")
_ESP_DESEN = {   # Jarvis olayı → ESP32 çıkışı
    "hatirlatma": [("led", "sari", "yan", 8), ("buzzer", "alarm")],
    "hata": [("led", "kirmizi", "ac", 6), ("buzzer", "hata")],
    "gorev_bitti": [("led", "yesil", "ac", 4), ("buzzer", "onay")],
    "onay": [("led", "sari", "yan", 10), ("buzzer", "bip2")],
    "yaklasma": [("led", "yesil", "ac", 2)],
}


def _esp_token():
    try:
        with open(ESP_TOKEN_FILE, encoding="utf-8") as f:
            t = f.read().strip()
        if len(t) >= 20:
            return t
    except Exception:
        pass
    t = secrets.token_urlsafe(24)
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(ESP_TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(t)
    except Exception:
        pass
    return t


def _esp_ayar():
    d = load_json(ESP_AYAR_FILE, {})
    return d if isinstance(d, dict) else {}


def _esp_ayar_yaz(**kw):
    d = _esp_ayar()
    d.update(kw)
    save_json(ESP_AYAR_FILE, d)


_ESP_ESKI = {"volume up": "sesi artır", "volume down": "sesi kıs", "next track": "sonraki şarkı",
             "previous track": "önceki şarkı", "play pause": "şarkıyı duraklat"}   # eski İngilizce varsayılanlar: Türkçe modda sohbet sanılıyordu


def _esp_eslemeler():
    d = load_json(ESP_ESLEME_FILE, None)
    if not isinstance(d, dict):
        d = dict(_ESP_VARSAYILAN)
        save_json(ESP_ESLEME_FILE, d)
        return d
    degisti = False
    for k, v in list(d.items()):
        if isinstance(v, str) and v.strip().lower() in _ESP_ESKI:
            d[k] = _ESP_ESKI[v.strip().lower()]
            degisti = True
    if not _esp_ayar().get("esleme_v2"):                    # bir kerelik: yeni varsayılanlar (ESP32 ışık/engel/sustur)
        for k in ("buton2_uzun", "engel"):
            d.setdefault(k, _ESP_VARSAYILAN[k])
        if str(d.get("buton1", "")).strip().lower() == "saat kaç":
            d["buton1"] = "sabah özeti"
        degisti = True
        _esp_ayar_yaz(esleme_v2=True)
    if degisti:
        save_json(ESP_ESLEME_FILE, d)
    return d


def _esp_ir_kodlar():
    d = load_json(ESP_IR_FILE, {})
    return d if isinstance(d, dict) else {}


def _esp_ip_ok(ip):
    try:
        if "_phone_ip_ok" in globals():
            return _phone_ip_ok(ip)
        a = ipaddress.ip_address(ip.split("%")[0])
        return a.is_loopback or a.is_private or a.is_link_local
    except Exception:
        return False


def _esp_komut_guvenli(cmd):
    """Eşlenen komutun çalışmasına izin verilir mi → (bool, neden)."""
    c = str(cmd or "").strip()
    if len(c) < 2 or len(c) > 160:
        return False, "komut boş ya da çok uzun"
    if T(c).startswith(("esp32 esle", "esp esle", "esp32 ir ogren", "esp32 sifirla")):
        return False, "bir eşleme komutu başka eşleme yapamaz"
    tc = T(c)
    if re.match(r"^esp\s*32\s+(bip|melodi|led|ir\s+gonder|mesafe)\b", tc):
        return True, ""
    if re.search(r"\b(format\w*|sil|sill\w*|silme\w*|delete|remove|rm|del|kapat\w*|shutdown|restart|yeniden\s+baslat\w*|sifre\w*|parola\w*|odeme\w*|transfer\w*|satin\w*|kur|kurulum\w*|yukle\w*|indir\w*|powershell|cmd|terminal|registry|kayit\s+defteri)\b", tc):
        return False, "riskli/silici bir komut (kapatma, silme, para, kurulum…) tuşa bağlanmaz"
    try:
        if "dd_riskli" in globals() and dd_riskli(c):
            return False, "riskli/silici bir komut (kapatma, silme, para, kurulum…) tuşa bağlanmaz"
    except Exception:
        return False, "güvenlik kontrolü yapılamadı"
    return True, ""


# ---------- çıkışlar (Jarvis → ESP32) ----------
def esp_cikti_ekle(tip, *a):
    """tip: led(led, mod, sn) | buzzer(melodi) | ir(proto, kod_hex, bit)."""
    with _esp_lock:
        if not _esp["httpd"]:
            return False
        _esp["seq"] += 1
        _esp["cikti"].append({"id": _esp["seq"], "ts": time.time(), "tip": tip, "a": list(a)})
        del _esp["cikti"][:-40]
    return True


def esp_olay_gonder(tur, metin=""):
    """Jarvis'te bir şey olunca (hatırlatma, hata, görev bitti…) ESP32'nin LED/buzzer'ını sürer; telefona bildirim de gider (ntfy açıksa)."""
    if "mobil_olay" in globals():
        try:
            mobil_olay(tur, metin)
        except Exception:
            pass
    try:
        for it in _ESP_DESEN.get(tur, []):
            esp_cikti_ekle(it[0], *it[1:])
    except Exception:
        pass


def _esp_satir(c):
    a = c["a"]
    if c["tip"] == "led":
        return f"{c['id']}|led|{a[0]}|{a[1]}|{int(a[2]) if len(a) > 2 else 0}"
    if c["tip"] == "buzzer":
        return f"{c['id']}|buzzer|{a[0]}"
    if c["tip"] == "ir":
        return f"{c['id']}|ir|{a[0]}|{a[1]}|{int(a[2])}"
    return ""


# ---------- durum ışıkları: Jarvis düşünürken sarı yanıp söner, cevapta yeşil, hatada kırmızı ----------
def _esp_isik_acik():
    try:
        return bool(_esp["httpd"]) and (time.time() - _esp["gorulme"] < 120) and _esp_ayar().get("isik", True) is not False
    except Exception:
        return False


def esp_isik_basla(q=""):
    """Komut işlenmeye başlayınca çağrılır → belirteç. 0,7 sn içinde bitmezse (yapay zekâ bekleniyorsa) sarı LED yanıp söner."""
    if re.match(r"\s*(esp\s*32|esp|donan[ıi]m|mikrodenetleyici)\b", str(q or ""), re.I):
        return None
    st = {"yandi": False, "iptal": False}

    def _yak():
        if not st["iptal"] and _esp_isik_acik():
            esp_cikti_ekle("led", "sari", "yan", 14)
            st["yandi"] = True
    t = threading.Timer(0.7, _yak)
    t.daemon = True
    t.start()
    st["t"] = t
    return st


def esp_isik_bitir(st, hata=False):
    if not st:
        return
    st["iptal"] = True
    try:
        st["t"].cancel()
    except Exception:
        pass
    if not _esp_isik_acik():
        return
    if hata:
        esp_cikti_ekle("led", "sari", "kapa", 0)
        esp_cikti_ekle("led", "kirmizi", "ac", 3)
    elif st["yandi"]:
        esp_cikti_ekle("led", "sari", "kapa", 0)
        esp_cikti_ekle("led", "yesil", "ac", 2)


# ---------- girişler (ESP32 → Jarvis) ----------
def _esp_olay_kaydet(olay):
    with _esp_lock:
        _esp["son_olaylar"].append((time.time(), olay))
        del _esp["son_olaylar"][:-12]


def esp_olay_isle(olay, ts=None):
    """Bir ESP32 olayını işler → yapılan şeyin kısa metni ya da None."""
    olay = str(olay or "").strip().lower()
    if not re.fullmatch(r"[a-z0-9_:.\-]{1,48}", olay):
        return None
    simdi = time.time()
    _esp_olay_kaydet(olay)
    ir_ad = None
    if olay.startswith("ir:"):
        kodlar = _esp_ir_kodlar()
        ogr = _esp["ir_ogren"]
        if ogr and simdi - ogr["ts"] < 60:
            kodlar[ogr["ad"]] = olay[3:]
            save_json(ESP_IR_FILE, kodlar)
            _esp["ir_ogren"] = None
            msg = f"IR kodunu öğrendim: {ogr['ad']}. Artık 'esp32 ir gönder {ogr['ad']}' ya da tuşa eşleyerek kullanabilirsiniz."
            try:
                respond(msg)
            except Exception:
                pass
            return msg
        for ad, k in kodlar.items():
            if k.lower() == olay[3:]:
                ir_ad = "ir:" + T(ad).replace(" ", "_")
                break
    em = _esp_eslemeler()
    cmd = em.get(olay) or (em.get(ir_ad) if ir_ad else None)
    if not cmd:
        return None
    # hız sınırı: aynı olay 1,2 sn'de bir; genel dakikada en çok 25
    with _esp_lock:
        if simdi - _esp["olay_ts"].get(olay, 0) < (0.25 if olay.startswith("joy") else 1.2):
            return None
        _esp["olay_ts"][olay] = simdi
        _esp["dk"] = [t for t in _esp["dk"] if simdi - t < 60]
        if len(_esp["dk"]) >= 25:
            return None
        _esp["dk"].append(simdi)
    ok, neden = _esp_komut_guvenli(cmd)
    if not ok:
        print(col(f"(ESP32: '{olay}' → '{cmd}' çalıştırılmadı: {neden})", "dim"))
        return None
    print(col(f"🔌 ESP32 {olay} → {cmd}", "b"))
    try:
        _feed_push("jv", f"🔌 {olay} → {cmd}", "info")
    except Exception:
        pass
    threading.Thread(target=voice_cmd, args=(cmd, True), daemon=True).start()
    return cmd


def esp_durum_isle(d):
    """ESP32'nin periyodik durumu: mesafe, sinyal. Yaklaşma/uzaklaşma olayı üretir."""
    simdi = time.time()
    with _esp_lock:
        _esp["gorulme"] = simdi
        for k_src, k_dst, tip in (("fw", "fw", str), ("rssi", "rssi", int), ("ip", "ip", str)):
            try:
                if k_src in d:
                    _esp[k_dst] = tip(d[k_src])
                    if tip is str:
                        _esp[k_dst] = re.sub(r"[^\w.\- ]", "", _esp[k_dst])[:24]
            except Exception:
                pass
        try:
            cm = float(d.get("mesafe"))
        except Exception:
            return
        if cm < 0:                                           # kart ölçmeye çalıştı ama yankı gelmedi
            _esp["mesafe_hata_ts"] = simdi
            return
        if not (2 <= cm <= 400):
            return
        _esp["mesafe"], _esp["mesafe_ts"] = round(cm, 1), simdi
        yakin = cm < 70
        tetik = False
        if yakin:
            _esp["yakin_say"] += 1
            if _esp["yakin_say"] >= 2 and not _esp["yakin"]:
                _esp["yakin"] = True
                tetik = (simdi - _esp.get("son_yakin", 0)) > 300      # 5 dk'dan uzun süre sonra geldiyse "yaklaşma"
            if _esp["yakin"]:
                _esp["son_yakin"] = simdi
        else:
            _esp["yakin_say"], _esp["yakin"] = 0, False
    if tetik:
        esp_cikti_ekle("led", "yesil", "ac", 2)
        esp_olay_isle("yaklasma")


# ---------- HTTP sunucusu ----------
class _EspHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="text/plain; charset=utf-8"):
        b = body if isinstance(body, bytes) else str(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def _auth(self):
        ip = self.client_address[0]
        if not _esp_ip_ok(ip):
            _esp["son_istek"] = {"ts": time.time(), "ip": ip, "sonuc": "ag"}
            self._send(403, "ag")
            return False
        n, t0 = _esp["fails"].get(ip, (0, 0))
        if n >= 8 and time.time() - t0 < 60:
            _esp["son_istek"] = {"ts": time.time(), "ip": ip, "sonuc": "cok-deneme"}
            self._send(429, "cok-deneme")
            return False
        if n >= 8:
            n = 0
        k = self.headers.get("X-Key", "")
        if secrets.compare_digest(k.encode("utf-8"), _esp["token"].encode("utf-8")):
            _esp["fails"].pop(ip, None)
            with _esp_lock:
                _esp["gorulme"] = time.time()
            _esp["son_istek"] = {"ts": time.time(), "ip": ip, "sonuc": "ok"}
            return True
        _esp["son_istek"] = {"ts": time.time(), "ip": ip, "sonuc": "anahtar"}
        _esp["fails"][ip] = (n + 1, time.time())
        self._send(401, "anahtar")
        return False

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if not self._auth():
            return
        if u.path == "/esp/ping":
            return self._send(200, "ok")
        if u.path == "/esp/cikti":                       # satır biçimi: id|tip|alan|alan  (ESP32'de JSON ayrıştırmaya gerek kalmaz)
            try:
                since = int(urllib.parse.parse_qs(u.query).get("since", ["0"])[0])
            except Exception:
                since = 0
            simdi = time.time()
            with _esp_lock:
                satir = [_esp_satir(c) for c in _esp["cikti"] if c["id"] > since and simdi - c["ts"] < 30]
                son = _esp["seq"]
            return self._send(200, f"seq|{son}\n" + "\n".join(x for x in satir if x))
        self._send(404, "yok")

    def do_POST(self):
        if self.path not in ("/esp/olay", "/esp/durum"):
            return self._send(404, "yok")
        if not self._auth():
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 600:
                return self._send(413, "buyuk")
            body = json.loads(self.rfile.read(n).decode("utf-8"))
            if not isinstance(body, dict):
                raise ValueError
        except Exception:
            return self._send(400, "istek")
        if self.path == "/esp/durum":
            esp_durum_isle(body)
            return self._send(200, "ok")
        threading.Thread(target=esp_olay_isle, args=(body.get("olay", ""),), daemon=True).start()
        self._send(200, "ok")


def _esp_lan_ip():
    return _lan_ip() if "_lan_ip" in globals() else "127.0.0.1"


def esp_baslat():
    """Köprüyü başlatır → (başarılı, adres/hata)."""
    if _esp["httpd"]:
        return True, f"{_esp_lan_ip()}:{_esp['port']}"
    _esp["token"] = _esp_token()
    for port in range(ESP_PORT, ESP_PORT + 10):
        try:
            h = http.server.ThreadingHTTPServer(("0.0.0.0", port), _EspHandler)
        except OSError:
            continue
        _esp["httpd"], _esp["port"] = h, port
        threading.Thread(target=h.serve_forever, daemon=True).start()
        _esp_eslemeler()
        return True, f"{_esp_lan_ip()}:{port}"
    return False, "Boş port bulunamadı."


def _esp_yerel_ipler():
    """Bu bilgisayarın IPv4 adresleri (birden çok ağ kartı varsa karta yanlış IP yazılmış olabilir)."""
    ipler = []
    try:
        for a in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = a[4][0]
            if not ip.startswith("127.") and ip not in ipler:
                ipler.append(ip)
    except Exception:
        pass
    return ipler


def esp_tani(ef):
    """'esp32 tanı': kartın neden bağlanamadığını bulmaya yardım eder (hiçbir şeyi değiştirmez, güvenlik duvarına dokunmaz)."""
    if not _esp["httpd"]:
        return (f"ESP32 köprüsü kapalı, {ef} — kart bu yüzden bağlanamaz. Önce: esp32 kurulum (köprüyü açar ve kodu yeniden yazar), sonra kodu karta yükleyin.")
    ip, port = _esp_lan_ip(), _esp["port"]
    s = [f"ESP32 tanı, {ef}:", f"• Köprü açık: {ip}:{port} (karta yazılan adres bu olmalı)."]
    ipler = _esp_yerel_ipler()
    if len(ipler) > 1:
        s.append(f"• Bilgisayarın birden çok IP'si var ({', '.join(ipler)}). Kartın bulunduğu Wi-Fi ağındaki IP'yi (genelde 192.168.x.x) seçmediyse kart ulaşamaz.")
    # yerel sınama: köprü gerçekten cevap veriyor mu? (kendi isteğimiz "kart göründü" sayılmasın diye kayıtları geri alırız)
    eski_g, eski_si = _esp["gorulme"], _esp.get("son_istek")
    try:
        r = urllib.request.Request(f"http://127.0.0.1:{port}/esp/ping", headers={"X-Key": _esp["token"]})
        with urllib.request.urlopen(r, timeout=3) as x:
            s.append("• Köprü bu bilgisayarda cevap veriyor ✔ (sorun köprüde değil)." if x.status == 200 else f"• Köprü beklenmedik cevap verdi: {x.status}.")
    except Exception as e:
        s.append(f"• Köprü bu bilgisayarda bile cevap vermedi ({type(e).__name__}): Jarvis'i yeniden başlatıp esp32 aç deneyin.")
    _esp["gorulme"], _esp["son_istek"] = eski_g, eski_si
    si = _esp.get("son_istek")
    g = time.time() - _esp["gorulme"] if _esp["gorulme"] else None
    if g is not None and g < 120:
        s.append(f"• Kart {int(g)} sn önce başarıyla görüldü ✔ — bağlantı çalışıyor.")
    elif not si:
        s.append("• Karttan bu oturumda HİÇ istek gelmedi. En olası nedenler:")
        s += ["   1) Windows Güvenlik Duvarı gelen bağlantıyı engelliyor (Python için 'Özel ağ' izni gerekir). Yönetici komut isteminde, izin vermek için:",
              f'      netsh advfirewall firewall add rule name="Jarvis ESP32" dir=in action=allow protocol=TCP localport={port} profile=private',
              "      (komutu ben çalıştırmıyorum; isterseniz siz çalıştırın)",
              f"   2) Karttaki IP/port eski: kodda {ip}:{port} yazmalı. IP değiştiyse ya da Jarvis başka port aldıysa 'esp32 kurulum' deyip YENİ dosyayı yükleyin.",
              "   3) Kart ve bilgisayar farklı ağda (misafir Wi-Fi / cihaz izolasyonu / 5 GHz-2.4 GHz ayrı ağ).",
              "   4) Karta zip'teki yer tutuculu dosya değil, 'esp32 kurulum'un yazdığı dolu dosya yüklenmeli."]
    else:
        ne = {"anahtar": "ANAHTAR uyuşmuyor (kart eski bir kodla çalışıyor): 'esp32 kurulum' deyip yeni dosyayı yükleyin.",
              "ag": "bu IP yerel ağ olarak kabul edilmedi (köprü yalnızca ev ağı/Tailscale IP'lerine cevap verir).",
              "cok-deneme": "çok fazla yanlış anahtar denemesi: bir dakika bekleyin; anahtarı düzeltin.",
              "ok": "istek başarılı ama sonra kesildi (kartın gücü/Wi-Fi sinyali?)."}.get(si["sonuc"], si["sonuc"])
        s.append(f"• Son istek {int(time.time() - si['ts'])} sn önce {si['ip']} adresinden geldi → {ne}")
    s.append("• Kartta: sarı SABİT = Wi-Fi tamam ama Jarvis'e ulaşılmadı · kırmızı yanıp sönüyor = ulaşılamıyor · yeşil SABİT = bağlı (yazılım 1.1). Arduino Seri Monitör (115200) nedeni yazar.")
    return "\n".join(s)


def esp_durdur():
    h = _esp["httpd"]
    if not h:
        return False
    try:
        h.shutdown()
        h.server_close()
    except Exception:
        pass
    _esp["httpd"] = None
    return True


def esp_kurulum_yaz():
    """Anahtar/IP'si doldurulmuş Arduino kodunu ~/.jarvis/esp32/ içine yazar → yol ya da None."""
    kaynak = os.path.join(os.path.dirname(PARCA_DIR), "esp32", "jarvis_esp32.ino")
    try:
        with open(kaynak, encoding="utf-8") as f:
            s = f.read()
    except Exception:
        return None
    ok, _ = esp_baslat()
    if not ok:
        return None
    s = s.replace("__JARVIS_IP__", _esp_lan_ip()).replace("__JARVIS_PORT__", str(_esp["port"])).replace("__JARVIS_KEY__", _esp["token"])
    hedef_dir = os.path.join(DATA_DIR, "esp32", "jarvis_esp32")
    os.makedirs(hedef_dir, exist_ok=True)
    yol = os.path.join(hedef_dir, "jarvis_esp32.ino")
    with open(yol, "w", encoding="utf-8") as f:
        f.write(s)
    return yol


# ---------- özetler ----------
def esp_durum_ozet():
    """Kısa durum cümlesi (sohbet/sabah özeti için)."""
    if not _esp["httpd"]:
        return ""
    g = time.time() - _esp["gorulme"]
    if g > 90:
        return "ESP32 köprüsü açık ama kart bağlı görünmüyor."
    s = "ESP32 bağlı"
    if _esp["mesafe"] is not None and time.time() - _esp["mesafe_ts"] < 30:
        s += f", önündeki mesafe {_esp['mesafe']:.0f} cm"
    return s + "."


def esp_tick():
    """Arka plan (≈20 sn): ayar açıksa köprüyü başlatır; öğrenme zaman aşımı."""
    if _esp_ayar().get("acik") and not _esp["httpd"] and not _esp["baslatma_denendi"]:
        _esp["baslatma_denendi"] = True
        ok, a = esp_baslat()
        print(col(f"🔌 ESP32 köprüsü: {'dinliyor ' + a if ok else a}", "b" if ok else "red"))
    o = _esp["ir_ogren"]
    if o and time.time() - o["ts"] > 60:
        _esp["ir_ogren"] = None


# ---------- komutlar ----------
def esp_dispatch(q, tq, ef):
    if not re.match(r"^(esp32?|esp\s*32|donanim|mikrodenetleyici)\b", tq):
        if re.match(r"^(odada\s+kimse\s+var\s+mi|mesafe\s+(ne\s+kadar|kac|nedir)|sensor\s+mesafe\w*)\b", tq) and _esp["httpd"]:
            return esp_dispatch(q, "esp32 mesafe", ef)
        return None
    kalan = re.sub(r"^(esp\s*32|esp|donanim|mikrodenetleyici)\s*", "", tq).strip()
    if kalan in ("", "yardim", "komutlar"):
        return (f"ESP32 komutları, {ef}: esp32 kurulum · esp32 ac / kapat / durum · esp32 eşle <olay> <komut> · esp32 eşlemeler · esp32 eşleme sil <olay> · "
                "esp32 son olay · esp32 ir öğren <ad> · esp32 ir gönder <ad> · esp32 irler · esp32 bip · esp32 led kırmızı aç/kapat/yan · esp32 melodi alarm · esp32 mesafe · esp32 ışık aç/kapat · esp32 test")
    if re.match(r"^(kurulum|kur|ayar\s*dosyasi|arduino)\b", kalan):
        yol = esp_kurulum_yaz()
        if not yol:
            return f"ESP32 kurulum dosyası hazırlanamadı, {ef}: jarvis/esp32/jarvis_esp32.ino bulunamadı ya da port açılamadı."
        _esp_ayar_yaz(acik=True)
        return (f"ESP32 köprüsü açıldı ve kodunuz hazır, {ef}: {yol}\nArduino IDE'de bu dosyayı açın, en üstteki WIFI_SSID ve WIFI_PASS satırlarını kendi Wi-Fi'nize göre doldurup ESP32'ye yükleyin "
                "(IRremoteESP8266 kütüphanesi gerekir). Bağlantı şeması: jarvis/esp32/BAGLANTI.txt. Anahtar dosyaya yazıldı; dosyayı paylaşmayın.")
    if re.match(r"^ac\b", kalan) or kalan in ("baslat", "etkinlestir"):
        ok, a = esp_baslat()
        if ok:
            _esp_ayar_yaz(acik=True)
        return (f"ESP32 köprüsü dinliyor, {ef}: {a}. Henüz kodu yazmadıysanız: esp32 kurulum" if ok else f"ESP32 köprüsü açılamadı, {ef}: {a}")
    if re.match(r"^(kapat|durdur)\b", kalan):
        _esp_ayar_yaz(acik=False)
        return f"ESP32 köprüsü kapatıldı, {ef}." if esp_durdur() else f"ESP32 köprüsü zaten kapalı, {ef}."
    if re.match(r"^(tani|teshis|baglanmiyor|baglanamiyor|sorun|neden\w*)\b", kalan):
        return esp_tani(ef)
    if kalan.startswith("durum"):
        if not _esp["httpd"]:
            return f"ESP32 köprüsü kapalı, {ef}. Açmak için: esp32 aç"
        g = time.time() - _esp["gorulme"]
        kart = "hiç bağlanmadı" if _esp["gorulme"] == 0 else (f"{int(g)} sn önce göründü" if g < 120 else f"{int(g // 60)} dk önce göründü (kapalı olabilir)")
        s = f"ESP32 köprüsü açık, {ef}: {_esp_lan_ip()}:{_esp['port']} · kart: {kart}"
        if _esp["fw"]:
            s += f" (yazılım {_esp['fw']}, Wi-Fi {_esp['rssi']} dBm)" if _esp["rssi"] is not None else f" (yazılım {_esp['fw']})"
        if _esp["mesafe"] is not None and time.time() - _esp["mesafe_ts"] < 60:
            s += f" · mesafe {_esp['mesafe']:.0f} cm"
        if _esp["gorulme"] == 0 or g > 120:
            s += " · bağlanmıyorsa: esp32 tanı"
        return s + f" · {len(_esp_eslemeler())} eşleme, {len(_esp_ir_kodlar())} IR kodu"
    m = re.match(r"^esle(?:stir|me)?\s+(\S+)\s+(.+)$", kalan)
    if m and not kalan.startswith("eslemeler") and not re.match(r"^eslem\w*\s+sil", kalan):
        olay = m.group(1).strip(":")
        if not re.fullmatch(r"[a-z0-9_:.\-]{1,48}", olay):
            return f"Olay adı anlaşılamadı, {ef}. Örnek: esp32 eşle buton1 saat kaç  (olayları görmek için: esp32 son olay)"
        sozcuk = q.split()
        i0 = 2 if (len(sozcuk) > 1 and T(sozcuk[1]) == "32") else 1      # "esp32 eşle …" / "esp 32 eşle …"
        cmd = " ".join(sozcuk[i0 + 2:]).strip()
        cmd = re.sub(r"^(?:->|→|=|=>|komutu|komut|olarak|ile)\s+", "", cmd, flags=re.I).strip()
        ok, neden = _esp_komut_guvenli(cmd)
        if not ok:
            return f"Bu komutu '{olay}' olayına bağlamam, {ef}: {neden}."
        em = _esp_eslemeler()
        em[olay] = cmd
        save_json(ESP_ESLEME_FILE, em)
        return f"Eşlendi, {ef}: {olay} → {cmd}"
    if re.match(r"^eslemeler\b|^eslestirmeler\b", kalan):
        em = _esp_eslemeler()
        if not em:
            return f"Hiç eşleme yok, {ef}. Örnek: esp32 eşle buton1 saat kaç"
        return f"ESP32 eşlemeleri, {ef}:\n" + "\n".join(f"• {k} → {v}" for k, v in sorted(em.items()))
    m = re.match(r"^eslem\w*\s+sil\w*\s+(\S+)", kalan)
    if m:
        em = _esp_eslemeler()
        if em.pop(m.group(1), None) is None:
            return f"'{m.group(1)}' diye bir eşleme yok, {ef}."
        save_json(ESP_ESLEME_FILE, em)
        return f"Eşleme silindi, {ef}: {m.group(1)}"
    if re.match(r"^son\s+olay", kalan):
        if not _esp["son_olaylar"]:
            return f"Henüz ESP32'den olay gelmedi, {ef}. Bir tuşa basın ve tekrar sorun."
        return f"Son olaylar, {ef}:\n" + "\n".join(f"• {time.strftime('%H:%M:%S', time.localtime(t))} — {o}" for t, o in reversed(_esp["son_olaylar"][-8:])) + "\n(eşlemek için: esp32 eşle <olay> <komut>)"
    m = re.match(r"^ir\s+ogren\w*\s+([\w\-]{2,24})$", kalan)
    if m:
        if not _esp["httpd"]:
            return f"Önce köprüyü açın, {ef}: esp32 aç"
        _esp["ir_ogren"] = {"ad": m.group(1), "ts": time.time()}
        return f"Hazırım, {ef}: 60 saniye içinde uzaktan kumandayı ESP32'deki IR alıcıya doğrultup '{m.group(1)}' tuşuna basın."
    if re.match(r"^irler\b|^ir\s+(listesi|kodlar\w*)\b", kalan):
        k = _esp_ir_kodlar()
        return (f"Öğrenilmiş IR kodları, {ef}: " + ", ".join(sorted(k))) if k else f"Henüz IR kodu öğrenmedim, {ef}. Örnek: esp32 ir öğren tv_ac"
    m = re.match(r"^ir\s+gonder\w*\s+([\w\-]{2,24})$", kalan)
    if m:
        k = _esp_ir_kodlar().get(m.group(1))
        if not k:
            return f"'{m.group(1)}' adında IR kodu yok, {ef}."
        try:
            proto, hx = k.split(":", 1)
            esp_cikti = esp_cikti_ekle("ir", proto.upper(), "0x" + hx.lower().replace("0x", ""), 32 if proto.upper() != "SONY" else 12)
        except Exception:
            return f"IR kodu bozuk, {ef}."
        return f"IR kodu gönderiliyor, {ef}: {m.group(1)}" if esp_cikti else f"Köprü kapalı, {ef}: esp32 aç"
    if re.match(r"^(bip|melodi)\b", kalan):
        mm = re.match(r"^melodi\s+(\w+)", kalan)
        ad = mm.group(1) if mm else "bip"
        if ad not in _ESP_MELODI:
            return f"Melodiler, {ef}: " + ", ".join(_ESP_MELODI)
        return f"Çalıyor, {ef}." if esp_cikti_ekle("buzzer", ad) else f"Köprü kapalı, {ef}: esp32 aç"
    m = re.match(r"^led\s+(kirmizi|sari|yesil)\s+(ac|kapat|kapa|yan|yanip\s*son\w*)", kalan)
    if m:
        mod = {"ac": "ac", "kapat": "kapa", "kapa": "kapa"}.get(m.group(2), "yan")
        return f"{m.group(1)} LED {m.group(2)}, {ef}." if esp_cikti_ekle("led", m.group(1), mod, 10 if mod == "yan" else 0) else f"Köprü kapalı, {ef}: esp32 aç"
    m = re.match(r"^isik(?:lar)?\s*(ac|kapat|kapa|durum)?\s*$", kalan)
    if m:
        k = m.group(1) or "durum"
        if k in ("kapat", "kapa"):
            _esp_ayar_yaz(isik=False)
            return f"Durum ışıkları kapatıldı, {ef}. Açmak için: esp32 ışık aç"
        if k == "ac":
            _esp_ayar_yaz(isik=True)
            return f"Durum ışıkları açıldı, {ef}: sarı = düşünüyorum, yeşil = cevap hazır, kırmızı = hata."
        return f"Durum ışıkları {'açık' if _esp_ayar().get('isik', True) is not False else 'kapalı'}, {ef}. (esp32 ışık aç / kapat)"
    if kalan.startswith("mesafe"):
        if not _esp["httpd"] or _esp["mesafe"] is None or time.time() - _esp["mesafe_ts"] > 60:
            if _esp["httpd"] and time.time() - _esp.get("mesafe_hata_ts", 0) < 30:
                return (f"Kart bağlı ama mesafe sensöründen yankı gelmiyor, {ef}. Kontrol: VCC→VIN (5V), GND ortak, TRIG→TX2, ECHO→RX2 "
                        "(5V'ta dirençli bölücü ile), kablolar yerinde mi? Sensör 3V3'ten beslenince çoğu modül ölçmez.")
            return f"Mesafe sensöründen güncel okuma yok, {ef}. Kart bağlı mı? (esp32 durum)"
        return f"Sensörün önündeki en yakın nesne yaklaşık {_esp['mesafe']:.0f} cm uzakta, {ef}."
    if kalan.startswith("test"):
        if not _esp["httpd"]:
            return f"Köprü kapalı, {ef}: esp32 aç"
        for it in (("led", "yesil", "yan", 3), ("buzzer", "onay")):
            esp_cikti_ekle(it[0], *it[1:])
        g = time.time() - _esp["gorulme"]
        return (f"Test sinyali gönderildi, {ef}: yeşil LED yanıp sönmeli ve kısa bir melodi çalmalı." if g < 30 else
                f"Test sinyali kuyruğa alındı ama kart {'hiç' if _esp['gorulme'] == 0 else 'son zamanlarda'} görünmedi, {ef}. Wi-Fi bilgilerini ve 'esp32 durum' çıktısını kontrol edin.")
    return f"ESP32 komutunu anlayamadım, {ef}. Komutlar için: esp32 yardım"
