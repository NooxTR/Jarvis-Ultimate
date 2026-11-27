# J.A.R.V.I.S — Personal AI Assistant for Windows

🇹🇷 [Türkçe](README.md) · 🇬🇧 English

A personal assistant that runs on your PC and your phone, **asks first and acts second**.
You give commands by typing or speaking; Jarvis organizes your files, researches the web, looks at your screen,
sets reminders, can be controlled from your phone, and **asks for your approval before any risky action**.

> 🌐 **Language note:** Jarvis is built for **Turkish**. It answers in Turkish and its commands are Turkish phrases
> (e.g. `saat kaç` = "what time is it"). This README keeps the commands exactly as you must type them and explains them in English.
> Free-form Turkish sentences are translated to commands by the AI; English sentences may work through the AI chain but are not tested.

> ⚠️ **Status:** an experimental release that grew out of a personal project. Most parts were tested with mock components;
> there has been no extensive testing on real Windows, phones, Tailscale or Unity setups.
> See [Known limitations](#known-limitations). Use at your own risk and keep backups of anything important.

## What it does

| Area | Summary |
|---|---|
| **Natural language** | You don't need to type exact commands; a free sentence is turned into a real command (Gemini → Groq → Ollama, in that order). |
| **Agents** | Research, web (Playwright), screen (looks, clicks, types), file agent (organizes, undoes, **never deletes anything**). |
| **Autonomous goal manager** | `hedef <big task>` splits it into 2–6 stages, runs each, verifies the result, stops and reports if something fails. |
| **Memory** | Chat memory, learning notebook, memory organizer (topics / importance / contradictions / cleanup). Nothing is deleted automatically; things are moved to an archive. |
| **Permissions & safety** | Every command is rated risk level 0–4; high-risk actions require approval and an automatic restore point is created first. |
| **Test lab** | `testleri çalıştır` tests the current code in an isolated folder and reports any feature that broke. |
| **Error Room** | When an error occurs, 3 AIs find the cause and write a report; **nothing changes without your approval**. |
| **Mobile Jarvis** | Runs on each user's own PC with its own random key (no shared server). Chat from your phone, watch the PC screen, virtual mouse/keyboard, file browser, clipboard, camera… (permissions are OFF by default). |
| **Voice** | Windows voice or an optional neural (Edge) human-like voice; voice commands. |
| **Reminders / routines / calendar** | "remind me tomorrow at 17:30 to drink water", "every morning at 9…", routines, morning summary. |
| **Optional add-ons** | Unity bridge and rooms, ESP32 hardware bridge, Android (adb) tools. |

## Requirements

- **Windows 10/11** (voice, screen control and some PC tools are Windows-specific; the core may start on Linux/macOS but is not fully tested)
- **Python 3.10 or newer** ([python.org](https://www.python.org/downloads/), tick *Add to PATH* during install; only tried with Python 3.13 during development)
- Internet (for installation and cloud models)
- AI access (details: [API keys](#api-keys-gemini-groq)): **a Gemini key is recommended**; Groq and Ollama are optional.

## Installation

```bat
git clone https://github.com/NooxTR/Jarvis-Ultimate.git
cd Jarvis-Ultimate
KURULUM.bat
```

`KURULUM.bat` installs the required Python packages (psutil, opencv-python, numpy, pyautogui, pillow, playwright, ddgs,
trafilatura, pywinauto) and Playwright Chromium, creates the `%USERPROFILE%\.jarvis` folder and reports anything missing.

Optional packages for voice commands and the fallback voice engine (not installed by KURULUM.bat):

```bat
pip install SpeechRecognition pyaudio pyttsx3 sounddevice
```

Verify the installation:

```bat
python jarvis.py --kontrol
```

## API keys (Gemini, Groq)

**Is a key required?** No, but most "smart" features need at least one AI. Things that work without any key: the clock, opening apps/sites,
notes, reminders, routines, file organizing, security, memory organizer, test lab, the phone page, voice.
Understanding free-form sentences, the research/screen/web agents, the meeting rooms and the Error Room need an AI.

| Key | What it is used for | Required? | Where to get it |
|---|---|---|---|
| **Gemini** (`AIza...`) | Turns free sentences into commands, agents, looking at the screen, the "Usta" (decision maker) in the rooms | **Recommended** (practically required without Ollama) | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |
| **Groq** (`gsk_...`) | Backup when Gemini's limit is reached; the "Mimar" in the Design/Unity/Error rooms | Optional | [console.groq.com](https://console.groq.com/) |
| **Ollama** (no key) | Fully local model (`qwen3:14b`); the "Kıvılcım" in the rooms, last fallback | Optional | [ollama.com](https://ollama.com/) |
| **Figma** (`figd_...`) | Only reads a Figma frame you provide | Optional | Figma → Settings → Personal access tokens |

Both free services have usage limits; check their sites for current quotas. When a limit is hit, Jarvis moves on to the next provider
(Gemini → Groq → local Ollama) and rests the one that hit the limit for a short while.

### How to add them

While Jarvis is running, type into its command line (easiest):

```
gemini key AIzaSy...YOUR_KEY
groq key gsk_...YOUR_KEY
figma key figd_...YOUR_KEY
```

Alternatives:

- **Environment variable:** `GEMINI_API_KEY`, `GROQ_API_KEY`, `FIGMA_TOKEN`
- **File:** `%USERPROFILE%\.jarvis\gemini_key.txt`, `groq_key.txt`, `figma_key.txt` (the file contains only the key)
- **Before installing:** put a `gemini_key.txt` in the project folder; `KURULUM.bat` moves it to `.jarvis` and removes it from the folder
- **Groq/Figma:** you can also paste them into the **Anahtarlar** (Keys) box in the Design or Unity room

Checking and managing:

```
gemini durum      → is a key set (only the first/last characters are shown)
groq durum        → is a Groq key set, which model is used, today's Gemini call count
gemini key sil    → turns Gemini off
groq sil | figma sil → deletes that key
kota              → how many calls were made today per model
figma gemini limit 20   → daily Gemini call limit for the rooms
```

**Security:** keys are not in the code; they are stored only on your computer and are never included in backups.
Never paste your key into GitHub, screenshots or chats. If you shared one by accident, delete it on the provider's site and create a new one.
When you use a cloud key, the text you type is sent to that service (Google/Groq). To stay fully local, enter no keys and use Ollama only.

## Starting Jarvis

Double-click `BASLAT.bat` every day (or run `python jarvis.py`).

Flags: `--no-voice` (voice off) · `--no-intro` (no opening animation) · `--kontrol` (installation check)

## Your first 10 minutes

1. **Add your key** ([details](#api-keys-gemini-groq)):
   ```
   gemini key AIza...
   groq key gsk_...          (optional)
   ```
2. **Help center:** type `yardım` → all commands, grouped by category.
3. **Run a self-check:** `kendini kontrol et` → internet, keys, Ollama, disk, part files.
4. **Try some commands:**
   - `saat kaç` (what time is it) · `hava durumu` (weather) · `youtube aç` (open YouTube)
   - `kısaca anlat kuantum bilgisayarlar` (explain quantum computers briefly) → answer + "save it?"
   - `görev python asyncio için kısa bir rehber araştır` (research task)
   - `yarın 17:30'da su iç diye hatırlat` (reminder)
   - `indirilenleri düzenle` (organize Downloads; file agent never deletes, undo with `son dosya işlemini geri al`)
   - `ekranıma bak` (look at my screen — local vision model, or Gemini with your permission)
5. **Pick a local model** (if you have Ollama): `ajan model qwen3:14b`

## Using it from your phone (Mobile Jarvis)

> **Everyone gets their own key and their own server.** There is no central Jarvis server: **your own computer** serves the phone page
> (default port `8780`; change it with `JARVIS_PHONE_PORT`). The key is generated **randomly on your computer** on first run
> and stays only in your `%USERPROFILE%\.jarvis` folder; this repository contains no shared key or address.
> Your address (local IP or your own Tailscale name) and your ntfy topic name are also yours alone. Don't share your key; if you did,
> delete `%USERPROFILE%\.jarvis\phone_token.txt`, restart Jarvis (a new key is generated), get it with `mobil jarvis` and enter it on the phone again.

1. On the PC type `mobil jarvis` → you get the address to open on your phone and the **key**. (Phone and PC must be on the same Wi-Fi.)
2. Open the address in the phone's browser, enter the key; you can add it to your home screen.
3. Tabs: Chat · PC · Unity · ESP32 · Share · Settings …
4. **Microphone, location and page notifications** only work over HTTPS in browsers. With free [Tailscale](https://tailscale.com/)
   type `mobil https` and follow the steps.
5. For **notifications while the app is closed** use [ntfy](https://ntfy.sh/): `mobil bildirim aç` (off by default; a random topic name is generated).

### Phone permissions (all OFF by default, can only be turned on from the PC)

| Command | What it enables |
|---|---|
| `mobil ekran aç` | Live view of the PC screen |
| `mobil kamera aç` | PC camera |
| `mobil dosyalar aç` | File browser (key/password-like files and `.jarvis` are never served) |
| `mobil kontrol aç [min]` | Virtual mouse and keyboard — **time-limited** (default 10 min), turns itself off when time is up |
| `mobil izinler` | Shows which permissions are on |

The phone cannot turn these **on** by itself, only off. Even if the key is stolen, permissions cannot be enabled without the PC.

## Security model

- Every command gets a **risk level**: `0` safe · `1` low · `2` medium · `3` high (deleting, shutting down, system settings,
  code changes, sending messages, adb) · `4` critical (e.g. formatting).
- Level 3 and above **asks first** (`onayla` = approve / `vazgeç` = cancel, 90 s). Critical actions need the on-screen code: `onayla <code>`.
- High-risk commands coming from the phone ask for approval **in every mode**; critical ones cannot be done from the phone at all.
- Before high-risk actions an automatic **restore point** is created: `noktalar` · `nokta oluştur` · `noktaya dön son`.
- Every action is logged before/after (`güvenlik kayıt`); key/password-like values are masked.
- Modes: `güvenlik mod standart|sıkı|gevşek` (standard / strict / relaxed) · to see a command's level without running it: `güvenlik seviye <command>`.
- **Nothing is deleted automatically.** Cleanup and contradiction resolution move things to an archive; deleting is only up to you (`nokta sil <no> onay`).
- The phone server only answers requests from the local network / loopback / Tailscale addresses.
- Risk classification is keyword-based, so it is **not perfect**; a disguised command could slip through.
  On a sensitive computer use `güvenlik mod sıkı` first.

## Memory, goals and tests

```
hafıza düzenle          → group by topic, sort by importance
hafıza çelişki          → find old/new contradictions (derin = with AI)
hafıza temizlik         → only SUGGESTS cleanup; "hafıza temizlik uygula" moves items to the archive
hafıza geri getir <no>  → restore from the archive

hedef <big task>        → make a plan, ask for approval, run stage by stage, verify
hedef durum | devam | tekrar <stage> | iptal | sonuç   (status | continue | retry | cancel | result)

testleri çalıştır       → module/connection/memory/command tests in an isolated environment
test lab durum          → latest result; "BOZULAN ÖZELLİK" (broken feature) means a test that passed earlier now fails
```

Data lives under `%USERPROFILE%\.jarvis` (memory, logs, backups, goal reports).

## Voice

```
ses kadın | ses erkek       ses hızı 10      ses perdesi -5      ses samimi | resmi
insansı ses kur             (pip install edge-tts; needs internet; falls back to the Windows voice if missing)
```

(`kadın`/`erkek` = female/male voice, `hızı` = speed, `perdesi` = pitch, `samimi|resmi` = casual/formal.)

## Optional: Unity, ESP32, Android

None of these are needed for the core; if you don't use them, do nothing.

- **Unity** (`unity/JarvisKopru.cs`): `unity kur "C:\Projects\MyGame"` copies it into the project's `Assets/Editor` folder.
  The robots write a JSON "scene recipe"; the bridge only listens on `127.0.0.1`, requires a key and rejects Play mode.
  Commands: `unity` · `unity sahne` · `unity iyileştir` · `unity script <request>` · `unity plan <big request>`
- **ESP32** (`esp32/`): `esp32 kurulum` prepares the Arduino code filled in with your key. Wi-Fi name/password and the wiring
  diagram are explained in `esp32/BAGLANTI.txt`. Buttons/joystick/IR/distance sensor can be mapped to commands.
- **Android (adb)**: `adb eslestir 192.168.1.X:PORT CODE` · `adb baglan 192.168.1.X:PORT`

## Architecture (for contributors)

`jarvis.py` is a small launcher; it runs the `NNN_name.py` files in `parcalar/` **in order, in one shared namespace**.
Every part can use functions defined by the earlier ones. Optional hooks are checked with `if "name" in globals()`.

| Range | Content |
|---|---|
| 010–050 | Core, security, PC tools, adb, voice input |
| 060–100 | Notes/web/Telegram, local AI, help center, theme, agent |
| 110–138 | Brain, agents, meeting rooms, command engine, Error Room, Unity intelligence |
| 140–144 | Command processing, **permissions/safety (141)**, **memory organizer (142)**, **goal manager (143)**, **test lab (144)** |
| 150–160 | Main loop, mobile page/control, phone bridge (`main()` is in 160) |

To add a part: create `parcalar/145_my_part.py` → restart → run `testleri çalıştır`.

## Known limitations

- No extensive testing on real Windows, phones, HTTPS/Tailscale or real ntfy; tests mostly ran with mock components.
- The Edge human-like voice was only tried with a mock component (`edge-tts` + internet required).
- The virtual mouse/keyboard and "click there" with Gemini were only tried with a fake `pyautogui`.
- Secure desktops such as UAC / the lock screen cannot be controlled.
- Plan and verification quality with real Ollama/Gemini varies; check the results.
- `JarvisKopru.cs` (v3) has not been compiled in a real Unity; the Arduino sketch has not been compiled.
- Risk classification is keyword-based (see above).

## Troubleshooting

| Problem | Fix |
|---|---|
| `python not found` | Install it from python.org with *Add to PATH* ticked, run `KURULUM.bat` again |
| Missing package warning | `python jarvis.py --kontrol` lists what is missing |
| The AI doesn't answer | `kota` (usage), `gemini durum` (is a key set), `kendini kontrol et` |
| Phone can't connect | Same network? Allow Jarvis's port in the Windows firewall; get the address/key again with `mobil jarvis` |
| Microphone/location don't work on the phone | HTTPS is required → `mobil https` |
| Something broke | `testleri çalıştır`, then `noktalar` → `noktaya dön <no>` |

## Privacy

- Keys and data stay only on your computer (`%USERPROFILE%\.jarvis`); **no keys or personal data are included in this repository**.
- When you use cloud models (Gemini/Groq), the text you type goes to those services. A screenshot is sent to Google **only with your permission** (it asks every time).
- To work fully locally, use Ollama only.

## Contributing and license

Bug reports and pull requests are welcome. Please include the result of `testleri çalıştır` with a PR.
License: [MIT](LICENSE).
