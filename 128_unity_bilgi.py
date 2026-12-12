# ═══════════════════════════════════════════════════════════════
# UNITY BİLGİ TABANI — Unity Odası'ndaki ajanların (usta/mimar/kıvılcım/hata düzeltici) kullandığı bilgiler
#  * UN_BILGI_KISA : öğrenciler / hata düzeltici için kısa sürüm (Qwen'in 4096 bağlamına sığsın diye)
#  * UN_BILGI      : öğretmen için tam sürüm (tarif şeması, model tarifleri, ışık/renk/kompozisyon dersleri, örnek)
#  * unity_tarif_ayikla / unity_tarif_temizle : modelin yazdığı JSON "sahne tarifini" ayıklar, DENETLER ve temizler
#      (yalnızca sabit işlemler: zemin, sekil, bos, isik, kamera, ortam, parcacik, tekrar — rastgele kod çalıştırılmaz)
#  * ~/.jarvis/toplanti/unity_notlar.txt : senin eklediğin + ajanların hatalardan çıkardığı dersler (her istemde eklenir)
#  NOT: tarif, Unity projesine kurulan köprü (unity/JarvisKopru.cs) tarafından sahneye uygulanır. Unity 2021 LTS+ varsayılır.
# ═══════════════════════════════════════════════════════════════
UN_NOTLAR_FILE = os.path.join(TOP_DIR, "unity_notlar.txt")
UN_MAX_NESNE = 400

UN_SEMA_KISA = """UNITY SAHNE TARİFİ (JSON; ham C# YAZMA, yalnızca bu işlemler):
Birim METRE; X sağ, Y yukarı, Z ileri; açılar derece; renk [r,g,b] her biri 0-1. Çıktı: {"ad":"...","ops":[ ... ]}
- {"op":"zemin","boyut":60,"renk":[.1,.12,.16]}
- {"op":"sekil","ad":"Govde","tip":"kup|kure|silindir|kapsul|koni|piramit|halka|duzlem","konum":[x,y,z],"olcek":[x,y,z],"don":[x,y,z],"renk":[r,g,b],"isik":0,"metal":0,"puruz":0.5,"ebeveyn":"ÖncekiAd"}
  olcek = metre boyut: kup (en,boy,derinlik) | kure çap | silindir/kapsul/koni/piramit (çap, YÜKSEKLİK, çap) | halka (çap, 1, çap) | duzlem (en,1,boy).
  konum = merkez → zemine oturtmak için y = yükseklik/2. isik>0 = parlar (neon/emissive, 1-4). puruz 0 parlak, 1 mat.
- {"op":"bos","ad":"Grup","konum":[..],"don":[..]}  ebeveyn verirsen konum/don YEREL olur (model parçalarını gruba bağla).
- {"op":"isik","ad":"Gunes","tip":"yon|nokta|spot","konum":[..],"don":[50,-30,0],"renk":[..],"siddet":1.2,"menzil":12,"aci":40,"golge":true}  (yon: 0.6-1.5, nokta: 1-6)
- {"op":"ortam","ortam_renk":[.1,.12,.2],"sis_renk":[.1,.15,.25],"yogunluk":0.02,"gokyuzu":[.2,.3,.6]}
- {"op":"kamera","konum":[-14,7,-16],"hedef":[0,1.5,0],"fov":50}
- {"op":"parcacik","ad":"Ates","konum":[..],"renk":[..],"miktar":25,"boyut":0.2,"hiz":1.5,"omur":2,"yercekimi":-0.1,"aci":15}
- {"op":"tekrar","ad":"Agac","say":12,"alan":[xmin,xmax,zmin,zmax],"konum":[0,0,0],"olcek_aralik":[0.8,1.4],"yaw":true,"tohum":7,"ops":[çocuk sekil/bos/isik/parcacik; konumlar kopyaya göre YEREL]}
Sınır: toplam ≤ 400 nesne; tekrar içinde tekrar yok. Silme/dosya/ağ/script işlemi YOK. Emin olmadığın alan adını uydurma.
İYİ GÖRÜNÜM: 3 renk (koyu ana ton + 1 vurgu + 1 parlak neon); 1 yön ışığı + 2-3 renkli nokta ışık; koyu ortam_renk + hafif sis; ön/orta/arka plan katmanı; bir odak noktası; kamera hafif yukarıdan 3/4 açıdan."""

UN_BILGI_KISA = UN_SEMA_KISA + """
(Önemli: yanıtında tarif TEK ```json bloğunda olsun.)"""

UN_BILGI = UN_SEMA_KISA + """

[USTA — AYRINTILI BİLGİ]
1) ÇALIŞMA ŞEKLİ: Tarif Unity Editör'deki köprüye (Jarvis > Köprü Penceresi) gider; her tarif TEK Undo adımıdır (Ctrl+Z). Materyaller Assets/JarvisTasarim/Materyaller içine
   YENİ asset olarak yazılır (mevcut asset'in üzerine yazılmaz). Render pipeline otomatik seçilir (Built-in Standard / URP Lit / HDRP Lit). Köprü sahneyi kurduktan sonra bir ekran görüntüsü alır.
2) ISIK DEĞERLERİ (Built-in/URP): yon 0.6-1.5 (gece 0.15-0.4, mavi tonlu); nokta 1-6, menzil 6-20; spot 2-8, aci 30-60. Ortam rengi koyu tut; ışıksız sahne düz görünür.
   Neon parlaması: parlak parçaya isik 2-4 ver + yanına aynı renkli nokta ışık koy (parlama ışığı gerçekten ışıtır). Sis (yogunluk 0.015-0.04) derinlik katar.
3) MODEL TARİFLERİ (hepsi 'bos' grup + ebeveyn'li parçalar; konumlar grup içinde YEREL; ≥ 4-6 parça ve 2-3 renk tonu kullan):
   Ağaç: silindir gövde (olcek .35,3,.35; y=1.5) + 3 üst üste küçülen koni/kure taç (2.6,2.2,2.6 @y=3.6 → 1.9,1.7,1.9 @y=5 → 1.1,1.2,1.1 @y=6) + 2 kök kapsulü. Çam: koniler; Palmiye/uzaylı bitki: ince eğik silindir + halka yapraklar + parlak küre meyve.
   Ev: kup duvar (6,3,5; y=1.5) + çatı: piramit (olcek 7.5,2.2,6.5 @y=4.1, don 0,45,0) + kapı kup (1,2,.1) + pencerelerde parlayan ince kup (isik 2) + baca silindir.
   Kule/fener: silindir gövde + halka bantlar + tepede parlayan kure + nokta ışık. Köprü: uzun ince kup tahta + silindir kolonlar + ince korkuluk.
   Robot: kup gövde (1,1.3,.7) + kure kafa + 2 parlayan küçük kure göz (isik 3) + silindir kol/bacak + antenli ince silindir + göğüste halka.
   Araba/uzay aracı: yassı kup gövde + yarı saydam görünümlü koyu kabin + 4 silindir tekerlek (don 0,0,90) ya da altında parlayan halka itici.
   Kristal: 3-5 piramit/koni birbirine eğik (don ±15-25), parlak renk isik 2.5 + dibinde nokta ışık. Kaya: sıkışmış kure (olcek 2,1.3,1.6) farklı yaw + 2 küçük kaya. Çadır: piramit (don 0,45,0) + ince kapı kup.
   Kamp ateşi: 5-6 eğik silindir odun (don 0,yaw,70) + parcacik (turuncu, yercekimi -0.1) + sıcak nokta ışık (1.0,.5,.2; siddet 3). Portal: halka (dik: don 90,0,0) + içinde parlayan ince silindir + parcacik + iki renkli nokta ışık.
   Gezegen/uzay: büyük kure + eğik halka (don 20,0,0) + küçük uydu kure; arka planda uzaktaki çok küçük parlak kure yıldızlar (tekrar ile). Habitat/kubbe: büyük kure zemine yarı gömülü (y=0) + ince halka bant + parlayan kapı + tüp (yatık silindir) bağlantılar.
   Çevre dokusu için 'tekrar' kullan: ağaç/kaya/kristal/ot kümeleri; olcek_aralik [0.7,1.5] + yaw:true; her tür için ayrı tohum.
4) KOMPOZİSYON: Bir odak noktası (ışıklı yapı) ve ona bakan kamera; ön plan (kaya/ot), orta plan (ana yapı), arka plan (uzak ağaçlar/tepeler/sis). Boyut çeşitliliği, asimetri, üçte-bir kuralı.
   Kamera: konum odaktan 12-20 m geride, y 5-9, fov 45-55, hedef odak noktasının biraz üstü. Zemini sade ama koyu tut; vurgu renklerini nadir kullan (parlak = az).
5) ÖRNEK (kısaltılmış; stil örneğidir, aynen kopyalama):
{"ad":"Gece Kampı","ops":[
 {"op":"ortam","ortam_renk":[0.06,0.08,0.16],"sis_renk":[0.07,0.1,0.2],"yogunluk":0.02,"gokyuzu":[0.05,0.08,0.2]},
 {"op":"zemin","boyut":80,"renk":[0.08,0.12,0.1]},
 {"op":"isik","ad":"Ay","tip":"yon","don":[40,-30,0],"renk":[0.5,0.6,1],"siddet":0.5,"golge":true},
 {"op":"bos","ad":"Ates","konum":[0,0,0]},
 {"op":"parcacik","ad":"Alev","ebeveyn":"Ates","konum":[0,0.6,0],"renk":[1,0.55,0.15],"miktar":30,"boyut":0.25,"hiz":1.6,"omur":1.6,"yercekimi":-0.15,"aci":12},
 {"op":"isik","ad":"AtesIsigi","ebeveyn":"Ates","tip":"nokta","konum":[0,1,0],"renk":[1,0.6,0.25],"siddet":4,"menzil":14,"golge":true},
 {"op":"sekil","ad":"Taslar","ebeveyn":"Ates","tip":"halka","konum":[0,0.1,0],"olcek":[1.6,1,1.6],"renk":[0.25,0.25,0.28],"puruz":1},
 {"op":"tekrar","ad":"Cam","say":14,"alan":[-26,26,-4,30],"tohum":5,"olcek_aralik":[0.8,1.5],"yaw":true,"ops":[
   {"op":"sekil","ad":"Govde","tip":"silindir","konum":[0,1.2,0],"olcek":[0.4,2.4,0.4],"renk":[0.25,0.15,0.1],"puruz":1},
   {"op":"sekil","ad":"Tac","tip":"koni","konum":[0,3.4,0],"olcek":[2.4,3.2,2.4],"renk":[0.05,0.25,0.18],"puruz":0.9}]},
 {"op":"kamera","konum":[-9,5,-12],"hedef":[0,1.5,0],"fov":52}]}
6) TUZAKLAR: 'don' derece ve [x,y,z] sıralıdır (silindiri yatırmak için don [0,0,90]); isimler benzersiz olsun; 'ebeveyn' yalnızca DAHA ÖNCE tanımlanmış ada bağlanır; tekrar çocuklarında ebeveyn/kamera/ortam kullanma.
   Büyük sayılarda toplam nesne ≤ 400 (bir tekrar: say × (1+çocuk sayısı)). Yalnızca tanımlı alan adlarını kullan; yeni alan uydurma."""


# ---------- tarif ayıklama + denetleme ----------
_UN_TIP_ESLE = {"kup": "kup", "cube": "kup", "box": "kup", "kutu": "kup", "kure": "kure", "sphere": "kure", "silindir": "silindir", "cylinder": "silindir",
                "kapsul": "kapsul", "capsule": "kapsul", "koni": "koni", "cone": "koni", "piramit": "piramit", "pyramid": "piramit",
                "halka": "halka", "torus": "halka", "ring": "halka", "duzlem": "duzlem", "plane": "duzlem", "zemin": "duzlem", "quad": "duzlem"}
_UN_ISIK_ESLE = {"yon": "yon", "yonlu": "yon", "directional": "yon", "gunes": "yon", "nokta": "nokta", "point": "nokta", "spot": "spot", "projektor": "spot"}
_UN_OPS = ("zemin", "sekil", "bos", "isik", "kamera", "ortam", "parcacik", "tekrar")
_UN_COCUK = ("sekil", "bos", "isik", "parcacik")


def _un_say(v, lo, hi, d):
    try:
        x = float(v)
        if x != x or x in (float("inf"), float("-inf")):
            return d
        return max(lo, min(hi, x))
    except Exception:
        return d


def _un_vec(v, lo=-5000.0, hi=5000.0, d=None):
    if isinstance(v, (list, tuple)) and len(v) >= 3:
        try:
            return [round(_un_say(x, lo, hi, 0.0), 4) for x in v[:3]]
        except Exception:
            return d
    return d


def _un_renk(v, d=None):
    if isinstance(v, str):
        m_ = re.fullmatch(r"#?([0-9a-fA-F]{6})", v.strip())
        if m_:
            h = m_.group(1)
            return [round(int(h[i:i + 2], 16) / 255.0, 3) for i in (0, 2, 4)]
        return d
    if isinstance(v, (list, tuple)) and len(v) >= 3:
        try:
            c = [float(x) for x in v[:3]]
        except Exception:
            return d
        if max(c) > 1.0 and max(c) <= 255.0:
            c = [x / 255.0 for x in c]
        return [round(max(0.0, min(1.0, x)), 3) for x in c]
    return d


def _un_ad(s, d):
    s = re.sub(r"[^\w .\-]", "", str(s or ""), flags=re.U).strip()[:40]
    return s or d


def unity_tarif_temizle(tarif):
    """Model çıktısı sözlük → (temiz tarif, uyarılar, hatalar). Hata varsa tarif gönderilmez. Bilinmeyen alan/işlem atılır."""
    uy, hata = [], []
    if not isinstance(tarif, dict):
        return None, uy, ["Tarif bir JSON nesnesi olmalı: {\"ad\":..., \"ops\":[...]}"]
    ops_in = tarif.get("ops")
    if not isinstance(ops_in, list) or not ops_in:
        return None, uy, ["Tarifte 'ops' listesi yok ya da boş."]
    kullanilan = set()
    sayac = [0]

    def benzersiz(ad):
        ad0, i = ad, 2
        while ad in kullanilan:
            ad = f"{ad0}_{i}"
            i += 1
        kullanilan.add(ad)
        return ad

    def tek(o, cocuk=False, onceki=()):
        if not isinstance(o, dict):
            uy.append("Sözlük olmayan bir işlem atlandı.")
            return None
        op = T(str(o.get("op", "")))
        op = {"shape": "sekil", "light": "isik", "camera": "kamera", "particle": "parcacik", "empty": "bos", "group": "bos", "repeat": "tekrar", "scatter": "tekrar",
              "ground": "zemin", "floor": "zemin", "environment": "ortam", "parcaciklar": "parcacik", "sahne": "ortam"}.get(op, op)
        if op not in _UN_OPS or (cocuk and op not in _UN_COCUK):
            uy.append(f"İşlem atlandı: '{str(o.get('op'))[:20]}'" + (" (tekrar içinde izinli değil)" if cocuk and op in _UN_OPS else " (tanımsız)"))
            return None
        r = {"op": op}
        ad = _un_ad(o.get("ad"), op.capitalize())
        konum, don = _un_vec(o.get("konum")), _un_vec(o.get("don"), -3600, 3600)
        if op in ("sekil", "bos", "isik", "parcacik", "zemin"):
            sayac[0] += 1
        if op == "zemin":
            b = _un_say(o.get("boyut"), 1, 2000, 60)
            r = {"op": "sekil", "ad": benzersiz(ad if o.get("ad") else "Zemin"), "tip": "duzlem", "konum": [0.0, 0.0, 0.0], "olcek": [b, 1.0, b],
                 "renk": _un_renk(o.get("renk"), [0.15, 0.16, 0.2]), "metal": 0.0, "puruz": _un_say(o.get("puruz"), 0, 1, 0.9), "isik": 0.0}
            return r
        if op == "sekil":
            tip = _UN_TIP_ESLE.get(T(str(o.get("tip", "kup"))))
            if not tip:
                uy.append(f"Bilinmeyen şekil tipi '{str(o.get('tip'))[:15]}' → küp yapıldı.")
                tip = "kup"
            r.update(ad=benzersiz(ad) if not cocuk else ad, tip=tip, konum=konum or [0.0, 0.0, 0.0], olcek=_un_vec(o.get("olcek"), 0.001, 2000, [1.0, 1.0, 1.0]),
                     don=don or [0.0, 0.0, 0.0], renk=_un_renk(o.get("renk"), [0.8, 0.8, 0.8]), isik=_un_say(o.get("isik"), 0, 20, 0.0),
                     metal=_un_say(o.get("metal"), 0, 1, 0.0), puruz=_un_say(o.get("puruz"), 0, 1, 0.5))
        elif op == "bos":
            r.update(ad=benzersiz(ad) if not cocuk else ad, konum=konum or [0.0, 0.0, 0.0], don=don or [0.0, 0.0, 0.0])
        elif op == "isik":
            tip = _UN_ISIK_ESLE.get(T(str(o.get("tip", "nokta"))), "nokta")
            r.update(ad=benzersiz(ad) if not cocuk else ad, tip=tip, konum=konum or [0.0, 5.0, 0.0], don=don or ([50.0, -30.0, 0.0] if tip == "yon" else [90.0, 0.0, 0.0]),
                     renk=_un_renk(o.get("renk"), [1.0, 1.0, 1.0]), siddet=_un_say(o.get("siddet"), 0, 30, 1.2 if tip == "yon" else 3.0),
                     menzil=_un_say(o.get("menzil"), 0.5, 500, 15.0), aci=_un_say(o.get("aci"), 5, 150, 40.0), golge=bool(o.get("golge", tip == "yon")))
        elif op == "parcacik":
            r.update(ad=benzersiz(ad) if not cocuk else ad, konum=konum or [0.0, 0.0, 0.0], don=don or [-90.0, 0.0, 0.0],      # Unity parçacık konisi yukarı bakar
                     renk=_un_renk(o.get("renk"), [1.0, 0.7, 0.3]), miktar=_un_say(o.get("miktar"), 1, 200, 20.0), boyut=_un_say(o.get("boyut"), 0.01, 5, 0.15),
                     hiz=_un_say(o.get("hiz"), 0, 30, 1.0), omur=_un_say(o.get("omur"), 0.1, 20, 3.0), yercekimi=_un_say(o.get("yercekimi"), -2, 2, 0.0),
                     aci=_un_say(o.get("aci"), 1, 90, 20.0))
        elif op == "kamera":
            r.update(konum=konum or [-10.0, 6.0, -12.0], hedef=_un_vec(o.get("hedef"), d=[0.0, 1.0, 0.0]), fov=_un_say(o.get("fov"), 20, 100, 50.0))
            return r
        elif op == "ortam":
            r.update(ortam_renk=_un_renk(o.get("ortam_renk")), sis_renk=_un_renk(o.get("sis_renk")), gokyuzu=_un_renk(o.get("gokyuzu")), yogunluk=_un_say(o.get("yogunluk"), 0, 0.2, 0.0))
            return r
        elif op == "tekrar":
            al = o.get("alan")
            al = [round(_un_say(x, -2000, 2000, 0.0), 3) for x in al[:4]] if isinstance(al, (list, tuple)) and len(al) >= 4 else [-10.0, 10.0, -10.0, 10.0]
            oa = o.get("olcek_aralik")
            oa = [round(_un_say(x, 0.05, 50, 1.0), 3) for x in oa[:2]] if isinstance(oa, (list, tuple)) and len(oa) >= 2 else [1.0, 1.0]
            say = int(_un_say(o.get("say"), 1, 300, 5))
            cocuklar = []
            for c_ in (o.get("ops") or [])[:40]:
                cc = tek(c_, True)
                if cc:
                    cocuklar.append(cc)
            if not cocuklar:
                uy.append("Boş 'tekrar' atlandı.")
                return None
            sayac[0] += 1 + say * (1 + len(cocuklar)) - len(cocuklar)          # üst grup + kopya grupları + kopya çocukları (çocuklar bir kez sayılmıştı)
            r.update(ad=benzersiz(ad), say=say, alan=al, konum=konum or [0.0, 0.0, 0.0], olcek_aralik=[min(oa), max(oa)], yaw=bool(o.get("yaw", True)),
                     tohum=int(_un_say(o.get("tohum"), 0, 99999, 1)), ops=cocuklar)
            return r
        if not cocuk:
            eb = o.get("ebeveyn")
            if isinstance(eb, str) and eb.strip():
                if eb in onceki:
                    r["ebeveyn"] = eb
                else:
                    uy.append(f"'{r.get('ad')}' için ebeveyn '{eb[:20]}' daha önce tanımlı değil; kök olarak eklendi.")
        return r

    temiz = []
    onceki = []
    for o in ops_in[:200]:
        r = tek(o, False, tuple(onceki))
        if r:
            temiz.append(r)
            if r.get("ad") and r["op"] in ("sekil", "bos", "isik", "parcacik", "tekrar"):
                onceki.append(r["ad"])
                if r["op"] == "tekrar":
                    onceki.append(r["ad"] + "_grup")
    if not temiz:
        hata.append("Geçerli hiçbir işlem kalmadı: " + ("; ".join(uy[:3]) or "ops boş"))
    if sayac[0] > UN_MAX_NESNE:
        hata.append(f"Toplam nesne sayısı ({sayac[0]}) sınırı ({UN_MAX_NESNE}) aşıyor; adetleri azaltın.")
    sonuc = {"ad": _un_ad(tarif.get("ad"), "Jarvis Sahnesi"), "ops": temiz}
    if tarif.get("yenile") is True:
        sonuc["yenile"] = True                  # köprü: aynı adlı önceki 'JV::<ad>' kökünü yenile (kopya oluşmasın)
    return (sonuc if not hata else None), uy[:8], hata


def unity_kod_denetle(tarif):
    """Kaydedilmiş tarif (sözlük ya da JSON metni) → sorun listesi (boşsa güvenli/geçerli)."""
    if isinstance(tarif, str):
        try:
            tarif = json.loads(tarif)
        except Exception as e:
            return [f"JSON okunamadı: {str(e)[:80]}"]
    _, _, hata = unity_tarif_temizle(tarif)
    return hata[:6]


def _un_json_oku(s):
    s = re.sub(r"(?m)^\s*//.*$", "", s)
    s = re.sub(r",\s*([}\]])", r"\1", s)
    s = re.sub(r"(?<=[\[:,\s])(-?)\.(\d)", r"\g<1>0.\2", s)          # .5 → 0.5 (modeller baştaki sıfırı atlayabiliyor)
    try:
        return json.loads(s)
    except Exception:
        i = s.find("{")
        if i < 0:
            raise
        obj, _ = json.JSONDecoder().raw_decode(s[i:])
        return obj


def unity_tarif_ayikla(txt):
    """Model yanıtı → (tarif sözlüğü ya da None, plan, yorum, json_hatası)."""
    txt = _temiz(txt)
    m_ = re.search(r"```(?:json|JSON)?[ \t]*\n(.*?)```", txt, re.S) or re.search(r"```(?:json|JSON)?[ \t]*\n(.*)$", txt, re.S)
    if m_:
        govde, head = m_.group(1).strip(), txt[:m_.start()]
    else:
        i, j = txt.find("{"), txt.rfind("}")
        govde, head = (txt[i:j + 1], txt[:i]) if 0 <= i < j else (None, txt)
    pm = re.search(r"(?is)PLAN\s*:(.*)$", head)
    plan = pm.group(1).strip() if pm else ""
    ym = re.search(r"(?is)YORUM\s*:(.*?)(?=PLAN\s*:|$)", head)
    yorum = ym.group(1).strip() if ym else ("" if pm else head.strip())
    if not govde:
        return None, plan, yorum, "JSON bloğu bulunamadı."
    try:
        return _un_json_oku(govde), plan, yorum, ""
    except Exception as e:
        return None, plan, yorum, "JSON okunamadı: " + _clip(str(e), 100)


# ---------- kullanıcı notları + otomatik çıkarılan dersler ----------
def unity_notlar_oku(n=40):
    try:
        with open(UN_NOTLAR_FILE, encoding="utf-8") as f:
            satirlar = [x.strip() for x in f.read().splitlines() if x.strip()]
    except Exception:
        return []
    return satirlar[-n:]


def unity_not_ekle(metin, kaynak="not"):
    metin = re.sub(r"\s+", " ", str(metin or "")).strip()[:240]
    if len(metin) < 8 or _KEYLIKE.search(metin) or "<" in metin:
        return False
    satir = {"ders": "DERS: ", "karar": "KARAR: "}.get(kaynak, "NOT: ") + metin
    mevcut = []
    try:
        with open(UN_NOTLAR_FILE, encoding="utf-8") as f:
            mevcut = [x.strip() for x in f.read().splitlines() if x.strip()]
    except Exception:
        pass
    if any(T(x) == T(satir) for x in mevcut):
        return False
    mevcut.append(satir)
    # Hiçbir not/ders otomatik silinmez: dosya yalnızca büyür (yalnızca kullanıcı siler: 'unity not sil <no> onay').
    os.makedirs(os.path.dirname(UN_NOTLAR_FILE), exist_ok=True)
    with open(UN_NOTLAR_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(mevcut) + "\n")
    return True


def unity_not_sil(no):
    """Kullanıcının isteğiyle: numaralı notu siler (1 = en eski). → silinen satır ya da None."""
    try:
        with open(UN_NOTLAR_FILE, encoding="utf-8") as f:
            satirlar = [x.rstrip("\n") for x in f.read().splitlines() if x.strip()]
    except Exception:
        return None
    if not (1 <= no <= len(satirlar)):
        return None
    silinen = satirlar.pop(no - 1)
    with open(UN_NOTLAR_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(satirlar) + ("\n" if satirlar else ""))
    return silinen


def _uz_ek(uzun):
    if "unity_proje_baglam" in globals():
        try:
            return unity_proje_baglam(uzun) or ""
        except Exception:
            return ""
    return ""


def unity_bilgi_tam():
    n = unity_notlar_oku()
    pr = _uz_ek(True)
    return (UN_BILGI + (("\n7) KULLANICI NOTLARI VE ÖĞRENİLEN DERSLER (öncelikli):\n" + "\n".join("   - " + x for x in n)) if n else "")
            + (("\n8) PROJE PROFİLİ (kullanıcının gerçek projesi; ona uy):\n" + pr) if pr else ""))


def unity_bilgi_kisa():
    n = unity_notlar_oku(8)
    pr = _uz_ek(False)
    return UN_BILGI_KISA + (("\nNOTLAR/DERSLER:\n" + "\n".join("- " + x for x in n)) if n else "") + (("\nPROJE PROFİLİ:\n" + pr) if pr else "")
