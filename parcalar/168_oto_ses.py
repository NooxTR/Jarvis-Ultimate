# -*- coding: utf-8 -*-
# ==================================================================
# 168 — Açılışta otomatik ses sayfası
# BASLAT.bat ile Jarvis açılınca konuşma (ses) sayfası kendiliğinden açılır.
# Komutlar:  otomatik ses  ·  otomatik ses aç  ·  otomatik ses kapat   (EN: turn off auto voice)
# Ayar dosyası: ~/.jarvis/oto_ses.json  ("oto_ses"); varsayılan: açık.
# Bu parça tek başına çalışır; 160_telefon_koprusu.py açılışta oto_acilis'i başlatır, 050_ses_girisi.py sayfayı açar.
# ==================================================================
OSES_AYAR = os.path.join(DATA_DIR, "oto_ses.json")


def oses_acik():
    d = load_json(OSES_AYAR, {})
    return not (isinstance(d, dict) and d.get("oto_ses", True) is False)


def oses_yaz(ac):
    d = load_json(OSES_AYAR, {})
    d = d if isinstance(d, dict) else {}
    d["oto_ses"] = bool(ac)
    try:
        os.makedirs(os.path.dirname(OSES_AYAR), exist_ok=True)
    except Exception:
        pass
    save_json(OSES_AYAR, d)


def oto_acilis(startup=False):
    """BASLAT ile açılışta ses sayfasını kendiliğinden açar. Kapatmak: 'otomatik ses kapat'."""
    try:
        time.sleep(6.5)
        if oses_acik() and not startup and "voice_web_open" in globals():
            voice_web_open(oto=True)
    except Exception as e:
        print(col(f"(otomatik açılış: {type(e).__name__}: {str(e)[:80]})", "dim"))


_OSES_ON = re.compile(r"^(?:(?:jarvis|simdi|bir|hadi|lutfen)\s+)*otomatik\s+ses\b")


def oses_dispatch(tq, ef):
    m = re.match(r"^(?:(?:jarvis|simdi|bir|hadi|lutfen)\s+)*(.*)$", tq)
    t = (m.group(1) if m else tq).strip()
    mo = re.match(r"^otomatik\s+ses\w*\s*(?:sayfa\w*)?\s*(ac|acik|acilsin|baslat|ac\w*|kapat\w*|kapa|iptal|kapali|olmasin)?\s*$", t)
    if not mo:
        return None
    if not mo.group(1):
        return f"Açılışta ses sayfası: {'AÇIK' if oses_acik() else 'KAPALI'}, {ef}.\nDeğiştirmek için: otomatik ses aç / kapat"
    ac = not re.match(r"^(kapa|iptal|olmasin)", mo.group(1))
    oses_yaz(ac)
    return f"Tamamdır {ef}: Jarvis başlayınca ses sayfası artık {'kendiliğinden açılacak' if ac else 'kendiliğinden açılmayacak'}."


def _oses_kendini_bagla():
    g = globals()
    asil = g.get("local_answer")
    if asil is not None and not getattr(asil, "_oses_sarili", False):
        def local_answer_oses(q, *a, **k):
            try:
                tq0 = T(q).strip()
                if _OSES_ON.match(tq0):
                    r = oses_dispatch(tq0, "efendim" + (" " + g["mem"]["isim"] if isinstance(g.get("mem"), dict) and g["mem"].get("isim") else ""))
                    if r:
                        return r
            except Exception as e:
                return f"Otomatik ses komutunda hata, efendim: {type(e).__name__}: {str(e)[:120]}"
            return asil(q, *a, **k)
        local_answer_oses._oses_sarili = True
        g["local_answer"] = local_answer_oses
    asil_s = g.get("sohbet_mi")
    if asil_s is not None and not getattr(asil_s, "_oses_sarili", False):
        def sohbet_mi_oses(q, *a, **k):
            try:
                if _OSES_ON.match(T(q).strip()):
                    return False
            except Exception:
                pass
            return asil_s(q, *a, **k)
        sohbet_mi_oses._oses_sarili = True
        g["sohbet_mi"] = sohbet_mi_oses


_oses_kendini_bagla()
