#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Yayın öncesi kişisel veri / sır taraması   (python tools/sizinti_tara.py [klasör_ya_da_zip] [--isim ad1,ad2])
Bulursa çıkış kodu 1 verir. Yalnızca standart kütüphane kullanır; hiçbir şeyi değiştirmez, ağa çıkmaz.
Aranan: API anahtarları/token, e-posta, telefon, özel IP/MAC, yerel kullanıcı yolları, Tailscale/ntfy adresleri, JWT,
        yayına girmemesi gereken dosyalar (.env, *.key, __pycache__, *.log, kullanıcı verisi) ve --isim ile verdiğiniz sözcükler.
"""
import os, re, sys, zipfile

KOD_DISI_UZANTI = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".mp3", ".wav", ".zip", ".pyc", ".woff", ".woff2"}
YASAK_DOSYA = [r"(^|/)\.env$", r"\.key$", r"(^|/)(gemini|groq|token|ntfy)[_-]?(key|token)?\.txt$", r"__pycache__", r"\.pyc$", r"\.log$",
               r"(^|/)\.jarvis(/|$)", r"(^|/)(ayar|ayarlar|hafiza|memory|notlar|notes|esp_esleme|ogrenme)[^/]*\.json$", r"\.DS_Store$", r"Thumbs\.db$"]
# (ad, regex, izin verilen örnek/yer tutucular)
DESENLER = [
    ("Google API anahtarı", r"AIza[0-9A-Za-z_\-]{30,}", ()),
    ("Groq anahtarı", r"gsk_[0-9A-Za-z]{20,}", ()),
    ("OpenAI/benzeri sk- anahtarı", r"\bsk-[0-9A-Za-z_\-]{20,}", ()),
    ("GitHub token", r"\bgh[pousr]_[0-9A-Za-z]{30,}", ()),
    ("Slack/Telegram token", r"\bxox[abprs]-[0-9A-Za-z-]{10,}|\b\d{8,10}:[A-Za-z0-9_-]{35}\b", ()),
    ("JWT", r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", ()),
    ("Uzun gizli dizge (hex/base64 ≥40)", r"(?i)(?:key|token|secret|sifre|parola|password)\s*[:=]\s*['\"][A-Za-z0-9+/_=\-]{40,}['\"]", ()),
    ("E-posta", r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b", ("noreply@anthropic.com", "example.com", "ornek.com", "users.noreply.github.com")),
    ("Telefon numarası", r"(?<!\d)(?:\+90|0)\s?5\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?!\d)", ("0532 123 45 67", "0555 555 55 55")),
    ("Özel IP adresi", r"\b(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b", ("192.168.1.x", "192.168.x.x", "10.x.x.x", "192.168.1.100", "192.168.1.50", "10.255.255.255", "10.0.0.0", "172.31.255.255")),
    ("Tailscale CGNAT IP", r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b", ("100.x.y.z", "100.64.0.1", "100.64.0.0", "100.127.255.255")),
    ("MAC adresi", r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b", ("AA:BB:CC:DD:EE:FF", "00:00:00:00:00:00")),
    ("Tailscale ana bilgisayar adı", r"\b[a-z0-9\-]+\.[a-z0-9\-]+\.ts\.net\b", ("adiniz.tailnet-adi.ts.net", "pc.tailnet.ts.net")),
    ("ntfy gizli konu", r"jarvis-[0-9a-f]{16,}", ()),
    ("Windows kullanıcı yolu", r"(?i)[A-Z]:\\Users\\(?!<|%|KULLANICI|kullanici|USERNAME|Public|Default|ADINIZ|user\b|\.\.\.)[^\\\s\"']+", ()),
    ("Linux/Mac kullanıcı yolu", r"(?<![A-Za-z0-9_.])/(?:home|Users)/(?!<|KULLANICI|kullanici|user\b|adiniz|\.\.\.|\$)[A-Za-z0-9._-]+", ()),
    ("Yerel çalışma yolu", r"/tmp/claude-[^\s\"']+|/mnt/user-data[^\s\"']*|/root/\.claude[^\s\"']*", ()),
]


def metin_oku(b):
    try:
        return b.decode("utf-8")
    except Exception:
        return b.decode("latin-1", "ignore")


def dosyalar(yol):
    if yol.lower().endswith(".zip"):
        with zipfile.ZipFile(yol) as z:
            for n in z.namelist():
                if not n.endswith("/"):
                    yield n, z.read(n)
    else:
        for k, _, fs in os.walk(yol):
            if os.sep + ".git" in k + os.sep:
                continue
            for f in fs:
                p = os.path.join(k, f)
                rel = os.path.relpath(p, yol).replace(os.sep, "/")
                try:
                    with open(p, "rb") as fh:
                        yield rel, fh.read()
                except Exception:
                    pass


def tara(yol, isimler=()):
    bulgu = []
    isim_re = [(i, re.compile(r"(?i)\b" + re.escape(i) + r"\b")) for i in isimler if i]
    for ad, b in dosyalar(yol):
        for r in YASAK_DOSYA:
            if re.search(r, ad):
                bulgu.append((ad, 0, "Yayına girmemesi gereken dosya", ad))
                break
        if os.path.splitext(ad)[1].lower() in KOD_DISI_UZANTI or ad.replace("\\", "/").endswith("tools/sizinti_tara.py"):
            continue
        for no, satir in enumerate(metin_oku(b).splitlines(), 1):
            for tur, rx, izinli in DESENLER:
                for m in re.finditer(rx, satir):
                    v = m.group(0)
                    if any(i.lower() in v.lower() for i in izinli):
                        continue
                    bulgu.append((ad, no, tur, v[:70]))
            for i, r in isim_re:
                if r.search(satir):
                    bulgu.append((ad, no, "Verilen isim/sözcük", i))
    return bulgu


def main(argv):
    isimler = []
    if "--isim" in argv:
        i = argv.index("--isim")
        isimler = [x.strip() for x in argv[i + 1].split(",")] if i + 1 < len(argv) else []
        argv = argv[:i] + argv[i + 2:]
    yol = argv[0] if argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    b = tara(yol, isimler)
    for ad, no, tur, v in b:
        print(f"✖ {ad}{':' + str(no) if no else ''}  [{tur}]  {v}")
    print(f"\n{'SIZINTI YOK ✔' if not b else str(len(b)) + ' bulgu ✖'}  ({yol})")
    return 1 if b else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
