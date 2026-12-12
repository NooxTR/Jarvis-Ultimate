#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
J.A.R.V.I.S başlatıcı
---------------------
Bu klasördeki  parcalar/  içindeki dosyaları (010_..., 020_... diye sırayla) tek bir program olarak yükler.
Çalıştırmak için:   python jarvis.py        (ya da BASLAT.bat'a çift tıkla)
Kontrol için:       python jarvis.py --kontrol   (eksik kurulumları listeler)
Kurulum:            python kurulum.py            (eksik kütüphaneleri SİZE SORARAK kurar)
Bayraklar:          --no-voice (ses kapalı)   --no-intro (açılış animasyonu yok)
"""
import os
import sys
import glob
import types

BASE = os.path.dirname(os.path.abspath(__file__))
PARCALAR = os.path.join(BASE, "parcalar")


def parca_dosyalari():
    return sorted(glob.glob(os.path.join(PARCALAR, "*.py")))


def yukle(name="jarvis_program", calistir=False):
    """Tüm parçaları sırayla aynı isim alanında yükler ve modülü döndürür.
    calistir=True ise program gerçekten başlar (son parçadaki  if __name__ == "__main__"  çalışır)."""
    dosyalar = parca_dosyalari()
    if not dosyalar:
        raise SystemExit("HATA: 'parcalar' klasörü bulunamadı ya da boş. ZIP'i tamamen çıkardınız mı?")
    mod = types.ModuleType(name)
    mod.__file__ = os.path.abspath(__file__)      # kısayol/yeniden başlatma bu başlatıcıyı göstersin
    sys.modules[name] = mod
    ns = mod.__dict__
    ns["__name__"] = "__main__" if calistir else name
    for f in dosyalar:
        with open(f, encoding="utf-8") as fh:
            kod = compile(fh.read(), f, "exec")    # hata mesajlarında parça dosyasının adı görünür
        exec(kod, ns)
    return mod


def kontrol():
    import importlib.util
    print("J.A.R.V.I.S kurulum kontrolü\n")
    print(f"Python: {sys.version.split()[0]}")
    bad = 0
    for f in parca_dosyalari():
        try:
            with open(f, encoding="utf-8") as fh:
                compile(fh.read(), f, "exec")
        except Exception as e:
            bad += 1
            print(f"  ✖ {os.path.basename(f)}: {e}")
    print(f"Parçalar: {len(parca_dosyalari())} dosya, {'hepsi geçerli' if not bad else str(bad) + ' hatalı'}\n")
    print("İsteğe bağlı kütüphaneler:")
    try:
        sys.path.insert(0, BASE)
        import kurulum
        for ad, ps in kurulum.durum():
            for pip, mod, ne, var in ps:
                print(f"  {'✔' if var else '✖'} {mod:<19} {ne}" + ("" if var else f"   → python kurulum.py --grup {ad}"))
    except Exception as e:
        print("  (kurulum.py okunamadı:", e, ")")
    home = os.path.expanduser("~")
    key = os.path.join(home, ".jarvis", "gemini_key.txt")
    print("\nGemini anahtarı:", "✔ kayıtlı" if os.path.exists(key) or os.environ.get("GEMINI_API_KEY") else "✖ yok  → Jarvis'e şunu yaz:  gemini key <ANAHTAR>")
    return 1 if bad else 0


if __name__ == "__main__":
    if "--kontrol" in sys.argv:
        raise SystemExit(kontrol())
    yukle(calistir=True)
