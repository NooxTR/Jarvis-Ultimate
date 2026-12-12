# ------------------------------------------------------------------
# DİL: telefon sayfası etiketleri (162_dil.dil_sayfa kullanır). Anahtar = sayfadaki tam metin (>metin<, "metin", 'metin').
# ------------------------------------------------------------------
DIL_SAYFA = {
    "bağlanıyor…": "connecting…", "PC ekranı": "PC screen", "▶ Canlı izle": "▶ Watch live", "🔍 Büyüt": "🔍 Enlarge",
    "Düşük (az veri)": "Low (less data)", "Yüksek": "High", "Tüm ekranlar": "All screens", "👁 Jarvis ekrana baksın": "👁 Let Jarvis look at the screen",
    "Fare ve klavye": "Mouse and keyboard", "👆 Tıkla": "👆 Click", "✌ Çift": "✌ Double", "☰ Sağ": "☰ Right", "✋ Sürükle": "✋ Drag", "↕ Kaydır": "↕ Scroll", "➤ İmleç": "➤ Cursor",
    "Bulunca hemen tıkla (riskli ise yine sorar)": "Click as soon as found (still asks if risky)", "✔ Tıkla": "✔ Click", "✖ İptal": "✖ Cancel",
    "Yaz": "Type", "Yapıştır": "Paste", "Tümü": "All", "Geri al": "Undo", "Masaüstü": "Desktop", "⊞ Başlat": "⊞ Start", "⏹ Kontrolü bitir": "⏹ End control",
    "PC kamerası": "PC camera", "📷 Anlık görüntü al": "📷 Take a snapshot", "🖥 Masaüstü": "🖥 Desktop", "🔒 Kilitle": "🔒 Lock", "🌙 Monitör": "🌙 Monitor",
    "Aç": "Open", "Sistem": "System", "CPU geçmişi": "CPU history", "PC dosyaları": "PC files", "✕ Kapat": "✕ Close", "Unity odası": "Unity room",
    "Henüz ekran görüntüsü yok.": "No screenshot yet.", "↻ Yenile": "↻ Refresh", "Ne yapalım?": "What shall we do?", "Gönder": "Send",
    "🔍 İyileştir": "🔍 Improve", "📜 Script": "📜 Script", "Hazır script": "Ready script", "Kodu göster": "Show code", "✔ Projeye ekle": "✔ Add to project",
    "Akıllı ayarlar": "Smart settings", "değiştir": "change", "📚 Projeyi oku": "📚 Read the project", "Son olanlar": "Recent",
    "Hata Odası": "Error Room", "Seçili hata": "Selected error", "🔎 Teşhis": "🔎 Diagnose", "✔ Yamayı uygula": "✔ Apply the patch", "↩ Geri al": "↩ Undo",
    "Yeni hatırlatıcı": "New reminder", "Ekle": "Add", "Çıkışlar": "Outputs", "IR kodları": "IR codes", "Eşlemeler": "Mappings", "Son olaylar": "Recent events",
    "📋 PC panosuna gönder": "📋 Send to the PC clipboard", "⬇ PC panosunu getir": "⬇ Fetch the PC clipboard", "Dosya / fotoğraf gönder": "Send file / photo",
    "📎 Dosya seç": "📎 Choose file", "📷 Fotoğraf çek": "📷 Take photo", "Fotoğrafı Jarvis açıklasın (yerel model)": "Let Jarvis describe the photo (local model)",
    "Gemini ile bak (fotoğraf Google'a gider)": "Look with Gemini (the photo goes to Google)", "📍 Konumu gönder": "📍 Send location", "Takip: kapalı": "Tracking: off",
    "🏠 Burayı ev yap": "🏠 Make this home", "Evi kaldır": "Remove home", "Bağlantı": "Connection", "Telefon bildirimi (ntfy)": "Phone notifications (ntfy)",
    "aç/kapat": "on/off", "Yeni konu": "New topic", "🔔 Bu sayfa için bildirim izni": "🔔 Notification permission for this page", "Ev eşlemeleri": "Home mappings",
    "Kısayollar": "Shortcuts", "Varsayılanlara dön": "Reset to defaults", "Anahtarı bu telefondan sil": "Delete the key from this phone", "Bağlan": "Connect",
    "Salt okunur. Yalnızca Masaüstü, İndirilenler, Belgeler, Resimler, Videolar, Müzik. Anahtar/şifre benzeri dosyalar verilmez, her indirme PC'de bildirilir (en çok 25 MB).":
    "Read-only. Only Desktop, Downloads, Documents, Pictures, Videos, Music. Key/password-like files are not served, and every download is reported on the PC (25 MB maximum).",
    "Gelenler: ~/.jarvis/mobil/gelen — hiçbir şeyin üzerine yazılmaz, çalıştırılabilir dosyalar .engelli eklenir.": "Received files: ~/.jarvis/mobil/gelen — nothing is overwritten; executable files get a .engelli (blocked) suffix.",
    "Telefona ücretsiz “ntfy” uygulamasını kur, konu adını ekle. Uygulama kapalıyken de bildirim gelir. Konu adı şifre gibidir.": "Install the free “ntfy” app on the phone and add the topic name. Notifications arrive even when the app is closed. Treat the topic name like a password.",
    "Alt+F4, Win+R, Ctrl+Alt+Del, Görev Yöneticisi gibi tehlikeli tuşlar yalnızca PC'den. Fare köşeye götürülürse kontrol anında kesilir. Kilit ekranı / UAC uzaktan kullanılamaz.":
    "Dangerous keys such as Alt+F4, Win+R, Ctrl+Alt+Del and Task Manager work only from the PC. Moving the mouse to a corner stops control instantly. The lock screen / UAC cannot be used remotely.",
    "PC'den telefona": "From PC to phone", "İçerik: …": "Content: …",
    "Kapatma/yeniden başlatma bilerek yok.": "Shutdown/restart are deliberately absent.",
    "Yalnızca izleme: ekrana dokunup tıklayamazsın. Telefon bakınca PC'de bildirim düşer.": "View only: you can't touch or click the screen. A notification appears on the PC when the phone looks.",
    "Mod seç, sonra yukarıdaki ekrana dokun (uzun bas = sağ tık). \"Büyüt\" ile daha hassas kullanılır.": "Pick a mode, then touch the screen above (long-press = right click). Use \"Enlarge\" for more precision.",
    "Takip yalnızca bu sayfa açıkken çalışır. Konum sadece PC'ye gider (geçmiş tutulmaz).": "Tracking only works while this page is open. Location goes only to the PC (no history is kept).",
    "Ev konumunu Paylaş sekmesinden belirle. Riskli komutlar bağlanmaz.": "Set the home location from the Share tab. Risky commands cannot be bound.",
    "PC'deki Jarvis'in verdiği bağlantıyı aç ya da anahtarı yapıştır.": "Open the link Jarvis on the PC gave you, or paste the key.",
    "PC'de \"mobil jarvis\" yaz.": "Type \"mobil jarvis\" on the PC.",
    "Ekran izni kapalı": "Screen access is off", "Sesli yanıt": "Voice reply", "Konuş": "Speak", "Komut yaz ya da 🎤'a bas": "Type a command or press 🎤",
    "Şuraya tıkla: örn. adres çubuğu, mavi Giriş düğmesi": "Click here: e.g. the address bar, the blue Sign-in button", "PC'ye yazılacak metin": "Text to type on the PC",
    "Uygulama adı (örn. spotify, hesap makinesi)": "App name (e.g. spotify, calculator)", "PC ekranı büyük": "PC screen (large)", "Unity ekran görüntüsü": "Unity screenshot",
    "PC'ye göndermek istediğin metin / link": "Text / link you want to send to the PC", "Fotoğraf için soru (isteğe bağlı)": "Question about the photo (optional)",
    "Eve varınca komut (örn. günaydın)": "Command on arriving home (e.g. günaydın)", "Evden çıkınca komut": "Command on leaving home", "Son cevabı telefondan oku": "Read the last reply on the phone",
    "Örn: sisli bir vadi, ortada eski bir kule…  (büyük iş için 'Plan' düğmesi)": "E.g. a foggy valley with an old tower in the middle…  (use the 'Plan' button for big jobs)",
    "yarın 17:30'da su iç  ·  her sabah 9'da ilaç  ·  2 saat sonra çamaşır": "drink water tomorrow at 17:30  ·  medicine every morning at 9  ·  laundry in 2 hours",
    "komut": "command", "Sustur": "Mute", "Son cevabı telefondan oku": "Read the last reply on the phone",
    # JS iletileri
    "Bağlantı yok": "No connection", "bağlantı yok": "no connection", "Kopyalandı": "Copied", "Kopyalanamadı": "Could not copy",
    "Sohbet": "Chat", "Paylaş": "Share", "Ayar": "Settings", "Sesli yanıt açık": "Voice reply on", "Mikrofon:": "Microphone:", "izin verilmedi": "permission denied",
    "izliyor": "watching", "hazır": "ready", "yok": "none", "çalışıyor": "running", "onay bekliyor": "awaiting approval", "bitti": "done", "Gönderildi:": "Sent:",
    "Bağlantı hatası": "Connection error", "Önce bir kare al": "Take a frame first", "Kamera alınamadı": "Could not get the camera", "Olmadı": "Failed",
    "Komut gönderildi": "Command sent", "izleme kapalı": "watching is off", "düz HTTP: görüntü şifresiz": "plain HTTP: the image is unencrypted", "Aktif pencere:": "Active window:",
    "Sistem bilgisi yok.": "No system information.", "En çok bellek:": "Most memory:", "Bir klasör seç.": "Choose a folder.", "🔒 korumalı": "🔒 protected", "büyük": "large",
    "Klasör boş.": "The folder is empty.", "Liste kısaltıldı.": "The list was shortened.", "Dosyalar alınamadı": "Could not get the files", "İndirilemedi": "Could not download",
    "İndirildi:": "Downloaded:", "kontrol açık ·": "control on ·", "Neye tıklanacağını yaz": "Say what to click", "Ekrana bakıyorum…": "Looking at the screen…", "Bulunamadı": "Not found",
    "✔ Tıklandı:": "✔ Clicked:", "İptal edildi.": "Cancelled.", "Unity bağlı": "Unity connected", "Unity yok": "No Unity", "çalışıyor…": "running…", "boşta": "idle", "Görev:": "Task:",
    "açık": "on", "kapalı": "off", "Önce isteği yaz": "Write the request first", "Kayıtlı hata yok. 🎉": "No logged errors. 🎉", "Henüz teşhis yok — Teşhis düğmesine bas.": "No diagnosis yet — press Diagnose.",
    "Yama geri alınsın mı?": "Undo the patch?", "Bekleyen hatırlatıcı yok.": "No pending reminders.", "Sil": "Delete", "Hatırlatıcı silinsin mi?\\n": "Delete the reminder?\\n",
    "ESP32 bölümü yüklü değil.": "The ESP32 section is not installed.", "köprü açık": "bridge on", "köprü kapalı": "bridge off", "sn önce": "s ago", "kapalı olabilir": "may be off",
    "Bip": "Beep", "IR:": "IR:", "eşlemesi silinsin mi?": "mapping will be deleted. Continue?", "Henüz olay yok.": "No events yet.", "Olay ve komut gerekli": "Event and command required",
    "Konum gönderilmedi.": "Location not sent.", "PC panosuna yazıldı": "Written to the PC clipboard", "PC panosuna yazılamadı": "Could not write to the PC clipboard",
    "PC panosu getirildi": "PC clipboard fetched", "PC panosu okunamadı": "Could not read the PC clipboard", "Yükleniyor:": "Uploading:", "✔ Gönderildi:": "✔ Sent:",
    "Konum gönderildi": "Location sent", "Bulunduğun yer EV konumu olarak kaydedilsin mi?": "Save where you are as the HOME location?", "Ev konumu kaydedildi": "Home location saved",
    "Ev konumu silinsin mi?": "Delete the home location?", "Ev konumu kaldırıldı": "Home location removed", "Bildirim:": "Notification:", "·  son hata:": "·  last error:",
    "İçerik:": "Content:", "tam metin": "full text", "gizli": "hidden", "kısayolu silinsin mi?": "shortcut will be deleted. Continue?",
    "Deneme bildirimi gönderildi": "Test notification sent", "Gönderilemedi:": "Could not send:", "İzin:": "Permission:", "Kaydedildi": "Saved", "Ad ve komut gerekli": "Name and command required",
    "Eklenemedi": "Could not add", "Anahtar bu telefondan silinsin mi?": "Delete the key from this phone?", "🖥📱 İKİ": "🖥📱 BOTH", "İKİ": "BOTH",
    "🔊 Etkinleştir": "🔊 Enable", "Pil": "Battery", "izin": "permission",
}

# ------------------------------------------------------------------
# DİL: yardım merkezi (kategoriler elle; komut açıklamaları: tablo → önbellek → yapay zekâ)
# Komutların kendisi Türkçe kalır ve İngilizce modda da çalışır; sık kullanılanların İngilizcesi de vardır (163).
# ------------------------------------------------------------------
DIL_YARDIM_UI = {
    "J.A.R.V.I.S · Yardım Merkezi": "J.A.R.V.I.S · Help Center", "YARDIM MERKEZİ": "HELP CENTER", "▶ Çalıştır": "▶ Run", "✔ Kopyalandı": "✔ Copied",
    "komutu çalıştırılsın mı?": "run this command?", "Eşleşen komut bulunamadı. Başka bir kelime dene.": "No matching command. Try another word.",
    "<b>İpuçları:</b> Komutları doğal söyleyebilir ya da yazabilirsin; yazım hataları otomatik düzeltilir. Mikrofon için <b>ses</b> yaz veya terminalde boş <b>Enter</b>\\'a bas. <b>&lt;…&gt;</b> içindekiler sana kalmış parametrelerdir (kopyalayıp doldur). Ultron modunda sadece İngilizce komut çalışır.":
    "<b>Tips:</b> You can say or type commands naturally; typos are corrected automatically. For the microphone type <b>ses</b> or press an empty <b>Enter</b> in the terminal. Items in <b>&lt;…&gt;</b> are parameters for you to fill in. Commands are shown in their Turkish form, which always works; common ones also work in English (e.g. \"what time is it\"). In Ultron mode only English commands work.",
    "İpuçları:": "Tips:", "Ara": "Search", "ara": "search",
}
DIL_YARDIM = {
    "Sistem & Modlar": "System & Modes", "Jarvis'in modları ve sistem bilgisi": "Jarvis modes and system information",
    "Güvenlik (Safe Mod)": "Security (Safe Mode)", "DDoS/flood, şüpheli bağlantı ve açık port izleme": "DDoS/flood, suspicious connection and open-port monitoring",
    "Telefon & Mobil Jarvis": "Phone & Mobile Jarvis", "Telefonu PC'den kontrol et, konum bak/gönder, telefondan Jarvis'e bağlan": "Control the phone from the PC, view/send location, connect to Jarvis from the phone",
    "Otomasyon & Telegram": "Automation & Telegram", "Telefonda görüntü eşleştirmeli rutinler, mesaj atma, Telegram paneli": "Image-matching routines on the phone, messaging, Telegram panel",
    "Ses & Konuşma": "Voice & Speech", "Mikrofon, uyandırma kelimesi, sesli komutlar": "Microphone, wake word, voice commands",
    "Kamera & Medya": "Camera & Media", "Kamera, fotoğraf/video, QR, müzik": "Camera, photo/video, QR, music",
    "Bilgisayar Kontrolü": "Computer Control", "Pencereler, güç, tema, uygulamalar, başlangıç": "Windows, power, theme, apps, startup",
    "İnternet & Bilgi": "Internet & Information", "Siteler, hava, döviz, harita, araştırma, yapay zekâ": "Websites, weather, exchange rates, maps, research, AI",
    "Yapay Zekâ Ajanı": "AI Agent", "Kendi PC'nde (Ollama) veya Gemini ile çalışan, web'i kendisi okuyan görev ajanı": "A task agent that runs with Gemini (or a local model) and reads the web by itself",
    "Yetki & Güvenlik": "Permissions & Safety", "Her komutu risk seviyesine göre sınıflar; riskli işlemde onay ister; işlem öncesi/sonrası kayıt tutar; geri alma noktası oluşturur":
    "Classifies every command by risk level, asks for approval on risky operations, keeps before/after records and creates restore points",
    "Hafıza Düzenleyici": "Memory Organiser", "Hafızayı önem · tarih · konuya göre düzenler, çelişkileri bulur, temizlik önerir, geçmiş arasında bağlantı kurar (hiçbir şey kendiliğinden silinmez)":
    "Organises memory by importance · date · topic, finds contradictions, suggests clean-ups and links past items (nothing is deleted automatically)",
    "Otonom Görev Yöneticisi": "Autonomous Task Manager", "Hedef verin: aşamalara bölünür, uygun ajan seçilir, ilerleme izlenir, HER AŞAMANIN sonucu doğrulanır":
    "Give a goal: it is split into stages, a suitable agent is chosen, progress is tracked and the result of EVERY STAGE is verified",
    "Test Laboratuvarı": "Test Lab", "Jarvis güncellenince eski özellikler bozuldu mu? Modül · bağlantı · hafıza · komut · hata senaryoları — sanal ortamda, gerçek verinize dokunmadan":
    "Did old features break after a Jarvis update? Module · connection · memory · command · error scenarios — in a sandbox, without touching your real data",
    "Kişisel Asistan": "Personal Assistant", "Notlar, bellek, alarm, hesap, eğlence": "Notes, memory, alarms, calculations, fun",
    "Jarvis'in genel durum raporu: mod, bellek, notlar": "Jarvis's general status report: mode, memory, notes",
    "Ultron modu: sadece İngilizce komut kabul eder, tavırlı bir kişilik": "Ultron mode: accepts English commands only, with an attitude",
}


def dil_yardim_ui(html):
    """Yardım sayfası sabit metinleri."""
    if not en_mod() or not html:
        return html
    html = html.replace('<html lang="tr"', '<html lang="en"')
    for tr in sorted(DIL_YARDIM_UI, key=len, reverse=True):
        if tr in html:
            html = html.replace(tr, DIL_YARDIM_UI[tr])
    return html


def dil_toplu(metinler, bekle=14):
    """Metin listesi → {tr: en}. Sıra: elle tablo → önbellek → yapay zekâ (bölümler halinde; bitmeyenler arka planda önbelleğe yazılır)."""
    sonuc, eksik = {}, []
    o = _onb()
    for t in dict.fromkeys(x for x in metinler if x):
        e = DIL_YARDIM.get(t) or o.get(t) or _statik(t)
        if e:
            sonuc[t] = e
        else:
            eksik.append(t)
    if eksik and _llm_hazir() and time.time() >= _dil["llm_bekle"]:
        def isle():
            for i in range(0, len(eksik), 60):
                parca = eksik[i:i + 60]
                try:
                    cv = _llm_ceviri_yap(parca)
                    with _dil["kilit"]:
                        for a, b in zip(parca, cv):
                            o[a] = b
                    _onb_kaydet()
                except Exception:
                    _dil["llm_bekle"] = time.time() + 90
                    break
        t = threading.Thread(target=isle, daemon=True)
        t.start()
        t.join(bekle)
        for x in eksik:
            if x in o:
                sonuc[x] = o[x]
    return sonuc


def dil_yardim(veri):
    """/api/help yanıtını (cats listesi) İngilizce moda çevirir; çevrilemeyenler Türkçe kalır."""
    if not en_mod():
        return veri
    try:
        tum = []
        for c in veri["cats"]:
            tum += [c["t"], c["d"]] + [i["d"] for i in c["items"]]
        h = dil_toplu(tum)
        for c in veri["cats"]:
            c["t"], c["d"] = h.get(c["t"], c["t"]), h.get(c["d"], c["d"])
            for i in c["items"]:
                i["d"] = h.get(i["d"], i["d"])
    except Exception:
        pass
    return veri
