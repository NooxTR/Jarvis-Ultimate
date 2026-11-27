# J.A.R.V.I.S — Kişisel Yapay Zekâ Asistanı (Windows)

🇹🇷 Türkçe · 🇬🇧 [English](README.en.md)

Türkçe konuşan, bilgisayarında ve telefonunda çalışan, **önce soran, sonra yapan** kişisel asistan.
Komutları yazarak ya da sesle verirsin; Jarvis dosyalarını düzenler, web'de araştırır, ekranına bakar,
hatırlatıcı kurar, telefonundan kumanda edilir ve riskli işlemlerden önce **senden onay ister**.

> ⚠️ **Durum:** Kişisel projeden çıkan, topluluğa açılmış bir deneme sürümüdür. Çoğu bölüm sahte (mock) bileşenlerle
> test edildi; gerçek Windows / telefon / Tailscale / Unity ortamlarında kapsamlı sınama yapılmadı.
> Bkz. [Bilinen sınırlar](#bilinen-sınırlar). Kendi sorumluluğunda, önemli verilerinin yedeği varken dene.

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
| **Hatırlatıcı / rutin / takvim** | "yarın 17:30'da su iç diye hatırlat", "her sabah 9'da…", rutinler, sabah özeti. |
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

`KURULUM.bat` gerekli Python paketlerini (psutil, opencv-python, numpy, pyautogui, pillow, playwright, ddgs,
trafilatura, pywinauto) ve Playwright Chromium'u kurar, `%USERPROFILE%\.jarvis` klasörünü oluşturur ve eksikleri raporlar.

Sesle komut ve yedek ses motoru için isteğe bağlı paketler (KURULUM.bat kurmaz):

```bat
pip install SpeechRecognition pyaudio pyttsx3 sounddevice
```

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
   ile HTTPS için `mobil https` yaz, adımları izle.
5. **Uygulama kapalıyken bildirim** için [ntfy](https://ntfy.sh/): `mobil bildirim aç` (varsayılan kapalı; rastgele konu adı üretilir).

### Telefon izinleri (hepsi varsayılan KAPALI, yalnızca PC'den açılır)

| Komut | Ne açılır |
|---|---|
| `mobil ekran aç` | PC ekranını canlı izleme |
| `mobil kamera aç` | PC kamerası |
| `mobil dosyalar aç` | Dosya gezgini (anahtar/şifre benzeri dosyalar ve `.jarvis` verilmez) |
| `mobil kontrol aç [dk]` | Sanal fare ve klavye — **süreli** (varsayılan 10 dk), süre bitince kendiliğinden kapanır |
| `mobil izinler` | Hangi izin açık, görürsün |

Telefon bunları kendi başına **açamaz**, yalnızca kapatabilir. Anahtar çalınsa bile izinler PC'den onaylanmadan açılmaz.

## Güvenlik modeli

- Her komut bir **risk seviyesine** ayrılır: `0` güvenli · `1` düşük · `2` orta · `3` yüksek (silme, kapatma, sistem ayarı,
  kod değiştirme, mesaj gönderme, adb) · `4` kritik (biçimlendirme gibi).
- 3 ve üstü **önce sorar** (`onayla` / `vazgeç`, 90 sn). Kritik işlemlerde ekrandaki kodla `onayla <kod>` gerekir.
- Telefondan gelen yüksek riskli komutlar **her modda** onay ister; kritik olanlar telefondan hiç yapılamaz.
- Yüksek riskli işlemlerden önce otomatik **geri alma noktası** alınır: `noktalar` · `nokta oluştur` · `noktaya dön son`.
- Her işlem öncesi/sonrası kaydedilir (`güvenlik kayıt`); anahtar/şifre benzeri değerler maskelenir.
- Modlar: `güvenlik mod standart|sıkı|gevşek` · bir komutun seviyesini görmek için `güvenlik seviye <komut>` (çalıştırmaz).
- **Hiçbir şey kendiliğinden silinmez.** Temizlik ve çelişki çözümü arşive taşır; silmek yalnızca sende (`nokta sil <no> onay`).
- Telefon sunucusu yalnızca yerel ağ / loopback / Tailscale adreslerinden gelen isteklere yanıt verir.
- Riskli işlemler anahtar kelimeyle sınıflandığı için **kusursuz değildir**; kılık değiştirmiş bir komut atlanabilir.
  Hassas bir bilgisayarda önce `güvenlik mod sıkı` kullan.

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

## Ses

```
ses kadın | ses erkek       ses hızı 10      ses perdesi -5      ses samimi | resmi
insansı ses kur             (pip install edge-tts; internet gerekir; yoksa Windows sesine düşer)
```

## İsteğe bağlı: Unity, ESP32, Android

Bunların hiçbiri çekirdek için gerekli değildir; kullanmıyorsan hiçbir şey yapma.

- **Unity** (`unity/JarvisKopru.cs`): `unity kur "C:\Projeler\OyunuM"` ile projenin `Assets/Editor` klasörüne kopyalanır.
  Robotlar JSON "sahne tarifi" yazar, köprü yalnızca `127.0.0.1`'de dinler, anahtar ister, Play modunu reddeder.
  Komutlar: `unity` · `unity sahne` · `unity iyileştir` · `unity script <istek>` · `unity plan <büyük istek>`
- **ESP32** (`esp32/`): `esp32 kurulum` ile anahtarla doldurulmuş Arduino kodu hazırlanır. Wi-Fi adı/şifresini ve
  bağlantı şemasını `esp32/BAGLANTI.txt` anlatır. Tuş/joystick/IR/mesafe sensörü → komut eşlemesi yapılabilir.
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
| 150-160 | Ana döngü, mobil sayfa/kontrol, telefon köprüsü (`main()` 160'tadır) |

Yeni parça eklemek: `parcalar/145_benim_parcam.py` oluştur → yeniden başlat → `testleri çalıştır`.

## Bilinen sınırlar

- Gerçek Windows, telefon, HTTPS/Tailscale ve gerçek ntfy üzerinde kapsamlı sınama yapılmadı; testler çoğunlukla sahte bileşenlerle koştu.
- Edge insansı ses yalnızca sahte bileşenle denendi (`edge-tts` + internet gerekir).
- Sanal fare/klavye ve Gemini ile "şuraya tıkla" yalnızca sahte `pyautogui` ile denendi.
- UAC / kilit ekranı gibi güvenli masaüstleri kontrol edilemez.
- Gerçek Ollama/Gemini ile plan ve doğrulama kalitesi değişkendir; sonuçları kontrol et.
- `JarvisKopru.cs` (v3) gerçek bir Unity'de derlenmedi; Arduino taslağı derlenmedi.
- Risk sınıflandırması anahtar kelime tabanlıdır (yukarıya bak).

## Sorun giderme

| Sorun | Çözüm |
|---|---|
| `python bulunamadı` | python.org'dan kur, *Add to PATH* işaretli olsun, `KURULUM.bat`'ı tekrar çalıştır |
| Eksik paket uyarısı | `python jarvis.py --kontrol` eksikleri listeler |
| Yapay zekâ cevap vermiyor | `kota` (kullanım), `gemini anahtar` (anahtar var mı), `kendini kontrol et` |
| Telefon bağlanamıyor | Aynı ağda mı? Windows güvenlik duvarında Jarvis'in portuna izin ver; adres/anahtarı `mobil jarvis` ile yeniden al |
| Mikrofon/konum telefonda çalışmıyor | HTTPS gerekir → `mobil https` |
| Bir şey bozuldu | `testleri çalıştır`, sonra `noktalar` → `noktaya dön <no>` |

## Gizlilik

- Anahtarlar ve veriler yalnızca senin bilgisayarında (`%USERPROFILE%\.jarvis`) durur; bu depoya **hiçbir anahtar/kişisel veri konmamıştır**.
- Bulut modeller (Gemini/Groq) kullandığında yazdığın metin o hizmetlere gider. Ekran görüntüsü Google'a **yalnızca izin verdiğinde** gönderilir (her seferinde sorar).
- Tamamen yerel çalışmak için yalnızca Ollama kullan.

## Katkı ve lisans

Hata bildirimleri ve çekme istekleri (PR) açıktır. Bir PR göndermeden önce `testleri çalıştır` komutunun sonucunu ekle.
Lisans: [MIT](LICENSE).

---

## English

Tam İngilizce sürüm: **[README.en.md](README.en.md)** · Full English version: **[README.en.md](README.en.md)**
