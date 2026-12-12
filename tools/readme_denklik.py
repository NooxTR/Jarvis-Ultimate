#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""README.md (Türkçe) ile README.en.md (İngilizce) aynı içeriği taşıyor mu? Başlık sayısı, kod bloğu, tablo satırı, komutlar ve bağlantılar karşılaştırılır.
Kullanım: python tools/readme_denklik.py     (fark varsa çıkış kodu 1)"""
import os, re, sys

K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def oku(ad):
    return open(os.path.join(K, ad), encoding="utf-8").read()


def ozet(s):
    kodlu = re.findall(r"```.*?```", s, re.S)
    govde = re.sub(r"```.*?```", "", s, flags=re.S)
    return {
        "başlık (##)": len(re.findall(r"^## ", govde, re.M)),
        "alt başlık (###)": len(re.findall(r"^### ", govde, re.M)),
        "kod bloğu": len(kodlu),
        "tablo satırı": len(re.findall(r"^\|", govde, re.M)),
        "madde (-)": len(re.findall(r"^\s*- ", govde, re.M)),
        "bağlantı": len(re.findall(r"\]\(http", s)),
    }


def komutlar(s):
    """Satır içi `kod` ve kod bloklarında geçen Türkçe komut/dosya adları (ASCII olmayan harf içerenler dahil değil; ortak olanlar karşılaştırılır)."""
    adaylar = {re.sub(r"[<\[][^>\]]*[>\]]", "<>", a) for a in re.findall(r"`([^`\n]{3,60})`", s)}
    adaylar = {a for a in adaylar if not re.search(r"(NNN_|145_)", a)}
    return {a for a in adaylar if re.search(r"(kurulum|esp32|mobil|ses |sus|oyun|hafıza|hedef|noktaya|testleri|kendini|gemini|groq|\.py|\.bat|\.txt|\.ino|\.cs)", a)}


def main():
    tr, en = oku("README.md"), oku("README.en.md")
    a, b = ozet(tr), ozet(en)
    kötü = 0
    print(f"{'ölçüt':<18}{'TR':>5}{'EN':>5}")
    for k in a:
        fark = abs(a[k] - b[k])
        izin = {"madde (-)": 6, "tablo satırı": 2, "bağlantı": 2, "başlık (##)": 1}.get(k, 0)   # TR'deki son "English" yönlendirme başlığı
        print(f"{k:<18}{a[k]:>5}{b[k]:>5}{'  ✖' if fark > izin else ''}")
        kötü += fark > izin
    ct, ce = komutlar(tr), komutlar(en)
    sadece_tr, sadece_en = sorted(ct - ce), sorted(ce - ct)
    if sadece_tr:
        print("\nYalnız Türkçede geçen komut/dosyalar:", ", ".join(sadece_tr[:25]))
    if sadece_en:
        print("Yalnız İngilizcede geçen komut/dosyalar:", ", ".join(sadece_en[:25]))
    kötü += (len(sadece_tr) + len(sadece_en)) > 6
    print("\n" + ("DENK ✔" if not kötü else "FARK VAR ✖"))
    return 1 if kötü else 0


if __name__ == "__main__":
    raise SystemExit(main())
