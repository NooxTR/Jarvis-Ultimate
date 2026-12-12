# J.A.R.V.I.S — Kişisel Yapay Zekâ Asistanı (Windows)

**Sürüm 1.0.0**

🇹🇷 Türkçe · 🇬🇧 [English](README.en.md)

Türkçe (ve `speak english` dersen İngilizce) konuşan, bilgisayarında ve telefonunda çalışan, **önce soran, sonra yapan** kişisel asistan.
Komutları yazarak ya da sesle verirsin; Jarvis dosyalarını düzenler, web'de araştırır, ekranına bakar,
hatırlatıcı kurar, telefonundan kumanda edilir ve riskli işlemlerden önce **senden onay ister**.

> ⚠️ **Durum:** Kişisel projeden çıkan, topluluğa açılmış bir deneme sürümüdür. Çoğu bölüm sahte (mock) bileşenlerle
> test edildi; gerçek Windows / telefon / Tailscale / Unity ortamlarında kapsamlı sınama yapılmadı.
> Bkz. [Bilinen sınırlar](#bilinen-sınırlar). Kendi sorumluluğunda, önemli verilerinin yedeği varken dene.

## Kararlılık durumu

| Durum | Özellikler |
|---|---|
| **Kararlı** (otomatik testlerden geçti: 2400+ cümlelik sohbet/komut testi, test laboratuvarı, mobil/güvenlik/hafıza testleri) | Komut motoru ve sohbet koruması, doğal dil yönlendirici, güvenlik katmanı ve onaylar, hafıza, hatırlatıcı/rutin, Hata Odası, görev yöneticisi, test lab, bağımlılık kurucusu, Türkçe PC ses/medya komutları, mobil sayfa, **İngilizce mod: yerleşik çeviri tabloları ve İngilizce komut eşlemesi** |
| **Deneysel** (mantık sahte bileşenlerle sınandı; gerçek cihazda denenmedi) | HOLO el takibi, telefona ses (PC/Telefon/İkisi), ESP32 (durum ışıkları, mesafe, engel sensörü, joystick), oyun modu, Unity köprüsü, Edge insansı ses, ekran/fare kontrolü, İngilizce modda yapay zekâ ile çeviri (anahtara bağlı; kalite dene-gör) |

## Neler yapar?

| Alan | Özet |
|---|---|
| **Doğal dil** | Komutu aynen yazman gerekmez; serbest cümle gerçek komuta çevrilir (Gemini → Groq → Ollama sırasıyla). |
| **Ajanlar** | Araştırma, web (Playwright), ekran (bakıp tıklar/yazar), dosya (düzenler, geri alır, **hiçbir şeyi silmez**). |
| **Otonom görev yöneticisi** | `hedef <büyük iş>` → 2-6 aşamaya böler, her aşamayı yapar, sonucu doğrular, olmazsa durur ve raporlar. |
| **Hafıza** | Sohbet hafızası, öğrenme defteri, hafıza düzenleyici (konu/önem/çelişki/temizlik). Hiçbir şey kendiliğinden silinmez; arşive taşınır. |
| **Yetki ve güvenlik** | Her komut 0-4 arası risk seviyesine ayrılır; yüksek riskli işlemler onay ister, öncesinde otomatik geri alma noktası alınır. |
| **Test laboratuvarı** | `testleri çalıştır` → güncel kodu izole bir klasörde sınar, bozulan özelliği bildirir. |
| **Hata Odası** | Bir hata çıkınca 3 yapay zekâ nedenini bulup rapor yazar; **sen onaylamadan hiçbir şey değişmez**. |
| **Mobil Jarvis** | Her kullanıcının kendi PC'sinde, kendi rastgele anahtarıyla çalışır (ortak sunucu yok). Telefondan sohbet, PC ekranını izleme, sanal fare/klavye, dosya gezgini, pano, kamera… (varsayılan kapalı izinlerle). |
| **Ses** | Windows sesi ya da isteğe bağlı nöral (Edge) insansı ses; sesle komut. |
| **İngilizce mod** | `speak english` → cevaplar, ses, mikrofon, telefon sayfası ve yardım merkezi İngilizce olur; İngilizce komutlar anlaşılır. `türkçe konuş` ile geri dönülür. |
| **Hatırlatıcı / rutin / takvim** | "yarın 17:30'da su iç diye hatırlat", "her sabah 9'da…", rutinler, sabah özeti. |
| **Sohbet / komut ayrımı** | "napıyon", "dün dosyayı sildim" gibi günlük cümleler komut sanılmaz; Jarvis sohbet eder. Emirler ("dosyayı sil") aynen çalışır, riskliler yine onay ister. |
| **İsteğe bağlı eklentiler** | Unity köprüsü ve odaları, ESP32 donanım köprüsü, Android (adb) araçları. |

## Gereksinimler

- **Windows 10/11** (ses, ekran kontrolü ve bazı PC araçları Windows'a özgüdür; çekirdek Linux/macOS'ta açılabilir ama tam test edilmedi)
- **Python 3.10 veya üzeri** ([python.org](https://www.python.org/downloads/), kurarken *Add to PATH* kutusunu işaretle; geliştirme sırasında yalnızca Python 3.13 ile denendi)
- İnternet (kurulum + bulut modeller için)
- Yapay zekâ erişimi (ayrıntı: [API anahtarları](#api-anahtarları-gemini-groq)): **Gemini anahtarı önerilir**; Groq ve Ollama isteğe bağlıdır.

## Kurulum

```bat
git clone https://github.com/NooxTR/Jarvis-Ultimate.git
cd Jarvis-Ultimate
KURULUM.bat
```

`KURULUM.bat` önce Python'u kontrol eder (yoksa `winget` ile kurmayı **sorar**), sonra `kurulum.py`'yi çalıştırır.
**Size sormadan hiçbir şey indirilmez:** kurucu eksik paketleri gruplar halinde (temel · ses · web · ekran · qr) neden gerektiklerini ve
yaklaşık boyutlarını yazarak listeler, her grup için ayrı onay ister. Yalnızca resmi paket kaynağı PyPI'dan indirir, yönetici yetkisi kullanmaz,
Web ajanı için Chromium'u (~150 MB) ayrıca sorar. Reddettiğiniz grubun özelliği kapalı kalır; Jarvis yine açılır.

```bat
python kurulum.py                  :: gruplar halinde sorarak kurar
python kurulum.py --liste          :: yalnızca durumu gösterir, hiçbir şey kurmaz
python kurulum.py --grup ses,web   :: yalnızca bu grupları sorar
python kurulum.py --dene           :: ne yapacağını yazar, hiçbir şey çalıştırmaz
python kurulum.py --evet           :: sormadan hepsini kurar (otomasyon için)
```

Jarvis açıkken de: `kurulum` (eksikleri listeler) · `kurulum başlat` (kurulum penceresini açar; onayı orada verirsiniz).
Rapor: `%USERPROFILE%\.jarvis\kurulum_raporu.txt`. Arduino IDE ve ESP32 kart paketi/IR kütüphanesi (`IRremoteESP8266`) bu araçla kurulamaz; bkz. `esp32/BAGLANTI.txt`.

Kurulumu doğrula:

```bat
python jarvis.py --kontrol
```

## API anahtarları (Gemini, Groq)

**Anahtar şart mı?** Hayır, ama çoğu "akıllı" özellik için en az biri gerekir. Anahtarsız da çalışan şeyler: saat, uygulama/site açma,
not, hatırlatıcı, rutin, dosya düzenleme, güvenlik, hafıza düzenleyici, test lab, telefon sayfası, ses.
Serbest cümleleri anlama, araştırma/ekran/web ajanları, toplantı odaları ve Hata Odası ise bir yapay zekâ ister.

| Anahtar | Ne işe yarar | Zorunlu mu? | Nereden alınır |
|---|---|---|---|
| **Gemini** (`AIza...`) | Serbest cümleyi komuta çevirir, ajanlar, ekrana bakma, odalarda "Usta" (karar veren) | **Önerilir** (Ollama yoksa pratikte gerekir) | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |
| **Groq** (`gsk_...`) | Gemini'nin sınırı dolunca yedek; Tasarım/Unity/Hata odalarında "Mimar" | İsteğe bağlı | [console.groq.com](https://console.groq.com/) |
| **Ollama** (anahtar yok) | Tamamen yerel model (`qwen3:14b`); odalarda "Kıvılcım", son yedek | İsteğe bağlı | [ollama.com](https://ollama.com/) |
| **Figma** (`figd_...`) | Yalnızca senin verdiğin Figma çerçevesini okur | İsteğe bağlı | Figma → Settings → Personal access tokens |

Her iki ücretsiz hizmetin de kullanım sınırları vardır; güncel kotalar için kendi sitelerine bak. Jarvis sınır dolunca sıradaki sağlayıcıya geçer
(Gemini → Groq → yerel Ollama) ve sınıra takılanı kısa süre dinlendirir.

### Nasıl eklenir?

Jarvis açıkken komut satırına yaz (en kolayı):

```
gemini key AIzaSy...ANAHTARIN
groq key gsk_...ANAHTARIN
figma key figd_...ANAHTARIN
```

Alternatifler (hangisi işine gelirse):

- **Ortam değişkeni:** `GEMINI_API_KEY`, `GROQ_API_KEY`, `FIGMA_TOKEN`
- **Dosya:** `%USERPROFILE%\.jarvis\gemini_key.txt`, `groq_key.txt`, `figma_key.txt` (içinde yalnızca anahtar)
- **Kurulumdan önce:** proje klasörüne `gemini_key.txt` koy; `KURULUM.bat` onu `.jarvis` klasörüne taşır ve klasörden siler
- **Groq/Figma:** Tasarım ya da Unity odasındaki **Anahtarlar** kutusuna da yapıştırabilirsin

Kontrol ve yönetim:

```
gemini durum      → anahtar var mı (yalnızca ilk/son harfler gösterilir)
groq durum        → Groq anahtarı var mı, kullanılan model, bugünkü Gemini çağrı sayısı
gemini key sil    → Gemini'yi kapatır
groq sil | figma sil → ilgili anahtarı siler
kota              → bugün hangi modelden kaç çağrı yapıldı
figma gemini limit 20   → odalardaki günlük Gemini çağrı sınırı
```

**Güvenlik:** Anahtarlar kodun içinde değildir; yalnızca senin bilgisayarında saklanır ve yedeklere girmez.
Anahtarını GitHub'a, ekran görüntüsüne veya sohbete yapıştırma. Yanlışlıkla paylaştıysan ilgili sitede anahtarı silip yenisini üret.
Bulut anahtarı kullandığında yazdığın metin o hizmete (Google/Groq) gider; tamamen yerel çalışmak istersen anahtar girme, yalnızca Ollama kullan.

## Başlatma

Her gün `BASLAT.bat` dosyasına çift tıkla (ya da `python jarvis.py`).

Bayraklar: `--no-voice` (ses kapalı) · `--no-intro` (açılış animasyonu yok) · `--kontrol` (kurulum denetimi)

## İlk 10 dakika

1. **Anahtarını ekle** ([ayrıntılar](#api-anahtarları-gemini-groq)):
   ```
   gemini key AIza...
   groq key gsk_...          (isteğe bağlı)
   ```
2. **Yardım merkezi:** `yardım` yaz → tüm komutlar kategorilere ayrılmış olarak listelenir.
3. **Kendini kontrol ettir:** `kendini kontrol et` → internet, anahtarlar, Ollama, disk, parça dosyaları.
4. **Deneme komutları:**
   - `saat kaç` · `hava durumu` · `youtube aç`
   - `kısaca anlat kuantum bilgisayarlar` → cevap + "kaydedeyim mi?"
   - `görev python asyncio için kısa bir rehber araştır`
   - `yarın 17:30'da su iç diye hatırlat`
   - `indirilenleri düzenle` (dosya ajanı; hiçbir şey silmez, `son dosya işlemini geri al` ile geri alınır)
   - `ekranıma bak` (yerel görüntü modeli ya da izninle Gemini)
5. **Sana en uygun yerel modeli seç** (Ollama varsa): `ajan model qwen3:14b`

## Telefondan kullanım (Mobil Jarvis)

> **Herkesin anahtarı ve sunucusu kendine özeldir.** Merkezi bir Jarvis sunucusu yoktur: telefon sayfasını **senin bilgisayarın** sunar
> (varsayılan port `8780`; değiştirmek için `JARVIS_PHONE_PORT`). Anahtar, ilk çalıştırmada senin bilgisayarında **rastgele üretilir**
> ve yalnızca senin `%USERPROFILE%\.jarvis` klasöründe durur; bu depoda herkes için ortak bir anahtar ya da adres yoktur.
> Adresin (yerel IP ya da kendi Tailscale adın) ve ntfy konu adın da sana özeldir. Anahtarını kimseyle paylaşma; paylaştıysan
> `%USERPROFILE%\.jarvis\phone_token.txt` dosyasını sil, Jarvis'i yeniden başlat (yeni anahtar üretilir), `mobil jarvis` ile al ve telefonda yeniden gir.

1. PC'de `mobil jarvis` yaz → telefonda açacağın adres ve **anahtar** verilir. (Telefon ve PC aynı Wi-Fi'de olmalı.)
2. Telefonun tarayıcısında adresi aç, anahtarı gir; ana ekrana ekleyebilirsin.
3. Sekmeler: Sohbet · PC · Unity · ESP32 · Paylaş · Ayar …
4. **Mikrofon, konum ve sayfa bildirimi** tarayıcılarda yalnızca HTTPS'te çalışır. Ücretsiz [Tailscale](https://tailscale.com/)
   ile HTTPS için `mobil https` yaz, adımları izle. Düz HTTP'de anahtar şifresiz gider: ortak Wi-Fi'de kullanma; HTTPS'i kurduktan sonra `mobil sadece https` ile düz HTTP'yi kapat.
5. **Uygulama kapalıyken bildirim** için [ntfy](https://ntfy.sh/): `telefon bildirimi kur` (varsayılan kapalı; rastgele konu adı üretilir).

### Telefon izinleri (hepsi varsayılan KAPALI, yalnızca PC'den açılır)

| Komut | Ne açılır |
|---|---|
| `mobil ekran aç` | PC ekranını canlı izleme |
| `mobil kamera aç` | PC kamerası |
| `mobil dosyalar aç` | Dosya gezgini (anahtar/şifre benzeri dosyalar ve `.jarvis` verilmez) |
| `mobil kontrol aç [dk]` | Sanal fare ve klavye — **süreli** (varsayılan 10 dk), süre bitince kendiliğinden kapanır |
| `mobil izinler` | Hangi izin açık, görürsün |

Telefon bunları kendi başına **açamaz**, yalnızca kapatabilir. Anahtar çalınsa bile izinler PC'den onaylanmadan açılmaz.

### Telefondan ses (deneysel)

Jarvis'in sesi bilgisayardan, telefondan ya da ikisinden çıkabilir: `ses telefona` · `ses bilgisayara` · `ses ikisine` · `ses hedefi`.
Telefon sayfasında sağ altta bir çubuk belirir: 🔊 hedefi değiştirir (PC · TEL · İKİ), ⏹ susturur, 🔁 son cevabı telefondan okur.
Tarayıcılar kullanıcı dokunmadan ses çaldırmadığı için telefonda 🔊'e **bir kez dokunup sesi etkinleştirmen** gerekir. Sayfa kapalıysa, ses etkin değilse
ya da üretim başarısız olursa bilgisayar konuşmaya devam eder. Telefona ses için `edge-tts` ve internet gerekir.

## El hareketiyle kontrol (HOLO, deneysel)

Telefonda `mobil hareket` de (ya da telefon sayfasındaki ✋ **HOLO** düğmesine bas): telefon kamerası açılır, **elini kameraya gösterirsin** ve Jarvis'i havada kontrol edersin — Iron Man tarzı holografik arayüz.

- 👌 **OK jesti** → menüyü açar: Jarvis komutları (saat, hava, sistem…), **UYGULAMALAR** (Chrome, Spotify, Discord, Steam… ya da istediğin uygulama adı), PC FARE, ayarlar. İşaret parmağını bir karenin üstünde ~1 sn tut → seçilir.
- ☝️ **PC fare modu:** işaret parmağın bilgisayarın imleci olur, parmağı 1 sn sabit tutarsan tıklar; ✌️ **iki parmak** 0,7 sn sabit = **çift tık**; 🤟 **üç parmak** (işaret+orta+yüzük) 0,7 sn sabit = **sağ tık**; **yumruk** + yukarı/aşağı sayfayı kaydırır. Bunun için bilgisayarda önce `mobil kontrol aç` demen gerekir (süreli, süre bitince kapanır; fareyi sol üst köşeye götürürsen anında durur).
- Ortadaki 3B sahne: tek yumrukla nesneyi tut/taşı, iki el ile döndür/büyüt.
- Komut karoları ve yazılan komutlar Jarvis'in normal komut yolundan geçer; yani **güvenlik seviyeleri ve onaylar aynen geçerlidir**.
- `mobil hareket durum` / `mobil hareket kapat` komutları da vardır.

**Dürüst sınırlar:** Kamera tarayıcıda yalnızca **HTTPS** (ör. Tailscale `https://` adresi) üzerinde açılır; el takibi (MediaPipe) ve 3B (three.js) kütüphaneleri internetten (CDN) yüklenir. Mantık sahte el/kamera ile 40+ kontrolle sınandı; **gerçek telefonda gerçek el takibi denenmedi** — jest eşikleri sende ayar isteyebilir. Işık iyiyse ve el kadrajın ortasındaysa en iyi çalışır.

## Güvenlik modeli

- Her komut bir **risk seviyesine** ayrılır: `0` güvenli · `1` düşük · `2` orta · `3` yüksek (silme, kapatma, sistem ayarı,
  kod değiştirme, mesaj gönderme, adb) · `4` kritik (biçimlendirme gibi).
- 3 ve üstü **önce sorar** (`onayla` / `vazgeç`, 90 sn). Kritik işlemlerde ekrandaki kodla `onayla <kod>` gerekir.
- Telefondan gelen yüksek riskli komutlar **her modda** onay ister; kritik olanlar telefondan hiç yapılamaz.
- Yüksek riskli işlemlerden önce otomatik **geri alma noktası** alınır: `noktalar` · `nokta oluştur` · `noktaya dön son`.
- Her işlem öncesi/sonrası kaydedilir (`güvenlik kayıt`); anahtar/şifre benzeri değerler maskelenir.
- Modlar: `güvenlik mod standart|sıkı|gevşek` · bir komutun seviyesini görmek için `güvenlik seviye <komut>` (çalıştırmaz).
- **Hiçbir şey kendiliğinden silinmez.** Temizlik ve çelişki çözümü arşive taşır; silmek yalnızca sende (`nokta sil <no> onay`).
- Telefon sunucusu yalnızca yerel ağ / loopback / Tailscale adreslerinden gelen isteklere yanıt verir (düz HTTP şifresizdir; aşağıya bak).
- Riskli işlemler anahtar kelimeyle sınıflandığı için **kusursuz değildir**; kılık değiştirmiş bir komut atlanabilir.
  Hassas bir bilgisayarda önce `güvenlik mod sıkı` kullan.

### ⚠️ Güvenlik izleyicisi antivirüs değildir

`güvenlik taraması`, Safe mod ve saldırı/izleme özellikleri (`parcalar/020_guvenlik.py`) **eşik tabanlı basit sezgisel kontrollerdir**
(ör. ani bağlantı/CPU artışı, şüpheli süreç adı, açık port). Bunlar gerçek bir **antivirüsün, güvenlik duvarının ya da profesyonel
DDoS korumasının yerini tutmaz**; zararlı yazılımı yakalamayı, saldırıyı engellemeyi veya yokluğunu garanti etmez; yanlış alarm
verebilir, gerçek bir tehdidi kaçırabilir. Windows Güvenlik (Defender) / güvenlik duvarını ve güncellemeleri açık tut; Jarvis'in
uyarılarını yalnızca ek bir ipucu olarak değerlendir.

### Mobil bağlantı şifrelemesi (HTTP / HTTPS)

- `mobil jarvis` adresi varsayılan olarak **düz HTTP**'dir. Anahtar (`X-Key`) ve içerik şifrelenmeden gider; aynı ağdaki biri trafiği
  dinleyebiliyorsa anahtarı ele geçirebilir. Bu yüzden **ortak / halka açık Wi-Fi'de düz HTTP kullanma**.
- Doğrulama (anahtar), yanlış denemede kilit ve yalnızca yerel ağ/loopback/Tailscale adreslerinden erişim yine de geçerlidir; ancak bunlar şifreleme değildir.
- Hassas kullanım için: `mobil https` (Tailscale ile ücretsiz HTTPS) → ardından **`mobil sadece https`** yaz; ev ağından düz HTTP
  bağlantısı kapanır, yalnızca Tailscale/HTTPS (`tailscale serve`) üzerinden bağlanılır. Geri almak: `mobil lan aç` · durum: `mobil güvenlik`.
- Jarvis'in kendisi TLS sertifikası üretmez; HTTPS Tailscale'in sertifikalarıyla sağlanır.

## Oyun modu (deneysel)

Jarvis ekrana bakıp fare ve klavyeyle **yavaş / sıra tabanlı** oyunları oynayabilir (satranç, kart, menü ağırlıklı yönetim oyunları…).

```
oyun oyna: açık olan satranç oyununda beyazla oyna     (oyun penceresi ekranda açık olsun)
oyun hızı 5          → adımlar arası en az 5 sn
oyun adım 60         → en çok 60 adım (üst sınır 300; 30 dakikada da durur)
oyun durum
```

- İlk kullanımda bir kez **onay** ister: çevrimiçi/rekabetçi oyunlarda otomatik oynatma oyunun kurallarına aykırı olabilir ve hesabın kapatılmasına yol açabilir. Yalnızca tek kişilik/çevrimdışı ya da izin verilen oyunlarda kullan.
- Her hamle için bir yapay zekâ çağrısı yapılır; **hızlı refleks gerektiren oyunlar için uygun değildir**.
- Model, durumu kendi yazdığı kısa bir "not" ile hatırlar; yürümek gibi işler için tuşu basılı tutabilir (en çok 5 sn).
- Durdurmak için fareyi **sol üst köşeye** götür ya da Görev Merkezi'nden Durdur'a bas.
- Gemini sınırı dolunca ekran görüntüleri **Groq**'a gider (`qwen/qwen3.8-27b`); bunun için ayrı bir onay sorulur ve ücretsiz plan sınırı yüzünden adımlar arası en az 30 sn beklenir. Groq'ta isabet düşük olabilir; bu yol gerçek bir oyunda denenmedi.
- **Ollama'sız çalışmak için:** `ajan ollama kapat` → ajanlar önce Gemini, sınırı dolunca Groq kullanır (geri açmak: `ajan ollama ac`).

## Hafıza, hedefler ve testler

```
hafıza düzenle          → konuya göre grupla, önem sırala
hafıza çelişki          → eski/yeni bilgi çelişkilerini bul (derin: yapay zekâyla)
hafıza temizlik         → gereksizleri ÖNERİR; "hafıza temizlik uygula" arşive taşır
hafıza geri getir <no>  → arşivden geri al

hedef <büyük iş>        → plan çıkar, onay iste, aşama aşama yap, doğrula
hedef durum | devam | tekrar <aşama> | iptal | sonuç

testleri çalıştır       → izole ortamda modül/bağlantı/hafıza/komut testleri
test lab durum          → son sonuç; "BOZULAN ÖZELLİK" varsa önceki başarılı testin artık başarısız olduğunu gösterir
```

Veriler `%USERPROFILE%\.jarvis` altında tutulur (hafıza, günlükler, yedekler, hedef raporları).

## Sohbet mi, komut mu?

Jarvis her cümlenin **emir mi, anlatı mı** olduğuna bakar (`parcalar/121_konusma_korumasi.py`). Anlatı/sohbet ("bugün çok yorgunum", "dün mesajı sildim ama")
yazım hatası düzeltmesine, anahtar kelime eşleşmesine ve onay sorularına girmez; doğrudan sohbete gider. 2400 cümlelik denemede komutların hiçbiri yanlışlıkla
sohbet sayılmadı; yine de sezgiseldir, yanlış anladığı bir cümle olursa `parcalar/121_konusma_korumasi.py` kurallarına eklenebilir.

## Ses

```
ses kadın | ses erkek       ses hızı 10      ses perdesi -5      ses samimi | resmi
sus | sustur                konuşmayı hemen keser (PC ve telefon)
sesi artır | sesi kıs | sessize al | sonraki şarkı | önceki şarkı | şarkıyı duraklat    (bilgisayar ses/medya tuşları)
insansı ses kur             (pip install edge-tts; internet gerekir; yoksa Windows sesine düşer)
otomatik ses | otomatik ses aç | otomatik ses kapat    (BASLAT.bat ile açılışta ses sayfası kendiliğinden açılsın mı; varsayılan: açık)
```

BASLAT.bat ile açılışta ses sayfası (Chrome uygulama penceresi) kendiliğinden açılır; "SESİ BAŞLAT"a basmanız gerekmez, boş Enter de bu sayfadan dinler. Mikrofon izni sorarsa bir kez "İzin ver" demeniz yeter. Kapatmak: `otomatik ses kapat` (ayar: `~/.jarvis/oto_ses.json`).

## İngilizce mod (Speak English)

```
speak english | english mode | ingilizce konuş      →  Jarvis İngilizceye geçer (seçim kalıcıdır)
türkçe konuş | speak turkish                          →  Türkçeye döner
dil durum | language status                           →  hangi dil açık, çeviri önbelleği ve anahtar durumu
```

İngilizce modda **her şey** İngilizce olur: yazılı ve sesli cevaplar (İngilizce nöral ses `en-GB-RyanNeural` / `SoniaNeural`), mikrofon dili (en-US),
yapay zekâ talimatları ("English, sir"), telefon sayfası etiketleri (sayfa dil değişince kendiliğinden yenilenir), yardım merkezi, durum etiketleri ve İngilizce Wikipedia.
İngilizce komutlar Türkçe karşılıklarına eşlenir: `what time is it`, `open chrome`, `volume up`, `take a note: buy milk`, `set a timer for 5 minutes`,
`remind me in 10 minutes to call mom`, `12 times 5`, `take a screenshot`, `lock the computer`, `mute`, `next song`… (200 kadar kalıp: `parcalar/163_dil_tablo.py`).
Tanınmayan serbest İngilizce cümleler doğal dil yönlendiriciye, o da bir komut bulamazsa sohbete gider. Türkçe komutlar İngilizce modda da çalışmaya devam eder.

**Nasıl çalışır ve sınırı nedir?** Komut işleyicilerin hepsi Türkçe kalır; İngilizce mod bir çeviri katmanıdır:

1. Elle yazılmış tablo (~320 çeviri kalıbı, internetsiz çalışır): en sık cevaplar, kişilik cevapları, hata/onay mesajları.
2. Tabloda olmayan Türkçe cevaplar **Gemini veya Groq anahtarınız varsa** İngilizceye çevrilir ve `~/.jarvis/ceviri_onbellek.json` içinde saklanır (aynı cümle ikinci kez çevrilmez).
3. **Anahtar yoksa** tabloda olmayan cevaplar Türkçe kalır; Jarvis bunu ilk geçişte söyler. Çeviri 14 saniyede gelmezse cevap Türkçe gösterilir, çeviri arka planda önbelleğe yazılır.

Bilinmesi gerekenler: konsoldaki tanı/günlük satırları Türkçe kalır; yardım merkezindeki komut örnekleri Türkçe gösterilir (açıklamaları çevrilir); Windows yedek sesi
(`pyttsx3`/SAPI) İngilizce metni kendi diliyle okuyabilir, en iyi sonuç için `insansı ses kur` ile Edge sesi kurun. Ultron modu ayrı bir moddur (kendi İngilizcesi vardır).

## İsteğe bağlı: Unity, ESP32, Android

Bunların hiçbiri çekirdek için gerekli değildir; kullanmıyorsan hiçbir şey yapma.

- **Unity** (`unity/JarvisKopru.cs`): `unity kur "C:\Projeler\OyunuM"` ile projenin `Assets/Editor` klasörüne kopyalanır.
  Robotlar JSON "sahne tarifi" yazar, köprü yalnızca `127.0.0.1`'de dinler, anahtar ister, Play modunu reddeder.
  Komutlar: `unity` · `unity sahne` · `unity iyileştir` · `unity script <istek>` · `unity plan <büyük istek>`
- **ESP32** (`esp32/`): `esp32 kurulum` ile anahtarla doldurulmuş Arduino kodu hazırlanır. Wi-Fi adı/şifresini ve
  bağlantı şemasını `esp32/BAGLANTI.txt` anlatır. Tuş/joystick/mesafe/engel sensörü → komut eşlemesi yapılabilir (`esp32 eşle <olay> <komut>`).
  **Durum ışıkları:** Jarvis düşünürken sarı LED yanıp söner, cevap gelince yeşil, hatada kırmızı yanar (`esp32 ışık aç|kapat`).
  **Bağlantı ışıkları (yazılım 1.1):** sarı yanıp söner = Wi-Fi aranıyor · sarı SABİT + kısa bip = Wi-Fi tamam ama Jarvis'e henüz ulaşılmadı · yeşil SABİT + çift bip = Jarvis'e ulaşıldı · kırmızı yanıp söner = Wi-Fi var ama Jarvis'e ulaşılamıyor.
  Kart bağlanmıyorsa `esp32 tanı` yazın: köprü açık mı, IP/port doğru mu, karttan hiç istek geldi mi (güvenlik duvarı, eski kod, farklı ağ) söyler; hiçbir şeyi kendisi değiştirmez, güvenlik duvarı komutunu yalnızca önerir.
  Hazır eşlemeler: joystick 1 = ses/şarkı, buton 1 = sabah özeti, buton 2 uzun basma = sustur, engel sensörü (el sallama) = şarkıyı duraklat.
  Not: IR engel sensörü (FC-51/MH-B) kumanda öğrenip gönderemez; TV kumandası için VS1838B alıcı + IR verici LED gerekir.
- **Android (adb)**: `adb eslestir 192.168.1.X:PORT KOD` · `adb baglan 192.168.1.X:PORT`

## Mimari (katkı vermek isteyenler için)

`jarvis.py` küçük bir başlatıcıdır; `parcalar/` içindeki `NNN_ad.py` dosyalarını **sırayla, tek bir ortak ad alanında** çalıştırır.
Her parça öncekilerin tanımladığı işlevleri kullanabilir. Dokunmadan bırakılabilen parçalar için kancalar
`if "ad" in globals()` ile kontrol edilir.

| Aralık | İçerik |
|---|---|
| 010-050 | Çekirdek, güvenlik, PC araçları, adb, ses girişi |
| 060-100 | Not/web/Telegram, yerel yapay zekâ, yardım merkezi, tema, ajan |
| 110-138 | Beyin, ajanlar, toplantı odaları, komut motoru, Hata Odası, Unity zekâsı |
| 140-144 | Komut işleme, **yetki/güvenlik (141)**, **hafıza düzenleyici (142)**, **görev yöneticisi (143)**, **test lab (144)** |
| 121 | Sohbet/komut koruması (`sohbet_mi`) |
| 150-161 | Ana döngü, mobil sayfa/kontrol, telefon köprüsü (`main()` 160'tadır), telefona ses (161) |
| 162-164 | **Dil motoru** (162: `speak english`, çeviri ve önbellek), tablolar (163: cevap kalıpları, İngilizce komut eşlemesi), sayfa/yardım çevirisi (164) |
| 168 | **Açılışta otomatik ses sayfası** (`otomatik ses aç/kapat`) |

Ayrıca kökte `kurulum.py` (bağımlılık kurucusu) ve `tools/sizinti_tara.py` (yayın öncesi sızıntı taraması) bulunur.

Yeni parça eklemek: `parcalar/145_benim_parcam.py` oluştur → yeniden başlat → `testleri çalıştır`.

## Bilinen sınırlar

- Gerçek Windows, telefon, HTTPS/Tailscale ve gerçek ntfy üzerinde kapsamlı sınama yapılmadı; testler çoğunlukla sahte bileşenlerle koştu.
- Edge insansı ses yalnızca sahte bileşenle denendi (`edge-tts` + internet gerekir).
- Sanal fare/klavye ve Gemini ile "şuraya tıkla" yalnızca sahte `pyautogui` ile denendi.
- UAC / kilit ekranı gibi güvenli masaüstleri kontrol edilemez.
- Gerçek Ollama/Gemini ile plan ve doğrulama kalitesi değişkendir; sonuçları kontrol et.
- `JarvisKopru.cs` (v3) gerçek bir Unity'de derlenmedi; Arduino taslağı derlenmedi.
- Risk sınıflandırması anahtar kelime tabanlıdır (yukarıya bak).
- Sohbet/komut ayrımı sezgiseldir; nadir cümlelerde yanılabilir.
- Telefona ses, ESP32 ışıkları, mesafe/engel sensörü ve HOLO gerçek cihazda denenmedi.
- Bağımlılık kurucusu `pip`'in gerçek indirmesiyle denenmedi (planlama, onay ve rapor mantığı sınandı).

## Sorun giderme

| Sorun | Çözüm |
|---|---|
| `python bulunamadı` | python.org'dan kur, *Add to PATH* işaretli olsun, `KURULUM.bat`'ı tekrar çalıştır |
| Eksik paket uyarısı | `python jarvis.py --kontrol` eksikleri listeler |
| Yapay zekâ cevap vermiyor | `kota` (kullanım), `gemini durum` (anahtar var mı), `kendini kontrol et` |
| Telefon bağlanamıyor | Aynı ağda mı? Windows güvenlik duvarında Jarvis'in portuna izin ver; adres/anahtarı `mobil jarvis` ile yeniden al |
| Mikrofon/konum telefonda çalışmıyor | HTTPS gerekir → `mobil https` |
| Bir şey bozuldu | `testleri çalıştır`, sonra `noktalar` → `noktaya dön <no>` |

## Gizlilik

- Yayın öncesi `python tools/sizinti_tara.py` anahtar, e-posta, telefon, özel IP/MAC, yerel kullanıcı yolu ve istenmeyen dosyaları arar (kendi adını `--isim` ile de verebilirsin). Fork'unu yayınlamadan önce çalıştır.
- Anahtarlar ve veriler yalnızca senin bilgisayarında (`%USERPROFILE%\.jarvis`) durur; bu depoya **hiçbir anahtar/kişisel veri konmamıştır**.
- Bulut modeller (Gemini/Groq) kullandığında yazdığın metin o hizmetlere gider. Ekran görüntüsü Google'a **yalnızca izin verdiğinde** gönderilir (her seferinde sorar).
- Tamamen yerel çalışmak için yalnızca Ollama kullan.

## Katkı ve lisans

Hata bildirimleri ve çekme istekleri (PR) açıktır. Bir PR göndermeden önce `testleri çalıştır` komutunun sonucunu ekle.
Lisans: [MIT](LICENSE).

---

## English

Tam İngilizce sürüm: **[README.en.md](README.en.md)** · Full English version: **[README.en.md](README.en.md)**
