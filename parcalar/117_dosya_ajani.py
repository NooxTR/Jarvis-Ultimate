# ------------------------------------------------------------------
# DOSYA / KLASÖR AJANI — güvenli ve geri alınabilir
#  * Yalnızca kullanıcı klasörlerinde çalışır: Masaüstü, İndirilenler, Belgeler, Resimler, Videolar, Müzik
#  * KALICI SİLME YOK: "sil" = _Jarvis_Silinenler klasörüne taşı. Taşıma/düzenleme işlemleri onay ister.
#  * Her taşıma günlüğe yazılır → "son dosya işlemini geri al"
# ------------------------------------------------------------------
DOSYA_LOG = os.path.join(DATA_DIR, "dosya_log.json")
DOSYA_COP = "_Jarvis_Silinenler"
DOSYA_ARACLARI = ("dosya_listele", "dosya_ara", "dosya_oku", "klasor_olustur", "dosya_tasi", "cop_tasi", "klasoru_duzenle", "geri_al")
_DKLASOR = {"masaustu": ("Desktop", "Masaüstü"), "desktop": ("Desktop", "Masaüstü"),
            "indirilenler": ("Downloads", "İndirilenler"), "downloads": ("Downloads", "İndirilenler"), "indirilen": ("Downloads", "İndirilenler"),
            "belgeler": ("Documents", "Belgeler"), "documents": ("Documents", "Belgeler"), "belgelerim": ("Documents", "Belgeler"),
            "resimler": ("Pictures", "Resimler"), "pictures": ("Pictures", "Resimler"), "fotograflar": ("Pictures", "Resimler"),
            "videolar": ("Videos", "Videolar"), "videos": ("Videos", "Videolar"),
            "muzik": ("Music", "Müzik"), "music": ("Music", "Müzik")}
_DKAT = [("Resimler", {"jpg", "jpeg", "png", "gif", "bmp", "webp", "heic", "svg", "tif", "tiff", "raw"}),
         ("Belgeler", {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "txt", "rtf", "odt", "ods", "csv", "md", "epub"}),
         ("Videolar", {"mp4", "mkv", "avi", "mov", "wmv", "webm", "flv", "m4v"}),
         ("Müzik", {"mp3", "wav", "flac", "aac", "ogg", "m4a", "wma"}),
         ("Arşivler", {"zip", "rar", "7z", "tar", "gz", "iso", "bz2", "xz"}),
         ("Programlar", {"exe", "msi", "msix", "appx", "apk", "bat"})]
_DATLA = {"lnk", "url", "ini", "tmp", "crdownload", "part", "partial", "download", "db", "sys", "dll"}
_DOKU = {"txt", "md", "csv", "json", "log", "py", "js", "html", "css", "xml", "yml", "yaml", "ini", "conf", "cfg", "tsv", "srt"}


def dosya_kokleri():
    """İzin verilen kök klasörler: [(gerçek yol, kısa ad)]"""
    home = os.path.realpath(os.path.expanduser(HOME))
    out, seen = [], set()
    for base in (home, os.path.join(home, "OneDrive")):
        for en, tr in set(_DKLASOR.values()):
            for n in (en, tr):
                p_ = os.path.join(base, n)
                if os.path.isdir(p_):
                    rp = os.path.realpath(p_)
                    if rp not in seen:
                        seen.add(rp)
                        out.append((rp, en))
    return out


def _dicinde(p_, root):
    try:
        return os.path.commonpath([p_, root]) == root
    except ValueError:
        return False


def dosya_coz(yol, kok_zorunlu=False):
    """Kullanıcının verdiği yolu güvenli, gerçek bir yola çevirir. İzin verilen köklerin dışındaysa AgentError."""
    y = str(yol or "").strip().strip('"').strip("'")
    if not y:
        raise AgentError("Yol boş.")
    kokler = dosya_kokleri()
    if not kokler:
        raise AgentError("Masaüstü/İndirilenler/Belgeler gibi klasörler bulunamadı.")
    n = T(y).replace("\\", "/").strip("/")
    first, _, rest = n.partition("/")
    cand = None
    if first in _DKLASOR:                                   # "indirilenler" / "masaüstü/alt klasör" gibi kısa adlar
        en = _DKLASOR[first][0]
        for rp, ad in kokler:
            if ad == en:
                cand = os.path.join(rp, *[x for x in y.replace("\\", "/").strip("/").split("/")[1:] if x])
                break
    if cand is None:
        cand = os.path.expanduser(y)
        if not os.path.isabs(cand):
            raise AgentError("Yol tanınmadı. Kısa ad (indirilenler, masaüstü, belgeler, resimler, videolar, muzik) ya da tam yol verin.")
    rp = os.path.realpath(cand)
    for kok, _ in kokler:
        if _dicinde(rp, kok):
            return rp
    raise AgentError("Bu yol izin verilen klasörlerin (Masaüstü, İndirilenler, Belgeler, Resimler, Videolar, Müzik) dışında.")


def _dkok_of(p_):
    for kok, ad in dosya_kokleri():
        if _dicinde(p_, kok):
            return kok, ad
    return None, None


def _dboyut(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024


def _dunique(dst):
    if not os.path.exists(dst):
        return dst
    b, e = os.path.splitext(dst)
    i = 1
    while os.path.exists(f"{b} ({i}){e}"):
        i += 1
    return f"{b} ({i}){e}"


def _dlog_ekle(aciklama, moves):
    log = load_json(DOSYA_LOG, [])
    log = log if isinstance(log, list) else []
    log.append({"zaman": datetime.now().isoformat(timespec="seconds"), "aciklama": aciklama, "moves": moves})
    save_json(DOSYA_LOG, log[-20:])


def _dtasi(moves):
    """[(kaynak, hedef)] → gerçekten taşır; (taşınanlar, hatalar) döner."""
    done, errs = [], []
    for src, dst in moves:
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            final = _dunique(dst)
            shutil.move(src, final)
            done.append([src, final])
        except Exception as e:
            errs.append(f"{os.path.basename(src)}: {type(e).__name__}")
    return done, errs


def dosya_geri_al():
    log = load_json(DOSYA_LOG, [])
    if not isinstance(log, list) or not log:
        return "Geri alınacak dosya işlemi yok."
    last = log.pop()
    ok_, skip = 0, 0
    for src, dst in reversed(last.get("moves", [])):
        try:
            if os.path.exists(dst) and not os.path.exists(src):
                os.makedirs(os.path.dirname(src), exist_ok=True)
                shutil.move(dst, src)
                ok_ += 1
            else:
                skip += 1
        except Exception:
            skip += 1
    save_json(DOSYA_LOG, log)
    return f"Geri alındı: {last.get('aciklama', '')} — {ok_} dosya yerine döndü" + (f", {skip} dosya atlandı (yer değişmiş/yeniden var)." if skip else ".")


def dosya_plan(klasor, min_yas=120):
    """Klasörün üst düzey dosyalarını türüne göre sınıflar → ({kategori: [(kaynak, hedef)]}, atlananlar)"""
    kok, kad = _dkok_of(klasor)
    if kok is None:
        raise AgentError("İzin verilen klasörlerin dışında.")
    plan, atla, n = {}, 0, 0
    now = time.time()
    for name in sorted(os.listdir(klasor)):
        p_ = os.path.join(klasor, name)
        if os.path.isdir(p_) or name.startswith(".") or name.startswith("_Jarvis"):
            continue
        ext = os.path.splitext(name)[1].lower().lstrip(".")
        try:
            young = now - os.path.getmtime(p_) < min_yas
        except OSError:
            continue
        if ext in _DATLA or young or (kad == "Desktop" and ext in ("exe", "msi", "bat", "lnk", "url")):
            atla += 1
            continue
        cat = next((c for c, exts in _DKAT if ext in exts), "Diğer")
        plan.setdefault(cat, []).append((p_, os.path.join(klasor, cat, name)))
        n += 1
        if n >= 500:
            break
    return plan, atla


def dosya_duzenle(task, klasor):
    plan, atla = dosya_plan(klasor)
    toplam = sum(len(v) for v in plan.values())
    if not toplam:
        return f"Düzenlenecek dosya bulunamadı ({atla} dosya atlandı: kısayol/yeni indirilen/sistem dosyası)."
    ozet = ", ".join(f"{c}: {len(v)}" for c, v in plan.items())
    orn = "; ".join(os.path.basename(v[0][0]) for v in list(plan.values())[:4])
    if not agent_approve(task, "dosya", {"klasor": klasor, "plan": ozet},
                         f"{os.path.basename(klasor)} klasöründe {toplam} dosya türüne göre alt klasörlere taşınacak ({ozet}). Örnekler: {_clip(orn, 120)}. "
                         f"Hiçbir şey silinmez; 'son dosya işlemini geri al' ile geri alınabilir. Onaylıyor musunuz?"):
        return "Kullanıcı düzenlemeyi reddetti; hiçbir dosya taşınmadı."
    moves = [m_ for v in plan.values() for m_ in v]
    done, errs = _dtasi(moves)
    if done:
        _dlog_ekle(f"{os.path.basename(klasor)} klasörü türüne göre düzenlendi ({len(done)} dosya)", done)
    return f"{len(done)} dosya taşındı ({ozet})." + (f" {atla} dosya atlandı." if atla else "") + (f" {len(errs)} hata: {_clip('; '.join(errs), 120)}" if errs else "") + \
           " Geri almak için: son dosya işlemini geri al."


def dosya_buyukler(n=10, kok_yol=None):
    """Kök(ler)deki en büyük dosyalar (salt okunur)."""
    roots = [kok_yol] if kok_yol else [k for k, _ in dosya_kokleri()]
    items, count = [], 0
    for r in roots:
        for dp, dns, fns in os.walk(r):
            dns[:] = [d for d in dns if not d.startswith(".") and d != DOSYA_COP and dp.count(os.sep) - r.count(os.sep) < 5]
            for f in fns:
                count += 1
                if count > 30000:
                    break
                p_ = os.path.join(dp, f)
                try:
                    items.append((os.path.getsize(p_), p_))
                except OSError:
                    pass
    items.sort(reverse=True)
    return items[:n]


def dosya_arac(task, tool, inp):
    """Ajan aracı → (sonuç metni, güvenilmez_veri_mi). Hatalar AgentError ile bildirilir (sonuç olarak modele gider)."""
    try:
        return _dosya_arac(task, tool, inp)
    except AgentError as e:
        return f"Hata: {e}", False
    except Exception as e:
        return f"Hata: {type(e).__name__}: {_clip(e, 150)}", False


def _dosya_arac(task, tool, inp):
    if tool == "dosya_listele":
        p_ = dosya_coz(inp.get("yol"))
        if not os.path.isdir(p_):
            return "Bu bir klasör değil.", False
        der = max(1, min(2, int(inp.get("derinlik") or 1)))
        lines = []
        for dp, dns, fns in os.walk(p_):
            lvl = dp[len(p_):].count(os.sep)
            dns[:] = sorted(d for d in dns if not d.startswith("."))
            if lvl >= der:
                dns[:] = []
            for nme in dns:
                lines.append(("  " * lvl) + f"📁 {nme}/")
            for nme in sorted(fns):
                fp = os.path.join(dp, nme)
                try:
                    st = os.stat(fp)
                    lines.append(("  " * lvl) + f"{nme}  ({_dboyut(st.st_size)}, {datetime.fromtimestamp(st.st_mtime):%d.%m.%Y})")
                except OSError:
                    pass
            if len(lines) >= 150:
                lines.append("… (liste kısaltıldı)")
                break
        return (f"{p_}\n" + "\n".join(lines)) if lines else f"{p_} boş.", True
    if tool == "dosya_ara":
        p_ = dosya_coz(inp.get("yol") or "indirilenler")
        key = T(str(inp.get("anahtar") or ""))
        ext = str(inp.get("uzanti") or "").lower().lstrip(".")
        if inp.get("en_buyuk"):
            res = dosya_buyukler(max(1, min(30, int(inp.get("en_buyuk")))), p_)
            return "\n".join(f"{_dboyut(s)}  {pp}" for s, pp in res) or "Dosya yok.", True
        res = []
        for dp, dns, fns in os.walk(p_):
            dns[:] = [d for d in dns if not d.startswith(".") and d != DOSYA_COP and dp.count(os.sep) - p_.count(os.sep) < 4]
            for f in fns:
                if (not key or key in T(f)) and (not ext or f.lower().endswith("." + ext)):
                    res.append(os.path.join(dp, f))
                    if len(res) >= 50:
                        break
            if len(res) >= 50:
                break
        return "\n".join(res) or "Eşleşen dosya yok.", True
    if tool == "dosya_oku":
        p_ = dosya_coz(inp.get("yol"))
        if not os.path.isfile(p_):
            return "Bu bir dosya değil.", False
        if os.path.splitext(p_)[1].lower().lstrip(".") not in _DOKU:
            return "Yalnızca düz metin dosyaları okunabilir (txt, md, csv, json, log, py, html...).", False
        if os.path.getsize(p_) > 400_000:
            return "Dosya çok büyük (en çok 400 KB).", False
        with open(p_, encoding="utf-8", errors="replace") as f:
            return _clip(f.read(), 6000), True
    if tool == "klasor_olustur":
        p_ = dosya_coz(inp.get("yol"))
        os.makedirs(p_, exist_ok=True)
        return f"Klasör hazır: {p_}", False
    if tool == "dosya_tasi":
        src = dosya_coz(inp.get("kaynak"))
        dst_dir = dosya_coz(inp.get("hedef_klasor"))
        if not os.path.exists(src) or src in [k for k, _ in dosya_kokleri()]:
            return "Kaynak yok ya da bir ana klasör (taşınamaz).", False
        if os.path.isdir(dst_dir) is False and os.path.exists(dst_dir):
            return "Hedef bir dosya; klasör verin.", False
        if not agent_approve(task, "dosya", inp, f"Taşınsın mı: {os.path.basename(src)} → {dst_dir}"):
            return "Kullanıcı taşımayı reddetti.", False
        done, errs = _dtasi([(src, os.path.join(dst_dir, os.path.basename(src)))])
        if done:
            _dlog_ekle(f"{os.path.basename(src)} taşındı", done)
            return f"Taşındı: {done[0][1]}", False
        return f"Taşınamadı: {errs}", False
    if tool == "cop_tasi":
        src = dosya_coz(inp.get("yol"))
        kok, _ = _dkok_of(src)
        if not os.path.exists(src) or src == kok:
            return "Dosya yok ya da ana klasör (taşınamaz).", False
        if not agent_approve(task, "dosya", inp, f"⚠ Çöpe (kurtarılabilir) taşınsın mı: {src}"):
            return "Kullanıcı reddetti.", False
        dst = os.path.join(kok, DOSYA_COP, f"{datetime.now():%Y%m%d}", os.path.basename(src))
        done, errs = _dtasi([(src, dst)])
        if done:
            _dlog_ekle(f"{os.path.basename(src)} çöpe taşındı", done)
            return f"Taşındı (kurtarılabilir): {done[0][1]}", False
        return f"Taşınamadı: {errs}", False
    if tool == "klasoru_duzenle":
        return dosya_duzenle(task, dosya_coz(inp.get("yol"))), False
    if tool == "geri_al":
        if not agent_approve(task, "dosya", inp, "Son dosya işlemi geri alınsın mı?"):
            return "Kullanıcı reddetti.", False
        return dosya_geri_al(), False
    return f"Bilinmeyen dosya aracı: {tool}", False


def dosya_run(task):
    """kind='dosya': 'indirilenleri düzenle' gibi doğrudan komutlar (model gerekmez)."""
    tq = T(task.text)
    key = next((k for k in _DKLASOR if re.search(r"\b" + k, tq)), None)
    if not key:
        raise AgentError("Hangi klasör? (indirilenler, masaüstü, belgeler, resimler, videolar, müzik)")
    task.model = "Kod (model gerekmez)"
    p_ = dosya_coz(key)
    task.log("arac", f"klasoru_duzenle {p_}")
    res = dosya_duzenle(task, p_)
    task.log("sonuc", res)
    _agent_finish(task, res)


def dosya_dispatch(q, tq, ef):
    if re.match(r"^(son\s+)?(dosya\s+islemi\w*|duzenlemey\w*|tasimay\w*)\s*(son\w*\s*)?(geri\s+al)|^son\s+dosya\s+islemini\s+geri\s+al|^duzenlemeyi\s+geri\s+al", tq):
        return dosya_geri_al() + f" ({ef})"
    if re.search(r"\b(en\s+buyuk\s+dosya\w*|buyuk\s+dosyalar\w*|yer\s+kaplayan)", tq):
        try:
            res = dosya_buyukler(10)
        except Exception as e:
            return f"Dosyalara bakamadım: {e}"
        return f"En büyük dosyalarınız, {ef}:\n" + "\n".join(f"{_dboyut(s)}  {p_}" for s, p_ in res) if res else f"Dosya bulunamadı, {ef}."
    m = re.match(r"^(indirilenleri|indirilenler\s+klasorunu|indirilenler|masaustunu|masaustundeki\s+dosyalari|belgelerimi|belgeleri|resimlerimi|resimleri|videolarimi|muzigimi|dosyalarimi)\s+(duzenle|topla|sirala|temizle)\b", tq)
    if m:
        w = m.group(1)
        if w == "dosyalarimi":
            return f"Hangi klasör, {ef}? Örnek: indirilenleri düzenle, masaüstünü düzenle, belgelerimi düzenle."
        text = {"indirilenleri": "indirilenler", "indirilenler klasorunu": "indirilenler", "masaustunu": "masaustu", "masaustundeki dosyalari": "masaustu",
                "belgelerimi": "belgeler", "belgeleri": "belgeler", "resimlerimi": "resimler", "resimleri": "resimler",
                "videolarimi": "videolar", "muzigimi": "muzik"}.get(w, "indirilenler")
        first = not _agent["page"]
        t = agent_submit(f"{text} klasörünü türüne göre düzenle", "dosya")
        url = agent_page_open(open_browser=first)
        return f"Dosya düzenleme görevi #{t.id} hazırlandı, {ef}. Önce ne yapacağını gösterip onayınızı isteyecek (hiçbir şey silinmez): {url}"
    return None

