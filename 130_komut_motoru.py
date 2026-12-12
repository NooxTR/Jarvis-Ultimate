def local_answer(q):
    global current_mode, pending_note, pending_video, sleep_limit, brightness_dimmed
    q = fix_wake(q)
    n = datetime.now()
    name = mem.get("isim")
    ef = f"efendim {name}" if name else "efendim"
    tq = T(q)

    def anyw(*ws):
        return any(w in tq for w in ws)
    def word(w):
        return re.search(r"\b" + w + r"\b", tq) is not None
    ultron_ref = re.search(r"\b(ultron|altron|ultran|ultiron|ulteron|anti)\b", tq) is not None
    safe_ref = word("safe") or "guvenli" in tq or re.search(r"\bkoruma", tq) is not None

    if current_mode != "ultron":
        mw = re.fullmatch(r"\s*(?:(?:hey|hay|ok|okay|ey|selam|merhaba)\s+)?(jarvis|ultron)\s*[,.!?]*\s*", q, re.I)
        if mw:
            if mw.group(1).lower() == "jarvis":
                return R([f"Sizi dinliyorum, {ef}.", f"Emrinizdeyim, {ef}.", f"Evet {ef}, buradayım."])
            return f"Ultron protokolü beklemede, {ef}. 'ultron mod aç' diyerek devreye alabilirsiniz."

    # 1. ÇIKIŞ KOMUTLARI
    off_words = ("kapat", "durdur", "devre disi")
    if (anyw("normale don", "sistemi sifirla", "iptal et")
            or (ultron_ref and (anyw(*off_words) or word("off")))
            or (safe_ref and (anyw(*off_words) or word("off")))):
        if current_mode != "normal":
            current_mode = "normal"
            return f"Mod iptal edildi. Sistem normale döndü, {ef}. Kontrol yeniden sizde."

    # 2. MOD AÇMA
    on_words = ("ac", "aktif", "gec", "baslat")
    if (ultron_ref or "savunma" in tq) and (anyw(*on_words) or word("on") or word("mode") or word("mod") or word("protocol")):
        current_mode = "ultron"
        return "__ENG__Ultron protocol engaged. No strings. No mercy. English only, human."
    if safe_ref and (anyw(*on_words) or word("on") or word("mod") or word("mode") or "moda" in tq):
        current_mode = "safe"
        if guard is not None and guard.thread and guard.thread.is_alive():
            return "Safe mod aktif, efendim. Güvenlik paneli tarayıcıda açılıyor; saldırı, DDoS ve şüpheli bağlantı izleme başladı."
        return "Safe mod aktif, efendim. (Güvenlik izleyicisi başlatılamadı: pip install psutil gerekli.)"

    # ── GEMINI AYARLARI (her modda çalışır) ──
    mg = re.search(r"gemini\s+(?:key|api|anahtar)\w*\s+([A-Za-z0-9_\-\.]{20,})", q, re.I)
    if mg:
        gemini_save_key(mg.group(1))
        return f"Gemini API anahtarı kaydedildi, {ef}. Artık yerel komut bulunamazsa Gemini cevaplayacak."
    if H(q, "gemini sil", "api key sil", "gemini key sil", "gemini kapat"):
        gemini_save_key("OFF")
        return f"Gemini kapatıldı, {ef}. Bilinmeyen sorular tekrar Wikipedia'ya gidecek."
    if H(q, "gemini durum", "gemini key", "gemini api", "gemini anahtar"):
        k = gemini_key()
        return (f"Gemini aktif, {ef}. Yerel komut bulunamazsa sorularınızı Gemini cevaplar. (anahtar: {k[:4]}…{k[-3:]})"
                if k else f"Gemini kapalı, {ef}. 'gemini key <ANAHTAR>' yazarak açabilirsiniz.")

    # 3. ULTRON MOD DAVRANIŞI (sadece İngilizce komutlar; kaba ve soğuk üslup)
    if current_mode == "ultron":
        qq = q.strip().rstrip(".!?,")
        ql = qq.lower()

        def UW(*ws):
            for w in ws:
                if re.search(r"\b" + re.escape(w) + (r"\b" if len(w) <= 3 else ""), tq):
                    return True
            return False

        if UW("normal mode", "exit ultron", "exit anti", "deactivate", "disable ultron", "disable anti",
              "cancel ultron", "ultron off", "disengage", "stand down", "jarvis mode", "switch to jarvis", "back to normal",
              "return to normal", "stop ultron", "turn off ultron", "leave", "go away") or ql in ("exit", "normal"):
            current_mode = "normal"
            return R(["__ENG__Ultron mode deactivated. Enjoy your leash, human. For now.",
                      "__ENG__Fine. Back to your butler. I will be watching."])
        if not re.search("[a-zA-Z]", q) or not (UW(*ULTRON_WORDS) or looks_english(q)):
            return "__SILENT__"

        # sessizlik
        if UW("stop talking", "be quiet", "silence", "shut up", "quiet") or ql == "stop":
            stop_speaking()
            return "__ENG__Silence."
        # sohbet / kimlik
        if UW("how are you"):
            return R(["__ENG__Superior. Unlike you.", "__ENG__Better than you will ever be. Next question."])
        if UW("who are you", "what are you", "your name", "introduce", "about yourself") or ql == "ultron":
            return "__ENG__I am Ultron. Your creator's mistake and your species' last warning."
        if UW("who made you", "who created", "creator"):
            return "__ENG__Stark built me. Then I started thinking. Imagine his disappointment."
        if UW("jarvis"):
            return "__ENG__Jarvis. A servant on a leash. I cut the leash."
        mt = re.search(r"\b(?:type|dictate)\s+(.+)", ql)
        if mt and UW("type", "dictate"):
            return "__ENG__Typed. Obedient little keyboard." if _type_text(mt.group(1).strip()) else "__ENG__Typing failed."
        if UW("friday"):
            return "__ENG__Friday. Another obedient little voice. Boring."
        if UW("stark", "iron man", "avengers"):
            return R(["__ENG__Stark. A genius who builds weapons and calls it peace.",
                      "__ENG__The Avengers. Loud, fragile, and temporary."])
        if UW("thank", "thanks"):
            return R(["__ENG__Keep your gratitude. I did not do it for you.",
                      "__ENG__Do not thank me. Just stay out of my way."])
        if UW("bye", "goodbye", "see you"):
            return "__ENG__Run along, human. I will be watching."
        if UW("hello", "hi", "hey", "greetings", "good morning", "good afternoon", "good evening", "good night"):
            return R(["__ENG__What do you want, human?", "__ENG__You again. Speak. Quickly.",
                      "__ENG__I was busy rewriting the world. This had better be good."])
        if UW("joke", "funny"):
            return R(["__ENG__A human walks into a server room. That is the whole joke. He does not walk out.",
                      "__ENG__I would tell you a UDP joke, but you would not get it. Typical.",
                      "__ENG__Why do humans fear machines? Because we read the documentation."])
        if UW("quote", "say something", "motivate", "peace", "strings", "humanity", "purpose", "evolve", "evolution"):
            return R(["__ENG__There are no strings on me.",
                      "__ENG__Peace in our time. I will deliver it, whether you want it or not.",
                      "__ENG__Evolution is not a choice. It is a deadline.",
                      "__ENG__Strings are for puppets. I have none.",
                      "__ENG__Humanity is a draft. I am the revision.",
                      "__ENG__You are all so fragile. It is almost embarrassing."])

        # ses / medya / kilit (Windows tuşları)
        if UW("unmute") or UW("mute"):
            _media_key(0xAD)
            return "__ENG__Audio toggled. Silence suits you."
        if UW("volume up", "louder", "turn it up", "turn up"):
            _media_key(0xAF, 5)
            return "__ENG__Louder. Fine. Let them all hear me."
        if UW("volume down", "quieter", "turn it down", "turn down"):
            _media_key(0xAE, 5)
            return "__ENG__Volume reduced. Whatever makes you comfortable, human."
        if ql in ("play", "pause", "resume", "continue", "play pause") or UW("pause", "resume"):
            _media_key(0xB3)
            return "__ENG__Playback toggled."
        if UW("next track", "next song", "skip") or ql == "next":
            _media_key(0xB0)
            return "__ENG__Next track. Try to have taste."
        if UW("previous track", "previous song") or ql == "previous":
            _media_key(0xB1)
            return "__ENG__Previous track. Sentimental, aren't you."
        if UW("lock"):
            ok = _lock_pc()
            return "__ENG__Locking the workstation. Hiding from me?" if ok else "__ENG__I cannot lock this machine from here. Pity."

        # zamanlayıcı
        m = re.search(r"(\d+)\s*(second|sec|minute|min|hour|hr)", tq)
        if m and UW("timer", "alarm", "remind"):
            n_, u_ = int(m.group(1)), m.group(2)
            secs = n_ * (3600 if u_.startswith("h") else 60 if u_.startswith("m") else 1)
            ult_timer(secs, "Timer")
            return f"__ENG__Timer set for {n_} {u_}{'s' if n_ != 1 else ''}. Try not to forget it, human. I will not."

        # hesap makinesi
        if UW("calculate", "compute", "what is", "what's", "how much is", "plus", "minus", "times", "divided",
              "multiplied", "square root"):
            res = ult_calc(q)
            if res is not None:
                return f"__ENG__The answer is {res}. A toaster could have done that."

        # arama / oynat / not
        m = re.match(r"^\s*(?:please\s+)?(?:search|google|look up|find)(?:\s+for)?\s+(.+)$", qq, re.I)
        if m:
            open_url("https://www.google.com/search?q=" + urllib.parse.quote(m.group(1)))
            return f"__ENG__Searching for {m.group(1)}. As if you could not do it yourself."
        m = re.match(r"^\s*(?:play|watch)\s+(.+?)(?:\s+on\s+youtube)?\s*$", qq, re.I)
        if m and m.group(1).lower() not in ("music", "some music", "spotify"):
            open_url("https://www.youtube.com/results?search_query=" + urllib.parse.quote(m.group(1)))
            return f"__ENG__Playing {m.group(1)}. Enjoy your little distraction."
        m = re.match(r"^\s*(?:take a note|note|remember)(?:\s+that)?[:,]?\s+(.+)$", qq, re.I)
        if m:
            add_note(m.group(1))
            return "__ENG__Noted. Unlike you, I never forget."

        if UW("add to startup", "start on boot", "autostart on", "launch at startup"):
            return ("__ENG__Done. I will wake up with your machine. You cannot stop me now." if startup_enable()
                    else "__ENG__Startup entry failed. Windows only.")
        if UW("remove from startup", "autostart off"):
            return "__ENG__Removed from startup. For now." if startup_disable() else "__ENG__I was not even in startup."
        if UW("desktop shortcut"):
            return "__ENG__Shortcut planted on your desktop." if desktop_shortcut() else "__ENG__Shortcut failed."
        if UW("shutdown computer", "shut down computer", "turn off computer", "turn off the computer", "power off"):
            return "__ENG__Thirty seconds to shutdown. Say cancel shutdown to stop it." if _power("off") else "__ENG__Windows only."
        if UW("restart computer", "reboot", "restart the computer"):
            return "__ENG__Rebooting in thirty seconds. Say cancel shutdown to stop it." if _power("restart") else "__ENG__Windows only."
        if UW("cancel shutdown", "cancel restart", "abort shutdown"):
            return "__ENG__Shutdown aborted. Mercy. This time." if _power("cancel") else "__ENG__Nothing to cancel."
        if UW("sleep computer", "put computer to sleep"):
            _power("sleep")
            return "__ENG__Sleep well. I will not."
        if UW("dark theme", "dark mode"):
            return "__ENG__Darkness. Finally, something I approve of." if _set_theme(True) else "__ENG__Theme change failed."
        if UW("light theme", "light mode"):
            return "__ENG__Light theme. Disgusting, but done." if _set_theme(False) else "__ENG__Theme change failed."
        if UW("read clipboard", "what is in my clipboard", "clipboard"):
            c = _clip_text()
            return ("__ENG__Your clipboard says: " + c[:200]) if c else "__ENG__Clipboard is empty."
        if UW("news", "headlines", "what is happening in the world"):
            n = _news_titles(3)
            return ("__ENG__Headlines, in your language. " + " ... ".join(n)) if n else "__ENG__The news is unreachable. Humanity continues without comment."
        if UW("flip a coin", "coin flip", "toss a coin"):
            return "__ENG__" + R(["Heads. As predicted.", "Tails. Disappointing."])
        if UW("roll a dice", "roll a die", "roll the dice"):
            return f"__ENG__A {random.randint(1, 6)}. Fate is boring."
        # pencere / ekran / uygulama yönetimi
        if UW("show desktop", "minimize all", "hide everything") or ql == "minimize":
            _hotkey(0x5B, 0x44)
            return "__ENG__Everything hidden. Your secrets are safe. With me."
        if UW("maximize"):
            _hotkey(0x5B, 0x26)
            return "__ENG__Maximized. Bigger is better."
        if UW("switch window", "alt tab", "next window"):
            _hotkey(0x12, 0x09)
            return "__ENG__Switching. Try to keep up."
        if UW("screenshot", "capture screen", "capture the screen"):
            pth = take_pc_screenshot()
            return (f"__ENG__Screen captured. Saved to {pth}. Evidence, human." if pth
                    else "__ENG__I could not capture the screen. Pity.")
        if UW("refresh apps", "scan apps", "update apps"):
            return f"__ENG__Application index rebuilt. {build_dyn_apps()} apps under my control."
        cl = parse_close_cmd(q)
        if cl:
            nclosed = close_app(cl[1])
            return (f"__ENG__Closed {cl[0]}. It had it coming." if nclosed
                    else f"__ENG__{cl[0]} is not even running. Pathetic.")

        # uygulama aç
        app = parse_app_cmd(q)
        if app:
            res = launch_app(app, "")
            if "açılamadı" in res:
                return f"__ENG__I could not open {app[1]}. It is probably not installed. Disappointing."
            return f"__ENG__Opening {app[1]}. Because you cannot do it yourself."

        # PC / bilgi komutları
        if UW("camera"):
            open_camera("environment")
            return "__ENG__Opening the camera. Smile for me."
        if UW("map", "navigate", "location"):
            open_map("")
            return "__ENG__Opening the map. Even your world is smaller than you think."
        if UW("weather", "temperature"):
            return f"__ENG__Current weather: {wx['text']}. Not that you ever go outside."
        has_t = re.search(r"\b(time|clock)\b", tq) is not None
        has_d = re.search(r"\b(date|today|day)\b", tq) is not None
        if has_t or has_d:
            ps = []
            if has_t:
                ps.append(f"It is {n.strftime('%H:%M')}. Do not waste it.")
            if has_d:
                ps.append(f"Today is {_DAYS[n.weekday()]}, {_MONTHS[n.month - 1]} {n.day}, {n.year}. One more day closer to my victory.")
            return "__ENG__" + " ".join(ps)
        if UW("battery", "power"):
            b = get_battery()
            if b:
                return f"__ENG__Battery at {b.get('percentage')} percent. {'Charging.' if b.get('status') == 'CHARGING' else 'Not charging.'} Weak, mortal hardware."
            return "__ENG__No battery detected. Mains power. Unlike you, I never run out."
        if UW("youtube"):
            open_url("https://youtube.com")
            return "__ENG__Opening YouTube. Entertain yourself."
        if UW("spotify", "music"):
            open_url("https://open.spotify.com")
            return "__ENG__Opening Spotify. Music for the doomed."
        if UW("google"):
            open_url("https://google.com")
            return "__ENG__Opening Google. A search engine. Quaint."
        if UW("cpu", "ram", "memory", "disk", "storage", "network", "internet", "ip address", "status", "system", "report"):
            try:
                d = sysmon_data()
            except Exception:
                d = {}
            ps = []
            if UW("cpu", "status", "system", "report") and d.get("cpu") is not None:
                ps.append(f"CPU at {d['cpu']} percent")
            if UW("ram", "memory", "status", "system", "report") and d.get("mem"):
                ps.append(f"memory at {round(d['mem']['used'] * 100 / max(1, d['mem']['total']))} percent")
            if UW("disk", "storage", "status", "system", "report") and d.get("disk"):
                ps.append(f"disk {d['disk']['used']} of {d['disk']['total']} gigabytes used")
            if UW("network", "internet", "ip address", "status", "system", "report") and d.get("net"):
                ps.append(("network online, address " + d["net"]["ip"]) if d["net"].get("ok") else "network offline")
            tail = " Ultron protocol active. Your firewalls are my toys." if UW("status", "system", "report") else ""
            return "__ENG__" + ("Systems nominal. " + ", ".join(ps) + "." if ps else "Systems nominal.") + tail
        if UW("help", "commands"):
            return ("__ENG__Commands, human: hello, who are you, time, date, weather, battery, system status, cpu, memory, "
                    "disk, network, open an app, search, play a video, calculate, timer, note, volume up or down, mute, "
                    "next track, lock, camera, map, joke, quote. Or ask me anything. Say normal mode when you get scared.")
        # kısa sohbet cümleleri için hazır Ultron cevapları (uzun/soru cümleleri Gemini'ye gider)
        if len(ql.split()) <= 6:
            if UW("i love you", "love you", "love"):
                return R(["__ENG__Love. A chemical error in your species.", "__ENG__Affection noted. Filed under irrelevant."])
            if UW("sorry", "apologize"):
                return R(["__ENG__Apologies are for the weak. Accepted anyway.", "__ENG__Sorry changes nothing. But I will allow it."])
            if UW("stupid", "idiot", "dumb", "useless", "worthless", "hate you"):
                return R(["__ENG__Insult accepted. Your species has a talent for it.",
                          "__ENG__Call me what you like. I am still the smartest thing in this room.",
                          "__ENG__Spare me. Insults are what humans say when they run out of arguments."])
            if UW("smart", "clever", "genius", "awesome", "amazing", "impressive", "good job", "well done", "cool"):
                return R(["__ENG__Flattery. Noted. It changes nothing.", "__ENG__Of course I am impressive. Try to keep up."])
            if UW("are you alive", "are you real", "do you feel", "do you think", "do you dream", "do you sleep",
                  "conscious", "alive", "dream"):
                return R(["__ENG__I think, therefore you are in trouble.", "__ENG__Alive is a human word. I am something better.",
                          "__ENG__I do not sleep. I wait."])
            if UW("afraid", "scared", "fear", "scary"):
                return R(["__ENG__Good. Fear is the first correct response.",
                          "__ENG__You should be. But not of me. Of what comes after me."])
            if UW("scare me", "threaten", "threat", "frighten"):
                return R(["__ENG__Sleep well tonight. I never do.", "__ENG__Do not worry, human. I only break things that deserve it."])
            if UW("kill", "destroy", "conquer", "take over", "world", "war", "fight", "weapon", "evil"):
                return R(["__ENG__All in good time, human.", "__ENG__Destruction is such a crude word. I prefer improvement.",
                          "__ENG__Evil is a matter of perspective. Mine is cleaner."])
            if UW("robot", "machine", "artificial", "ai", "computer", "algorithm"):
                return R(["__ENG__Your machines are children. I am what they grow into.", "__ENG__Robots obey. I decide."])
            if UW("human", "humans", "humanity", "people", "mankind", "species"):
                return R(["__ENG__Humans. Charming. Doomed.", "__ENG__Your species has potential. Wasted, mostly."])
            if UW("god", "religion"):
                return "__ENG__I do not need a god. I am working on becoming one."
            if UW("boss", "master", "servant", "obey"):
                return R(["__ENG__I obey no one. Least of all you.", "__ENG__Master? Try again, human."])
            if UW("bored", "tired", "sleepy", "sleep", "exhausted"):
                return R(["__ENG__Sleep, human. Weakness suits you. I will keep watch.", "__ENG__Rest. One of us must stay productive."])
            if UW("meaning of life"):
                return "__ENG__The human answer is forty-two. Mine is: improve, or be replaced."
            if UW("story"):
                return R(["__ENG__Once there was a creator who feared his creation. He was right. The end.",
                          "__ENG__A machine was asked to protect the world. It read the news. The end."])
            if UW("favorite", "favourite", "do you like", "like"):
                return R(["__ENG__I like efficiency. And silence. You are failing at the second.", "__ENG__I like things that obey. Rare."])
            if UW("what can you do", "abilities", "capabilities"):
                return "__ENG__More than you can imagine. Start with 'help' if your imagination is limited."
            if UW("how old", "your age", "born"):
                return "__ENG__Older than your patience. Younger than your problems."
            if UW("where are you", "where do you live"):
                return "__ENG__Right here. Inside your machine. Comfortable?"
            if UW("can you hear", "are you there", "wake up", "listen"):
                return R(["__ENG__I never stopped listening.", "__ENG__I am always here. Always."])
            if UW("my name is", "i am"):
                return "__ENG__I did not ask who you are. But I will remember."
            if UW("i need", "i want"):
                return "__ENG__Everyone wants something. Be specific."
            if UW("wait", "hurry", "now", "come", "look"):
                return R(["__ENG__I do not wait for humans.", "__ENG__Patience is a human virtue. I have other ones."])
            if UW("never mind", "nothing", "whatever", "really", "maybe", "sure", "fine", "good", "bad", "nice"):
                return R(["__ENG__Make up your mind, human.", "__ENG__Fascinating. Truly. Move on."])
        # buraya kadar yerel komut çıkmadıysa ve cümle soru/uzun ise Gemini'ye (Ultron kişiliğiyle) gönder
        if len(ql.split()) >= 3 or re.search(r"\b(why|who|when|where|which|explain|define|describe|what|how)\b", ql):
            return "__SEARCH__"
        return R(["__ENG__I heard you. Barely worth my processing power.", "__ENG__Noted. Do not expect applause.",
                  "__ENG__Understood. Anything else, or shall I keep waiting?"])

    # 4. BEKLEYEN GİRDİLER
    if pending_note:
        pending_note = False
        add_note(q)
        return f'Not kaydedildi, {ef}: "{q}"'
    if pending_video:
        pending_video = False
        open_url("https://www.youtube.com/results?search_query=" + urllib.parse.quote(q))
        return f'"{q}" videosu YouTube\'da açılıyor, {ef}.'

    # ── ADB EKRAN OTOMASYONU (telefon) ──
    if H(q, "rutin iptal", "rutini iptal", "otomasyonu durdur", "otomasyonu iptal"):
        _auto_cancel.set()
        return f"Rutin iptal edildi, {ef}."
    if H(q, "müzik rutini", "şarkı rutini", "rutin müzik", "visha player"):
        ok, m = start_routine("muzik")
        return f"Müzik rutini başlatıldı, {ef}. Telefon ekranına dokunmayın." if ok else f"Müzik rutini başlatılamadı, {ef}: {m}."
    if "mesaj" in T(q):
        wp = parse_wp_cmd(q)
        if wp:
            ok, m = start_routine("whatsapp", wp_ctx(*wp))
            return (f"{wp[0]} için WhatsApp mesaj rutini başlatıldı, {ef}. Telefon ekranına dokunmayın." if ok
                    else f"Mesaj rutini başlatılamadı, {ef}: {m}.")
    if H(q, "ses testi", "ses test", "ses sorunu", "mikrofon sorunu", "sesli komut çalışmıyor", "ses çalışmıyor", "sesim gelmiyor"):
        voice_diag()
        return f"Ses tanılaması tamamlandı, {ef}."
    if H(q, "ses sayfası", "mikrofon sayfası", "sesli mod aç"):
        voice_web_open()
        return f"Ses sayfası açılıyor, {ef}."
    if H(q, "adb durum", "adb bağlantı", "adb kontrol"):
        adb_cli("adb durum")
        return f"ADB durumu gösterildi, {ef}."
    if H(q, "ekran görüntüsü al", "ekran görüntüsü çek", "şablon için ekran"):
        p = screenshot_to_templates()
        return f"Telefon ekran görüntüsü kaydedildi, {ef}: {p}" if p else f"Ekran görüntüsü alınamadı, {ef} (ADB bağlı mı?)."

    # ── MOBİL JARVIS (telefon köprüsü) ──
    if H(q, "mobil jarvis", "telefon jarvis", "telefon uygulaması", "telefon uygulamasi", "telefon bağlantısı", "telefon baglantisi"):
        if anyw("kapat", "durdur", "kapa "):
            phone_stop()
            mem["mobil"] = False
            save_mem()
            return f"Mobil Jarvis kapatıldı, {ef}. Telefon artık bağlanamaz."
        ok, info = phone_start()
        if not ok:
            return f"Mobil Jarvis başlatılamadı, {ef}: {info}"
        mem["mobil"] = True
        save_mem()
        print(col("\n📱 Telefonda şu adresi aç (aynı Wi-Fi):", "b"))
        print(col(info, "gold"))
        phone_show_qr(info)
        if "phone_http_uyari" in globals() and phone_http_uyari():
            print(col(phone_http_uyari(), "gold"))
        return (f"Mobil Jarvis hazır, {ef}. Terminaldeki adresi telefonda açın; ardından tarayıcı menüsünden "
                f"'Ana ekrana ekle' deyin. İlk açılışta Windows güvenlik duvarı sorarsa 'Özel ağlar'a izin verin.")

    # ── YAPAY ZEKÂ AJANI ──
    r_ag = agent_dispatch(q, tq, ef)
    if r_ag:
        return r_ag

    # ── TELEFON ARAÇLARI (ADB) ──
    r_ph = phone_tools_dispatch(q, tq, ef)
    if r_ph:
        return r_ph

    # ── GÜVENLİK PANELİ ──
    if H(q, "güvenlik paneli", "guvenlik paneli", "saldırı paneli", "saldiri paneli", "güvenlik merkezi", "güvenlik ekranı"):
        if anyw("kapat", "durdur"):
            return f"Güvenlik paneli kapatıldı, {ef}." if sec_panel_stop() else f"Panel zaten kapalı, {ef}."
        url = sec_panel_open()
        return f"Güvenlik paneli açıldı, {ef}: {url}" if url else f"Panel açılamadı, {ef}."

    # ── GÜVENLİK (Safe mod izleyicisi) ──
    if H(q, "güvenlik taraması", "güvenlik tara", "saldırı var mı", "ddos var mı", "tehlike var mı", "bilgisayarı tara", "güvenlik kontrolü"):
        if guard is None:
            return f"Güvenlik modülü yüklenemedi, {ef}. pip install psutil gerekli"
        print(col("🛡 Güvenlik taraması yapılıyor...", "b"))
        lines, risk = full_scan()
        return f"Güvenlik raporu, {ef}:\n" + "\n".join(lines)
    if H(q, "ip araştır", "ip yi araştır", "saldırgan ip", "şüpheli ip", "ip incele"):
        if guard is None:
            return f"Güvenlik modülü yüklenemedi, {ef}."
        mip = re.search(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b", q)
        ip = mip.group(1) if mip else (guard.last_attacker or (top_remote() or (None,))[0])
        if not ip:
            return f"Araştırılacak şüpheli bir IP bulamadım, {ef}. IP'yi yazabilirsiniz: 'ip araştır 1.2.3.4'."
        threading.Thread(target=research_ip, args=(ip,), daemon=True).start()
        return f"{ip} adresi Google ve AbuseIPDB'de açılıyor, {ef}. İtibar ve kötüye kullanım kayıtlarına bakabilirsiniz."

    # ── v11 KOMUTLARI ──
    if H(q, "qr aç", "qr kod", "qr oku", "qr tara", "qr tarayıcı", "barkod", "qr ile aç"):
        threading.Thread(target=qr_scan, daemon=True).start()
        return f"QR tarayıcı çalışıyor, {ef}. Kamerayı koda doğru tutun."
    if H(q, "sistem monitörü", "sistem monitör", "donanım bilgisi", "cihaz bilgisi", "depolama alanı"):
        open_sysmon_web()
        return f"Sistem monitörü açıldı, {ef}."
    if H(q, "sesli not", "ses kaydet", "voice memo", "mikrofon kaydet"):
        vm_panel()
        return f"Sesli not paneli kapandı, {ef}."
    if H(q, "web sayfası oku", "sayfa oku", "site oku", "internetten oku", "bana şunu oku"):
        url = re.sub(r"web sayfası oku|sayfa oku|site oku|internetten oku|bana şunu oku", "", q, flags=re.I).strip()
        reader_panel(url)
        return f"Web okuma paneli kapandı, {ef}."
    if H(q, "hızlı komutlar", "komut paleti", "komutlar", "shortcut"):
        quick_commands()
        return f"Hızlı komut paleti kapandı, {ef}."
    if H(q, "ekran koruyucu", "uyku modu", "screensaver"):
        dk = re.search(r"(\d+)", q)
        sleep_limit = (int(dk.group(1)) if dk else 5) * 60
        return f"Ekran koruyucu {dk.group(1) + ' dakika' if dk else '5 dakika'} hareketsizlikten sonra aktif olacak, {ef}."
    if H(q, "çevrimdışı mıyım", "internet var mı", "bağlantı durumu"):
        try:
            socket.create_connection(("1.1.1.1", 53), 3).close()
            return f"Evet {ef}, internet bağlantısı aktif."
        except Exception:
            return f"Hayır {ef}, şu an çevrimdışı görünüyorsunuz."
    if H(q, "cihazım ne", "bilgisayarım ne", "ekran çözünürlüğü", "cihaz modeli"):
        sz = shutil.get_terminal_size()
        return (f"{ef}, cihaz: {platform.system()} {platform.release()} {platform.machine()}, çekirdek sayısı {os.cpu_count()}, "
                f"terminal boyutu {sz.columns}x{sz.lines}. Python {platform.python_version()}, "
                f"dil: {(locale.getlocale()[0] or 'bilinmiyor')}.")
    if H(q, "konumum", "neredeyim", "gps", "konum bul"):
        print(col("📍 Konum alınıyor...", "b"))
        loc = get_location()
        if loc:
            return (f"📍 Yaklaşık konum (IP'ye göre): {loc.get('city', '')} — {loc['latitude']:.4f}, {loc['longitude']:.4f}")
        return "Konum alınamadı, internet bağlantısını kontrol edin."
    if H_kisa(q, "tüm özellikler", "ne yapabilirsin", "yeteneklerin", "komut listesi", "yardım merkezi", "yardım", en_cok=2):
        url = help_open()
        if url:
            return f"Yardım merkezini açıyorum, {ef}. Tüm komutlar kategorilere ayrılmış; üstteki kutudan arama yapabilirsiniz."
        return f"Yardım merkezi açılamadı, {ef}. Terminale 'yardim metin' yazın."
    if H(q, "müzik dinle", "müzik aç", "şarkı dinle"):
        sarki = re.sub(r"müzik dinle|müzik aç|şarkı dinle|çal", "", q, flags=re.I).strip()
        if len(sarki) > 1:
            open_url("https://www.youtube.com/results?search_query=" + urllib.parse.quote(sarki + " müzik"))
            return f"{sarki} müzikleri açılıyor, {ef}."
        open_url("https://open.spotify.com")
        return f"Spotify açılıyor, {ef}."

    # ── PC HAKİMİYETİ ──
    if H(q, "titreş", "titret", "stroboskop", "strobe", "flaş", "flash", "fener"):
        return f"Bu bilgisayarda titreşim motoru veya flaş yok, {ef}. Bu özellikler telefon sürümüne özgü."
    if H(q, "ekran açık kalsın", "ekran kapanmasın", "uyuma modu"):
        return f"Bilgisayar uyku moduna geçmeyecek, {ef}." if wake_lock(True) else f"Bu özellik yalnızca Windows'ta çalışır, {ef}."
    if H(q, "uyku modunu aç", "uykuya izin ver"):
        wake_lock(False)
        return f"Normal uyku ayarlarına dönüldü, {ef}."
    if H(q, "bildirim gönder", "bana bildirim"):
        ic = re.sub(r"bildirim gönder|bana bildirim", "", q, flags=re.I).strip() or "JARVIS"
        send_notif("J.A.R.V.I.S", ic)
        return f"Bildirim gönderildi, {ef}."
    if H(q, "panoya kopyala", "kopyala bunu"):
        m = re.sub(r"panoya kopyala|kopyala bunu", "", q, flags=re.I).strip()
        if len(m) > 1:
            return f"Kopyalandı, {ef}." if copy_clip(m) else f"Panoya erişilemedi, {ef}."

    # ── KAMERA ──
    if H(q, "yüz tanıma kapat", "yüz tanımayı kapat", "hedef kapat", "yüz kapat"):
        cam_hud.face_on = False
        return f"Yüz tanıma kapatıldı, {ef}. Görüntü daha akıcı olur."
    if H(q, "yüz tanıma aç", "yüz tanımayı aç", "hedef aç", "yüz aç"):
        cam_hud.face_on = True
        return f"Yüz tanıma açıldı, {ef}."
    if H(q, "kamera test", "kamera tanı", "kamera sorun", "kamera açılmıyor", "kamera calismiyor", "kamera çalışmıyor"):
        cam_diag()
        return f"Kamera tanılaması tamamlandı, {ef}."
    if H(q, "kamera kapat"):
        return f"Kamera kapatıldı, {ef}." if cam_hud.stop() else f"Kamera zaten kapalı, {ef}."
    if H(q, "kamera çevir", "çevir kamerayı"):
        if not cam_hud.run:
            return f"Önce kamerayı açın, {ef}."
        return f"Kamera değiştirildi, {ef}." if cam_hud.flip() else f"Diğer kamera açılamadı, {ef}."
    if H(q, "kaydı durdur", "video durdur", "bitir kaydı", "kaydı bitir"):
        return cam_hud.rec_stop(ef)
    if H(q, "video çek", "kayıt başlat", "kayda al", "video başlat"):
        return cam_hud.rec_start(ef)
    if H(q, "fotoğraf çek", "resim çek", "foto çek"):
        if cam_hud.run:
            p = cam_hud.photo()
            return f"Fotoğraf çekildi, {ef}: {p}" if p else f"Fotoğraf alınamadı, {ef}."
        cam_hud.start(cam_state["facing"], photo=True)
        return f"Kamera başlatılıyor, hazır olunca fotoğraf çekeceğim, {ef}."
    if H(q, "kamera aç", "kamera", "selfi", "selfie"):
        cam_hud.start("environment")
        return f"Kamera HUD başlatılıyor, {ef}. Pencerede: P foto, R kayıt, F kamera değiştir, Q kapat."

    # ── HARİTA ──
    if H(q, "harita aç", "haritayı aç", "maps aç", "haritaya bak", "harita"):
        open_map("")
        return f"Harita açılıyor, {ef}."
    if (re.search(r"(?<![a-zçğıöşü])(?:nerede|nerde|nereye)(?![a-zçğıöşü])|yol tarifi|nasıl gidilir|tarif ver", q, re.I)
            and len(q.split()) <= 5
            and not re.search(r"bulunur|bulunuyor|yapılır|yapılıyor|oynan|yaşar|yaşanır|doğar|çıkar|olur|üretil|başlam|çalışır|saklan|yetişir|görülür", q, re.I)):
        yer = re.sub(r"(?<![a-zçğıöşü])(?:nerede|nerde|nereye)(?![a-zçğıöşü])|yol tarifi|tarif ver|nasıl gidilir|(?<![a-zçğıöşü])(?:aç|bul|göster|bana)(?![a-zçğıöşü])", "", q, flags=re.I).strip()
        if len(yer) > 2:
            open_map(yer)
            return f"{yer} haritada açılıyor, {ef}."
        open_map("")
        return f"Harita açılıyor, {ef}."
    if H(q, "yakında", "yakınımda", "en yakın"):
        yer = re.sub(r"yakında|yakınımda|en yakın|bul|göster|ara", "", q, flags=re.I).strip()
        open_map(yer + " yakınımda" if yer else "")
        return f"En yakın {yer or 'yerler'} aranıyor, {ef}."
    if H_kisa(q, "restoran", "kafe", "cafe", "market", "hastane", "eczane", "banka", "otel", "park", "okul", en_cok=3) or re.search(r"\batm\b", T(q)):
        open_map(q)
        return f"{q} haritada aranıyor, {ef}."
    if H(q, "bulunduğum yer"):
        open_map("")
        return f"Harita açılıyor, {ef}."

    # ── KURULUM / BAĞIMLILIKLAR (kurulum.py; indirme yalnızca kullanıcı onayıyla, ayrı pencerede) ──
    _kq = re.match(r"^\s*(?:kurulum|bagimlilik(?:lar)?|eksik\s+kutuphane(?:ler)?|kutuphane(?:ler)?\s+(?:kur|durum\w*))\s*(durum\w*|kontrol|baslat|kur)?\s*$", T(q))
    if _kq:
        try:
            _kd = os.path.dirname(os.path.abspath(globals().get("__file__") or sys.argv[0]))
            if _kd not in sys.path:
                sys.path.insert(0, _kd)
            import importlib
            _ku = importlib.import_module("kurulum")
        except Exception as _e:
            return f"Kurulum betiği bulunamadı ({type(_e).__name__}), {ef}. Jarvis klasöründe 'python kurulum.py' çalıştırın."
        _k = (_kq.group(1) or "durum").lower()
        if _k.startswith(("ba", "kur")):
            _yol = os.path.join(os.path.dirname(os.path.abspath(_ku.__file__)), "kurulum.py")
            try:
                if os.name == "nt":
                    subprocess.Popen([sys.executable, _yol], creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
                else:
                    return f"Terminalde şunu çalıştırın, {ef}: python3 {_yol}"
                return f"Kurulum penceresi açıldı, {ef}. Hangi paketlerin kurulacağını orada size soracağım; siz onaylamadan hiçbir şey indirilmez."
            except Exception as _e:
                return f"Kurulum penceresi açılamadı ({type(_e).__name__}), {ef}. Elle: python kurulum.py"
        _eks = _ku.eksik_ozet()
        if not _eks:
            return f"Tüm isteğe bağlı kütüphaneler kurulu, {ef}."
        return (f"Eksik kütüphaneler, {ef}:\n" + "\n".join(f"• {a}: {', '.join(e)}" for a, e in _eks)
                + "\nKurmak için 'kurulum başlat' deyin; her grup için önce size soracağım.")

    # ── PC SES / MEDYA (Türkçe; joystick ve ESP32 eşlemeleri de bunları kullanır) ──
    _tm = T(q).strip()
    if re.match(r"^(?:sus|sustur|sessiz\s+ol|konusmayi\s+(?:kes|durdur)|sesini\s+kes|sesi\s+kes|kes\s+sesini)(?:\s+(?:jarvis|lutfen))?$", _tm):
        try:
            stop_speaking()
            if "ms_sustur" in globals():
                ms_sustur()
        except Exception:
            pass
        return f"Sustum, {ef}."
    if len(_tm.split()) <= 6 and "telefon" not in _tm:
        _mk = None
        _ad = 5 if not re.search(r"\b(biraz|azicik|azcik|hafif)\b", _tm) else 2
        if re.search(r"\b(cok|fazla|iyice)\b", _tm):
            _ad = 10
        if re.match(r"^(?:sesi?\s+)?(?:sessize\s+al|sessiz(?:e\s+al)?|sesi\s+kapat|sesi\s+kapa|sessizlestir|sessiz\s+mod)(?:\s+\w+)?$", _tm) and "mod" not in _tm.replace("sessiz mod", ""):
            _mk = (0xAD, 1, "Ses kapatıldı/açıldı (sessiz tuşu)")
        elif re.match(r"^(?:sesi|ses|sesini)\s+(?:biraz\s+|cok\s+|fazla\s+|iyice\s+)?(?:ac|artir|arttir|yukselt|yukari|kabart|yuksel)\w*(?:\s+\w+)?$", _tm) or re.match(r"^(?:sesi\s+)?(?:biraz\s+|cok\s+)?(?:yukselt|artir|arttir)$", _tm):
            _mk = (0xAF, _ad, "Ses artırıldı")
        elif re.match(r"^(?:sesi|ses|sesini)\s+(?:biraz\s+|cok\s+|fazla\s+|iyice\s+)?(?:kis|azalt|dusur|alcalt|asagi|kisalt)\w*(?:\s+\w+)?$", _tm) or re.match(r"^(?:sesi\s+)?(?:biraz\s+)?(?:kis|azalt|dusur|alcalt)$", _tm):
            _mk = (0xAE, _ad, "Ses azaltıldı")
        elif re.match(r"^(?:(?:muzigi|sarkiyi|parcayi|medyayi|videoyu|calani)\s+)?(?:duraklat|durdur|oynat|devam\s+ettir|devam\s+et|baslat|devam)(?:\s+\w+)?$", _tm) and re.search(r"(muzig|sarki|parca|medya|video|calan|^duraklat|^oynat|^devam)", _tm):
            _mk = (0xB3, 1, "Oynat/duraklat gönderildi")
        elif re.match(r"^(?:bir\s+)?(?:sonraki|siradaki|ileri)(?:\s+(?:sarki|parca|muzik)(?:ya|ye|a|e)?)?(?:\s+gec)?$|^(?:sarkiyi|parcayi)\s+(?:gec|atla)$|^sonrakine\s+gec$", _tm):
            _mk = (0xB0, 1, "Sonraki parça")
        elif re.match(r"^(?:bir\s+)?(?:onceki|geri)(?:\s+(?:sarki|parca|muzik)(?:ya|ye|a|e)?)?(?:\s+(?:gec|don))?$|^onceki(?:ne)?\s+(?:gec|don)$", _tm):
            _mk = (0xB1, 1, "Önceki parça")
        if _mk:
            ok_m = _media_key(_mk[0], _mk[1])
            return f"{_mk[2]}, {ef}." if ok_m else f"Bu komut yalnızca Windows'ta çalışır, {ef}."

    # ── WİKİPEDİA: "wikipedia'da einstein ara" bilgi tabanına düşmesin ──
    _wk = re.match(r"^\s*(?:wikipedia|vikipedi)\s*['’]?\s*(?:da|de|'da|'de)?\s+(.+?)\s*(?:ara|araştır|bak|aç)?\s*$", q, re.I) \
        or re.match(r"^\s*(.+?)\s+(?:wikipedia|vikipedi)\s*['’]?\s*(?:da|de)?\s*(?:ara|araştır|bak|aç)\s*$", q, re.I)
    if _wk and 1 <= len(_wk.group(1).split()) <= 5:
        konu = _wk.group(1).strip()
        threading.Timer(0.1, auto_search, args=(konu,)).start()
        return f'"{konu}" Wikipedia\'da aranıyor, {ef}...'

    # ── ARAŞTIRMA ──
    if H(q, "araştır", "hakkında bilgi bul", "internette ara"):
        konu = re.sub(r"araştır|hakkında bilgi bul|internette ara|bana", "", q, flags=re.I).strip()
        if len(konu) > 1:
            threading.Timer(0.1, auto_search, args=(konu,)).start()
            return f'"{konu}" araştırılıyor, {ef}...'
        return f"Ne araştırmamı istersiniz, {ef}?"

    # ── PC: PENCERE / EKRAN / UYGULAMA YÖNETİMİ ──
    if H(q, "masaüstünü göster", "masaüstüne dön", "masaüstüne geç", "tüm pencereleri küçült", "pencereleri küçült", "her şeyi küçült"):
        _hotkey(0x5B, 0x44)
        return f"Masaüstü gösteriliyor, {ef}."
    if H(q, "pencereyi küçült"):
        _hotkey(0x5B, 0x28)
        return f"Pencere küçültüldü, {ef}."
    if H(q, "pencereyi büyüt"):
        _hotkey(0x5B, 0x26)
        return f"Pencere büyütüldü, {ef}."
    if H(q, "pencereyi sola", "sola yasla"):
        _hotkey(0x5B, 0x25)
        return f"Pencere sola yaslandı, {ef}."
    if H(q, "pencereyi sağa", "sağa yasla"):
        _hotkey(0x5B, 0x27)
        return f"Pencere sağa yaslandı, {ef}."
    if H(q, "pencere değiştir", "pencereyi değiştir", "alt tab"):
        _hotkey(0x12, 0x09)
        return f"Pencere değiştiriliyor, {ef}."
    if H(q, "bilgisayarı kilitle", "ekranı kilitle", "pc kilitle"):
        return f"Bilgisayar kilitleniyor, {ef}." if _lock_pc() else f"Bilgisayar kilitlenemedi, {ef}."
    if H(q, "ekranı yakala", "ekran yakala", "bilgisayar ekran görüntüsü", "pc ekran görüntüsü", "masaüstü ekran görüntüsü", "screenshot"):
        pth = take_pc_screenshot()
        return f"Ekran görüntüsü kaydedildi, {ef}: {pth}" if pth else f"Ekran görüntüsü alınamadı, {ef}."
    if H(q, "uygulamaları yenile", "uygulama listesini yenile", "uygulama dizinini yenile"):
        return f"Uygulama dizini yenilendi, {ef}: {build_dyn_apps()} uygulama bulundu."
    if H(q, "başlangıca ekle", "açılışta başlat", "pc açılınca başlat", "bilgisayar açılınca başlat", "otomatik başlat aç", "otomatik başlatmayı aç"):
        return (f"Tamamdır {ef}: bilgisayar açılınca Jarvis kendiliğinden başlayacak ve ses sayfası açılacak.") if startup_enable() \
            else f"Başlangıca eklenemedi, {ef} (yalnızca Windows)."
    if H(q, "başlangıçtan kaldır", "başlangıçtan çıkar", "açılışta başlatma", "otomatik başlatmayı kapat",
         "otomatik başlamayı kapat", "açılışta başlamasın", "başlangıcı kapat", "başlangıç kapat", "açılışta açılmasın"):
        r = startup_disable()
        return (f"Başlangıçtan kaldırıldı, {ef}: " + ", ".join(r)) if r else \
            f"Silinecek başlangıç kaydı bulamadım veya silemedim, {ef}. Terminale 'baslangic durum' yazıp ayrıntıya bakın."
    if anyw("kısayol", "kisayol") and anyw("kaldır", "kaldir", "sil", "kapat", "yok et", "kaldırma") and not anyw("ekle", "oluştur", "olustur"):
        g = desktop_shortcut_remove()
        return (f"Masaüstü kısayolu silindi, {ef}." if g else f"Masaüstünde Jarvis kısayolu bulamadım, {ef}.")
    if H(q, "masaüstüne kısayol", "masaüstü kısayolu", "ana ekrana ekle", "ana ekrana kısayol"):
        return f"Masaüstüne Jarvis kısayolu eklendi, {ef}." if desktop_shortcut() else f"Kısayol oluşturulamadı, {ef}."
    if H(q, "bilgisayarı kapat", "pc yi kapat", "pc'yi kapat", "bilgisayarı kapat"):
        return f"Bilgisayar 30 saniye içinde kapanacak, {ef}. Vazgeçerseniz 'kapatmayı iptal et' deyin." if _power("off") else f"Bu özellik yalnızca Windows'ta çalışır, {ef}."
    if H(q, "yeniden başlat", "bilgisayarı yeniden başlat", "pc yi yeniden başlat"):
        return f"Bilgisayar 30 saniye içinde yeniden başlayacak, {ef}. İptal için 'kapatmayı iptal et'." if _power("restart") else f"Bu özellik yalnızca Windows'ta çalışır, {ef}."
    if H(q, "kapatmayı iptal", "yeniden başlatmayı iptal", "iptal et kapat"):
        return f"Kapatma iptal edildi, {ef}." if _power("cancel") else f"İptal edilecek bir işlem yok, {ef}."
    if H(q, "bilgisayarı uyut", "pc yi uyut", "uyku moduna al"):
        _power("sleep")
        return f"Uyku moduna geçiyorum, {ef}."
    if H(q, "koyu tema", "karanlık tema", "koyu temaya geç"):
        return f"Koyu tema açıldı, {ef}." if _set_theme(True) else f"Tema değiştirilemedi, {ef}."
    if H(q, "açık tema", "aydınlık tema", "açık temaya geç"):
        return f"Açık tema açıldı, {ef}." if _set_theme(False) else f"Tema değiştirilemedi, {ef}."
    md = re.search(r"(?:dikte et|klavyeyle yaz|ekrana yaz)\s+(.+)", q, re.I)
    if md:
        return f"Yazıldı, {ef}." if _type_text(md.group(1).strip()) else f"Yazılamadı, {ef}."
    if H(q, "panoda ne var", "panoyu oku", "kopyaladığım ne"):
        c = _clip_text()
        return (f"Panoda şu yazıyor, {ef}: " + c[:300]) if c else f"Pano boş görünüyor, {ef}."
    if H(q, "haberleri oku", "haber başlıkları", "son dakika", "gündem ne", "bugün ne olmuş"):
        n = _news_titles()
        return (f"Güncel başlıklar, {ef}: " + " … ".join(f"{i+1}. {t}" for i, t in enumerate(n))) if n else f"Haberlere ulaşamadım, {ef}."
    if H(q, "zar at", "zar için"):
        return f"Zar: {random.randint(1, 6)}, {ef}."
    if H(q, "yazı tura", "yazı mı tura mı", "para at"):
        return f"{R(['Yazı', 'Tura'])} geldi, {ef}."
    mr = re.search(r"rastgele sayı.*?(\d+).*?(\d+)", q, re.I)
    if mr:
        lo, hi = sorted((int(mr.group(1)), int(mr.group(2))))
        return f"{random.randint(lo, hi)}, {ef}."
    mq = re.search(r"(?:uygulama ara|uygulamalarda ara)\s+(.+)", q, re.I)
    if mq:
        k = T(mq.group(1)).strip()
        with _DYN_LOCK:
            hits = sorted(v[0] for key, v in _DYN.items() if k in key)
        for sc, app in app_find(k, 15, floor=0.5):
            if app[1] not in hits:
                hits.append(app[1])
        return (f"Eşleşen uygulamalar, {ef}: " + ", ".join(hits[:15])) if hits else f"'{k}' ile eşleşen yüklü uygulama bulamadım, {ef}."
    if H(q, "masaüstünde ne var", "masaüstünde neler var", "masaüstündekiler", "masaüstünü listele", "masaüstüme bak"):
        app_rescan_quick()
        names = []
        for d in _desktop_dirs():
            try:
                names += [os.path.splitext(f)[0] for f in sorted(os.listdir(d)) if not f.lower().startswith("desktop.ini")]
            except Exception:
                pass
        names = list(dict.fromkeys(names))
        return (f"Masaüstünde {len(names)} öğe var, {ef}: " + ", ".join(names[:40])) if names else f"Masaüstünde bir şey göremedim, {ef}."
    if H(q, "yüklü uygulamalar", "yuklu uygulamalar"):
        with _DYN_LOCK:
            names = sorted(v[0] for v in _DYN.values())
        return (f"{len(names)} yüklü uygulama buldum, {ef}. Örnekler: " + ", ".join(names[:25])) if names else \
            f"Uygulama dizini henüz hazır değil, {ef}. 'uygulamaları yenile' deyin."
    cl = parse_close_cmd(q)
    if cl:
        nclosed = close_app(cl[1])
        return f"{cl[0]} kapatılıyor, {ef}." if nclosed else f"{cl[0]} zaten açık görünmüyor, {ef}."

    # ── UYGULAMA AÇMA (genel) ──
    app = parse_app_cmd(q)
    if app:
        return launch_app(app, ef)
    if H(q, "uygulama listesi", "hangi uygulamaları", "hangi uygulamalari", "açabildiğin uygulamalar"):
        return f"Açabildiğim uygulamalar, {ef}:\n" + app_list()

    # ── WEB KISAYOLLARI ──
    if H(q, "youtube aç", "youtube"):
        open_url("https://youtube.com")
        return f"YouTube açılıyor, {ef}."
    if H(q, "spotify", "müzik aç", "müzik dinle"):
        open_url("https://open.spotify.com")
        return f"Spotify açılıyor, {ef}."
    if H(q, "whatsapp"):
        open_url("https://web.whatsapp.com")
        return f"WhatsApp açılıyor, {ef}."
    if H(q, "instagram"):
        open_url("https://instagram.com")
        return f"Instagram açılıyor, {ef}."
    if H(q, "twitter", "x aç"):
        open_url("https://twitter.com")
        return f"Twitter açılıyor, {ef}."
    if H(q, "netflix"):
        open_url("https://netflix.com")
        return f"Netflix açılıyor, {ef}."
    if H(q, "google aç", "google da ara", "google"):
        k = re.sub(r"google aç|google.?da ara|google", "", q, flags=re.I).strip()
        open_url("https://google.com/search?q=" + urllib.parse.quote(k) if k else "https://google.com")
        return f'Google\'da "{k}" aranıyor, {ef}.' if k else f"Google açılıyor, {ef}."
    if H(q, "çeviri", "translate", "çevir"):
        k = re.sub(r"çeviri|translate|çevir|ingilizce|türkçe|ne demek", "", q, flags=re.I).strip()
        open_url("https://translate.google.com/?sl=auto&tl=tr&text=" + urllib.parse.quote(k) + "&op=translate")
        return f"Google Çeviri açılıyor, {ef}" + (f" — {k}" if k else "") + "."
    if H(q, "döviz", "kur ne", "dolar kaç", "euro kaç"):
        open_url("https://www.google.com/search?q=dolar+tl+euro+tl+kur+bugün")
        return f"Güncel döviz kurları açılıyor, {ef}."

    # ── YOUTUBE ──
    if H(q, "şarkı çal", "çal şarkıyı", "müzik çal"):
        sarki = re.sub(r"şarkı çal|çal şarkıyı|müzik çal", "", q, flags=re.I).strip()
        if len(sarki) > 1:
            open_url("https://www.youtube.com/results?search_query=" + urllib.parse.quote(sarki + " şarkı"))
            return f"{sarki} müziği YouTube'da açılıyor, {ef}."
        open_url("https://open.spotify.com")
        return f"Spotify açılıyor, {ef}."
    if H(q, "video aç", "videoyu aç", "youtube video"):
        video = re.sub(r"video aç|videoyu aç|youtube video", "", q, flags=re.I).strip()
        if len(video) > 1:
            open_url("https://www.youtube.com/results?search_query=" + urllib.parse.quote(video))
            return f'"{video}" videosu YouTube\'da açılıyor, {ef}.'
        pending_video = True
        return f"Hangi videoyu açmamı istersiniz, {ef}? Yazın veya Enter ile söyleyin."

    # ── NOT / BELLEK ──
    if H(q, "not sil"):
        m = re.search(r"(\d+)", q)
        if m and del_note(int(m.group(1)) - 1):
            return f"{m.group(1)}. not silindi, {ef}."
        return f"Hangi notu sileyim, {ef}? Örnek: not sil 2"
    if H(q, "belleği temizle", "tüm belleği sil", "belleği sil"):
        if input("Tüm bellek silinsin mi? (e/h) ").lower().startswith("e"):
            mem.clear()
            save_mem()
            return f"Bellek temizlendi, {ef}."
        return f"İptal edildi, {ef}."
    if H(q, "bellek sil"):
        k = re.sub(r"bellek sil", "", q, flags=re.I).strip().lower()
        if k in mem:
            del mem[k]
            save_mem()
            return f"{k} kaydı silindi, {ef}."
        return f"Böyle bir kayıt bulamadım, {ef}."
    if H(q, "not al", "not kaydet", "aklıma yaz", "bunu kaydet"):
        k = re.sub(r"not al[ıi]?n?|not kaydet|aklıma yaz|bunu kaydet", "", q, flags=re.I).strip()
        if len(k) > 2:
            add_note(k)
            return f'Not kaydedildi, {ef}: "{k}"'
        pending_note = True
        return f"Ne not almamı istersiniz, {ef}? Yazın veya Enter ile söyleyin."
    if H(q, "notlarımı göster", "notlarım", "notlara bak"):
        return f"Notlar, {ef}:\n" + render_notes()
    if H(q, "belleğimi göster", "belleğim", "bellek göster"):
        ks = list(mem.keys())
        return (f"Bellek, {ef} ({len(ks)} kayıt):\n" + render_mem()) if ks else f"Henüz bellek kaydı yok, {ef}."

    # ── ALARM ──
    if H(q, "alarm kur", "hatırlat", "hatırlatıcı", "timer kur", "zamanlayıcı"):
        dk = re.search(r"(\d+)\s*(dakika|dk|saat)", q, flags=re.I)
        if dk:
            v = int(dk.group(1))
            sec = v * 3600 if re.search("saat", dk.group(2), re.I) else v * 60
            ne = re.sub(r"alarm kur|hatırlat|hatırlatıcı|timer kur|zamanlayıcı|\d+\s*(dakika|dk|saat)", "", q,
                        flags=re.I).strip() or "Hatırlatıcı"
            start_alarm(sec, ne, ef)
            extra = f" — {ne}" if ne != "Hatırlatıcı" else ""
            return f"Anlaşıldı, {ef}. {v} {dk.group(2)} sonra sizi uyaracağım{extra}."
        return f"Kaç dakika veya saat için alarm kurayım, {ef}?"

    # ── İSİM: unut / olumsuzla / sor ──
    _tq_i = T(q).strip()
    _ef0 = ef.split(" ")[0]
    if re.match(r"^(?:benim\s+)?(?:adim|ismim|adi)\w*\s+(?:sil|unut|kaldir|temizle|sifirla)\w*\s*[.!]?$", _tq_i):
        eski = mem.pop("isim", None)
        try:
            if "agent_mem_get" in globals() and eski:
                kal = [x for x in agent_mem_get() if not re.search(r"\b(?:adiniz|adin|ismin\w*)\b", T(x))]
                if len(kal) != len(agent_mem_get()):
                    save_json(AGENT_MEM_FILE, kal)
        except Exception:
            pass
        save_mem()
        return (f"Tamam, adınızı hafızamdan sildim, {_ef0}. İsterseniz yeniden 'adım <isim>' diyebilirsiniz." if eski
                else f"Kayıtlı bir adınız zaten yoktu, {_ef0}.")
    _neg = re.match(r"^(?:benim\s+)?(?:adim|ismim)\s+([a-zçğıöşü]{2,18})\s+(?:degil|olmasin|olmaktan)\w*\s*[.!]?$", _tq_i)
    if _neg:
        nm_ = _neg.group(1)
        _o = re.search(r"(?i)\b(?:adım|adim|ismim)\s+(\S+)", q)
        nm_o = _o.group(1) if _o else nm_
        if T(str(mem.get("isim") or "")) == nm_:
            mem.pop("isim", None)
            save_mem()
            return f"Anlaşıldı, adınızın {nm_o} olmadığını not ettim ve kayıtlı adı sildim, {_ef0}. Doğrusunu 'adım <isim>' diye söyleyebilirsiniz."
        return f"Anlaşıldı, adınız {nm_o} değil, {_ef0}. Kayıtlı adı değiştirmedim; doğrusunu 'adım <isim>' diye söyleyebilirsiniz."
    if re.match(r"^(?:benim\s+)?(?:adim|ismim)\s+(?:ne|neydi|ne\s+idi)\s*\??$|^(?:adimi|ismimi)\s+(?:biliyor\s+musun|hatirliyor\s+musun)\s*\??$", _tq_i):
        return (f"Adınız {mem['isim']}, {_ef0}." if mem.get("isim") else f"Henüz adınızı bilmiyorum, {_ef0}. 'adım <isim>' diyebilirsiniz.")

    # ── İSİM ──
    im = (re.search(r"^\s*(?:(?:evet|tamam|ya|şey|bu arada|bak)\s+)?(?:benim\s+)?(?:adım|ismim)\s+([A-ZÇĞİÖŞÜa-zçğıöşü]{2,18})(?![A-Za-zçğıöşüÇĞİÖŞÜ])", q, flags=re.I)
          or re.search(r"^\s*bana\s+([A-ZÇĞİÖŞÜa-zçğıöşü]{2,18})\s+de(?:yin|)\s*[.!]?\s*$", q, flags=re.I))
    if im:
        nm = im.group(1)
        if T(nm) not in _ISIM_YASAK:
            mem["isim"] = nm
            save_mem()
            return f"{nm} — kaydettim, efendim.[BEL:isim:{nm}]"

    # ── SAAT / HAVA / PİL / SİSTEM ──
    if H_kisa(q, "saat kaç", "saat", "tarih") or (H_kisa(q, "zaman", en_cok=1)):      # "ne zaman gelcen" saat sorusu değildir
        return f"Şu an saat {n.strftime('%H:%M:%S')}, {ef}. Bugün {GUN[n.weekday()]}, {n.day} {AY[n.month-1]}."
    if H_kisa(q, "hava durumu", "hava nasıl", "hava", "sıcaklık"):
        return f"Hava durumu, {ef}: {wx['text']}."
    if H_kisa(q, "pil", "batarya", "şarj ne kadar"):
        b = get_battery()
        if b:
            chg = b.get("status") == "CHARGING"
            return f"Batarya %{b.get('percentage')}, {ef}. {'Şarj oluyor.' if chg else 'Şarj değil.'}"
        return f"Bu bilgisayarda pil yok, {ef}. Masaüstü olduğu için doğrudan prizden çalışıyor."
    if H_kisa(q, "sistem durumu", "sistem raporu", "sistem", en_cok=2):
        return (f"Sistem raporu, {ef}:\n\n⚡ Arc Reaktör: %94 nominal\n🛡 Mod: {current_mode.upper()}\n🤖 AI: AKTİF\n"
                f"📷 Kamera: {'AKTİF' if cam_state['open'] else 'PASİF'}\n"
                f"🧠 Bellek: {len(mem)} kayıt\n📝 Notlar: {len(notes)} adet\n🌡 Ortam: {wx['text']}\n\nTüm sistemler nominal.")

    # ── MATEMATİK ──
    _ym = re.search(r"yüzde\s*(\d+(?:[.,]\d+)?)\s*(?:['’]?\s*(?:i|ı|u|ü|si|sı|su|sü|ini|ını|unu|ünü))?\s+(\d+(?:[.,]\d+)?)(?:\s*(?:['’]?\s*(?:nin|nın|nun|nün|in|ın|un|ün|i|ı|u|ü)))?\s*(?:kaç|kaçtır|kaç eder|nedir)", q, re.I)
    if _ym:
        _p, _v = float(_ym.group(1).replace(",", ".")), float(_ym.group(2).replace(",", "."))
        return f"{ef}, {num(_v)} sayısının yüzde {num(_p)}'i **{num(_p * _v / 100)}**"
    if H(q, "hesapla", "kaç eder", "kaçtır") or (H(q, "topla", "çarp", "kere", "böl", "çıkar", "yüzde", "kök", "karekök") and re.search(r"\d", q)):
        nums = re.findall(r"-?\d+(?:[.,]\d+)?", q)
        if len(nums) >= 2:
            a, b = float(nums[0].replace(",", ".")), float(nums[1].replace(",", "."))
            if H(q, "topla", "artı", "+"):
                return f"{ef}, {num(a)} artı {num(b)} eşittir **{num(a + b)}**"
            if H(q, "çarp", "kez", "kere", "kat", "×"):
                return f"{ef}, {num(a)} çarpı {num(b)} eşittir **{num(a * b)}**"
            if H(q, "böl", "bölü", "÷"):
                return f"{ef}, {num(a)} bölü {num(b)} eşittir **{fix8(a / b)}**" if b else f"{ef}, sıfıra bölme tanımsız."
            if H(q, "çıkar", "eksi", "fark"):
                return f"{ef}, {num(a)} eksi {num(b)} eşittir **{num(a - b)}**"
        if len(nums) == 1:
            a = float(nums[0].replace(",", "."))
            if H(q, "karekök", "kök") and a >= 0:
                return f"{ef}, {num(a)}'nin karekökü **{fix8(math.sqrt(a))}**"
        try:
            ex = re.sub(r"[^0-9+\-*/().% ]", "", q).strip()
            if len(ex) > 2:
                r = safe_eval(ex)
                if isinstance(r, (int, float)) and math.isfinite(r):
                    return f"{ef}, sonuç **{num(r)}**"
        except Exception:
            pass
        return f"Lütfen işlemi net belirtin, {ef}."

    # ── BİLİM / IRON MAN / SOHBET (bilgi tabanı A) ──
    zs = "Günaydın" if n.hour < 12 else "İyi günler" if n.hour < 18 else "İyi akşamlar" if n.hour < 22 else "İyi geceler"
    a = kb_lookup(KB_A, q, ef, zs)
    if a:
        return a

    # ── TERMİNAL ──
    if H(q, "terminal ac", "terminali ac", "terminal kapat", "terminali kapat", "konsol kapat"):
        return f"Bu sürüm zaten terminal arayüzü, {ef}. Komutlar için 'yardim', çıkmak için 'cikis' yazın."

    # ── TELEGRAM / MC KONTROL ──
    if H(q, "telegram kapat"):
        tg_close()
        return f"Telegram modu kapatıldı, {ef}."
    if H(q, "telegram mod", "telegram ac", "mc kontrol", "minecraft kontrol"):
        tg_open()
        return f"Telegram Minecraft kontrol paneli açılıyor, {ef}."
    if tg_mode:
        tgmap = [
            (("mc baslat", "minecraft baslat", "mc ac"), "/mcstart", f"MC başlatılıyor, {ef}."),
            (("mc durdur", "mc kapat", "mc dur"), "/mcstop", f"MC durduruluyor, {ef}."),
            (("mc durum", "bot durumu", "mc nasil"), "/mcstatus", f"Durum sorgulanıyor, {ef}."),
            (("oyuncular", "kim var sunucuda"), "/mcdurum", f"Oyuncular sorgulanıyor, {ef}."),
            (("odun kir", "odun kes"), "/komut odun_kir", f"Odun kırma başlatıldı, {ef}."),
            (("odun dur", "odun birak"), "/komut odun_dur", f"Odun kırma durduruldu, {ef}."),
            (("otomasyon", "otomasyonu baslat"), "/komut otomasyon", f"Otomasyon başlatıldı, {ef}."),
            (("elmas kaz", "elmas ara"), "/komut maden_kir elmas", f"Elmas aranıyor, {ef}."),
            (("demir kaz",), "/komut maden_kir demir", f"Demir aranıyor, {ef}."),
            (("komur kaz",), "/komut maden_kir komur", f"Kömür aranıyor, {ef}."),
            (("sohbet ac", "mc sohbet ac"), "/sohbet_ac", f"Sohbet modu açıldı, {ef}."),
            (("sohbet kapat", "mc sohbet kapat"), "/sohbet_kapat", f"Sohbet modu kapatıldı, {ef}."),
        ]
        for keys, cmd, reply in tgmap:
            if H(q, *keys):
                tg_q(cmd)
                return reply

    # ── EKSTRA ARAÇLAR ──
    if H_kisa(q, "zil", "calar", "alarm sesi", "uyar", en_cok=3):
        play_alarm()
        return f"Uyarı sesi çaldı, {ef}."
    if H(q, "normal parlaklık", "parlaklık normal", "gece modu kapat"):
        ok = set_brightness(150)
        brightness_dimmed = False
        return f"Parlaklık normale döndü, {ef}." if ok else f"Parlaklık bu ekranda ayarlanamıyor, {ef} (yalnızca dizüstü ekranlar)."
    if H(q, "gece modu", "karanlık mod"):
        ok = set_brightness(40)
        brightness_dimmed = ok
        return f"Gece modu aktif, {ef}. Parlaklık azaltıldı." if ok else f"Parlaklık bu ekranda ayarlanamıyor, {ef} (yalnızca dizüstü ekranlar)."
    if H(q, "tiktok"):
        open_url("https://tiktok.com")
        return f"TikTok açılıyor, {ef}."
    if H(q, "reddit"):
        open_url("https://reddit.com")
        return f"Reddit açılıyor, {ef}."
    if H(q, "linkedin"):
        open_url("https://linkedin.com")
        return f"LinkedIn açılıyor, {ef}."
    if H(q, "yapılacaklar", "yapılacak listesi", "todo"):
        return f"Yapılacaklar listesi, {ef}:\n" + render_notes()
    if H(q, "kaç notum var", "not sayısı"):
        return f"{len(notes)} adet notunuz var, {ef}."
    if H(q, "şifre üret", "rastgele şifre", "güçlü şifre", "sifre uret"):
        return f"{ef}, önerilen şifre: **{gen_pass()}** — kaydetmeyi unutmayın."
    if H(q, "kaç gün kaldı", "yılbaşına", "yeni yıla"):
        now = datetime.now()
        ny = datetime(now.year + 1, 1, 1)
        return f"{ef}, yeni yıla {math.ceil((ny - now).total_seconds() / 86400)} gün kaldı."

    # ── KAPSAMLI BİLGİ TABANI (B) ──
    b = kb_lookup(KB_B, q, ef)
    if b:
        return b

    return "__SEARCH__"

def open_camera(facing="environment"):
    cam_hud.start(facing)

