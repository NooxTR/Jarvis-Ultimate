# ------------------------------------------------------------------
# TELEFONA BİLDİRİM (ntfy.sh) — görev bitti / onay gerekli / güvenlik uyarısı / sabah özeti
#  * Telefonda "ntfy" uygulamasını kurup konu adına abone olursunuz; uygulama kapalıyken bile bildirim gelir.
#  * Konu adı rastgele ve gizlidir (parola gibi saklayın). Mesajlar ntfy.sh sunucusundan geçer; bu yüzden yalnızca KISA özetler
#    gönderilir (rapor içeriği, şifre, dosya içeriği gönderilmez).
#  * Komutlar: telefon bildirimi kur / test / aç / kapat / durum
# ------------------------------------------------------------------
NTFY_FILE = os.path.join(DATA_DIR, "ntfy.json")
_ntfy = {"last": {}}


def ntfy_cfg():
    c = load_json(NTFY_FILE, {})
    c = c if isinstance(c, dict) else {}
    srv = str(c.get("server") or "https://ntfy.sh").rstrip("/")
    if not re.match(r"^https://[\w.\-]+(:\d+)?$", srv):
        srv = "https://ntfy.sh"
    topic = str(c.get("topic") or "")
    return {"server": srv, "topic": topic if re.fullmatch(r"[A-Za-z0-9_\-]{8,64}", topic) else "", "aktif": c.get("aktif", True) is not False}


def ntfy_gonder(baslik, mesaj, oncelik=3, etiket=None, zorla=False):
    """Arka planda gönderir; kurulu değilse/kapalıysa sessizce atlar. → gönderim başlatıldı mı"""
    c = ntfy_cfg()
    if not c["topic"] or (not c["aktif"] and not zorla):
        return False
    now = time.time()
    key = baslik + "|" + mesaj[:40]
    if not zorla and now - _ntfy["last"].get(key, 0) < 8:
        return False
    _ntfy["last"][key] = now
    body = {"topic": c["topic"], "title": str(baslik)[:100], "message": str(mesaj)[:400], "priority": int(oncelik)}
    if etiket:
        body["tags"] = [etiket]

    def _go():
        try:
            req = urllib.request.Request(c["server"], data=json.dumps(body).encode("utf-8"),
                                         headers={"Content-Type": "application/json"}, method="POST")
            urllib.request.urlopen(req, timeout=10).read()
        except Exception:
            pass
    threading.Thread(target=_go, daemon=True).start()
    return True


def ntfy_olay(tur, mesaj):
    """tur: gorev | onay | guvenlik | ozet"""
    try:
        if tur == "onay":
            ntfy_gonder("Jarvis: onayınız gerekiyor", mesaj, 4, "warning")
        elif tur == "guvenlik":
            ntfy_gonder("Jarvis GÜVENLİK", mesaj, 5, "rotating_light")
        elif tur == "ozet":
            ntfy_gonder("Jarvis özet", mesaj, 3, "sunny")
        else:
            ntfy_gonder("Jarvis görev", mesaj, 3, "white_check_mark")
    except Exception:
        pass


def bildirim_dispatch(q, tq, ef):
    m = re.match(r"^(telefon(a|)\s+bildirim\w*|bildirimleri\s+telefon\w*|ntfy)\s*(kur|ayarla|test|ac|kapat|durum|sifirla)?\b", tq)
    if not m:
        return None
    act = m.group(3) or "durum"
    c = ntfy_cfg()
    if act in ("kur", "ayarla", "sifirla"):
        if c["topic"] and act == "kur":
            act = "durum"
        else:
            topic = "jarvis-" + secrets.token_hex(10)
            save_json(NTFY_FILE, {"server": c["server"], "topic": topic, "aktif": True})
            ntfy_gonder("Jarvis bağlandı", "Bildirimler bu telefona gelecek.", 3, "tada", zorla=True)
            return (f"Telefon bildirimi hazır, {ef}.\n1) Telefona 'ntfy' uygulamasını kurun (Play Store / App Store, ücretsiz).\n"
                    f"2) Uygulamada + (Subscribe to topic) → konu adı olarak şunu yazın:  {topic}\n"
                    f"   (sunucu: {c['server']}). Bu konu adını kimseyle paylaşmayın, parola gibidir.\n"
                    "Bildirim: görev bitince, onay gerekince, güvenlik uyarısında ve sabah özetinde gelir. Test için: telefon bildirimi test")
    if act == "test":
        if not c["topic"]:
            return f"Henüz kurulu değil, {ef}. 'telefon bildirimi kur' yazın."
        ntfy_gonder("Jarvis testi", "Bildirim çalışıyor, efendim.", 3, "bell", zorla=True)
        return f"Test bildirimi gönderildi, {ef}. Telefonunuza birkaç saniyede gelmeli."
    if act in ("ac", "kapat"):
        if not c["topic"]:
            return f"Henüz kurulu değil, {ef}. 'telefon bildirimi kur' yazın."
        save_json(NTFY_FILE, {"server": c["server"], "topic": c["topic"], "aktif": act == "ac"})
        return f"Telefon bildirimleri {'açıldı' if act == 'ac' else 'kapatıldı'}, {ef}."
    if not c["topic"]:
        return f"Telefon bildirimi kurulu değil, {ef}. Kurmak için: telefon bildirimi kur"
    return f"Telefon bildirimi {'açık' if c['aktif'] else 'kapalı'}, {ef}. Konu: {c['topic'][:10]}… (sunucu {c['server']})."

