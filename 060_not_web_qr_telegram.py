# ------------------------------------------------------------------
# 12. SESLİ NOT (sounddevice)
# ------------------------------------------------------------------
vm_state = {"rec": False, "path": None, "start": 0, "frames": [], "stream": None}

def vm_start():
    if sd is None or not HAVE_CV:
        toast("Sesli not için:  pip install sounddevice numpy", "error")
        return
    if vm_state["rec"]:
        return
    vm_state["frames"] = []
    def cb(indata, frames, t, st):
        vm_state["frames"].append(indata.copy())
    try:
        stream = sd.InputStream(samplerate=16000, channels=1, dtype="int16", callback=cb)
        stream.start()
    except Exception as e:
        toast("Mikrofon açılamadı: " + str(e)[:80], "error")
        return
    vm_state.update(rec=True, stream=stream, path=os.path.join(VM_DIR, f"not_{int(time.time())}.wav"), start=time.time())
    toast("Sesli not kaydı başladı", "success")

def vm_stop():
    if not vm_state["rec"]:
        return
    try:
        vm_state["stream"].stop()
        vm_state["stream"].close()
    except Exception:
        pass
    vm_state["rec"] = False
    if vm_state["frames"]:
        data = np.concatenate(vm_state["frames"]).tobytes()
        with wave.open(vm_state["path"], "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes(data)
    s = int(time.time() - vm_state["start"])
    vm_list.insert(0, {"path": vm_state["path"], "time": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
                       "dur": f"{s // 60:02d}:{s % 60:02d}"})
    save_json(VM_FILE, vm_list)
    toast("Sesli not kaydedildi", "success")

def vm_render():
    if not vm_list:
        return "Henüz sesli not yok."
    return "\n".join(f"{i+1}. 🎙️ Sesli Not #{len(vm_list)-i}  {v['time']} — {v['dur']}" for i, v in enumerate(vm_list))

def vm_panel():
    print(col("── 🎙️ SESLİ NOT ──", "pu"))
    print(vm_render())
    print(col("k=kayıt başlat  d=durdur  l=liste  o N=oynat  s N=sil  çık=geri", "dim"))
    while True:
        try:
            c = input(col("SESLİ NOT› ", "pu")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if c in ("", "çık", "cik", "exit", "q"):
            break
        if c in ("k", "kayit", "kayıt"):
            vm_start()
        elif c in ("d", "dur", "durdur"):
            vm_stop()
        elif c == "l":
            print(vm_render())
        elif re.match(r"^o\s+\d+$", c):
            i = int(c.split()[1]) - 1
            if 0 <= i < len(vm_list) and os.path.exists(vm_list[i]["path"]):
                try:
                    os.startfile(vm_list[i]["path"]) if IS_WIN else None
                    toast("Sesli not oynatılıyor...", "success")
                except Exception:
                    toast("Oynatılamadı", "error")
        elif re.match(r"^s\s+\d+$", c):
            i = int(c.split()[1]) - 1
            if 0 <= i < len(vm_list):
                if input("Bu sesli not silinsin mi? (e/h) ").lower().startswith("e"):
                    try:
                        os.remove(vm_list[i]["path"])
                    except Exception:
                        pass
                    vm_list.pop(i)
                    save_json(VM_FILE, vm_list)
                    print("Silindi.")
        else:
            print("Bilinmeyen komut.")
    if vm_state["rec"]:
        vm_stop()

# ------------------------------------------------------------------
# 13. WEB SAYFASI OKUMA
# ------------------------------------------------------------------
rd_text = ""

def reader_fetch(url):
    global rd_text
    url = url.strip()
    looks_url = url.startswith("http") or (" " not in url and "." in url)
    if looks_url:
        target = "https://r.jina.ai/" + (url if url.startswith("http") else "https://" + url)
        try:
            print(col("⏳ İçerik çekiliyor...", "b"))
            rd_text = http_get(target, 15)[:8000]
            print(re.sub(r"\n{3,}", "\n\n", rd_text[:1500]))
            toast("İçerik çekildi.", "success")
            return True
        except Exception:
            toast("İçerik çekilemedi. Doğrudan metin okunacak", "warn")
    rd_text = url
    return bool(url)

def reader_speak():
    if not rd_text:
        toast("Önce bir URL çekin veya metin girin", "warn")
        return
    speak_long(rd_text[:5000])
    toast("🔊 Okunuyor...", "success")

def reader_panel(url=""):
    if not url:
        url = input(col("URL veya okunacak metin› ", "b")).strip()
    if url and reader_fetch(url):
        if input("Sesli okunsun mu? (e/h) ").lower().startswith("e"):
            reader_speak()

# ------------------------------------------------------------------
# 14. QR / BARKOD
# ------------------------------------------------------------------
def qr_decode(path):
    if HAVE_CV:
        try:
            img = cv2.imread(path)
            data, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
            if data:
                return data
        except Exception:
            pass
    try:
        from pyzbar.pyzbar import decode
        from PIL import Image
        r = decode(Image.open(path))
        if r:
            return r[0].data.decode("utf-8", "replace")
    except Exception:
        pass
    return None

def qr_scan(path=None):
    if not path:
        if HAVE_CV:
            cam_hud.start(cam_state["facing"], qr=True)
            return None
        toast("QR için:  pip install opencv-python numpy", "error")
        return None
    data = qr_decode(path)
    if data:
        print(col("✅ " + data[:120], "grn"))
        if data.startswith("http"):
            time.sleep(1.2)
            open_url(data)
        return data
    toast("QR kod okunamadı (dosya yolu doğru mu? opencv-python kurulu mu?).", "warn")
    return None

# ------------------------------------------------------------------
# 15. TELEGRAM KÖPRÜSÜ (jarvis_telegram_v3.py ile konuşur)
# ------------------------------------------------------------------
def tg_request(path, payload=None, timeout=6):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(JARVIS_BRIDGE + path, data=data,
                                 headers={"Content-Type": "application/json"} if data else {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def tg_check():
    try:
        d = tg_request("/status")
        if d.get("ok"):
            print(col("● BAĞLI - Kendi hesabınla. Komutlar senin hesabından gidecek.", "grn"))
            return True
    except Exception:
        pass
    print(col("● BAĞLANTI YOK", "red"))
    print(col("Ayrı bir pencerede: python jarvis_telegram_v3.py", "dim"))
    return False

def tg_send_msg(txt):
    try:
        return bool(tg_request("/send", {"message": txt}).get("ok"))
    except Exception:
        print(col("Gönderim başarısız - köprü çalışıyor mu?", "red"))
        return False

def tg_q(cmd):
    print(col("→ " + cmd, "pu"))
    return tg_send_msg(cmd)

def tg_poll_loop():
    while tg_thread_run:
        try:
            d = tg_request("/messages")
            for m in d.get("messages") or []:
                text = m.get("text", "")
                print("\n" + col("← " + text, "grn"))
                c = re.sub(r"[*_]", "", text).strip()[:200]
                if len(c) > 2:
                    speak("Minecraft botu: " + c)
        except Exception:
            pass
        time.sleep(3)

def tg_open():
    global tg_mode, tg_thread_run
    tg_mode = True
    print(col("── TELEGRAM / MC KONTROL PANELİ ──", "pu"))
    tg_check()
    print(col("Hazır komutlar: /mcstart /mcstop /mcstatus /mcdurum /komut odun_kir /komut odun_dur "
              "/komut otomasyon /sohbet_ac /sohbet_kapat", "dim"))
    print(col("Bu modda '/' ile başlayan her satır doğrudan Telegram'a gider. 'tg dinle' = sesli komut (başına / eklenir).", "dim"))
    if not tg_thread_run:
        tg_thread_run = True
        threading.Thread(target=tg_poll_loop, daemon=True).start()

def tg_close():
    global tg_mode, tg_thread_run
    tg_mode = False
    tg_thread_run = False

def tg_mic():
    text = voice_listen()
    if not text:
        toast("Ses algılanamadı", "error")
        return
    slash = "/" + text.strip()
    toast("Algılandı: " + slash, "success")
    tg_q(slash)

def manual_listen():
    if speaking.is_set():
        stop_speaking()
    play_wake()
    if current_mode == "ultron":
        set_st("ULTRON", "red")
    elif current_mode == "safe":
        set_st("GÜVENLİ", "grn")
    else:
        set_st("DİNLİYOR", "b")
    print(col("🎙 DİNLİYORUM...", "b"))
    t = voice_listen()
    set_st("AKTİF", "grn")
    if not t:
        print(col("Ses algılanamadı.", "dim"))
        return
    set_heard(t)
    process_cmd(t)

# ------------------------------------------------------------------
# 16. EKRAN KORUYUCU
# ------------------------------------------------------------------
def touch():
    global last_activity, sleep_active
    last_activity = time.time()
    if sleep_active:
        sleep_active = False
        set_st("AKTİF", "grn")
        print(col("Ekran koruyucu kapandı.", "grn"))

def sleep_watcher():
    global sleep_active
    while True:
        time.sleep(5)
        if (not sleep_active and time.time() - last_activity > sleep_limit
                and not speaking.is_set() and not tg_mode):
            sleep_active = True
            set_st("UYKU", "b")
            clear_screen()
            print(col("\n\n\n      · · ·  J.A.R.V.I.S UYKU MODUNDA  · · ·\n      (devam etmek için Enter'a basın)", "dim"))

