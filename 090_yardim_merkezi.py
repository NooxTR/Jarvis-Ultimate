# ------------------------------------------------------------------
# YARDIM MERKEZİ (localhost) — 'yardim' dediğinde açılır: tüm özellikler, kategorili ve aranabilir
#  * Sadece bu bilgisayardan erişilir; "çalıştır" düğmesi yalnızca bu listedeki komutları çalıştırır
# ------------------------------------------------------------------
# Her komut: (söylenecek/yazılacak, açıklama, bayraklar)  r = sayfadan çalıştırılabilir, d = onay ister (tehlikeli),
# t = sonuç terminalde görünür.  <...> içeren komutlar parametre ister, sadece kopyalanır.
HELP_CATS = [
    ("🎯", "Sistem & Modlar", "Jarvis'in modları ve sistem bilgisi", "", [
        ("sistem durumu", "Jarvis'in genel durum raporu: mod, bellek, notlar", "r"),
        ("speak english", "Jarvis tamamen İngilizce olur: cevaplar, ses, mikrofon, telefon sayfası, yardım merkezi. İngilizce komutlar da anlaşılır ('what time is it', 'open chrome'…). Tabloda olmayan cevapları Gemini/Groq anahtarı çevirir", "r"),
        ("türkçe konuş", "Türkçeye geri döner (seçim kalıcıdır; 'dil durum' ile bakılır)", "r"),
        ("dil durum", "Hangi dil açık, çeviri önbelleği ve yapay zekâ çeviri anahtarı durumu", "r"),
        ("ultron mod aç", "Ultron modu: sadece İngilizce komut kabul eder, tavırlı bir kişilik", "r"),
        ("safe mod aç", "Güvenlik izleyicisini başlatır ve güvenlik panelini otomatik açar", "r"),
        ("normale dön", "Ultron veya Safe modundan çıkar", "r"),
        ("sistem monitörü", "Canlı işlemci/RAM/disk/pil paneli (tarayıcıda). Terminalde: monitor | monitor canli | monitor kapat", "r"),
        ("cihazım ne", "Bilgisayar, Python ve dil bilgisi", "r"),
        ("internet var mı", "İnternet bağlantısı kontrolü", "r"),
        ("ekran açık kalsın", "Bilgisayarın uykuya geçmesini engeller (geri almak: uyku modunu aç)", "r"),
        ("uyku modunu aç", "Normal uyku ayarlarına döner", "r"),
        ("ekran koruyucu 10 dakika", "Hareketsizlikte ekran koruyucu/parlaklık düşürme süresi", ""),
        ("gece modu", "Parlaklığı düşürür (dizüstü ekranlar). Geri almak: normal parlaklık", "r"),
        ("bildirim gönder merhaba", "Windows bildirimi gösterir", ""),
        ("zil çal", "Uyarı sesi çalar", "r"),
        ("hud", "HUD göstergeleri (terminal)", "rt"),
        ("q", "Hızlı komut paleti: numara seçerek komut çalıştır (terminal)", "t"),
        ("yardim metin", "Komut listesini terminalde düz metin olarak yazar", "rt"),
        ("temizle", "Terminal ekranını temizler", "t"),
        ("cikis", "Jarvis'ten çıkar", "t")]),
    ("🛡", "Güvenlik (Safe Mod)", "DDoS/flood, şüpheli bağlantı ve açık port izleme", "Safe", [
        ("safe mod aç", "Arka planda saldırı, flood, yeni port ve şüpheli program izler; paneli açar", "r"),
        ("güvenlik paneli", "Canlı güvenlik paneli: durum, risk puanı, trafik grafikleri, en çok bağlanan IP'ler", "r"),
        ("güvenlik paneli kapat", "Paneli kapatır", "r"),
        ("güvenlik taraması", "Defender, güvenlik duvarı, RDP, açık port ve şüpheli program taraması (risk puanı)", "r"),
        ("saldırı var mı", "Anlık tarama yapar (ddos var mı / tehlike var mı de olur)", "r"),
        ("ip araştır 1.2.3.4", "Şüpheli IP'yi Google ve AbuseIPDB'de açar (IP yazmazsan en çok bağlananı seçer)", "")]),
    ("📱", "Telefon & Mobil Jarvis", "Telefonu PC'den kontrol et, konum bak/gönder, telefondan Jarvis'e bağlan", "ADB", [
        ("mobil jarvis", "Telefon için web uygulamasını açar (adres + QR). Aynı Wi-Fi'den bağlanılır. Sayfada 8 sekme var: Sohbet, PC (ekranı canlı izle, kamera, kumanda, dosyalar), Unity (ekran görüntüsü, plan, script onayı), Hata (yama onayı), Zaman (hatırlatıcılar), ESP32, Paylaş (pano, dosya, fotoğraf, konum), Ayar (bildirim, ev eşlemeleri, kısayollar)", "r"),
        ("mobil jarvis kapat", "Telefon bağlantısını kapatır", "r"),
        ("mobil bildirim aç|kapat|durum|test", "Uygulama kapalıyken de telefona bildirim (ücretsiz ntfy uygulaması; konu adı şifre gibidir). Varsayılan KAPALI, içerik varsayılan gizli: mobil bildirim içerik tam|gizli", ""),
        ("mobil https", "Evin dışından erişim + telefonda mikrofon/konum/bildirim için ücretsiz Tailscale ile HTTPS kurulum rehberi", ""),
        ("mobil sadece https | mobil lan aç | mobil güvenlik", "Telefon köprüsünü yalnızca Tailscale/HTTPS'e kilitler (ev ağından düz HTTP kapanır) · geri almak: mobil lan aç · mevcut durum: mobil güvenlik", ""),
        ("mobil kısayol ekle <ad> = <komut>", "Telefondaki düğmeleri değiştirir (mobil kısayollar · mobil kısayol sil <ad>)", ""),
        ("mobil gönder <metin>", "PC'den telefona metin (Kopyala düğmeli) gönderir; dosya için: mobil dosya gönder <yol>", ""),
        ("mobil gelenler", "Telefondan gelen dosyaları/fotoğrafları listeler (~/.jarvis/mobil/gelen)", ""),
        ("mobil ekran aç|kapat|durum", "Telefondan PC ekranını CANLI izleme (yalnızca görüntü; tıklayıp yazamazsınız). Varsayılan KAPALI ve yalnızca PC'den açılır; telefon bakınca burada bildirim düşer. Düz http'de görüntü şifresizdir → Tailscale HTTPS (mobil https)", ""),
        ("mobil kamera aç|kapat", "Telefondan PC kamerasının anlık görüntüsü (varsayılan KAPALI; her bakışta bildirim)", ""),
        ("mobil dosyalar aç|kapat", "Telefondan PC'deki Masaüstü/İndirilenler/Belgeler/Resimler/Videolar/Müzik klasörlerine SALT OKUNUR göz atma + indirme (≤25 MB). Anahtar/şifre benzeri dosyalar verilmez; her indirme bildirilir. Varsayılan KAPALI", ""),
        ("mobil izinler", "Telefonun ekran/kamera/dosya erişim izinlerinin durumu (hepsi PC'den açılıp kapanır)", ""),
        ("mobil kontrol aç [dk] | kapat | durum", "Telefondan PC'ye SANAL FARE VE KLAVYE: PC ekranını canlı görürken dokunup tıklarsınız, yazarsınız, kısayol/medya tuşu basarsınız. Varsayılan KAPALI, yalnızca PC'den ve süreli açılır (varsayılan 10 dk; süre bitince kendiliğinden kapanır), telefon yalnızca kapatabilir. Fare köşeye giderse acil durdurma. Riskli kısayollar engelli. UAC/kilit ekranı kontrol edilemez", ""),
        ("mobil kontrol bulut aç|kapat", "Telefonda 'şuraya tıkla' dediğinizde Gemini ekranı görüp hedefi bulur (yalnızca siz açarsanız; ekran görüntüsü Google'a gider). Kapalıyken yalnızca yerel Ollama görü modeli denenir", ""),
        ("mobil çal | mobil telefonumu bul", "Telefonu çaldırır: ntfy açıksa en yüksek öncelikli bildirim, ayrıca açık Jarvis sayfasında ses+titreşim", ""),
        ("mobil eve varınca <komut>", "Telefon eve girince/çıkınca komut çalıştırır (mobil evden çıkınca <komut>); riskli komutlar bağlanmaz. Konum: mobil konum", ""),
        ("adb durum", "Telefonun ADB bağlantısını kontrol eder", "r"),
        ("adb eslestir IP:PORT KOD", "Kablosuz ADB eşleştirme (Android 11+)", ""),
        ("adb baglan IP:PORT", "Kablosuz ADB bağlan (kes: adb kes)", ""),
        ("telefonun konumu", "Telefonun son bilinen konumu: koordinat, adres, haritada açar", "r"),
        ("telefonumu bul", "Google 'Cihazımı Bul' sayfasını açar (çaldır, kilitle, uzaktan konum)", "r"),
        ("brom'a konumumu gönder", "Konumu WhatsApp ile yollar (sms eklersen SMS). Kişi kayıtlı olmalı", ""),
        ("kişi ekle brom 0532 123 45 67", "Konum/arama için kişi kaydeder", ""),
        ("kişileri göster", "Kayıtlı kişileri listeler (kişi sil brom ile silinir)", "r"),
        ("telefonu yansıt", "Telefon ekranını PC'de açar, fareyle kontrol edersin (scrcpy gerekir)", "r"),
        ("ses telefona / ses bilgisayara / ses ikisine / ses hedefi", "Jarvis'in sesi nereden çıksın: telefondan (sayfadaki 🔊 düğmesine bir kez dokunun), bilgisayardan ya da ikisinden. Telefon kapalıysa bilgisayar konuşur.", "r"),
        ("sus / sustur / konuşmayı kes", "Jarvis'i (PC ve telefon) hemen susturur.", "r"),
        ("sesi artır / sesi kıs / sessize al / sonraki şarkı / önceki şarkı / şarkıyı duraklat", "Bilgisayar ses ve medya tuşları (Türkçe).", "r"),
        ("esp32 ışık aç / kapat", "ESP32 durum ışıkları: sarı = Jarvis düşünüyor, yeşil = cevap hazır, kırmızı = hata.", "r"),
        ("telefonda sesi artır", "Telefon sesi (azalt, sessize al, müziği durdur, sonraki şarkı da olur)", "r"),
        ("telefonu kilitle", "Telefon ekranını kilitler", "r"),
        ("telefonun ekranını aç", "Ekranı uyandırır ve kaydırır (PIN/parmak izi elle)", "r"),
        ("telefonda whatsapp aç", "Telefonda uygulama açar (youtube, instagram, spotify, chrome, harita...)", "r"),
        ("telefonda kamera aç", "Telefonun kamerasını açar (telefonda ayarlar aç da olur)", "r"),
        ("telefondan brom'u ara", "Kayıtlı kişiyi telefondan arar", ""),
        ("telefon pil durumu", "Telefon modeli, Android sürümü ve pil", "r"),
        ("ekran görüntüsü al", "Telefonun ekran görüntüsünü şablon klasörüne kaydeder (kısa: ss)", "r")]),
    ("🤖", "Otomasyon & Telegram", "Telefonda görüntü eşleştirmeli rutinler, mesaj atma, Telegram paneli", "ADB", [
        ("wp brom merhaba", "Telefondan WhatsApp mesajı atar (veya: brom'a merhaba diye mesaj at)", ""),
        ("rutin müzik", "Telefonda müzik rutinini çalıştırır (rutin ornek: örnek rutin; rutin iptal: durdurur)", "r"),
        ("rutin iptal", "Çalışan rutini durdurur", "r"),
        ("sablon", "Rutinlerin ihtiyaç duyduğu şablon dosyalarının durumunu gösterir", "rt"),
        ("telegram ac", "Telegram/Minecraft kontrol paneli (jarvis_telegram_v3.py köprüsü gerekir; kapat: telegram kapat)", ""),
        ("tg dinle", "Telegram için sesli komut dinler (terminal)", "t")]),
    ("🎙", "Ses & Konuşma", "Mikrofon, uyandırma kelimesi, sesli komutlar", "", [
        ("ses", "Chrome ses sayfası: mikrofon, konuşma ve JARVIS ses efekti (orb de olur)", "r"),
        ("ses test", "Mikrofon ve ses sorunlarını tanılar", "r"),
        ("otomatik ses aç/kapat", "BASLAT ile açılışta ses sayfası (Enter'sız konuşma) kendiliğinden açılsın ya da açılmasın (varsayılan: açık)", ""),
        ("ses kadın | erkek | değiştir", "Jarvis'in sesi: Emel (kadın) ya da Ahmet (erkek) — insansı nöral ses (Edge). Yoksa Windows sesi kullanılır", ""),
        ("ses hızı 10 | hızlı | yavaş | normal", "Konuşma hızı (-40..+40 %)", ""),
        ("ses perdesi -5 | kalın | ince", "Ses perdesi (-30..+30 Hz)", ""),
        ("ses samimi | resmi", "Samimi: yanıtları doğal konuşmaya çevirir ('efendim' her cümlede değil), sayı/kısaltmaları okunur yazar. Resmi: olduğu gibi", ""),
        ("ses motoru edge|windows|otomatik", "Ses motoru seçimi (otomatik: önce Edge nöral, olmazsa Windows)", ""),
        ("ses durum | ses dene", "Ses ayarlarını ve motoru gösterir / örnek cümle okur", "r"),
        ("insansı ses kur", "edge-tts paketini kurar (internet gerekir); sonra 'ses dene'", ""),
        ("hey jarvis", "Ses sayfası açıkken uyandırma kelimesi (hey ultron: Ultron modu)", ""),
        ("Enter (boş satır)", "Terminalde boş Enter'a basınca mikrofonla komut dinler", ""),
        ("dikte et merhaba dünya", "Söylediğini/yazdığını aktif pencereye yazar", ""),
        ("sesli not", "Sesli not paneli", "r")]),
    ("📷", "Kamera & Medya", "Kamera, fotoğraf/video, QR, müzik", "", [
        ("kamera aç", "Canlı kamera HUD'u (P foto, R kayıt, F kamera çevir, S QR, Q kapat)", "r"),
        ("kamera kapat", "Kamerayı kapatır", "r"),
        ("kamera çevir", "Ön/arka kamera", "r"),
        ("kamera test", "Kamera sorun tanılaması", "r"),
        ("fotoğraf çek", "Fotoğraf kaydeder (Resimler\\JARVIS)", "r"),
        ("video çek", "Video kaydını başlatır (kaydı durdur ile biter)", "r"),
        ("yüz tanıma kapat", "Kamerada yüz kutularını kapatır (daha akıcı). Açmak: yüz tanıma aç", "r"),
        ("qr aç", "QR kod okur (kamera veya resim: qr dosya.png)", "r"),
        ("müzik dinle sezen aksu", "YouTube'da müzik arar ve açar", ""),
        ("şarkı çal tarkan", "Şarkıyı çalar", ""),
        ("video aç kedi videoları", "YouTube'da video arar", "")]),
    ("💻", "Bilgisayar Kontrolü", "Pencereler, güç, tema, uygulamalar, başlangıç", "Windows", [
        ("masaüstünü göster", "Tüm pencereleri küçültür", "r"),
        ("pencereyi küçült", "Aktif pencereyi küçültür (büyüt, sola yasla, sağa yasla da olur)", "r"),
        ("alt tab", "Pencere değiştirir", "r"),
        ("bilgisayarı kilitle", "Ekranı kilitler", "d r"),
        ("ekranı yakala", "Bilgisayarın ekran görüntüsünü alır", "r"),
        ("bilgisayarı kapat", "30 saniye sonra kapatır (kapatmayı iptal et ile vazgeç)", "d r"),
        ("bilgisayarı yeniden başlat", "30 saniye sonra yeniden başlatır", "d r"),
        ("kapatmayı iptal et", "Bekleyen kapatma/yeniden başlatmayı iptal eder", "r"),
        ("bilgisayarı uyut", "Uyku moduna alır", "d r"),
        ("koyu tema", "Windows koyu tema (açık tema: aydınlık)", "r"),
        ("panoyu oku", "Panodaki metni okur", "r"),
        ("panoya kopyala merhaba", "Metni panoya kopyalar", ""),
        ("chrome aç", "Başlat menüsündeki ve MASAÜSTÜNDEKİ her uygulama açılır; adı kısa/yaklaşık yazabilirsin (mine → Minecraft); kapatmak: chrome kapat", ""),
        ("uygulama ara spotify", "Yüklü uygulamalarda ve masaüstünde arar (uygulamaları yenile: dizini tazeler)", ""),
        ("masaüstünde ne var", "Masaüstündeki kısayol ve programları listeler", "r"),
        ("yüklü uygulamalar", "Açabildiği uygulamaları listeler", "r"),
        ("indirilenleri aç", "Klasörü açar (masaüstünü aç, belgeleri aç da olur)", "r"),
        ("başlangıca ekle", "PC açılınca Jarvis + ses sayfası otomatik başlar", ""),
        ("başlangıçtan kaldır", "Otomatik başlamayı kapatır (terminal: baslangic kaldir | baslangic durum)", ""),
        ("masaüstüne kısayol", "Masaüstüne Jarvis kısayolu ekler", ""),
        ("masaüstü kısayolunu kaldır", "Kısayolu siler (terminal: kisayol kaldir)", "")]),
    ("🌐", "İnternet & Bilgi", "Siteler, hava, döviz, harita, araştırma, yapay zekâ", "", [
        ("youtube aç", "Siteyi/uygulamayı açar: spotify, instagram, whatsapp, netflix, tiktok, reddit, linkedin, twitter, google", ""),
        ("hava durumu", "Anlık hava ve sıcaklık", "r"),
        ("dolar kaç", "Döviz kurları (euro kaç / döviz de olur)", "r"),
        ("çeviri hello world", "Google Çeviri'yi metinle açar", ""),
        ("haberleri oku", "Son haber başlıklarını okur", "r"),
        ("araştır yapay zeka", "Konuyu Gemini/Wikipedia ile araştırır", ""),
        ("oku https://site.com", "Web sayfasını okur (web sayfası oku: panodaki adres)", ""),
        ("harita aç", "Haritayı açar (yol tarifi kadıköy: tarif)", "r"),
        ("yakınımda eczane", "Yakındaki yerleri haritada arar (restoran, kafe, market, hastane, banka, otel...)", ""),
        ("konumum", "Bilgisayarın yaklaşık konumu (IP'ye göre)", "r"),
        ("gemini key AIza...", "Gemini anahtarını kaydeder: bilinmeyen sorulara yapay zekâ cevap verir (gemini durum / gemini sil)", "")]),
    ("🧠", "Yapay Zekâ Ajanı", "Kendi PC'nde (Ollama) veya Gemini ile çalışan, web'i kendisi okuyan görev ajanı", "Ollama", [
        ("görev merkezi", "Görev Merkezi sayfasını açar: görev ver, adımları canlı izle, onay ver, raporları oku", "r"),
        ("derin araştır: kuantum bilgisayarlar", "Web'de arar, sayfaları kendisi okur, kaynaklı rapor yazar (birden çok konu verebilirsin)", ""),
        ("görev yerel yapay zekâ modellerini araştır", "Terminalden/sesle doğal görev: 'görev ...' yaz, otomatik araştırma ya da genel görev seçilir", ""),
        ("web görevi: YouTube'a gir, lofi müzik ara, ilk videoyu aç", "Web ajanı: gerçek Chrome'u Playwright ile kontrol eder (sayfa öğelerini numarayla kullanır, ekran ajanından çok daha güvenilir). Şifre yazmaz, riskli düğmeler onay ister. Kurulum: pip install playwright", ""),
        ("ekran görevi: Chrome'u aç, YouTube'a gir, arama kutusuna lofi yaz", "Ekran ajanı: ekranı görüntü modeliyle görür, fare/klavyeyle insan gibi yapar (fareyi sol üst köşeye götür = acil dur)", ""),
        ("ajan ekran yerel", "Ekran ajanı sadece yerel modelle görsün (gizli, yavaş) — geri dönüş: ajan ekran gemini", ""),
        ("mobil hareket | mobil holo", "Telefon kamerasıyla el jestleriyle Jarvis kontrolü (Iron Man tarzı holografik ekran): 👌 OK=menü, ☝️ parmak=seç/tık, ✌️=çift tık, 🤟=sağ tık; komut karoları ve yazarak komut. Telefonda '✋ HOLO' düğmesi ya da /holo adresi; kamera için HTTPS (Tailscale) gerekir", ""),
        ("mobil hareket durum | kapat", "Hareket modu adresini ve PC fare modunun durumunu gösterir / bekleyen isteği iptal eder", ""),
        ("oyun oyna: <talimat>", "Ekran ajanı oyunu kendisi oynar (ör. 'oyun oyna: açık satranç oyununda beyazla oyna'). Yavaş/sıra tabanlı oyunlar içindir; hamleler birkaç saniyede bir yapılır. İlk kullanımda kural/hesap riski için onay ister. Durdurmak: fareyi sol üst köşeye götür", ""),
        ("oyun hızı <sn> / oyun adım <n> / oyun durum", "Oyun modunda adımlar arası bekleme (sn), en çok adım sayısı ve ayarları gösterir", ""),
        ("ajan ollama kapat / ajan ollama ac", "Ollama hiç kullanılmasın: ajanlar önce Gemini, sınırı dolunca Groq ile çalışır (metin ve ekran görüntüsü bu bulut hizmetlerine gider)", ""),
        ("ajan görsel qwen3-vl:8b", "Ekran ajanının görüntü modelini seçer (kurulum: ollama pull qwen3-vl:8b)", ""),
        ("görevleri durdur", "Çalışan/bekleyen tüm görevleri durdurur", "r"),
        ("her sabah 9'da yapay zeka haberlerini araştır", "Zamanlı görev: günlük/haftalık/aralıklı/tek seferlik (her pazartesi 10:00 ..., 2 saatte bir ..., yarın 14:00'te ..., 45 dakika sonra ...). Jarvis açıkken çalışır", ""),
        ("figma [görev]", "Tasarım Odası: aynı yeni salonda 3 robot (Gemini = Usta, Groq = Mimar, Qwen = Kıvılcım) tartışıp tasarım üretir; Gemini'yi az harcar. Sayfada görev yaz, hazır fikir düğmelerini kullan, Figma bağlantısı ver, PNG kaydet", "r"),
        ("groq key gsk_… / figma key figd_… / groq durum", "Groq ve Figma (yalnız okuma) anahtarlarını kaydeder; groq model <ad>, figma gemini limit <n>, figma durdur", "r"),
        ("unity [görev]", "Unity Odası (YENİ salon): hologram masalı toplantı salonunda 3 robot çalışır — Gemini = Usta (öğretmen), Groq = Mimar (yapı/ölçü), Qwen = Kıvılcım (yerel; renk/ışık/atmosfer). Taslak → Usta'nın fikri → karşılaştırma → karar akışı üstteki aşama çubuğundan izlenir; Usta, Unity sahnesi için JSON tarifi yazar (şekil, ışık, sis, parçacık, kamera, tekrar). Köprü tarifi Unity'de KENDİ KENDİNE kurar, hata olursa düzeltip tekrar dener (en çok 4), sahne görüntüsü alır. Ctrl+Z ile geri alınır", "r"),
        ("unity kur \"<proje klasörü>\"", "Köprü dosyasını (unity/JarvisKopru.cs) Unity projenin Assets/Editor klasörüne kopyalar. Sonra Unity'de menü: Jarvis > Köprü Penceresi (durum 'Dinliyor' olmalı). Sayfadaki 'Unity köprüsü' kartından da yapılır", ""),
        ("unity not <metin> / unity notlar / unity bilgi / unity port <n> / unity bağlantı / unity durdur", "Ajanlara kalıcı Unity notu ekle, notları/öğrenilen dersleri gör, bilgi tabanı özeti, köprü portu (varsayılan 30020), bağlantı testi, toplantıyı durdur", "r"),
        ("unity geçmiş / unity aç <no> / unity sil <no> onay / unity karar <metin>", "KALICI HAFIZA: Unity (ve Tasarım) odasındaki her çalışma otomatik kaydedilir; Jarvis'ten çıkıp tekrar açınca oda kaldığın yerden devam eder. Her toplantı Geçmiş'e arşivlenir (odada 'Geçmiş' sekmesi). Robotlar önceki çalışmaları 'proje defteri'nden hatırlar. HİÇBİR ŞEY OTOMATİK SİLİNMEZ — notlar, dersler, geçmiş yalnızca sen silersen silinir (unity sil <no> onay, unity not sil <no> onay, Geçmiş'te Sil düğmesi). 'unity karar ...' robotların uyacağı kalıcı karar yazar.", "r"),
        ("unity sahne / unity iyileştir", "unity sahne: açık Unity sahnesini okur (kaç nesne/ışık, Jarvis'in kurduğu 'JV::' kökleri, senin nesnelerin; yalnızca okur). unity iyileştir (odada '🔍 Sahneyi incele & iyileştir'): usta Gemini sahnenin ekran görüntüsüne bakıp tarifi iyileştirir ve sahneyi YENİLER. Aynı sahnede revizyon yapınca Jarvis kopya oluşturmaz: önceki 'JV::<ad>' grubu değiştirilir (yalnızca 'JV::' ile başlayan Jarvis grubu; senin nesnelerine dokunulmaz; Ctrl+Z geri alır). Not: JV:: grubunun içini elle düzenlersen bir sonraki revizyonda üzerine yazılır — elle yaptıklarını grup dışına koy.", "r"),
        ("unity script <istek> / unity script kur onay", "Usta Unity için C# script yazar (odada 'Script' sekmesi). Dosya/ağ/süreç/yansıma/editör kodu içeren script reddedilir. Script OTOMATİK eklenmez ve çalıştırılmaz: okuyup onaylarsan Assets/Scripts/'a eklenir (var olan dosyanın üstüne yazılmaz). Proje yolu 'unity kur' ile hatırlanır.", "r"),
        ("kota / yedekle / yedekler / yedek otomatik aç|kapat", "kota: Gemini/Groq/Qwen günlük çağrı sayıları (odada sol duvar panelinde de görünür). yedekle: ~/.jarvis klasörünü ~/.jarvis/yedekler/ altına zip'ler (API anahtarları, token ve tarayıcı profili dahil edilmez; eski yedekler silinmez). Haftalık otomatik yedek isteğe bağlıdır (sabah özetiyle kontrol edilir).", "r"),
        ("pano geçmişi aç|kapat|son|ara <kelime>|temizle onay", "İSTEĞE BAĞLI (varsayılan KAPALI, yalnızca Windows): kopyaladığın metinleri ~/.jarvis/pano_gecmisi.jsonl'e yazar; anahtar/parola benzeri metinler yazılmaz. Sürekli ekran kaydı YOKTUR.", "r"),
        ("özet çıkar <metin veya dosya yolu> / eylem günlüğü / bilgileri doğrula", "özet çıkar: yapıştırdığın toplantı/ders notundan (ya da kullanıcı klasöründeki txt/md/srt/vtt dosyasından) özet, kararlar ve yapılacaklar çıkarır (~/.jarvis/ozetler/; ses kaydı almaz). eylem günlüğü: Unity kurulumları, yedekler, silmeler vb. kısa kayıt (yalnızca büyür). bilgileri doğrula: otomatik öğrenilen bilgileri web'de arayıp destekliyor/çelişiyor işaretler (silmez). Sabah özeti artık son Unity çalışmanı, proje defteri ve kullanımı da içerir. Odadaki '🔊 Sesli robotlar' düğmesi robotların cevaplarını farklı seslerle okutur (tarayıcı sesi).", "r"),
        ("doğal dil aç / doğal dil kapat / doğal dil durum / doğal dil gemini aç / doğal dil gemini kapat", "Komutu tam yazman gerekmez: 'şu an vakit nedir', 'dışarısı nasıl', 'son Unity çalışmamı aç' gibi serbest cümleler, kesin komut bulunamazsa yapay zekâ ile Yardım'daki gerçek komutlardan birine çevrilir. Zincir: önce Gemini; günlük sınırı dolarsa / istek sınırına takılırsa Groq; Groq da dolarsa yerel Qwen (Ollama). Sınıra takılan sağlayıcı kısa süre dinlendirilir. Hangi modelin anladığı '(anlaşılan komut: … · Gemini)' satırında görünür. Silici/önemli komutlar kendiliğinden çalışmaz, 'şunu mu demek istediniz?' diye sorulur. Bilinen komutlar eskisi gibi anında çalışır.", "r"),
        ("hata odası / hata incele [açıklama] / hatalar", "Jarvis bir hata verdiğinde (komut işlenirken, arka plan işinde ya da yakalanmamış istisna) hatayı kaydeder ve Hata Odası'nda 3 yapay zekâ arkada konuşur: Mimar (Groq) ve Kıvılcım (Qwen) hipotez kurar → Usta (Gemini) teşhis koyar → öğrenciler çapraz kontrol eder → Usta SANA yazılı rapor verir (ne bozuldu, neden, hangi dosya/satır, etkisi, düzeltme planı, risk). Sen onay vermeden hiçbir şey değişmez. 'hata incele ses çalışmıyor' gibi kendi anlattığın sorunları da araştırırlar. Oda sayfası: /hata. Kayıtlar ~/.jarvis/hatalar (silinmez).", "r"),
        ("hata onayla / hata reddet / hata geri al / hata uygula onay / hata sil <no> onay", "hata onayla: raporu okuduktan sonra düzeltmeyi başlatır; ekip en küçük yamayı yazar, sözdizimi ve 'temiz kopyada Jarvis'i yükleme' testinden geçirir, yedek alıp uygular, değişen fonksiyonlar anında yenilenir. Hassas işlem içeren (dosya silme, komut çalıştırma, ağ vb.) yamalar kendiliğinden uygulanmaz: 'hata uygula onay' gerekir. hata geri al: yamayı yedekten eski haline döndürür. hata otomatik aç / kapat: hata olunca kendiliğinden inceleme (günde en çok 5; düzeltme yine onayınla).", "rd"),
        ("neyi konuşuyorduk / sohbeti unut onay", "Jarvis artık tek, süregelen bir sohbet yürütür: son mesajları ve uzun konuşmaların otomatik özetini hatırlar (kapatıp açsan da), 'peki ya yarın?', 'onu aç', 'devam et' gibi bağlı cümleleri önceki konuya göre anlar. 'neyi konuşuyorduk' son konuyu ve özeti söyler. Geçmiş kendiliğinden silinmez; yalnızca 'sohbeti unut onay' siler.", "r"),
        ("yarın 17:30'da su iç diye hatırlat / 20 dakika sonra ara diye hatırlat / her sabah 9'da ilaç al diye hatırlat", "Serbest cümleyle hatırlatıcı kurar (yarın, cuma 10'da, 23 kasımda 14:00, 2 saat sonra, her gün/her pazartesi). Jarvis kapalıyken kaçan hatırlatma açılınca söylenir. ESP32 bağlıysa LED + melodi de çalar.", ""),
        ("hatırlatıcılar / takvim / hatırlatıcı sil <no> / ertele 10 dakika", "Bekleyen hatırlatıcıları ve önümüzdeki 7 günü (zamanlı görevlerle birlikte) gösterir; hatırlatma çalınca 'ertele' diyerek erteler.", ""),
        ("rutin kaydet sabah: kota, saat kaç / rutinler / rutin çalıştır sabah / rutin sil sabah onay", "Birden çok komutu tek isme bağlar ve sırayla çalıştırır ('sabah modu' da yeter). Riskli/silici komutlar rutine girmez.", ""),
        ("kendini kontrol et / kontrol raporu / kontrol otomatik aç|kapat|durum", "Jarvis kendi sağlığına bakar: internet, Gemini/Groq/Ollama, disk, parça dosyaları, veri dosyaları, bekleyen hatalar. Günde bir kez kendiliğinden bakar, yalnızca ciddi sorunda konuşur. Yalnızca OKUR, hiçbir şeyi değiştirmez.", ""),
        ("ekranıma bak / ekranda ne yazıyor / bu hata ne demek", "Ekran görüntüsünü yerel görüntü modeli (qwen3-vl) ya da — izninizle — Gemini yorumlar. Gemini için görüntü Google'a gider; her seferinde sorar ('gönder' dersiniz) ya da 'ekran bulut izin ver'.", ""),
        ("unity proje / unity proje tara", "Unity projenizi okur (sürüm, URP/HDRP, girdi sistemi, paketler, betikler, kod tarzı) ve bu profili odadaki tüm robotlara bağlam olarak verir; yeni kodlar projenizin tarzına uyar. Yalnızca OKUR.", ""),
        ("unity plan <büyük istek>", "Usta büyük isteği en çok 5 aşamaya böler; her sahne aşaması ayrı JV:: kökü olarak kurulur, biri başarısız olursa durur. Script aşaması yalnızca hazırlanır, onayınızla eklenir. Odada 'plan: <istek>' diye de yazılabilir.", ""),
        ("unity öz kontrol aç|kapat|durum", "Sahne kurulunca Usta ekran görüntüsüne bakıp puan verir; 7 ve altıysa en çok 2 kez düzeltip yeniden kurar (kurulamazsa önceki sürümü geri yükler). Varsayılan: açık.", ""),
        ("unity script doğrula aç|kapat|durum", "Onayladığınız script Assets/Scripts'e eklenince Unity derlemesi izlenir; hata varsa script düzeltilir (3 tur), düzelmezse kendi eklediği dosya geri alınır. Sizin değiştirdiğiniz dosyaya dokunmaz.", ""),
        ("unity hata / unity hata izle aç|kapat", "Unity konsolundaki derleme/çalışma hatalarını izler; Hata Odası C# dosyasında nedeni bulur, siz onaylayınca yamayı yazar, Unity derlemesini bekler ve derleme bozulursa OTOMATİK geri alır. (Köprü v3 gerekir: unity kur '<proje>')", ""),
        ("esp32 kurulum / esp32 aç|kapat|durum / esp32 test / esp32 tanı", "ESP32 (lehimsiz, breadboard) ile gerçek dünya köprüsü: buton, joystick, IR kumanda, mesafe sensörü → Jarvis komutu; Jarvis → LED, buzzer, IR verici. 'esp32 kurulum' anahtarla doldurulmuş Arduino kodunu yazar (şema: jarvis/esp32/BAGLANTI.txt).", ""),
        ("esp32 eşle <olay> <komut> / esp32 eşlemeler / esp32 son olay / esp32 eşleme sil <olay>", "Bir tuşa/olaya komut bağlar (örn. esp32 eşle buton1 saat kaç). Riskli komutlar (kapatma, silme, para…) bağlanmaz. 'son olay' hangi tuşa bastığını gösterir.", ""),
        ("esp32 ir öğren tv_ac / esp32 ir gönder tv_ac / esp32 irler / esp32 mesafe / esp32 bip / esp32 led kırmızı aç|kapat|yan", "Uzaktan kumanda kodunu öğrenip IR LED ile geri gönderir; mesafeyi söyler; LED/buzzer'ı elle sürer.", ""),
        ("şunu öğren: <cümle> = <komut> / <cümle> dersem <komut> yap / öğrenilen ifadeler / ifade sil <no>", "Öğrenme defteri: serbest cümleniz bir kez komuta çevrilince kaydedilir ve sonra model çağırmadan, anında çalışır. 'yanlış anladın' derseniz o eşleşme unutulur. Riskli komutlar öğrenilmez.", ""),
        ("bundan sonra kısa cevap ver / tercihlerim / tercih sil <no>", "Üslup/biçim tercihlerinizi sohbet bağlamına ekler (güvenlik kurallarını değiştirmez).", ""),
        ("öğrenme defteri / öğrenme defteri aç|kapat / alışkanlığı kabul et|reddet / öğrenme defterini sıfırla onay", "Ne öğrendiğini gösterir. Aynı komutu hep aynı saatte söylüyorsanız ÖNERİR (kabul ederseniz günlük hatırlatıcı kurar). Hata Odası çözdüğü hataları ders olarak saklar ve benzer hatada kullanır.", ""),
        ("kısaca anlat <konu>", "Yerel model konuyu 2-3 cümleyle anlatır, ardından 'kaydedeyim mi?' diye sorar; 'evet' dersen yerel belleğe yazar", "r"),
        ("kendi kendine öğren [konular: a, b]", "Yerel model (Ollama) konuları kendisi düşünüp kısa bilgileri belleğe yazar (Gemini harcamaz). Durdurmak: öğrenmeyi durdur", "r"),
        ("ne öğrendin / öğrenilenleri temizle", "Öğrenilen bilgileri listeler / siler. Görev Merkezi'nde de görünür (🤖 = doğrulanmamış model bilgisi)", "r"),
        ("zamanlı görevler", "Zamanlanmış görevleri listeler (silmek: zamanlı görev sil 2)", "r"),
        ("sabah özeti", "Tarih, hava, notlar, biten görevler, bugünkü zamanlı görevler. Her sabah için: her sabah 8:30'da özet ver", "r"),
        ("indirilenleri düzenle", "İndirilenler'i türüne göre alt klasörlere ayırır (Resimler, Belgeler, Videolar...). Önce plan gösterir, onayınızı ister, hiçbir şey silmez. Masaüstü/belgeler/resimler için de çalışır", ""),
        ("son dosya işlemini geri al", "Son dosya taşıma/düzenleme işlemini geri alır", "r"),
        ("en büyük dosyalarım", "Klasörlerinizdeki en büyük 10 dosyayı gösterir (yalnızca okur)", "r"),
        ("telefon bildirimi kur", "Telefona push bildirim (ntfy uygulaması): görev bitti, onay gerekli, güvenlik uyarısı, sabah özeti. Kısa özetler ntfy.sh üzerinden geçer", ""),
        ("telefon bildirimi test", "Test bildirimi gönderir (kapat/aç/durum da var)", "r"),
        ("görevler", "Görevlerin durumunu listeler", "r"),
        ("son rapor", "En son biten görevin raporunu gösterir", "r"),
        ("raporları aç", "Raporların kaydedildiği klasörü açar (her rapor .md dosyası olarak saklanır)", "r"),
        ("konuşmalarımı analiz et", "Son konuşmaları inceler, kalıcı bilgileri hafızaya yazar (Gemini'ye düşerse özet Google'a gider)", ""),
        ("ajan hafıza", "Jarvis'in senin hakkında bildiklerini listeler", "r"),
        ("ajan otomatik", "Önce Ollama düşünür, bulamazsa/çalışmazsa Gemini (varsayılan)", "r"),
        ("ajan: bu hafta hava nasıl olacak ve bana not al", "Serbest görev: arama, Jarvis komutları, not alma. Yalnızca riskli işlemler onay ister", ""),
        ("ajan durum", "Model, Ollama durumu ve çalışan görevler", "r"),
        ("ajan model qwen3:14b", "Ollama modelini seçer (12 GB ekran belleği için qwen3:14b önerilir)", ""),
        ("ajan gemini", "Bulut modeline (Gemini) geçer", "r"),
        ("ajan ollama", "Kendi bilgisayarındaki modele geçer", "r")]),
    ("🔐", "Yetki & Güvenlik", "Her komutu risk seviyesine göre sınıflar; riskli işlemde onay ister; işlem öncesi/sonrası kayıt tutar; geri alma noktası oluşturur", "", [
        ("güvenlik özet", "Mod, bu oturumdaki komutların risk dağılımı, geri alma noktaları ve bekleyen onay", "r"),
        ("güvenlik kayıt [n]", "Son işlemler: komut · seviye · onay · sonuç (anahtar/şifre gizlenir; ~/.jarvis/guvenlik/denetim.jsonl)", "r"),
        ("güvenlik seviye <komut>", "Bir komutun risk seviyesini (0 güvenli … 4 kritik) ve onay isteyip istemeyeceğini söyler, çalıştırmaz", ""),
        ("güvenlik kuralları", "Seviyelerin açıklaması: 0 güvenli · 1 düşük · 2 orta · 3 yüksek (silme, kapatma, sistem ayarı, kod değiştirme, mesaj) · 4 kritik (biçimlendirme, toplu silme)", "r"),
        ("güvenlik mod standart|sıkı|gevşek", "Standart: YÜKSEK ve üstü onay ister · sıkı: ORTA da · gevşek: yalnızca KRİTİK (yalnızca PC'den; telefondan gelen 3+ işlem her modda onay ister, KRİTİK uzaktan yapılamaz)", ""),
        ("onayla | vazgeç", "Bekleyen riskli komutu onaylar / iptal eder (90 sn). KRİTİK için: onayla <kod>. Telefondan da onaylanır (KRİTİK hariç)", ""),
        ("noktalar", "Geri alma noktaları (riskli işlemden önce otomatik alınır; Jarvis verisi + komutta geçen dosya/klasör)", "r"),
        ("nokta oluştur [ad]", "Elle geri alma noktası (Jarvis verisi + kod parçaları)", ""),
        ("nokta bilgi <no>", "Noktanın içeriği", ""),
        ("noktaya dön <no|son>", "Noktadaki dosyaları geri yükler (önce MEVCUT durumun yeni noktasını alır; geri dönülebilir)", "d"),
        ("nokta sil <no> onay", "Noktayı siler (yalnızca PC'den, yalnızca siz)", "d")]),
    ("🗂", "Hafıza Düzenleyici", "Hafızayı önem · tarih · konuya göre düzenler, çelişkileri bulur, temizlik önerir, geçmiş arasında bağlantı kurar (hiçbir şey kendiliğinden silinmez)", "", [
        ("hafıza düzenle", "Tüm hafızayı (ajan bilgileri, öğrenilenler, notlar, profil) konuya göre gruplar, önem ★●○ ve tarihle sıralar", "r"),
        ("hafıza özet | konular | önemli", "Kısa özet · konu dağılımı · yalnızca önemli (★) kayıtlar", ""),
        ("hafıza sabitle <no>", "Kaydı önemli işaretler (temizlik önerilerine girmez); kaldırmak: hafıza sabit kaldır <no>", ""),
        ("hafıza çelişki [derin]", "Eski ve yeni bilgi çelişiyor mu (şehir, isim, favori, farklı sayı, olumsuz/değişim)? 'derin' Ollama/Gemini'ye danışır", "r"),
        ("hafıza çelişki çöz <no> yeni|eski|ikisi", "Yeni kalsın (eskiyi ARŞİVE taşır) · eski kalsın · ikisi de kalsın. Önce geri alma noktası alınır", ""),
        ("hafıza temizlik", "Gereksiz bilgi önerileri: yinelenenler, süresi geçmiş, kullanılmayan, belirsiz. Hiçbiri uygulanmaz", "r"),
        ("hafıza temizlik uygula <no,no|hepsi>", "Seçilenleri silmez, ARŞİVE taşır", ""),
        ("hafıza arşiv | geri getir <no>", "Arşivlenenleri listeler / geri koyar", ""),
        ("hafıza bağlantı [konu] [derin]", "Geçmiş konuşma/not/bilgiler arasında bağlantılar: tekrar eden temalar, birbirine bağlı kayıtlar; konu verirseniz o konuyla ilgili her şey", "r"),
        ("hafıza ara <kelime>", "Tüm hafızada tarihli arama", "")]),
    ("🎯", "Otonom Görev Yöneticisi", "Hedef verin: aşamalara bölünür, uygun ajan seçilir, ilerleme izlenir, HER AŞAMANIN sonucu doğrulanır", "Ollama", [
        ("hedef <metin>", "Hedefi 2-6 aşamaya böler (ölçütleriyle), her aşamayı uygun ajana (araştırma/genel/dosya/web/ekran) yaptırır ve sonucunu denetler. Ekran/web/dosya ajanı varsa önce onay ister", ""),
        ("hedef plan <metin>", "Yalnızca planı gösterir (çalıştırmaz)", ""),
        ("hedef onayla", "Bekleyen planı başlatır", ""),
        ("hedef durum [no] | hedefler", "Aşama aşama ilerleme, doğrulama sonucu, hangi görev çalışıyor", ""),
        ("hedef tekrar <aşama> | devam | iptal", "Doğrulanamayan aşamayı yeniden dene · başarısızı atlayarak sürdür · iptal (çalışan ajan da durdurulur)", ""),
        ("hedef sonuç [no]", "Son aşamanın sonucu ve rapor dosyası (~/.jarvis/hedefler/h001_rapor.md)", "r")]),
    ("🧪", "Test Laboratuvarı", "Jarvis güncellenince eski özellikler bozuldu mu? Modül · bağlantı · hafıza · komut · hata senaryoları — sanal ortamda, gerçek verinize dokunmadan", "", [
        ("testleri çalıştır", "Tam test turu (~10-30 sn). Bozulan özellik varsa ayrıca 🚨 işaretlenir", ""),
        ("test lab durum | ayrıntı | geçmiş", "Son tur özeti · tüm testler · geçmiş turlar", ""),
        ("test lab bağlantı", "Yalnızca canlı bağlantılar: internet, Ollama, Gemini anahtarı, telefon köprüsü, ntfy", "r"),
        ("test lab kabul et", "Bilerek kaldırdığınız işlevleri yeni temel say", ""),
        ("test lab otomatik aç|kapat", "Parça dosyaları değişince (güncelleme, Hata Odası yaması) testleri kendiliğinden çalıştır (varsayılan AÇIK)", "")]),
    ("📝", "Kişisel Asistan", "Notlar, bellek, alarm, hesap, eğlence", "", [
        ("not al yarın toplantı var", "Not kaydeder (terminal: not: metin)", ""),
        ("notlarımı göster", "Notları listeler (not sil ile silinir, kaç notum var)", "r"),
        ("belleğimi göster", "Jarvis'in hakkında hatırladıkları (belleği temizle: siler)", "r"),
        ("benim adım Ali", "Adını hatırlar ve sana ona göre hitap eder", ""),
        ("alarm kur 5 dakika", "Alarm/hatırlatıcı kurar (saat de olur)", ""),
        ("saat kaç", "Saat ve tarih", "r"),
        ("yeni yıla kaç gün kaldı", "Geri sayım", "r"),
        ("yapılacaklar", "Yapılacak listesi", "r"),
        ("şifre üret", "Güçlü rastgele şifre üretir (terminal: sifre)", "r"),
        ("hesapla 12 çarp 5", "Hesap makinesi: topla, çıkar, çarp, böl, yüzde, karekök (terminal: hesap 5*4)", ""),
        ("zar at", "Zar atar", "r"),
        ("yazı tura", "Yazı tura atar", "r"),
        ("rastgele sayı 1 ile 50", "Verdiğin aralıkta sayı seçer", ""),
        ("şaka", "Tony Stark esprileri", "r"),
        ("motivasyon", "Motivasyon sözü; stresliysen nefes tekniği de önerir", "r"),
        ("nasılsın", "Sohbet: merhaba, nasılsın, teşekkürler...", "r")]),
]
HELP_RUN = {c[0] for cat in HELP_CATS for c in cat[4] if "r" in c[2]}
HELP_DANGER = {c[0] for cat in HELP_CATS for c in cat[4] if "d" in c[2]}
HELP_QUICK = ["sistem durumu", "safe mod aç", "güvenlik paneli", "mobil jarvis", "telefonun konumu", "hava durumu", "saat kaç", "notlarımı göster"]
_help = {"httpd": None, "port": 0}


def _post_ok(h, port):
    """CSRF/DNS-rebinding koruması: özel başlık + aynı kaynak (origin) şart."""
    if h.headers.get("X-Jarvis") != "1":
        return False
    o = h.headers.get("Origin")
    return o is None or o in (f"http://127.0.0.1:{port}", f"http://localhost:{port}")


class _HelpHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        b = body if isinstance(body, bytes) else body.encode("utf-8")
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)
        except Exception:
            pass

    def _host_ok(self):
        return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, "yasak", "text/plain")
        u = urllib.parse.urlparse(self.path)
        if u.path == "/":
            return self._send(200, dil_yardim_ui(HELP_HTML) if "dil_yardim_ui" in globals() else HELP_HTML, "text/html; charset=utf-8")
        if u.path == "/api/help":
            cats = [{"e": e, "t": t, "d": d, "tag": tag, "items": [{"c": c, "d": ds, "f": f} for c, ds, f in items]}
                    for e, t, d, tag, items in HELP_CATS]
            _v = {"cats": cats, "quick": HELP_QUICK, "seq": _feed_seq[0]}
            if "dil_yardim" in globals():
                _v = dil_yardim(_v)
            return self._send(200, json.dumps(_v))
        if u.path == "/api/out":
            try:
                since = int(urllib.parse.parse_qs(u.query).get("since", ["0"])[0])
            except Exception:
                since = 0
            return self._send(200, json.dumps({"items": [x["text"] for x in list(_feed) if x["id"] > since and x["kind"] == "jv"]}))
        self._send(404, "yok", "text/plain")

    def do_POST(self):
        if not self._host_ok() or not _post_ok(self, _help["port"]) or self.path != "/api/run":
            return self._send(403, '{"err":"yasak"}')
        try:
            n = int(self.headers.get("Content-Length") or 0)
            d = json.loads(self.rfile.read(min(n, 2000)).decode("utf-8"))
        except Exception:
            return self._send(400, '{"err":"istek"}')
        text = str(d.get("text", ""))
        if text not in HELP_RUN:
            return self._send(403, '{"err":"listede yok"}')
        if text in HELP_DANGER and d.get("confirm") is not True:
            return self._send(409, '{"err":"onay gerekli"}')
        seq = _feed_seq[0]
        threading.Thread(target=voice_cmd, args=(text, True), daemon=True).start()
        self._send(200, json.dumps({"ok": True, "seq": seq}))


def help_open():
    if not _help["httpd"]:
        for port in range(8796, 8802):
            try:
                h = http.server.ThreadingHTTPServer(("127.0.0.1", port), _HelpHandler)
            except OSError:
                continue
            h.daemon_threads = True
            _help["httpd"], _help["port"] = h, port
            threading.Thread(target=h.serve_forever, daemon=True).start()
            break
        else:
            print(col("✖ Yardım merkezi için boş port yok.", "red"))
            return None
    url = f"http://127.0.0.1:{_help['port']}"
    print(col(f"📖 Yardım merkezi → {url}", "grn"))
    open_url(url)
    return url


HELP_HTML = r'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>J.A.R.V.I.S · Yardım Merkezi</title>
<style>
:root{--bg:#04080f;--pn:#0a1422;--pn2:#0d1b2e;--ln:#16304a;--ac:#00d4ff;--tx:#d7ecf7;--dm:#6f8da3;--ok:#3ddc97;--wn:#ffc247;--bad:#ff4d5e}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:90px}body{margin:0;background:radial-gradient(1100px 500px at 75% -10%,#0b2238 0,transparent 60%),var(--bg);color:var(--tx);font:15px/1.5 system-ui,"Segoe UI",Roboto,sans-serif}
header{position:sticky;top:0;z-index:5;background:#04080fe6;backdrop-filter:blur(8px);border-bottom:1px solid var(--ln);padding:12px 20px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.logo{font-weight:700;letter-spacing:.3em;color:var(--ac)}.logo small{letter-spacing:.14em;color:var(--dm);font-weight:500;margin-left:8px}
#q{flex:1;min-width:220px;max-width:560px;background:var(--pn);color:var(--tx);border:1px solid var(--ln);border-radius:12px;padding:10px 14px;font-size:15px}#q:focus{outline:1px solid var(--ac)}
.cnt{color:var(--dm);font-size:13px}
.layout{display:grid;grid-template-columns:230px 1fr;gap:22px;max-width:1280px;margin:0 auto;padding:18px 20px 90px}
nav{position:sticky;top:78px;align-self:start;display:flex;flex-direction:column;gap:4px;max-height:calc(100vh - 100px);overflow:auto}
nav a{display:flex;justify-content:space-between;gap:8px;padding:8px 12px;border-radius:10px;color:var(--tx);text-decoration:none;font-size:14px;border:1px solid transparent}nav a:hover{background:var(--pn);border-color:var(--ln)}nav a.on{background:var(--pn2);border-color:var(--ln);color:var(--ac)}nav a span{color:var(--dm);font-size:12px}
.quick{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}.quick h3{width:100%;margin:0 0 2px}
h3{font-size:12px;letter-spacing:.16em;color:var(--dm);text-transform:uppercase;font-weight:600}
.chip{background:var(--pn);color:var(--ac);border:1px solid var(--ln);border-radius:99px;padding:7px 14px;font-size:14px;cursor:pointer}.chip:hover{border-color:var(--ac)}
section.cat{margin-bottom:26px}.cat h2{display:flex;align-items:center;gap:10px;margin:0;font-size:20px}.cat h2 .n{font-size:12px;color:var(--dm);font-weight:500;border:1px solid var(--ln);border-radius:99px;padding:1px 9px}
.cat p{margin:2px 0 10px;color:var(--dm);font-size:14px}.tag{font-size:11px;border:1px solid var(--ln);border-radius:99px;padding:1px 9px;color:var(--wn);border-color:#5a4513}
.list{background:linear-gradient(180deg,var(--pn2),var(--pn));border:1px solid var(--ln);border-radius:16px;overflow:hidden}
.it{display:grid;grid-template-columns:minmax(220px,36%) 1fr auto;gap:14px;align-items:center;padding:10px 14px;border-bottom:1px solid #12263b}.it:last-child{border-bottom:0}.it:hover{background:#0c1a2c}
code{font:13.5px ui-monospace,Consolas,monospace;color:var(--ac);background:#06121f;border:1px solid #12304a;border-radius:8px;padding:4px 9px;display:inline-block;word-break:break-word}
code i{color:var(--wn);font-style:normal}
.ds{color:var(--tx);opacity:.88;font-size:14px}.bt{display:flex;gap:6px}
button{background:transparent;color:var(--ac);border:1px solid var(--ln);border-radius:8px;padding:5px 10px;cursor:pointer;font-size:12px;white-space:nowrap}button:hover{border-color:var(--ac)}button.run{color:var(--ok);border-color:#1d5a44}button.run.dg{color:var(--bad);border-color:#6a2430}
.empty{color:var(--dm);padding:40px;text-align:center}
.tips{margin-top:8px;padding:14px 16px;border:1px dashed var(--ln);border-radius:14px;color:var(--dm);font-size:14px}.tips b{color:var(--tx)}
#out{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);width:min(760px,calc(100% - 28px));background:#08182a;border:1px solid var(--ac);border-radius:14px;padding:12px 16px;display:none;white-space:pre-wrap;max-height:40vh;overflow:auto;box-shadow:0 10px 40px #000a}
#out .h{color:var(--dm);font-size:12px;margin-bottom:4px;display:flex;justify-content:space-between}
@media(max-width:900px){.layout{grid-template-columns:1fr}nav{position:static;flex-direction:row;overflow:auto;max-height:none}nav a{white-space:nowrap}.it{grid-template-columns:1fr}.bt{justify-content:flex-start}}
</style></head><body>
<header><div class="logo">J.A.R.V.I.S<small>YARDIM MERKEZİ</small></div><input id="q" placeholder="Komut veya özellik ara…  ( / )" autocomplete="off"><div class="cnt" id="cnt"></div></header>
<div class="layout"><nav id="nav"></nav><main id="main"></main></div>
<div id="out"><div class="h"><span id="oh"></span><a href="#" id="ox" style="color:var(--dm);text-decoration:none">✕</a></div><div id="ob"></div></div>
<script>
const $=id=>document.getElementById(id);
const norm=s=>(s||'').toLowerCase().replace(/İ/g,'i').replace(/ğ/g,'g').replace(/ü/g,'u').replace(/ş/g,'s').replace(/ö/g,'o').replace(/ç/g,'c').replace(/ı/g,'i');
let D=null,Q='',timer=null;
function el(t,c,x){const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function codeEl(s){const c=el('code');s.split(/(<[^>]+>|\b[A-Z]{3,}\b(?=\s|$)|IP:PORT)/).forEach(p=>{if(/^<.+>$/.test(p)||p==='IP:PORT'){const i=el('i',null,p);c.append(i)}else c.append(document.createTextNode(p))});return c}
async function copy(t,b){try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.append(a);a.select();document.execCommand('copy');a.remove()}const o=b.textContent;b.textContent='✔ Kopyalandı';setTimeout(()=>b.textContent=o,1100)}
async function run(c,dg){
  if(dg&&!confirm('"'+c+'" komutu çalıştırılsın mı?'))return;
  $('out').style.display='block';$('oh').textContent='▶ '+c;$('ob').textContent='Çalışıyor…';
  let r;try{r=await fetch('/api/run',{method:'POST',headers:{'X-Jarvis':'1','Content-Type':'application/json'},body:JSON.stringify({text:c,confirm:!!dg})})}catch(e){$('ob').textContent='Jarvis ile bağlantı koptu.';return}
  if(!r.ok){$('ob').textContent='Çalıştırılamadı ('+r.status+').';return}
  const seq=(await r.json()).seq;let got='',n=0;
  const poll=async()=>{try{const d=await (await fetch('/api/out?since='+seq)).json();if(d.items.length){got=d.items.join('\n\n');$('ob').textContent=got}}catch(e){}if(++n<14)setTimeout(poll,700);else if(!got)$('ob').textContent='Komut gönderildi. Sonuç terminalde veya yeni açılan pencerede olabilir.'};
  setTimeout(poll,500);
}
$('ox').onclick=e=>{e.preventDefault();$('out').style.display='none'};
function render(){
  const q=norm(Q).trim(),M=$('main'),N=$('nav');M.replaceChildren();N.replaceChildren();let total=0,shown=0;
  if(!Q){const qk=el('div','quick');qk.append(el('h3',null,'Hızlı başlangıç'));D.quick.forEach(c=>{const b=el('button','chip',c);b.onclick=()=>run(c,false);qk.append(b)});M.append(qk)}
  D.cats.forEach((cat,i)=>{
    total+=cat.items.length;
    const its=cat.items.filter(x=>!q||norm(x.c+' '+x.d+' '+cat.t+' '+cat.tag).includes(q));shown+=its.length;if(!its.length)return;
    const id='c'+i,a=el('a',null,cat.e+' '+cat.t);a.href='#'+id;a.append(el('span',null,its.length));N.append(a);
    const s=el('section','cat');s.id=id;const h=el('h2');h.append(document.createTextNode(cat.e+' '+cat.t));h.append(el('span','n',its.length+' komut'));if(cat.tag)h.append(el('span','tag',cat.tag));s.append(h,el('p',null,cat.d));
    const L=el('div','list');its.forEach(x=>{const r=el('div','it');r.append(codeEl(x.c),el('div','ds',x.d));const b=el('div','bt');
      const cp=el('button',null,'Kopyala');cp.onclick=()=>copy(x.c,cp);b.append(cp);
      if(x.f.includes('r')){const dg=x.f.includes('d'),rb=el('button','run'+(dg?' dg':''),'▶ Çalıştır');rb.onclick=()=>run(x.c,dg);b.append(rb)}
      r.append(b);L.append(r)});s.append(L);M.append(s)});
  if(!shown)M.append(el('div','empty','Eşleşen komut bulunamadı. Başka bir kelime dene.'));
  if(!Q){const t=el('div','tips');t.innerHTML='<b>İpuçları:</b> Komutları doğal söyleyebilir ya da yazabilirsin; yazım hataları otomatik düzeltilir. Mikrofon için <b>ses</b> yaz veya terminalde boş <b>Enter</b>\'a bas. <b>&lt;…&gt;</b> içindekiler sana kalmış parametrelerdir (kopyalayıp doldur). Ultron modunda sadece İngilizce komut çalışır.';M.append(t)}
  $('cnt').textContent=(Q?shown+' / ':'')+total+' komut · '+D.cats.length+' kategori';
}
$('q').oninput=e=>{Q=e.target.value;clearTimeout(timer);timer=setTimeout(render,80)};
addEventListener('keydown',e=>{if(e.key==='/'&&document.activeElement!==$('q')){e.preventDefault();$('q').focus()}else if(e.key==='Escape'){$('q').value='';Q='';render();$('q').blur()}});
fetch('/api/help').then(r=>r.json()).then(d=>{D=d;render()});
</script></body></html>'''


