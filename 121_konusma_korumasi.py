# ------------------------------------------------------------------
# KONUŞMA KORUMASI — "napıyon", "yeni telefon almayı düşünüyorum ama…" gibi günlük cümleler komut sanılmasın
#  * Yerel komut eşleştirici kelime-başı eşleşmesi yaptığı için, içinde "telefon/harita/saat/yardım…" geçen sıradan bir cümle
#    komut gibi çalışabiliyordu. Bu dosya cümlenin KONUŞMA/ANLATI olup olmadığına bakar.
#  * Karar kuralları (hepsi yerel, internet/yapay zekâ gerekmez):
#      - Emir/rica kipi (aç, kapat, göster, ara, kur… ya da "açar mısın", "açsana") varsa: KOMUT sayılır, dokunulmaz.
#      - Aksi hâlde anlatı kanıtı toplanır: "-dım/-yorum/-mem" gibi 1. kişi çekimleri, "ama/çünkü/bence/sence…",
#        "dedi/diyor" ile aktarma, yargı sözcükleri ("çok zor", "güzeldi")… Yeterli kanıt varsa cümle sohbettir:
#        yerel komut/kelime düzeltme atlanır, doğrudan doğal dil yönlendiricisine ve yapay zekâya gider.
#  * Bekleyen bir soru/not varsa (pending_note, pending_video) ya da cümle çok kısaysa (≤2 kelime) hiçbir şeye karışmaz.
# ------------------------------------------------------------------
import re as _re

# Eski 010_cekirdek.py (H_kisa tanımsız) ile de çalışsın: yedek tanım
if "H_kisa" not in globals():
    def H_kisa(q, *ws, en_cok=4):
        coklu = [w for w in ws if " " in w.strip()]
        tek = [w for w in ws if " " not in w.strip()]
        if coklu and H(q, *coklu):
            return True
        if tek and len(q.split()) <= en_cok:
            return H(q, *tek)
        return False

_KG_TR_ALT = str.maketrans({"I": "ı", "İ": "i"})

# emir/rica kökleri. KESİN: anlamı neredeyse hep emirdir; BELİRSİZ: "geç saat", "ara sıra", "yaz tatili", "al" gibi isim/zarf olarak da geçer
_KG_KESIN = ("aç|kapat|kapa|göster|söyle|ekle|durdur|duraklat|başlat|gönder|hatırlat|çalıştır|kaydet|indir|yükle|artır|arttır|azalt|kıs|yükselt|düşür|tıkla|kaydır|oyna|"
             "izle|dinle|hesapla|çiz|listele|temizle|değiştir|ayarla|sıfırla|iptal|onayla|reddet|kilitle|uyandır|uyut|paylaş|kopyala|yapıştır|bağlan|eşleştir|tara|güncelle|"
             "araştır|öğren|özetle|yönlendir|sustur|sessize|büyüt|küçült|ilerlet|ertele|kaldır|tekrarla|bildir|uyar|bitir|hazırla|kurtar|aktar|kontrol|çevir|bul|başla").split("|")
_KG_BELIRSIZ = ("al|geç|yap|ver|koy|çek|kes|gir|çık|yaz|ara|bak|sor|kur|dene|konuş|git|çal|devam|oku|anlat|sil|getir|sakla").split("|")
_KG_EMIR_EK = (r"(?:|n|ın|in|un|ün|sana|sene|sanıza|senize|sın|sin|sun|sün|ar\s+m[ıi]s[ıi]n(?:[ıi]z)?|er\s+misin(?:iz)?|ır\s+m[ıi]s[ıi]n(?:[ıi]z)?|ir\s+misin(?:iz)?|"
               r"ur\s+musun(?:uz)?|ür\s+müsün(?:üz)?|abilir\s+misin(?:iz)?|ebilir\s+misin(?:iz)?|sanız|(?:\s+(?:et|eder\s+misin|edebilir\s+misin)|et|etsene))")
def _kg_rx(kokler):
    return _re.compile(r"(?<![\wçğıöşü])(?:" + "|".join(_re.escape(k) for k in kokler) + r")" + _KG_EMIR_EK + r"$")
_KG_KESIN_RX = _kg_rx(_KG_KESIN)
_KG_BELIRSIZ_RX = _kg_rx(_KG_BELIRSIZ)
_KG_BAS_RX = _re.compile(r"^(?:lütfen\s+|hadi\s+|şimdi\s+|jarvis\s+|efendim\s+|bi\s+)*(?:(?:" + "|".join(_re.escape(k) for k in _KG_KESIN) + r")(?:\s|$)|(?:not|alarm|hatırlatıcı|zamanlayıcı|timer|notu|hatırlat)\s+(?:al|ekle|kur|yaz|ver|oluştur)(?:\s|$))")
_KG_DOLGU = {"lütfen", "hemen", "şimdi", "ya", "bakalım", "bi", "bir", "efendim", "jarvis", "rica", "ederim", "abi", "kanka", "hadi", "artık", "tamam", "olur", "mu", "mı", "acaba"}


def _kg_emir_var(tk):
    t = list(tk)
    while len(t) > 1 and t[-1] in _KG_DOLGU:
        t.pop()
    kuyruk3, kuyruk2 = " ".join(t[-3:]), " ".join(t[-2:])
    return bool(_KG_KESIN_RX.search(kuyruk3) or _KG_BELIRSIZ_RX.search(kuyruk2) or _KG_BAS_RX.search(" ".join(tk[:4])))

_KG_AKTARMA = _re.compile(r"(?<![\wçğıöşü])(?:dedi|dediler|diyor|diyorlar|dedim|dedin|dese|derken|diye\s+söyledi|söyledi|söylüyor|sordu|istedi|istiyor|istiyorlar)(?![\wçğıöşü])")
_KG_SOYLEM = _re.compile(r"(?<![\wçğıöşü])(?:ama|fakat|çünkü|ayrıca|üstelik|bence|sence|galiba|sanırım|aslında|gerçekten|bazen|asla|maalesef|keşke|belki|herhalde|neyse|valla|işte|yoksa|halbuki|oysa|ne yazık ki|yine de|bu yüzden|ondan sonra|sonra|dün|geçen|şimdilik)(?![\wçğıöşü])")
_KG_YARGI = _re.compile(r"(?<![\wçğıöşü])(?:üzücü\w*|mükemmel\w*|etkileyici\w*|şaşırtıcı\w*|sevimli\w*|hoş\w*|verimli\w*|güzel\w*|kötü\w*|zor\w*|kolay\w*|ilginç\w*|harika\w*|berbat\w*|komik\w*|sıkıcı\w*|pahalı\w*|ucuz\w*|rahatsız\w*|şahane\w*|muhteşem\w*|saçma\w*|korkunç\w*|bunaltıcı\w*|yorucu\w*|eğlenceli\w*|keyifli\w*|tatlı\w*|çirkin\w*|ağır\w*|hafif\w*)")
_KG_YUKLEM_GECMIS1 = _re.compile(r"^[\wçğıöşü]{3,}(?:d[ıiuü]m|t[ıiuü]m|d[ıiuü]k|t[ıiuü]k|m[ıi]şt[ıiuü]m|m[ıiuü]ş[ıiuü]m)$")           # 1. kişi geçmiş: gittim, aradık
_KG_YUKLEM_GECMIS3 = _re.compile(r"^[\wçğıöşü]{4,}(?:di|dı|du|dü)$")                                           # bozuldu, güzeldi, güldürdü (3. kişi, sesli ünsüzle)
_KG_YUKLEM_GECMIS3S = _re.compile(r"^[\wçğıöşü]{2,}(?:[çfhkpsş]t[ıiuü]|tt[ıiuü])$")                              # bıraktı, çalıştı, bitti (sessiz+tı: isim değil fiil)
_KG_YUKLEM_GECMIS3Z = _re.compile(r"^[\wçğıöşü]{4,}(?:ti|tı|tu|tü|mış|miş|muş|müş)$")                             # zayıf kanıt (şirketi gibi isimlerle karışabilir)
_KG_YUKLEM_ETKEN1 = _re.compile(r"^[\wçğıöşü]{3,}(?:[ıiuü]?yor(?:um|uz)|[ae]c[ae]ğ[ıi]m|[ae]c[ae]ğ[ıi]z|[ae]r[ıi]m|[ae]l[ıi]m|m[ae]m|m[ae]d[ıi]m|mad[ıi]k|med[ıi]k)$")  # 1. kişi: düşünüyorum, sevmem
_KG_YUKLEM_ETKEN2 = _re.compile(r"^[\wçğıöşü]{3,}(?:[ıiuü]?yorsun(?:uz)?|m[ae]l[ıi]y[ıi][mz]|m[ae]l[ıi]sin(?:iz)?|[ae]r\s?s[ıi]n(?:[ıi]z)?)$")  # düşünüyorsun, başlamalıyım
_KG_DERECE = _re.compile(r"(?<![\wçğıöşü])(?:çok|biraz|hiç|hep|fazla|oldukça|gayet|epey|bayağı|pek|iyice|tamamen|kesinlikle|inanılmaz|bütün|tüm|herkes|kimse|hiçbir)(?![\wçğıöşü])")
_KG_NESNE = _re.compile(r"(?<![\wçğıöşü])(?:beni|bana|bizi|bize|benim|bende|bence)(?![\wçğıöşü])")
_KG_BILGI = _re.compile(r"(?<![\wçğıöşü])(?:nedir|kimdir|ne\s+demek|ne\s+işe\s+yarar|nasıl\s+(?:çalışır|yapılır|oluşur|kullanılır|bir)|neden|niçin|niye|nerede\s+bulunur|hakkında|konusunda|ilgili|anlatır\s+mısın|nasıl\s+ortaya)(?![\wçğıöşü])")
_KG_MASTAR = _re.compile(r"^[\wçğıöşü]{3,}(?:m[ae]k|m[ae]y[ıi]|m[ae]s[ıi]|m[ae]d[ae]n|m[ae]ktan|arak|erek|ken|m[ae]s[ıi]n[ıi])$")
_KG_SAHIPLIK = _re.compile(r"^[\wçğıöşü]{3,}(?:[ıiuü]m|lar[ıi]m|ler[ıi]m|[ıiuü]m[ıiuü])$")
_KG_SORU_1TEK = _re.compile(r"^(?:miyim|mıyım|muyum|müyüm)$")
_KG_ZAMAN = _re.compile(r"(?<![\wçğıöşü])(?:bu\s+(?:sabah|akşam|hafta|yıl|ay|gece)|geçen\s+\w+|dün\s*\w*|bugün|sabahtan|akşamdan|haftasonu|hafta\s+sonu)(?![\wçğıöşü])")
_KG_YUKLEM_ETKEN3 = _re.compile(r"^[\wçğıöşü]{3,}(?:[ıiuü]?yor|[ıiuü]?yordu|m[ae]z)$")                          # 3. kişi: oynuyor, olmaz (tek başına yetmez)
_KG_SAHTE_FIIL = {"efendim", "şimdi", "günaydın", "özeti", "hangi", "kadim", "tarihi", "saati", "hesabı", "sabahı", "akşamı", "yarını", "bugünü", "dünü", "gündi",
                  "alarmı", "notu", "notları", "bilgi", "kadar", "hakkında", "sırada", "yardım", "hazırım", "tamam", "olur", "iyidir", "hoşça", "kalın", "görüşürüz",
                  "teşekkürler", "teşekkür", "sağol", "eyvallah", "testi", "listesi", "raporu", "durumu", "kontrolü", "sayfası"}
_KG_BEN_COPULA = _re.compile(r"^[\wçğıöşü]{3,}(?:y[ıiuü]m|[ıiuü]m|y[ıiuü]z)$")
_KG_DUYGU = ("yorgun", "mutlu", "üzgün", "sinirli", "stresli", "kızgın", "endişeli", "heyecanlı", "huzursuz", "gergin", "bitkin", "keyifsiz", "şaşkın", "hasta",
             "aç", "tok", "uykulu", "bıkkın", "sıkkın", "neşeli", "rahat", "gururlu", "utangaç", "korkak", "meraklı", "perişan", "dertli", "yalnız")
_KG_ESIK_KISA = 2          # ≤2 kelimelik cümleye karışma


def _kg_tokenlar(q):
    return _re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜ0-9']+", q.translate(_KG_TR_ALT).lower())


def _llm_hazir():
    """Gemini ya da Groq anahtarı tanımlıysa True (bilgi sorularını yerel hazır bilgi yerine yapay zekâya bırakmak için)."""
    try:
        if "gemini_key" in globals() and gemini_key():
            return True
        if "groq_key" in globals() and groq_key():
            return True
    except Exception:
        pass
    return False


def _kg_duygu_1kisi(t):
    """yorgunum / endişeliyim / mutluyum gibi 1. kişi duygu-durum sözcüğü mü?"""
    if len(t) >= 4 and _KG_BEN_COPULA.match(t):
        return any(t.startswith(d) for d in _KG_DUYGU)
    return False


_KG_SAYI = {"sıfır": 0, "bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10, "yirmi": 20, "otuz": 30, "kırk": 40,
            "elli": 50, "altmış": 60, "yetmiş": 70, "seksen": 80, "doksan": 90, "yüz": 100, "bin": 1000}
_KG_NEZAKET_BAS = _re.compile(r"^(?:(?:hey|hadi|tamam|abi|kanka|lütfen|rica\s+etsem|şimdi|jarvis|efendim|acaba|bi|bir)\s+)+", _re.I)
_KG_NEZAKET_SON = _re.compile(r"(?:\s+(?:lütfen|şimdi|acaba|hemen|ya|rica\s+ederim|bakalım))+\s*[.!?]*$", _re.I)
_KG_ISTEK_KOK = ("söyle", "aç", "kapat", "göster", "durdur", "başlat", "kıs", "artır", "arttır", "oku", "çal", "al", "kur", "yaz", "ara", "bul", "çevir", "gönder", "hatırlat", "kontrol et", "anlat", "ekle")


def _kg_sayi_cevir(q):
    """'on beş çarpı yirmi' → '15 çarpı 20' (yalnızca ardışık sayı sözcüklerini birleştirir)."""
    toks = q.split()
    out, i = [], 0
    while i < len(toks):
        w = toks[i].lower().translate(_KG_TR_ALT)
        if w in _KG_SAYI and w != "sıfır" or w == "sıfır":
            top, j, son = 0, i, 0
            while j < len(toks) and toks[j].lower().translate(_KG_TR_ALT) in _KG_SAYI:
                v = _KG_SAYI[toks[j].lower().translate(_KG_TR_ALT)]
                if v == 100:
                    son = max(son, 1) * 100
                elif v == 1000:
                    top += max(son, 1) * 1000; son = 0
                else:
                    son += v
                j += 1
            out.append(str(top + son)); i = j
        else:
            out.append(toks[i]); i += 1
    return " ".join(out)


def komut_sadelestir(q):
    """Yerel eşleşme bulamayan KOMUT cümlesini sadeleştirir: nezaket sözlerini atar ("rica etsem … lütfen"),
    rica kalıbını emre çevirir ("saati söyler misin" → "saati söyle"), yazıyla söylenen sayıları rakama çevirir.
    Değişiklik yoksa aynı cümleyi döndürür."""
    s = (q or "").strip()
    s = _KG_NEZAKET_BAS.sub("", s)
    s = _KG_NEZAKET_SON.sub("", s)
    s = _re.sub(r"(?:rica\s+etsem|rica\s+edebilir\s+miyim)\s*", "", s, flags=_re.I)
    def _emre(m):
        govde = m.group(1).translate(_KG_TR_ALT).lower()
        for k in _KG_ISTEK_KOK:
            if " " in k:
                continue
            if govde == k or govde in (k + "r", k + "ar", k + "er", k + "ır", k + "ir", k + "ur", k + "ür", k + "abilir", k + "ebilir"):
                return k
        return m.group(0)
    s = _re.sub(r"(?<![\wçğıöşü])([\wçğıöşü]+)\s+m[ıiuü]s[ıiuü]n(?:[ıi]z)?(?![\wçğıöşü])", _emre, s, flags=_re.I)
    s = _re.sub(r"(?<![\wçğıöşü])([\wçğıöşü]+?)(?:sana|sene)(?![\wçğıöşü])", lambda m: m.group(1) if m.group(1).lower() in _KG_ISTEK_KOK else m.group(0), s, flags=_re.I)
    s = _re.sub(r"(?<![\wçğıöşü])arttır(?![\wçğıöşü])", "artır", s, flags=_re.I)
    if _re.search(r"(?<![\wçğıöşü])(?:sıfır|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|yüz|bin)(?![\wçğıöşü])", s, _re.I) \
            and _re.search(r"çarpı|bölü|artı|eksi|kere|üzeri|kaç\s+eder|kök", s, _re.I):
        s = _kg_sayi_cevir(s)
    return s.strip()


def sohbet_mi(q):
    """True → cümle komut değil sohbet/anlatı: yerel komut ve kelime düzeltme atlanır."""
    try:
        if "pending_note" in globals() and (globals().get("pending_note") or globals().get("pending_video")):
            return False
        tk = _kg_tokenlar(q or "")
        while tk and tk[0] in _KG_DOLGU:
            tk.pop(0)
        while tk and tk[-1] in _KG_DOLGU:
            tk.pop()
        n = len(tk)
        if n == 0:
            return False
        ql = " ".join(tk)
        emir = _kg_emir_var(tk)
        aktarma = bool(_KG_AKTARMA.search(ql))
        if emir and not aktarma:
            return False                                        # açık emir/rica: komut
        kisa = n <= 2                                           # kısa cümlede yalnızca çekim kanıtına bakılır ("rahatladım", "telefonum bozuldu", "nerede yaşıyorsun")
        puan = 3 if aktarma else 0                              # "kapıyı kapat dedi annem"
        fiil_sayisi = 0
        for t in tk:
            if t in _KG_SAHTE_FIIL:
                continue
            if len(t) >= 5 and (_KG_YUKLEM_GECMIS1.match(t) or _KG_YUKLEM_ETKEN1.match(t) or _KG_YUKLEM_ETKEN2.match(t)):
                puan += 2                                       # gittim, düşünüyorum, sevmem, ne düşünüyorsun, nereden başlamalıyım
            elif _kg_duygu_1kisi(t):
                puan += 2                                       # yorgunum, endişeliyim
            elif _KG_YUKLEM_GECMIS3.match(t) or _KG_YUKLEM_GECMIS3S.match(t):
                puan += 2; fiil_sayisi += 1                     # bozuldu, güzeldi, bıraktı, bitti
            elif not kisa and t in ("miyim", "mıyım", "muyum", "müyüm"):
                puan += 1                                       # "çalışabilir miyim" (saati öğrenebilir miyim = komut olabilir)
            elif _KG_YUKLEM_ETKEN3.match(t) or _KG_YUKLEM_GECMIS3Z.match(t) or _KG_MASTAR.match(t):
                puan += 1; fiil_sayisi += 1                     # oynuyor, yazmayı, konuşalım (tek başına yetmez)
            if len(t) >= 5 and t.endswith(("meli", "malı", "melidir", "malıdır")):
                puan += 2                                       # geri dönüştürülmeli
        soru = bool(_re.search(r"(?:nedir|nasıl|kaç|ne kadar|nerede|kim|hangi|ne|m[ıiuü])$", ql))     # "bilgisayarın durumu nedir": sahiplik eki değil
        if any(len(t) >= 5 and t not in _KG_SAHTE_FIIL and t not in ("miyim", "mıyım", "muyum", "müyüm") and _KG_SAHIPLIK.match(t) for t in tk) and (fiil_sayisi or (n >= 3 and not soru)):
            puan += 1                                           # "telefonum bozuldu", "gözlerimi yoruyor"
        if kisa:
            return puan >= 2
        if "ben" in tk or ("bana" in tk and "göre" in tk):
            puan += 1
        if _KG_NESNE.search(ql):
            puan += 2                                           # "beni yoruyor", "bana hediye edildi"
        if _KG_BILGI.search(ql):
            puan += 1
            if _llm_hazir():
                puan += 2                                       # "X nedir/nasıl çalışır": hazır bilgi yerine yapay zekâ daha iyi cevaplar
        puan += min(2, len(_KG_SOYLEM.findall(ql)) * 2)         # ama/çünkü/bence/sence…
        if _KG_YARGI.search(ql):
            puan += 2                                           # "… harika", "… zor"
        if _KG_DERECE.search(ql):
            puan += 2                                           # "… çok …", "… biraz karışık"
        if _KG_ZAMAN.search(ql):
            puan += 1
        if n >= 9:
            puan += 1
        return puan >= 2
    except Exception:
        return False
