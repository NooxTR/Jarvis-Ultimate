# ------------------------------------------------------------------
# 19. KOMUT İŞLE
# ------------------------------------------------------------------
def calc_score(q, ans):
    if not ans or ans == "__SEARCH__":
        return 0
    if any(k in ans for k in ("açılıyor", "açıldı", "kaydedildi", "başladı", "kapatıldı")):
        return 99
    if any(k in ans for k in ("saat", "Hava", "Sistem raporu")):
        return 98
    if any(k in ans for k in ("Newton", "Einstein", "J.A.R.V.I.S")):
        return 96
    if any(k in ans for k in ("eşittir", "sonuç", "karekökü")):
        return 99
    return 78

SAFE_PHRASES = ["Çevresel tehdit taraması temiz. ", "Güvenli bağlantı üzerinden işlem yapılıyor. ",
                "Sistem güvenliği sağlandı. ", "Tüm güvenlik protokolleri aktif, efendim. ",
                "Dikkatli olmanızı öneririm efendim. "]

def process_cmd(q):
    """Komutu işler; içeride bir hata çıkarsa Hata Odası'na bildirir (133_hata_odasi.py), kullanıcıya kısa bilgi verir."""
    _gv_hata = None
    _isik = None
    try:
        _isik = esp_isik_basla(q) if "esp_isik_basla" in globals() else None      # ESP32 durum ışıkları (136)
    except Exception:
        _isik = None
    try:
        return _process_cmd_ic(q)
    except Exception as e:
        _gv_hata = e
        rec = hata_bildir(e, "komut işlenirken", komut=q, kaynak="komut") if "hata_bildir" in globals() else None
        print(col(f"(hata: {type(e).__name__}: {str(e)[:120]})", "red"))
        try:
            set_st("AKTİF", "grn")
        except Exception:
            pass
        ef = f"efendim {mem['isim']}" if mem.get("isim") else "efendim"
        d_ = _h_oku(rec["id"]) if rec and "_h_oku" in globals() else None
        respond(f"Bu komutta bir hata oluştu, {ef}." + (" Nedenini Hata Odası inceliyor; raporu size yazıp onayınızı bekleyecek." if d_ and d_.get("durum") == "teshis" else
                                                      (" Kaydettim; 'hata incele' derseniz ekip nedenini bulur." if rec else "")))
    finally:
        try:
            if _isik:
                esp_isik_bitir(_isik, _gv_hata is not None)
        except Exception:
            pass
        if "gv_sonra" in globals():                            # Yetki ve Güvenlik: işlem sonrası kayıt (141_guvenlik_yetki.py)
            try:
                gv_sonra(_gv_hata)
            except Exception:
                pass


def _process_cmd_ic(q):
    q0, q = q, fix_wake(q)
    if q != q0:
        print(col(f'(anlaşılan: "{q}")', "dim"))
    conv_add("u", q)
    _ing_ham = False
    if "dil_komut" in globals():                               # Dil motoru (162/163): "speak english" / "türkçe konuş", İngilizce komut → Türkçe komut
        try:
            if dil_komut(q):
                return
            _q_en, _dd = dil_giris(q)
            if _dd == "eslesti":
                print(col(f'(English → komut: "{q}" → "{_q_en}")', "dim"))
                q = _q_en
            elif _dd == "ing":
                _ing_ham = True
        except Exception as e:
            print(col(f"(dil motoru hatası: {type(e).__name__}: {str(e)[:100]})", "red"))
    if "gv_kapi" in globals():                                 # Yetki ve Güvenlik kapısı: risk sınıfı, onay, kayıt, geri alma noktası (141)
        try:
            _g = gv_kapi(q)
        except Exception as e:
            _g = None
            print(col(f"(güvenlik kapısı hatası: {type(e).__name__}: {str(e)[:100]})", "red"))
        if _g is True:
            return
        if isinstance(_g, str):
            respond(_g)
            return
    if "ogren2_kayit" in globals():
        ogren2_kayit(q)
    set_st("İŞLİYOR", "gold")
    time.sleep(0.28)
    _sohbet = False
    if _ing_ham and len(q.split()) > 3:                        # serbest İngilizce cümle: Türkçe kelime düzeltme/komut tahmini yapılmaz, doğrudan yapay zekâya
        _sohbet = True
    elif current_mode != "ultron" and "sohbet_mi" in globals():
        try:
            _sohbet = bool(sohbet_mi(q)) and not re.match(r"^(?:benim\s+)?(?:adim|ismim|adi)\w*\s+\S+(?:\s+(?:degil|olmasin))?\s*[.!?]?$", T(q).strip())   # günlük konuşma/anlatı: yerel komut ve kelime düzeltme atlanır (121_konusma_korumasi.py); "benim adım X" isim bildirimidir
        except Exception:
            _sohbet = False
    if _sohbet:
        print(col("(sohbet cümlesi: komut aranmadı)", "dim"))
        raw = "__SEARCH__"
    else:
        raw = local_answer(q)
    if raw == "__SEARCH__" and not _sohbet and not _ing_ham and current_mode != "ultron" and "komut_sadelestir" in globals():
        try:
            _q2 = komut_sadelestir(q)                          # nezaket sözleri, "söyler misin", yazıyla sayılar
            if _q2 and _q2 != q:
                _r2 = local_answer(_q2)
                if _r2 != "__SEARCH__":
                    q, raw = _q2, _r2
        except Exception:
            pass
    if raw == "__SEARCH__" and not _sohbet and not _ing_ham:
        fixed = autocorrect(q) if current_mode != "ultron" else None
        if fixed:
            r2 = local_answer(fixed)
            if r2 not in ("__SEARCH__", "__SILENT__"):
                print(col(f'(düzeltildi: "{q}" → "{fixed}")', "dim"))
                raw = r2

    if raw == "__SEARCH__" and not _ing_ham and current_mode != "ultron" and "sohbet_tamamla" in globals():
        try:                                                   # "peki ya yarın?" → önceki konuya göre tam cümle (132_sohbet.py)
            q2 = sohbet_tamamla(q)
            if q2:
                r2 = local_answer(q2)
                if r2 not in ("__SEARCH__", "__SILENT__") and not r2.startswith("__ENG__"):
                    print(col(f'(devam cümlesi: "{q2}")', "dim"))
                    raw = r2
        except Exception:
            pass
    if raw == "__SEARCH__" and current_mode != "ultron" and "dogal_dil_yonlendir" in globals():
        try:                                                   # serbest cümle → gerçek komut (131_dogal_dil.py)
            r3 = dogal_dil_yonlendir(q)
        except Exception:
            r3 = None
        if r3:
            raw = r3

    if raw == "__SILENT__":
        set_resp("[ULTRON MOD] Sadece İngilizce komut kabul edilir. Komut reddedildi.", "red")
        set_st("SESSİZ", "red")
        return
    eng = False
    if raw.startswith("__ENG__"):
        eng = True
        raw = raw.replace("__ENG__", "", 1)
    if raw == "__SEARCH__":
        sug = app_suggest(q) if not (_sohbet or _ing_ham) else None
        if sug and current_mode != "ultron":
            respond(f"Tam bulamadım, {('efendim ' + mem['isim']) if mem.get('isim') else 'efendim'}. Şunlardan biri mi: " + ", ".join(sug) + "? Adı biraz daha açık söyleyin.")
            set_st("AKTİF", "grn")
            return
        # yerel komut yok → önce Gemini, olmazsa Wikipedia (osmo.html'deki akış)
        set_resp("[ULTRON] Calculating, human..." if current_mode == "ultron" else f'"{q}" hakkında düşünüyorum, efendim...')
        show_score(50)
        set_st("DÜŞÜNÜYOR", "gold")
        g = None
        if current_mode != "ultron":
            try:
                g = brain_answer(q, f"efendim {mem['isim']}" if mem.get("isim") else "efendim")
            except Exception as e:
                print(col(f"(beyin hatası: {type(e).__name__})", "dim"))
            if g:
                print(col(f"(yanıt kaynağı: {_brain['src']})", "dim"))
                if current_mode == "safe" and _brain["src"] != "görev":
                    g = R(SAFE_PHRASES) + g
                show_score(88)
                respond(g)
                set_st("AKTİF", "grn")
                return
        g = ask_gemini(q)
        if g:
            print(col("(yanıt kaynağı: Gemini)", "dim"))
            if current_mode == "safe":
                g = R(SAFE_PHRASES) + g
            show_score(92)
            respond(g, current_mode == "ultron")
            set_st("AKTİF", "grn")
            return
        if current_mode == "ultron":
            respond("My mind is offline. Try again, human.", True)
            set_st("AKTİF", "grn")
            return
        set_resp(f'"{q}" için Gemini yanıt veremedi, Wikipedia\'ya bakıyorum, efendim...')
        show_score(40)
        threading.Timer(0.5, auto_search, args=(q,)).start()
        set_st("AKTİF", "grn")
        return

    ans = parse_mem(raw)
    if current_mode == "safe" and not eng and len(ans) > 5 and "Safe mod" not in ans and "Ultron mod" not in ans:
        ans = R(SAFE_PHRASES) + ans

    show_score(calc_score(q, ans))
    respond(ans, eng)
    set_st("AKTİF", "grn")

# ------------------------------------------------------------------
# 20. HIZLI KOMUT PALETİ
# ------------------------------------------------------------------
QC = [
    ("🎯 Sistem", [("Durum", "sistem durumu"), ("Ultron Mod", "ultron mod aç"), ("Safe Mod", "safe mod aç"),
                   ("Normal", "normale dön"), ("Uyutma", "ekran açık kalsın"), ("Monitör", "sistem monitörü")]),
    ("📱 Medya & Araçlar", [("Kamera", "kamera aç"), ("QR Tarama", "qr aç"), ("Sesli Not", "sesli not"),
                            ("Web Oku", "web sayfası oku")]),
    ("🌐 İnternet", [("YouTube", "youtube aç"), ("Spotify", "spotify aç"), ("Google", "google aç"),
                     ("WhatsApp", "whatsapp aç"), ("Harita", "harita aç"), ("Hava", "hava durumu"),
                     ("Kur", "döviz"), ("Çeviri", "çeviri")]),
    ("📝 Kişisel", [("Notlar", "notlarımı göster"), ("Bellek", "belleğimi göster"), ("Saat", "saat kaç"),
                    ("Alarm 5dk", "alarm kur 5 dakika"), ("Şifre", "şifre üret"), ("Şaka", "şaka"),
                    ("JARVIS", "nasılsın"), ("Bilgi", "sen kimsin")]),
]

def quick_commands():
    items = []
    print(col("⚡ HIZLI KOMUTLAR", "gold"))
    for cat, cmds in QC:
        print(col(cat, "b"))
        for label, cmd in cmds:
            items.append(cmd)
            print(f"  {len(items):>2}. {label}")
    try:
        c = input(col("Numara (boş = iptal)› ", "gold")).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return
    if c.isdigit() and 1 <= int(c) <= len(items):
        process_cmd(items[int(c) - 1])

# ------------------------------------------------------------------
# 21. TERMİNAL KOMUTLARI
# ------------------------------------------------------------------
HELP_TXT = """── Mevcut Komutlar ──
kamera ac / kapat        — Canlı OpenCV HUD kamera (pencerede P foto, R kayıt, F kamera, S QR, Q kapat)
kamera test              — Kamera sorun tanılaması
fotograf cek / video cek — Foto / video kaydı (Resimler\\JARVIS klasörüne)
kaydi durdur             — Video kaydını bitir
harita                   — Google Maps aç
hava / saat / batarya    — Bilgi
youtube / spotify        — Uygulama aç
not: [metin]             — Not kaydet
notlar / bellek          — Notları / belleği göster
alarm [dk]               — Alarm kur
hesap [islem]            — Matematik
ultron ac / kapat        — Ultron mod (sadece İngilizce komutlar; eski adı: anti)
gemini key <KEY> / sil / durum — Gemini (bilinmeyen sorular için; anahtarı ~/.jarvis/gemini_key.txt tutar)
safe ac / kapat          — Safe mod
sifre                    — Şifre üret
sistem / status          — Sistem durumu
monitor                  — Canlı sistem paneli (tarayıcıda)   |  monitor canli = terminalde  |  monitor kapat
adb [durum|eslestir IP:PORT KOD|baglan IP:PORT]  — Telefonu ADB ile bağla
ses / orb                — Chrome ses sayfası (mikrofon + konuşma + JARVIS ses efekti: halka/nokta/küre) | ses test = tanılama
<uygulama> aç / kapat    — Yüklü HER uygulama açılır (Başlat menüsü dizini), bilinenler kapatılır | uygulamaları yenile | uygulama ara <ad>
indirilenleri / masaüstünü / belgeleri aç — Klasörler | masaüstünü göster | pencereyi küçült/büyüt | alt tab | bilgisayarı kilitle | ekranı yakala
başlangıca ekle / kaldır (terminal: baslangic kaldir | baslangic durum) — PC açılınca Jarvis + ses sayfası otomatik başlar | masaüstüne kısayol / kısayolu kaldır (terminal: kisayol kaldir) | "hey jarvis" / "hey ultron" ile uyanır
bilgisayarı kapat/yeniden başlat/uyut (30 sn, "kapatmayı iptal et") | koyu tema / açık tema | dikte et <metin> | panoyu oku | haberleri oku | zar at | yazı tura | rastgele sayı 1 ile 50
koruma aç / ultron aç    — Safe mod / Ultron mod (yanlış duyulsa da: sef mod, ultran aç...)
rutin [muzik|whatsapp ...]  — Telefonda görüntü eşleştirmeli rutinler (rutin iptal, rutin ornek)
wp <kisi> <mesaj>        — Telefondan WhatsApp mesajı at (ADB ile)
telefonun konumu / telefonumu bul — Telefonun son bilinen konumu (haritada açar) | Google 'Cihazımı Bul'
<kişi>'a konum gönder [sms] — Konumu WhatsApp/SMS ile yollar | kişi ekle <ad> <numara> | kişileri göster | kişi sil <ad>
görev <metin> / görev merkezi / derin araştır: <konu> — Yapay zekâ ajanı (önce Ollama, olmazsa Gemini): web'de arar, okur, rapor yazar; yalnızca riskli işlemler onay ister
görevler / görevleri durdur / son rapor / konuşmalarımı analiz et / ajan hafıza / ajan otomatik
telefon bildirimi kur / test / kapat — Telefona push bildirim (ntfy). Telefon sayfasından da görev ver, durumu gör, onayla
indirilenleri düzenle / masaüstünü düzenle / son dosya işlemini geri al / en büyük dosyalarım — Dosya ajanı (yalnızca kullanıcı klasörleri, silme yok, onaylı, geri alınabilir)
unity [görev] / unity kur "<proje>" / unity not <metin> / unity notlar / unity bilgi / unity port <n> / unity bağlantı / unity durdur — Unity Odası (robotlar sahne tarifi yazar, köprü Unity'de kendi kurar)
unity geçmiş / unity aç <no> / unity sil <no> onay / unity karar <metin> / unity sahne / unity iyileştir / unity script <istek> — Kalıcı hafıza (hiçbir şey otomatik silinmez), sahne okuma, iyileştirme, script odası
kota / yedekle / yedekler / pano geçmişi aç|kapat|son|ara|temizle onay / özet çıkar <metin|dosya> / eylem günlüğü / bilgileri doğrula — Ekstralar
figma [görev] / groq key / figma key / figma durdur — Tasarım Odası (Gemini öğretmen + Groq & Qwen öğrenci)
kısaca anlat <konu> → evet/hayır / kendi kendine öğren [konular: a, b] / öğrenmeyi durdur / ne öğrendin — Yerel öğrenme belleği
her sabah 9'da <görev> / zamanlı görevler / zamanlı görev sil <no> / sabah özeti — Zamanlı görevler ve günlük özet (Jarvis açıkken çalışır)
web görevi: <iş> — Web ajanı: gerçek Chrome'u Playwright ile kontrol eder (pip install playwright); güvenilir, şifre yazmaz, riskli düğmeler onay ister
ekran görevi: <iş> — Ekran ajanı (masaüstü uygulamaları): ekranı görür, fare/klavyeyle yapar (qwen3-vl; fareyi sol üst köşeye götürürsen durur) | ajan görsel <model>
telefonu yansıt          — Telefon ekranını PC'de aç ve fareyle kontrol et (scrcpy)
telefonda <ses artır|kilitle|ana ekran|geri|kamera|whatsapp aç|<kişi>'yi ara|pil> — Telefonu PC'den kontrol et
sablon / ss              — Gerekli şablon dosyaları / telefon ekran görüntüsü al
<uygulama> ac            — chrome, discord, hesap makinesi, vscode, ayarlar, wifi ... (uygulama listesi yaz)
yuz tanima kapat / ac    — Kamerada yüz kutuları (kapalıyken daha akıcı)
(Yazım hataları otomatik düzeltilir: monitoe → monitor)
qr [dosya]               — QR oku (kamera veya resim dosyası)
sesli not                — Sesli not paneli
oku [url]                — Web sayfası oku
telegram ac / kapat      — Telegram/MC paneli (tg dinle = sesli komut)
hud                      — HUD göstergeleri
q                        — Hızlı komut paleti
Enter (boş)              — Sesli komut
temizle                  — Ekranı temizle
cikis                    — Çıkış"""

def do_exit():
    voice_web.stop()
    _auto_cancel.set()
    cam_hud.stop()
    sys_web.stop()
    stop_speaking()
    _tts_stop.set()
    tg_close()
    wake_lock(False)
    if brightness_dimmed:
        set_brightness(150)
    print(col("\nJ.A.R.V.I.S bekleme moduna geçiyor. Görüşmek üzere.", "b"))
    raise SystemExit(0)

def hud():
    ai = random.randint(42, 99)
    print(col("── HUD ──", "b"))
    print(f"AI      %{ai:<3} {bar(ai)}")
    print(f"BELLEK  {len(mem)} kayıt   NOTLAR {len(notes)} adet")
    print(f"HAVA    {wx['short']} {wx['desc']}")
    print(f"MOD     {current_mode.upper()}   DURUM {status['txt']}")

def terminal_command(raw):
    """True dönerse komut terminalde işlendi."""
    global current_mode
    q = T(raw).strip()
    toks = q.split()
    if toks and len(toks) <= 3 and toks[0] not in TERM_CMDS and len(toks[0]) >= 4:
        m = difflib.get_close_matches(toks[0], TERM_CMDS, n=1, cutoff=0.8)
        if m:
            print(col(f'(düzeltildi: "{toks[0]}" → "{m[0]}")', "dim"))
            parts = raw.strip().split(None, 1)
            raw = m[0] + (" " + parts[1] if len(parts) > 1 else "")
            q = T(raw).strip()
    if "gv_terminal_kapi" in globals() and re.match(r"^(adb\b|rutin\b|wp\s|baslangic\s+(kaldir|kapat|sil)|baslangici\s+kapat|autostart\s+off|startup\s+off|kisayol\s+(kaldir|sil)|masaustu\s+kisayol\s+kaldir)", q):
        try:
            if gv_terminal_kapi(raw):                           # Yetki ve Güvenlik (141): terminal komutları da kapıdan geçer
                return True
        except Exception as e:
            print(col(f"(güvenlik kapısı hatası: {type(e).__name__}: {str(e)[:100]})", "red"))
    if q in ("yardim metin", "help text", "yardim yazi", "yardim liste"):
        print(col(HELP_TXT, "grn"))
        return True
    if q in ("yardim", "help", "?", "yardim merkezi", "yardim ac", "komutlar"):
        if not help_open():
            print(col(HELP_TXT, "grn"))
        return True
    if q in ("temizle", "cls", "clear"):
        clear_screen()
        print(col("Ekran temizlendi.", "grn"))
        return True
    if q in ("cikis", "exit", "quit"):
        do_exit()
    if q in ("ses", "orb", "efekt") or (q.startswith("ses ") and q[4:].strip() in ("test", "tani", "sorun", "ac", "sayfa", "mikrofon", "kapat", "dur")):
        sub = q[4:].strip()
        if sub in ("test", "tani", "sorun"):
            voice_diag()
        elif sub in ("kapat", "dur"):
            print(col("Ses sayfası kapatıldı." if voice_web.stop() else "Ses sayfası zaten kapalı.", "grn"))
        else:
            voice_web_open()
        return True
    if q == "adb" or q.startswith("adb "):
        adb_cli(raw)
        return True
    if q == "rutin" or q.startswith("rutin "):
        rutin_cli(raw)
        return True
    if q == "sablon":
        sablon_list()
        return True
    if q in ("ekran goruntusu", "ss"):
        p = screenshot_to_templates()
        print(col(f"Kaydedildi: {p}  (kırpıp şablon olarak kullanabilirsin)" if p else "Alınamadı (ADB bağlı mı?)", "grn" if p else "red"))
        return True
    if q.startswith("wp "):
        parts = raw.strip().split(None, 2)
        if len(parts) < 3:
            print(col("Kullanım: wp <kisi> <mesaj>", "red"))
        else:
            ok, m = start_routine("whatsapp", wp_ctx(parts[1], parts[2]))
            print(col(("✔ " if ok else "✖ ") + m, "grn" if ok else "red"))
        return True
    if q in ("kamera test", "kamera tani", "kamera sorun"):
        cam_diag()
        return True
    if q in ("baslangic kaldir", "baslangic kapat", "baslangici kapat", "autostart off", "startup off", "baslangic sil"):
        r = startup_disable()
        print(col("Başlangıçtan kaldırıldı: " + ", ".join(r) if r else "Silinecek kayıt bulunamadı.", "grn" if r else "gold"))
        return True
    if q in ("kisayol kaldir", "kisayol sil", "masaustu kisayol kaldir"):
        g = desktop_shortcut_remove()
        print(col("Silindi: " + ", ".join(g) if g else "Masaüstünde Jarvis kısayolu bulunamadı.", "grn" if g else "gold"))
        return True
    if q in ("baslangic durum", "baslangic", "autostart", "startup"):
        f = startup_scan()
        if not f:
            print(col("Jarvis'in otomatik başlama kaydı bulunamadı.", "grn"))
        for kind, name, target in f:
            print(col(f"• {kind}: {name}  ({target})", "gold"))
        return True
    if q == "hud":
        hud()
        return True
    if q in ("monitor", "monitor ac", "monitor web"):
        open_sysmon_web()
        return True
    if q in ("monitor canli", "monitor live", "monitor terminal"):
        open_sysmon(live=True)
        return True
    if q in ("monitor kapat", "monitor dur"):
        print(col("Monitör paneli kapatıldı." if sys_web.stop() else "Monitör zaten kapalı.", "grn"))
        return True
    if q == "sifre":
        print(col("Üretilen şifre: ", "grn") + col(gen_pass(), "gold"))
        return True
    if q in ("sistem", "status"):
        print(col("── Sistem Durumu ──", "b"))
        print(f"Mod: {current_mode.upper()}\nKamera: {'AKTİF' if cam_state['open'] else 'PASİF'}\n"
              f"Bellek: {len(mem)} kayıt\nNotlar: {len(notes)} adet\nHava: {wx['text']}")
        return True
    if q == "normal":
        current_mode = "normal"
        print(col("Normal moda dönüldü.", "grn"))
        return True
    if q == "tg dinle":
        tg_mic()
        return True
    if q == "qr" or q.startswith("qr "):
        arg = raw.strip()[2:].strip().strip('"')
        qr_scan(os.path.expanduser(arg) if arg else None)
        return True
    if q == "oku" or q.startswith("oku "):
        reader_panel(raw.strip()[3:].strip())
        return True
    if q.startswith("not:") or raw.lower().startswith("not:"):
        txt = raw[4:].strip()
        if txt:
            add_note(txt)
            print(col("Not kaydedildi: " + txt, "grn"))
        else:
            print(col("Kullanım: not: [metin]", "red"))
        return True
    m = re.match(r"^alarm\s+(\d+)$", q)
    if m:
        dk = int(m.group(1))
        start_alarm(dk * 60, f"{dk} dakika", "efendim")
        print(col(f"{dk} dakika sonra alarm kuruldu.", "grn"))
        return True
    if q.startswith("hesap ") or q.startswith("calc "):
        expr = re.sub(r"^(hesap|calc)\s+", "", raw.strip(), flags=re.I)
        try:
            r = safe_eval(expr)
            print(col("= " + num(r), "grn"))
        except Exception:
            print(col("Geçersiz işlem: " + expr, "red"))
        return True
    if q.startswith("ara ") or q.startswith("search "):
        kw = re.sub(r"^(ara|search)\s+", "", raw.strip(), flags=re.I)
        open_url("https://google.com/search?q=" + urllib.parse.quote(kw))
        print(col(f'"{kw}" Google\'da arandı.', "grn"))
        return True
    return False

