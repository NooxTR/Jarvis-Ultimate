#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
J.A.R.V.I.S bağımlılık kurucusu  /  dependency installer
--------------------------------------------------------
Jarvis çekirdeği yalnızca Python standart kütüphanesiyle çalışır; aşağıdaki paketler özelliklerin tamamını açar.
Bu betik SİZE SORMADAN HİÇBİR ŞEY İNDİRMEZ: önce neyin neden kurulacağını gösterir, her grup için onay ister.

  python kurulum.py               gruplar halinde sorarak kurar
  python kurulum.py --liste       yalnızca durumu gösterir, hiçbir şey kurmaz
  python kurulum.py --grup ses,web    yalnızca bu grupları sorar
  python kurulum.py --evet        sormadan hepsini kurar (planı yine de yazar; otomasyon içindir)
  python kurulum.py --dene        ne yapacağını yazar, hiçbir şey çalıştırmaz

Yalnızca resmi paket kaynağı PyPI'dan (pip) paket indirilir; yönetici/sudo yetkisi kullanılmaz.
Rapor:  ~/.jarvis/kurulum_raporu.txt
"""
import importlib.util
import os
import platform
import subprocess
import sys
import time

WINDOWS = platform.system() == "Windows"

# (grup, açıklama, [(pip_adı, import_adı, ne_için, yalnız_windows)], yaklaşık_boyut)
GRUPLAR = [
    ("temel", "Önerilen çekirdek: sistem izleme, ekran görüntüsü, kamera/QR altyapısı", 60,
     [("psutil>=5.9", "psutil", "Güvenlik izleyici, sistem durumu", False),
      ("numpy>=1.24", "numpy", "Kamera, görüntü işleme", False),
      ("opencv-python>=4.8", "cv2", "Kamera, QR okuma", False),
      ("pillow>=10.0", "PIL", "Ekran görüntüsü", False),
      ("pyautogui>=0.9.54", "pyautogui", "Ekran ajanı: fare/klavye", False)]),
    ("ses", "Doğal ses ve mikrofonla komut", 25,
     [("edge-tts>=6.1", "edge_tts", "İnsansı (nöral) Jarvis sesi + telefona ses", False),
      ("SpeechRecognition>=3.10", "speech_recognition", "Mikrofonla komut", False),
      ("sounddevice>=0.4.6", "sounddevice", "Sesli not / PyAudio'suz mikrofon", False),
      ("pyttsx3>=2.90", "pyttsx3", "İnternetsiz yedek ses", False),
      ("PyAudio>=0.2.13", "pyaudio", "Doğrudan mikrofon (Windows'ta bazen derleme ister; olmazsa sounddevice yeter)", False)]),
    ("web", "Web ajanı ve araştırma", 40,
     [("ddgs>=9.0", "ddgs", "Ajan: web arama", False),
      ("trafilatura>=1.8", "trafilatura", "Ajan: sayfa metni çıkarma", False),
      ("playwright>=1.40", "playwright", "Web ajanı: tarayıcı kontrolü", False)]),
    ("ekran", "Windows pencere öğelerini okuma (ekran ajanı için isteğe bağlı)", 10,
     [("pywinauto>=0.6.8", "pywinauto", "Pencere öğeleri", True)]),
    ("qr", "QR kod üretme / okuma", 5,
     [("qrcode>=7.4", "qrcode", "QR üret", False),
      ("pyzbar>=0.1.9", "pyzbar", "QR oku (Windows'ta ek DLL gerekebilir)", False)]),
]
TARAYICI_MB = 150     # playwright chromium


def var_mi(modul):
    try:
        return importlib.util.find_spec(modul) is not None
    except Exception:
        return False


def chromium_var():
    yollar = []
    if WINDOWS:
        yollar.append(os.path.join(os.environ.get("LOCALAPPDATA", ""), "ms-playwright"))
    yollar += [os.path.expanduser("~/.cache/ms-playwright"), os.path.expanduser("~/Library/Caches/ms-playwright")]
    return any(os.path.isdir(y) and any(n.startswith("chromium") for n in os.listdir(y)) for y in yollar if y)


def paketler(grup):
    return [p for p in grup[3] if (not p[3]) or WINDOWS]


def durum():
    """[(grup_adı, [(pip, modül, ne_için, kurulu_mu)])]"""
    return [(g[0], [(p[0], p[1], p[2], var_mi(p[1])) for p in paketler(g)]) for g in GRUPLAR]


def eksik_ozet():
    out = []
    for ad, ps in durum():
        e = [p[1] for p in ps if not p[3]]
        if e:
            out.append((ad, e))
    return out


def yaz(m=""):
    print(m, flush=True)


def evet_mi(soru, varsayilan=True, otomatik=False):
    if otomatik:
        return True
    ek = "[E/h]" if varsayilan else "[e/H]"
    while True:
        try:
            c = input(f"{soru} {ek} ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            yaz()
            return False
        if not c:
            return varsayilan
        if c in ("e", "evet", "y", "yes"):
            return True
        if c in ("h", "hayir", "hayır", "n", "no"):
            return False


def pip_kur(paket, dene=False):
    komut = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", paket]
    yaz("    $ " + " ".join(komut[:-1]) + f' "{paket}"')
    if dene:
        return True, ""
    try:
        r = subprocess.run(komut, capture_output=True, text=True, timeout=900)
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"
    if r.returncode == 0:
        return True, ""
    son = [s for s in (r.stderr or r.stdout or "").strip().splitlines() if s.strip()][-3:]
    return False, " | ".join(son)[:300]


def plan_yaz(secili):
    yaz("Kurulum planı (hepsi PyPI'dan, yönetici yetkisi gerekmez):\n")
    for g in GRUPLAR:
        if g[0] not in secili:
            continue
        ps = paketler(g)
        if not ps:
            continue
        yaz(f"■ {g[0].upper()} — {g[1]}  (≈{g[2]} MB)")
        for pip, mod, ne, _ in ps:
            yaz(f"   {'✔ kurulu ' if var_mi(mod) else '✖ eksik  '} {pip:<26} {ne}")
        yaz()
    if "web" in secili:
        yaz(f"■ TARAYICI — Web ajanı için Chromium (≈{TARAYICI_MB} MB, playwright ile): {'✔ kurulu' if chromium_var() else '✖ eksik'}\n")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    liste, evet, dene = "--liste" in argv, "--evet" in argv, "--dene" in argv
    secili = [g[0] for g in GRUPLAR]
    if "--grup" in argv:
        i = argv.index("--grup")
        if i + 1 < len(argv):
            istenen = [x.strip().lower() for x in argv[i + 1].split(",") if x.strip()]
            bilinmeyen = [x for x in istenen if x not in secili]
            if bilinmeyen:
                yaz("Bilinmeyen grup: " + ", ".join(bilinmeyen) + "  (gruplar: " + ", ".join(secili) + ")")
                return 2
            secili = istenen
    yaz("J.A.R.V.I.S bağımlılık kurucusu")
    yaz(f"Python {sys.version.split()[0]} · {platform.system()} · {sys.executable}\n")
    if sys.version_info < (3, 10):
        yaz("✖ Python 3.10 veya üstü gerekir (önerilen 3.11+). python.org adresinden güncelleyin.")
        return 1
    plan_yaz(secili)
    if liste:
        yaz("(--liste: hiçbir şey kurulmadı)")
        return 0
    rapor, hata = [], 0
    topla = False
    cikti = False
    for g in GRUPLAR:
        if g[0] not in secili:
            continue
        eksik = [p for p in paketler(g) if not var_mi(p[1])]
        if not eksik:
            rapor.append(f"{g[0]}: zaten kurulu")
            continue
        if not topla and not evet:
            c = ""
            try:
                c = input(f"■ {g[0].upper()} grubu ({len(eksik)} eksik paket, ≈{g[2]} MB) kurulsun mu?  [E]vet / [h]ayır / [t]ümü / [ç]ık: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                c = "ç"
            if c in ("ç", "c", "q"):
                yaz("Çıkıldı; hiçbir ek şey kurulmadı.")
                rapor.append("kullanıcı çıktı")
                cikti = True
                break
            if c in ("h", "hayir", "hayır", "n"):
                rapor.append(f"{g[0]}: kullanıcı reddetti")
                continue
            if c in ("t", "tumu", "tümü", "a"):
                topla = True
        for pip, mod, ne, _ in eksik:
            ok, msg = pip_kur(pip, dene)
            if ok:
                yaz(f"   ✔ {pip}")
                rapor.append(f"{pip}: kuruldu" + (" (deneme)" if dene else ""))
            else:
                hata += 1
                yaz(f"   ✖ {pip} kurulamadı: {msg}")
                if "pyaudio" in pip.lower():
                    yaz("     İpucu: PyAudio olmadan da mikrofon çalışır (sounddevice yeter); atlayabilirsiniz.")
                rapor.append(f"{pip}: HATA {msg}")
        yaz()
    if not cikti and "web" in secili and var_mi("playwright") and not chromium_var():
        if evet_mi(f"■ Web ajanı için Chromium tarayıcısı indirilsin mi? (≈{TARAYICI_MB} MB)", True, evet):
            yaz("    $ python -m playwright install chromium")
            if not dene:
                r = subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"])
                if r.returncode != 0:
                    hata += 1
                    rapor.append("chromium: HATA")
                else:
                    rapor.append("chromium: kuruldu")
        else:
            rapor.append("chromium: kullanıcı reddetti")
    yaz("\nDurum:")
    for ad, ps in durum():
        if ad not in secili:
            continue
        yaz(f"  {ad:<6} " + "  ".join(("✔" if k else "✖") + m for _, m, _, k in ps))
    yaz("\nArduino tarafı (ESP32 kullanacaksanız): Arduino IDE → ESP32 kart paketi; IR için 'IRremoteESP8266' kütüphanesi. Bunlar buradan kurulamaz, esp32/BAGLANTI.txt'ye bakın.")
    try:
        d = os.path.join(os.path.expanduser("~"), ".jarvis")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "kurulum_raporu.txt"), "w", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M") + "\n" + "\n".join(rapor) + "\n")
    except Exception:
        pass
    yaz("\n" + ("Bitti." if not hata else f"Bitti; {hata} paket kurulamadı (yukarıya bakın). Jarvis o özellikler olmadan da çalışır."))
    return 0 if not hata else 1


if __name__ == "__main__":
    raise SystemExit(main())
