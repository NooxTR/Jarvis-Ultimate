#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
J.A.R.V.I.S — PC (Windows) sürümü
---------------------------------
Termux sürümünün Windows karşılığı: aynı komut motoru, aynı bilgi tabanı.
Telefon donanımına bağlı özellikler (flaş, titreşim, sallama sensörü, termux-api) çıkarıldı;
yerine PC karşılıkları eklendi. ADB ile telefonu bilgisayardan kontrol etme özelliği korundu.

Kurulum (PowerShell):
    pip install opencv-python numpy psutil
    pip install SpeechRecognition pyaudio      (isteğe bağlı: mikrofonla komut)
    pip install sounddevice                    (isteğe bağlı: sesli not)
    pip install pyttsx3                        (isteğe bağlı: yedek ses motoru)
    Çalıştır:  python jarvis_pc.py

Ses çıkışı Windows'un kendi sesiyle (PowerShell System.Speech) çalışır, ek kurulum gerekmez.
Mikrofon için PyAudio kurulamazsa 'ses' yaz: Chrome sayfası açılır, mikrofonu o kullanır.

Kullanım:
    - Komutu yaz + Enter
    - Sadece Enter = sesli komut
    - q + Enter    = Hızlı komut paleti
    - yardim       = terminal komutları
    - cikis        = çıkış
Bayraklar: --no-voice (sesli çıktı kapalı)   --no-intro (açılış animasyonu yok)
"""
import os, sys, re, json, time, math, random, shutil, socket, platform, threading, wave
import subprocess, ast, operator, webbrowser, locale, secrets, difflib, shlex, http.server
import urllib.request, urllib.parse, urllib.error
from datetime import datetime, timedelta
from collections import deque

VERSION = "v1.0.0"
JARVIS_BRIDGE = os.environ.get("JARVIS_BRIDGE", "http://localhost:8765")
IS_WIN = os.name == "nt"
CNW = 0x08000000 if IS_WIN else 0      # alt süreçlerde konsol penceresi açma

if IS_WIN:
    os.system("")                       # ANSI renkleri etkinleştir
    for _s in (sys.stdout, sys.stderr, sys.stdin):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    import winsound

def clear_screen():
    os.system("cls" if IS_WIN else "clear")

def opt(name):
    try:
        return __import__(name)
    except Exception:
        return None

psutil = opt("psutil")
sr = opt("speech_recognition")
sd = opt("sounddevice")
_np = opt("numpy")
pyttsx3 = opt("pyttsx3")
os.environ.setdefault("OPENCV_LOG_LEVEL", "SILENT")
try:
    import cv2
    import numpy as np
    HAVE_CV = True
except Exception:
    HAVE_CV = False

HOME = os.path.expanduser("~")
DATA_DIR = os.path.join(HOME, ".jarvis")
VM_DIR = os.path.join(DATA_DIR, "sesli_notlar")
MEDIA_DIR = os.path.join(HOME, "Pictures", "JARVIS")
for _d in (DATA_DIR, VM_DIR, MEDIA_DIR):
    try:
        os.makedirs(_d, exist_ok=True)
    except Exception:
        pass
MEM_FILE = os.path.join(DATA_DIR, "j10mem.json")
NOTES_FILE = os.path.join(DATA_DIR, "j10notes.json")
VM_FILE = os.path.join(DATA_DIR, "jarvis_vmemo.json")

VOICE_OUT = "--no-voice" not in sys.argv
SHOW_INTRO = "--no-intro" not in sys.argv
STARTUP = "--startup" in sys.argv

# ------------------------------------------------------------------
# 1. RENK / ÇIKTI
# ------------------------------------------------------------------
C = dict(b="\033[96m", gold="\033[93m", red="\033[91m", grn="\033[92m",
         pu="\033[95m", dim="\033[2m", rst="\033[0m", bold="\033[1m")

def col(t, c):
    return C[c] + str(t) + C["rst"]

def fmt_bold(t):
    return re.sub(r"\*\*([^*]+)\*\*", lambda m: C["gold"] + m.group(1) + C["rst"], t)

_feed = deque(maxlen=120)
_feed_seq = [0]

def _feed_push(kind, text, level="info"):
    _feed_seq[0] += 1
    _feed.append({"id": _feed_seq[0], "kind": kind, "level": level, "t": int(time.time()),
                  "text": re.sub(r"\033\[[0-9;]*m", "", str(text))})

def set_resp(txt, color=None):
    if "dil_cevir" in globals():                       # İngilizce mod (162_dil.py): Türkçe cevap İngilizceye çevrilir
        txt = dil_cevir(txt)
    _feed_push("jv", txt, {"red": "bad", "gold": "warn"}.get(color, "info"))
    t = fmt_bold(txt)
    if color:
        t = C[color] + t + C["rst"]
    print("\n" + col("┌─ J.A.R.V.I.S ─────────────────", "b"))
    for line in t.split("\n"):
        print(col("│ ", "b") + line)
    print(col("└────────────────────────────────", "b"))

def set_heard(txt):
    if txt:
        print(col('🎙 "' + txt + '"', "gold"))

def show_score(score):
    if not score:
        return
    c = "grn" if score >= 90 else "gold" if score >= 70 else "red"
    print(col(f"GÜVEN SKORU: %{score}", c))

status = {"txt": "AKTİF", "c": "grn"}
def set_st(txt, c="grn"):
    status["txt"], status["c"] = (dil_durum_yazi(txt) if "dil_durum_yazi" in globals() else txt), c

def toast(msg, kind="", ms=0):
    icon = {"success": "✔", "error": "✖", "warn": "⚠"}.get(kind, "•")
    c = {"success": "grn", "error": "red", "warn": "gold"}.get(kind, "b")
    print(col(f"[{icon}] {msg}", c))

# ------------------------------------------------------------------
# 2. SİSTEM YARDIMCILARI
# ------------------------------------------------------------------
def have(cmd):
    return shutil.which(cmd) is not None

def run_ex(cmd, timeout=20, inp=None):
    """(returncode, stdout, stderr, zaman_aşımı) — hataları yutmaz."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, input=inp,
                           encoding="utf-8", errors="replace", creationflags=CNW)
        return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip(), False
    except subprocess.TimeoutExpired:
        return -1, "", "", True
    except Exception as e:
        return -1, "", str(e), False

def run(cmd, timeout=20, inp=None):
    rc, out, err, to = run_ex(cmd, timeout, inp)
    return out if rc == 0 else None

def ps_run(script, timeout=15):
    return run_ex(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], timeout)

def http_get(url, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 JARVIS"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")

def open_url(url):
    print(col("🌐 " + url, "dim"))
    try:
        webbrowser.open(url)
    except Exception:
        pass

_VOCAB_COLLECT = None

def T(s):
    """Türkçe karakterleri sadeleştirip küçük harfe çevirir."""
    s = s.replace("İ", "i").replace("I", "i").lower()
    return s.translate(str.maketrans({"ğ": "g", "ü": "u", "ş": "s", "ö": "o", "ç": "c", "ı": "i"}))

_H_ONBELLEK = {}

def _h_desen(w):
    """Komut ifadesi → kelime BAŞI eşleşmesi. 'zil' artık 'Brezilya'nın, 'pil' 'kopilot'un ortasında eşleşmez;
    ama sondaki ekler serbest kalır ('havada', 'markete', 'saatler' hâlâ eşleşir)."""
    r = _H_ONBELLEK.get(w)
    if r is None:
        t = T(w)
        r = re.compile((r"(?<![a-z0-9])" if t[:1].isalnum() else "") + re.escape(t))
        _H_ONBELLEK[w] = r
    return r

def H(q, *ws):
    if _VOCAB_COLLECT is not None:
        _VOCAB_COLLECT.update(ws)
    ql = T(q)
    return any(_h_desen(w).search(ql) for w in ws)

def H_kisa(q, *ws, en_cok=4):
    """Genel tek kelimelik tetikleyiciler ('saat', 'hava', 'pil', 'park'…) için: yalnızca KISA cümlede eşleşir.
    Uzun bir cümlenin içinde geçen sıradan bir kelime ('oyunun tarihi hakkında…') komutu tetiklemesin; o cümle doğal dile gider.
    Birden çok sözcüklü ifadeler ('saat kaç', 'hava durumu') cümle ne kadar uzun olursa olsun eşleşir."""
    coklu = [w for w in ws if " " in w.strip()]
    tek = [w for w in ws if " " not in w.strip()]
    if coklu and H(q, *coklu):
        return True
    if tek and len(q.split()) <= en_cok:
        return H(q, *tek)
    if _VOCAB_COLLECT is not None:
        _VOCAB_COLLECT.update(tek)
    return False

def R(a):
    return random.choice(a)

# ------------------------------------------------------------------
# 3. SES SİSTEMİ (Windows TTS + bip)
# ------------------------------------------------------------------
speaking = threading.Event()
_tts_lock = threading.Lock()
_ps_proc = None
_tts_stop = threading.Event()

def _beep(seq):
    def go():
        for f, ms in seq:
            try:
                if IS_WIN:
                    winsound.Beep(f, ms)
                else:
                    sys.stdout.write("\a")
                    sys.stdout.flush()
                    time.sleep(ms / 1000)
            except Exception:
                pass
    threading.Thread(target=go, daemon=True).start()

def play_wake():
    _beep([(880, 80), (1320, 90)])

def play_alarm():
    _beep([(1200, 220), (900, 220)] * 3)

def _ps_speak(clean, eng):
    """Windows'un kendi sesi (System.Speech). Öldürülebilir, ek kurulum gerekmez."""
    global _ps_proc
    if not have("powershell"):
        return False
    tmp = os.path.join(DATA_DIR, "_tts.txt")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(clean)
    cult = "en-US" if eng else "tr-TR"
    path = tmp.replace("'", "''")
    script = ("Add-Type -AssemblyName System.Speech;"
              "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
              "try{$s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::NotSet,"
              f"[System.Speech.Synthesis.VoiceAge]::NotSet,0,[Globalization.CultureInfo]'{cult}')}}catch{{}};"
              "$s.Rate=0;"
              f"$s.Speak((Get-Content -Raw -Encoding UTF8 '{path}'))")
    try:
        _ps_proc = subprocess.Popen(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=CNW)
        _ps_proc.wait(timeout=max(len(clean.split()) * 1.5 + 15, 20))
        return _ps_proc.returncode == 0
    except Exception:
        try:
            _ps_proc.kill()
        except Exception:
            pass
        return False

def _py_speak(clean):
    if pyttsx3 is None:
        return False
    try:
        e = pyttsx3.init()
        e.say(clean)
        e.runAndWait()
        return True
    except Exception:
        return False

# ---- ULTRON SESİ: Windows sesi dosyaya alınır, numpy ile kalın ve kaba hale getirilir ----
_ult_cache = {}
_ult_seq = [0]

def _ult_ok():
    return IS_WIN and _np is not None and have("powershell")

def _ultron_dsp(x, rate):
    """Perdeyi indirir, bas ekler, 55 Hz titreşim + sert kırpma ile kabalaştırır, metalik yankı katar."""
    np = _np
    x = x.astype(np.float32)
    f = 0.72                                    # perde ~ -5.7 yarım ton (SAPI hızı bunu dengeler)
    n = int((len(x) - 1) / f)
    y = np.interp(np.arange(n) * f, np.arange(len(x)), x).astype(np.float32)
    Y = np.fft.rfft(y)
    fr = np.fft.rfftfreq(len(y), 1.0 / rate)
    g = 1.0 + 1.6 * np.exp(-(fr / 260.0) ** 2) - 0.45 / (1.0 + np.exp(-(fr - 4200.0) / 500.0))
    y = np.fft.irfft(Y * g, len(y)).astype(np.float32)
    t = np.arange(len(y)) / float(rate)
    y = y * (0.68 + 0.32 * np.sin(2 * np.pi * 55.0 * t))
    pk = max(1e-6, float(np.max(np.abs(y))))
    y = np.tanh(2.2 * y / pk)
    def dl(a, ms, gain):
        d = max(1, int(rate * ms / 1000.0))
        o = np.zeros_like(a)
        o[d:] = a[:-d] * gain
        return o
    y = y + dl(y, 9, 0.5) + dl(y, 23, 0.3)
    y = y / max(1e-6, float(np.max(np.abs(y)))) * 0.92
    return (y * 32767).astype(np.int16)

def ultron_voice(clean):
    """Metni Ultron sesiyle WAV baytlarına çevirir. Olmazsa None."""
    if clean in _ult_cache:
        return _ult_cache[clean]
    if not _ult_ok():
        return None
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        _ult_seq[0] += 1
        base = os.path.join(DATA_DIR, "_ult%d" % (_ult_seq[0] % 40))
        txt, wav_in = base + ".txt", base + "_in.wav"
        with open(txt, "w", encoding="utf-8") as f:
            f.write(clean)
        ps = ("Add-Type -AssemblyName System.Speech;"
              "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
              "try{$s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::Male,"
              "[System.Speech.Synthesis.VoiceAge]::Adult,0,[Globalization.CultureInfo]'en-US')}catch{};"
              "$s.Rate=2;"
              "$s.SetOutputToWaveFile('" + wav_in.replace("'", "''") + "');"
              "$s.Speak((Get-Content -Raw -Encoding UTF8 '" + txt.replace("'", "''") + "'));$s.Dispose()")
        subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=40, creationflags=CNW)
        with wave.open(wav_in, "rb") as w:
            rate, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
            raw = w.readframes(w.getnframes())
        if sw != 2 or not raw:
            return None
        x = _np.frombuffer(raw, dtype=_np.int16).astype(_np.float32) / 32768.0
        if ch > 1:
            x = x.reshape(-1, ch).mean(axis=1)
        out = _ultron_dsp(x, rate)
        import io
        bio = io.BytesIO()
        with wave.open(bio, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(out.tobytes())
        data = bio.getvalue()
        if len(_ult_cache) > 20:
            _ult_cache.clear()
        _ult_cache[clean] = data
        return data
    except Exception:
        return None

def _ult_console(clean):
    data = ultron_voice(clean)
    if not data:
        return False
    try:
        winsound.PlaySound(data, winsound.SND_MEMORY)
        return True
    except Exception:
        return False

def _ult_web_voice(clean):
    """Chrome sayfasına işlenmiş Ultron sesini gönderir; olmazsa tarayıcının kendi (alçak perdeli) sesine düşer."""
    data = ultron_voice(clean)
    if data:
        voice_web.say_audio(data)
    else:
        voice_web.say(clean, True, True, nolog=True)

def _tts_run(clean, eng):
    global _ps_proc
    with _tts_lock:
        speaking.set()
        set_st("KONUŞUYOR", "gold")
        try:
            done = ((current_mode == "ultron" and eng and _ult_console(clean))
                    or _ps_speak(clean, eng) or _py_speak(clean))
            if not done and not getattr(_tts_run, "warned", False):
                _tts_run.warned = True
                print(col("✖ Ses çıkışı yok. 'ses test' yaz (tanılama) veya 'ses' yaz (Chrome sesi).", "red"))
        finally:
            _ps_proc = None
            speaking.clear()
            set_st("AKTİF", "grn")

def stop_speaking():
    try:
        voice_web.stop_tts()
    except Exception:
        pass
    if IS_WIN:
        try:
            winsound.PlaySound(None, winsound.SND_PURGE)
        except Exception:
            pass
    try:
        if _ps_proc:
            _ps_proc.kill()
    except Exception:
        pass

def clean_speech(txt, limit=700):
    c = re.sub(r"\*\*([^*]+)\*\*", r"\1", txt)
    c = c.replace("<br>", ", ")
    c = re.sub(r"<[^>]+>", "", c)
    c = re.sub(r"[*_`#\[\]]", "", c)
    return c.strip()[:limit]

def speak(txt, eng=False, wait=False, limit=700):
    if "dil_cevir" in globals():                       # çeviri önbelleği: set_resp ile aynı metin, ikinci kez çevrilmez
        txt = dil_cevir(txt)
    clean = clean_speech(txt, limit)
    if not clean:
        return
    if "ms_konus" in globals():           # Mobil ses (161): hedef telefonsa konuşmayı telefon üstlenir
        try:
            if ms_konus(clean, eng):
                return
        except Exception:
            pass
    if voice_web.connected():            # Chrome ses sayfası bağlıysa oradan konuş
        if VOICE_OUT and eng and current_mode == "ultron" and _ult_ok():
            voice_web.say(clean, eng, False)             # metin hemen görünsün
            threading.Thread(target=_ult_web_voice, args=(clean,), daemon=True).start()
            return
        voice_web.say(clean, eng or ("dil_metin_en" in globals() and dil_metin_en(clean)), VOICE_OUT)
        return
    if not VOICE_OUT or speaking.is_set():
        return
    t = threading.Thread(target=_tts_run, args=(clean, eng), daemon=True)
    t.start()
    if wait:
        t.join()

def speak_long(txt):
    """Web okuyucu için uzun metin (parçalara böler)."""
    if voice_web.connected():
        voice_web.say(txt[:5000], False, True)
        return
    if not VOICE_OUT:
        return
    def worker():
        chunks, cur = [], ""
        for sent in re.split(r"(?<=[.!?])\s+", txt[:5000]):
            if len(cur) + len(sent) > 900:
                chunks.append(cur)
                cur = ""
            cur += sent + " "
        if cur.strip():
            chunks.append(cur)
        for ch in chunks:
            if _tts_stop.is_set():
                break
            _tts_run(ch.strip(), False)
    _tts_stop.clear()
    threading.Thread(target=worker, daemon=True).start()

def respond(txt, eng=False):
    conv_add("j", txt)
    set_resp(txt)
    speak(txt, eng)

# ------------------------------------------------------------------
# 4. STATE / KALICI VERİ
# ------------------------------------------------------------------
mem, notes, vm_list = {}, [], []
pending_note = False
pending_video = False
current_mode = "normal"   # normal | ultron | safe
wx = {"text": "bilinmiyor", "short": "?", "desc": "N/A"}
cam_state = {"open": False, "facing": "environment"}
tg_mode = False
tg_thread_run = False
last_activity = time.time()
sleep_active = False
sleep_limit = 5 * 60
brightness_dimmed = False

def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    except Exception:
        pass

def save_mem():
    save_json(MEM_FILE, mem)

def save_notes():
    save_json(NOTES_FILE, notes)

def add_note(txt):
    notes.insert(0, {"text": txt, "time": datetime.now().strftime("%d.%m.%Y %H:%M:%S")})
    save_notes()

def del_note(i):
    if 0 <= i < len(notes):
        notes.pop(i)
        save_notes()
        return True
    return False

_ISIM_YASAK = {"merhaba", "selam", "hayir", "evet", "tamam", "jarvis", "efendim", "lutfen", "ama", "bu", "su", "o", "cok", "hic", "bunu", "sunu",
               "onu", "bir", "ne", "kim", "nedir", "nasil", "senin", "benim", "ben", "sen", "var", "yok", "iyi", "kotu", "degil", "sil", "unut",
               "kaldir", "temizle", "sifirla", "olmasin", "adim", "ismim", "bilmiyorum", "bilinmiyor", "belirsiz", "none", "null", "yanlis", "dogru"}


def parse_mem(txt):
    for k, v in re.findall(r"\[BEL:([^:]+):([^\]]+)\]", txt):
        k = k.strip().lower()
        v = v.strip()
        if k in ("isim", "ad", "adi", "name"):
            vt = T(v)
            if (not re.fullmatch(r"[A-Za-zÇĞİÖŞÜçğıöşü]{2,18}", v) or vt in _ISIM_YASAK or "degil" in vt):
                continue                      # "değil", "sil", komut sözcüğü vb. isim olarak kaydedilmez
        mem[k] = v
    save_mem()
    return re.sub(r"\[BEL:[^\]]+\]", "", txt).strip()

def render_notes():
    if not notes:
        return "Henüz not yok."
    return "\n".join(f"{i+1}. [{n['time']}] {n['text']}" for i, n in enumerate(notes))

def render_mem():
    if not mem:
        return "Kayıt yok."
    return "\n".join(f"{k.upper()}: {v}" for k, v in mem.items())

# ------------------------------------------------------------------
# 5. SAAT / HAVA
# ------------------------------------------------------------------
AY = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUN = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]

def get_weather():
    global wx
    try:
        t = http_get("https://wttr.in/?format=%t+%C&lang=tr", 8).strip()
        if t and len(t) < 80 and "<" not in t:
            p = t.replace("+", " ").strip().split()
            wx = {"text": t, "short": p[0] if p else t[:7], "desc": " ".join(p[1:]) or "—"}
            return
    except Exception:
        pass
    wx["short"] = "--"

def weather_loop():
    while True:
        get_weather()
        time.sleep(600)

# ------------------------------------------------------------------
# 6. PC KONTROLLERİ
# ------------------------------------------------------------------
def send_notif(title, body):
    """Windows balon bildirimi (PowerShell)."""
    if not have("powershell"):
        return
    env = dict(os.environ, JT=title, JB=body)
    script = ("Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
              "$n=New-Object System.Windows.Forms.NotifyIcon;$n.Icon=[System.Drawing.SystemIcons]::Information;"
              "$n.Visible=$true;$n.ShowBalloonTip(5000,$env:JT,$env:JB,[System.Windows.Forms.ToolTipIcon]::None);"
              "Start-Sleep 6;$n.Dispose()")
    try:
        subprocess.Popen(["powershell", "-NoProfile", "-Command", script], env=env,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=CNW)
    except Exception:
        pass

def copy_clip(txt):
    if not have("powershell"):
        return False
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "[Console]::InputEncoding=[Text.Encoding]::UTF8;Set-Clipboard -Value ([Console]::In.ReadToEnd())"],
                           input=txt.encode("utf-8"), timeout=10, creationflags=CNW)
        return r.returncode == 0
    except Exception:
        return False

def wake_lock(on=True):
    """Ekranın/bilgisayarın uykuya geçmesini engelle (SetThreadExecutionState)."""
    if not IS_WIN:
        return False
    try:
        import ctypes
        flags = 0x80000000 | 0x00000001 | 0x00000002 if on else 0x80000000
        ctypes.windll.kernel32.SetThreadExecutionState(flags)
        return True
    except Exception:
        return False

def set_brightness(level):
    """Parlaklık (yalnızca dizüstü / destekleyen ekranlarda çalışır)."""
    if not IS_WIN:
        return False
    rc, out, err, to = ps_run("(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods)"
                              f".WmiSetBrightness(1,{int(level * 100 / 255)})", 10)
    return rc == 0 and not to

def open_map(q=""):
    url = ("https://www.google.com/maps/search/" + urllib.parse.quote(q)) if q and q.strip() \
        else "https://www.google.com/maps/@41.01,28.97,13z"
    open_url(url)

def get_location():
    """IP'ye göre yaklaşık konum (PC'de GPS yok)."""
    try:
        d = json.loads(http_get("http://ip-api.com/json/?fields=status,lat,lon,city,country", 6))
        if d.get("status") == "success":
            return {"latitude": d["lat"], "longitude": d["lon"], "city": d.get("city", ""), "accuracy": 5000}
    except Exception:
        pass
    return None

def auto_search(q):
    _wl = "en" if ("en_mod" in globals() and en_mod()) else "tr"            # İngilizce modda İngilizce Wikipedia
    open_url("https://" + _wl + ".wikipedia.org/w/index.php?search=" + urllib.parse.quote(q))
    summary = None
    try:
        api = "https://" + _wl + ".wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(q.strip().replace(" ", "_"))
        d = json.loads(http_get(api, 8))
        summary = d.get("extract")
    except Exception:
        pass
    msg = f'"{q}" hakkında Wikipedia\'da araştırıyorum, efendim. Tarayıcıda açıldı.'
    if summary:
        msg += "\n\n" + summary[:500]
    respond(msg)

# ------------------------------------------------------------------
# 6b. KAMERA HUD (OpenCV penceresi)
# ------------------------------------------------------------------
CY, GD, GR, RD = (255, 212, 0), (68, 200, 255), (136, 255, 0), (48, 48, 255)   # BGR
CAM_WIN = "J.A.R.V.I.S KAMERA"

def asc(s):
    """cv2.putText sadece ASCII çizer: Türkçe karakterleri sadeleştir."""
    return T(str(s)).upper().encode("ascii", "ignore").decode()

def _brackets(img, x1, y1, x2, y2, c, l=18, th=2):
    for x, y, dx, dy in ((x1, y1, 1, 1), (x2, y1, -1, 1), (x1, y2, 1, -1), (x2, y2, -1, -1)):
        cv2.line(img, (x, y), (x + dx * l, y), c, th, cv2.LINE_AA)
        cv2.line(img, (x, y), (x, y + dy * l), c, th, cv2.LINE_AA)

def _txt(img, s, x, y, c, sc=0.45, th=1, center=False, right=False):
    s = asc(s)
    (tw, _), _ = cv2.getTextSize(s, cv2.FONT_HERSHEY_SIMPLEX, sc, th)
    if center:
        x -= tw // 2
    if right:
        x -= tw
    cv2.putText(img, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, sc, c, th, cv2.LINE_AA)

def _mode_color():
    return {"normal": CY, "ultron": RD, "safe": GR}.get(current_mode, CY)

class CamHUD:
    """Webcam → HUD çizimi → OpenCV penceresi. Pencerede: P foto, R kayıt, F kamera değiştir, S QR, Q/ESC kapat."""
    def __init__(self):
        self.run, self.idx, self.facing, self.thread = False, 0, "environment", None
        self.cascade, self.qrdet, self.faces, self.face_on = None, None, [], True
        self.qr_mode, self.qr_pts, self.qr_seen, self.last_qr, self.last_qr_t = False, None, 0, "", 0
        self.writer, self.wsize, self.rec_path, self.rec_t0 = None, None, None, 0
        self.msg, self.msg_t, self.flash, self.fps = "", 0, 0, 0.0
        self.raw, self.last_hud, self.todo = None, None, []
        self._tint, self._tint_key = None, None

    def say(self, m):
        self.msg, self.msg_t = m, time.time()

    def start(self, facing="environment", qr=False, photo=False, rec=False):
        if self.run:
            if qr:
                self.qr_mode = True
            if photo:
                self.todo.append("photo")
            if rec:
                self.todo.append("rec")
            return
        if not HAVE_CV:
            print(col("✖ OpenCV kurulu değil →  pip install opencv-python numpy", "red"))
            return
        self.facing, self.qr_mode = facing, qr
        self.todo = (["photo"] if photo else []) + (["rec"] if rec else [])
        self.run = True
        cam_state["open"], cam_state["facing"] = True, facing
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def _open_cap(self):
        cap = cv2.VideoCapture(self.idx, cv2.CAP_DSHOW) if IS_WIN else cv2.VideoCapture(self.idx)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            return cap
        cap.release()
        return None

    def stop(self):
        was = self.run
        self.run = False
        self.qr_mode = False
        return was

    def flip(self):
        self.idx = 1 - self.idx
        self.facing = "user" if self.facing == "environment" else "environment"
        cam_state["facing"] = self.facing
        self.say(f"KAMERA {self.idx}")
        return True

    # ---------- foto / video ----------
    def photo(self):
        fr = self.raw
        if not self.run or fr is None:
            return None
        ts = int(time.time() * 1000)
        p = os.path.join(MEDIA_DIR, f"jarvis_{ts}.jpg")
        cv2.imwrite(p, fr, [cv2.IMWRITE_JPEG_QUALITY, 95])
        if self.last_hud is not None:
            cv2.imwrite(os.path.join(MEDIA_DIR, f"jarvis_{ts}_hud.jpg"), self.last_hud)
        self.flash = time.time()
        self.say("FOTOGRAF KAYDEDILDI")
        return p

    def rec_start(self, ef="efendim"):
        if not self.run:
            self.start(self.facing, rec=True)
            return f"Kamera başlatılıyor, hazır olunca kayıt başlayacak, {ef}."
        if self.writer:
            return f"Kayıt zaten devam ediyor, {ef}."
        img = self.last_hud
        if img is None:
            return f"Görüntü henüz hazır değil, {ef}. Birkaç saniye sonra tekrar deneyin."
        h, w = img.shape[:2]
        base = os.path.join(MEDIA_DIR, f"jarvis_video_{int(time.time())}")
        for ext, cc in ((".mp4", "mp4v"), (".avi", "MJPG")):
            wr = cv2.VideoWriter(base + ext, cv2.VideoWriter_fourcc(*cc), 20, (w, h))
            if wr.isOpened():
                self.writer, self.wsize, self.rec_path, self.rec_t0 = wr, (w, h), base + ext, time.time()
                self.say("KAYIT BASLADI")
                return f"Video kaydı başladı, {ef}."
        return f"VideoWriter açılamadı, {ef}."

    def rec_stop(self, ef="efendim"):
        if not self.writer:
            return f"Aktif kayıt yok, {ef}."
        wr, self.writer = self.writer, None
        wr.release()
        self.say("KAYIT KAYDEDILDI")
        return f"Video kaydedildi, {ef}. Dosya: {self.rec_path}"

    # ---------- QR / tespit ----------
    def _on_qr(self, data):
        if data == self.last_qr and time.time() - self.last_qr_t < 5:
            return
        self.last_qr, self.last_qr_t, self.qr_mode = data, time.time(), False
        self.say("QR: " + data[:50])
        print(col("\n✅ QR: " + data[:120], "grn"))
        if data.startswith("http"):
            threading.Timer(1.2, open_url, args=(data,)).start()

    def _detect(self, fr):
        try:
            if self.face_on and self.cascade is not None:
                w = fr.shape[1]
                sc = 240.0 / w if w > 240 else 1.0
                g = cv2.cvtColor(cv2.resize(fr, None, fx=sc, fy=sc) if sc != 1.0 else fr, cv2.COLOR_BGR2GRAY)
                r = self.cascade.detectMultiScale(g, 1.2, 4, minSize=(18, 18))
                self.faces = [(int(x / sc), int(y / sc), int(a / sc), int(b / sc)) for x, y, a, b in r]
            elif not self.face_on:
                self.faces = []
            if self.qr_mode and self.qrdet is not None:
                data, pts, _ = self.qrdet.detectAndDecode(fr)
                if pts is not None:
                    self.qr_pts, self.qr_seen = pts.astype(int).reshape(-1, 2), time.time()
                if data:
                    self._on_qr(data)
        except Exception:
            pass

    # ---------- çizim ----------
    def render(self, fr, t):
        h0, w0 = fr.shape[:2]
        if w0 > 640:
            fr = cv2.resize(fr, (640, int(h0 * 640 / w0)))
        h, w = fr.shape[:2]
        mc = _mode_color()
        if self._tint_key != (h, w):
            self._tint, self._tint_key = np.full((h, w, 3), (255, 190, 0), np.uint8), (h, w)
        f = cv2.addWeighted(fr, 0.85, self._tint, 0.15, 0)
        sl = f[::3]
        f[::3] = (sl >> 1) + (sl >> 2) + (sl >> 3)
        for i, (x, y, a, b) in enumerate(self.faces):
            _brackets(f, x, y, x + a, y + b, GD, 12, 2)
            _txt(f, f"HEDEF {i+1}", x, max(y - 6, 40), GD, 0.4)
        if self.qr_pts is not None and t - self.qr_seen < 0.8:
            cv2.polylines(f, [self.qr_pts], True, GD, 3, cv2.LINE_AA)
        cx, cy = w // 2, h // 2
        cv2.circle(f, (cx, cy), 34, mc, 1, cv2.LINE_AA)
        for ang in (0, 90, 180, 270):
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            cv2.line(f, (cx + int(28 * c), cy + int(28 * s)), (cx + int(46 * c), cy + int(46 * s)), mc, 1, cv2.LINE_AA)
        _brackets(f, 8, 30, w - 8, h - 28, mc, 26, 2)
        rx, ry, a = w - 46, h - 72, (t * 90) % 360
        for k in range(3):
            cv2.ellipse(f, (rx, ry), (26, 26), 0, a + k * 120, a + k * 120 + 70, mc, 2, cv2.LINE_AA)
        cv2.ellipse(f, (rx, ry), (18, 18), 0, -a * 1.6, -a * 1.6 + 200, GD, 1, cv2.LINE_AA)
        cv2.circle(f, (rx, ry), 8, (255, 255, 210), -1, cv2.LINE_AA)
        cv2.circle(f, (rx, ry), 11, mc, 1, cv2.LINE_AA)
        f[:26] >>= 2
        f[h - 24:] >>= 2
        _txt(f, "J.A.R.V.I.S", 8, 18, mc, 0.55)
        _txt(f, datetime.now().strftime("%H:%M:%S"), w // 2, 19, GD, 0.55, center=True)
        _txt(f, wx["short"], w - 8, 18, GR, 0.5, right=True)
        _txt(f, f"MOD {current_mode.upper()}  CAM{self.idx}  {self.fps:.0f}FPS", 8, h - 8, mc, 0.42)
        _txt(f, f"YUZ {len(self.faces)}", w - 8, h - 8, GD, 0.42, right=True)
        if self.qr_mode:
            _txt(f, "QR TARANIYOR..." if int(t * 2) % 2 else "QR KODU CERCEVEYE HIZALAYIN", cx, 48, GD, 0.5, center=True)
        if self.writer:
            el = int(t - self.rec_t0)
            if int(t * 2) % 2:
                cv2.circle(f, (18, 44), 6, RD, -1, cv2.LINE_AA)
            _txt(f, f"REC {el // 60:02d}:{el % 60:02d}", 30, 49, RD, 0.5)
        if self.msg and t - self.msg_t < 4:
            _txt(f, self.msg, cx, h - 36, GD, 0.5, center=True)
        _txt(f, "P FOTO  R KAYIT  F KAMERA  S QR  Q KAPAT", cx, h - 8, mc, 0.34, center=True)
        if t - self.flash < 0.15:
            f = cv2.addWeighted(f, 0.3, np.full_like(f, 255), 0.7, 0)
        return f

    def _loop(self):
        cap = None
        try:
            cap = self._open_cap()
            cur = self.idx
            if cap is None:
                print(col("✖ Kamera açılamadı. Başka bir program kullanıyor olabilir veya Ayarlar → Gizlilik → Kamera "
                          "izni kapalı. 'kamera test' yaz.", "red"))
                return
            try:
                self.cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
                if self.cascade.empty():
                    self.cascade = None
            except Exception:
                self.cascade = None
            self.qrdet = cv2.QRCodeDetector()
            print(col("✔ Kamera açıldı. Pencerede: P=foto  R=kayıt  F=kamera değiştir  S=QR  Q/ESC=kapat", "grn"))
            cv2.namedWindow(CAM_WIN, cv2.WINDOW_AUTOSIZE)
            fail, n, t0, fi = 0, 0, time.time(), 0
            while self.run:
                if self.idx != cur:
                    cap.release()
                    nc = self._open_cap()
                    if nc is None:
                        self.say("DIGER KAMERA YOK")
                        self.idx = cur
                        nc = self._open_cap()
                        if nc is None:
                            break
                    cap, cur = nc, self.idx
                ok, fr = cap.read()
                if not ok or fr is None:
                    fail += 1
                    if fail > 40:
                        print(col("✖ Kamera akışı koptu.", "red"))
                        break
                    time.sleep(0.05)
                    continue
                fail = 0
                now = time.time()
                n += 1
                if now - t0 >= 1:
                    self.fps, n, t0 = n / (now - t0), 0, now
                self.raw = fr
                fi += 1
                if fi % 3 == 0:
                    self._detect(fr)
                img = self.render(fr, now)
                self.last_hud = img
                while self.todo:
                    job = self.todo.pop(0)
                    print(col(("📸 " + str(self.photo())) if job == "photo" else self.rec_start(), "grn"))
                if self.writer is not None:
                    self.writer.write(img if (img.shape[1], img.shape[0]) == self.wsize else cv2.resize(img, self.wsize))
                cv2.imshow(CAM_WIN, img)
                k = cv2.waitKey(1) & 0xFF
                if k in (ord("q"), ord("Q"), 27):
                    break
                elif k in (ord("p"), ord("P")):
                    self.photo()
                elif k in (ord("r"), ord("R")):
                    print(col(self.rec_stop() if self.writer else self.rec_start(), "grn"))
                elif k in (ord("f"), ord("F")):
                    self.flip()
                elif k in (ord("s"), ord("S")):
                    self.qr_mode = not self.qr_mode
                if fi > 10 and cv2.getWindowProperty(CAM_WIN, cv2.WND_PROP_VISIBLE) < 0.5:
                    break
        except Exception as e:
            print(col(f"✖ Kamera hatası: {e}", "red"))
        finally:
            self.run = False
            if self.writer:
                print(col(self.rec_stop(), "grn"))
            try:
                if cap is not None:
                    cap.release()
                cv2.destroyWindow(CAM_WIN)
            except Exception:
                pass
            cam_state["open"] = False
            self.qr_mode = False
            self.raw = None

cam_hud = CamHUD()


