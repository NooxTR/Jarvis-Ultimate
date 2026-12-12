# J.A.R.V.I.S — Personal AI Assistant for Windows

**Version 1.0.0**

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

## Stability status

| Status | Features |
|---|---|
| **Stable** (passed the automated tests: a 2,400+ sentence chat/command test, the test lab, mobile/security/memory tests) | Command engine and conversation guard, natural-language router, safety layer and confirmations, memory, reminders/routines, Error Room, goal manager, test lab, dependency installer, Turkish PC volume/media commands, mobile page, **English mode: built-in translation tables and English command mapping** |
| **Experimental** (logic tested with mock components; not tried on real devices) | HOLO hand tracking, voice on the phone (PC/Phone/Both), ESP32 (status lights, distance, obstacle sensor, joystick), game mode, Unity bridge, Edge human-like voice, screen/mouse control, AI translation in English mode (depends on a key; quality is best-effort) |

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
| **English mode** | `speak english` → replies, voice, microphone, the phone page and the help center all switch to English; English commands are understood. `türkçe konuş` switches back. |
| **Voice** | Windows voice or an optional neural (Edge) human-like voice; voice commands. |
| **Reminders / routines / calendar** | "remind me tomorrow at 17:30 to drink water", "every morning at 9…", routines, morning summary. |
| **Chat vs. command** | Everyday sentences like "napıyon" or "I deleted the file yesterday" are not mistaken for commands; Jarvis chats. Imperatives ("delete the file") still run, and risky ones still ask for confirmation. |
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

`KURULUM.bat` first checks for Python (and **asks** before installing it with `winget` if missing), then runs `kurulum.py`.
**Nothing is downloaded without asking you:** the installer lists the missing packages in groups (basic · voice · web · screen · qr) with what each is for
and its approximate size, and asks separately for each group. It only downloads from the official package index PyPI, never uses admin rights, and asks
separately before fetching Chromium (~150 MB) for the web agent. A group you decline just leaves that feature off; Jarvis still starts.

```bat
python kurulum.py                  :: asks group by group
python kurulum.py --liste          :: shows the status only, installs nothing
python kurulum.py --grup ses,web   :: asks only about these groups
python kurulum.py --dene           :: prints what it would do, runs nothing
python kurulum.py --evet           :: installs everything without asking (for automation)
```

While Jarvis is running: `kurulum` (lists what is missing) · `kurulum başlat` (opens the installer window; you give consent there).
Report: `%USERPROFILE%\.jarvis\kurulum_raporu.txt`. The Arduino IDE, the ESP32 board package and the IR library (`IRremoteESP8266`) cannot be installed by this tool; see `esp32/BAGLANTI.txt`.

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
   type `mobil https` and follow the steps. Over plain HTTP the key travels unencrypted: don't use it on shared Wi-Fi; after setting up HTTPS, close plain HTTP with `mobil sadece https`.
5. For **notifications while the app is closed** use [ntfy](https://ntfy.sh/): `telefon bildirimi kur` (off by default; a random topic name is generated).

### Phone permissions (all OFF by default, can only be turned on from the PC)

| Command | What it enables |
|---|---|
| `mobil ekran aç` | Live view of the PC screen |
| `mobil kamera aç` | PC camera |
| `mobil dosyalar aç` | File browser (key/password-like files and `.jarvis` are never served) |
| `mobil kontrol aç [min]` | Virtual mouse and keyboard — **time-limited** (default 10 min), turns itself off when time is up |
| `mobil izinler` | Shows which permissions are on |

The phone cannot turn these **on** by itself, only off. Even if the key is stolen, permissions cannot be enabled without the PC.

### Voice on the phone (experimental)

Jarvis's voice can come out of the computer, the phone or both: `ses telefona` (voice to phone) · `ses bilgisayara` (to computer) · `ses ikisine` (to both) · `ses hedefi` (show target).
A bar appears at the bottom right of the phone page: 🔊 switches the target (PC · TEL · BOTH), ⏹ stops, 🔁 reads the last answer on the phone.
Browsers do not play sound without a tap, so you must **tap 🔊 once on the phone to enable sound**. If the page is closed, sound is not enabled, or generation fails,
the computer keeps speaking. Voice on the phone needs `edge-tts` and internet.

## Hand-gesture control (HOLO, experimental)

Say `mobil hareket` (or tap the ✋ **HOLO** button on the phone page): the phone camera opens, **you show your hand to the camera** and control Jarvis in mid-air — an Iron-Man-style holographic interface.

- 👌 **OK gesture** → opens the menu: Jarvis commands (time, weather, system…), **UYGULAMALAR** (apps: Chrome, Spotify, Discord, Steam… or any app name you type), PC mouse, settings. Hold your index finger over a tile for ~1 s to select it.
- ☝️ **PC mouse mode:** your index finger becomes the PC cursor; hold it still for 1 s to click; ✌️ **two fingers** held still 0.7 s = **double-click**; 🤟 **three fingers** (index+middle+ring) held still 0.7 s = **right-click**; make a **fist** and move up/down to scroll. You must first say `mobil kontrol aç` on the PC (time-limited, turns itself off; moving the mouse to the top-left corner stops it instantly).
- The 3D scene in the middle: grab/move the object with one fist, rotate/scale with two hands.
- Tiles and typed commands go through Jarvis's normal command path, so **security levels and confirmations still apply**.
- `mobil hareket durum` / `mobil hareket kapat` also exist.

**Honest limits:** the browser opens the camera only over **HTTPS** (e.g. a Tailscale `https://` address); the hand-tracking (MediaPipe) and 3D (three.js) libraries load from a CDN, so internet is needed. The logic was tested with fake hands/camera (40+ checks); **real hand tracking on a real phone was not tried** — gesture thresholds may need tuning. It works best in good light with the hand centred in frame.

## Security model

- Every command gets a **risk level**: `0` safe · `1` low · `2` medium · `3` high (deleting, shutting down, system settings,
  code changes, sending messages, adb) · `4` critical (e.g. formatting).
- Level 3 and above **asks first** (`onayla` = approve / `vazgeç` = cancel, 90 s). Critical actions need the on-screen code: `onayla <code>`.
- High-risk commands coming from the phone ask for approval **in every mode**; critical ones cannot be done from the phone at all.
- Before high-risk actions an automatic **restore point** is created: `noktalar` · `nokta oluştur` · `noktaya dön son`.
- Every action is logged before/after (`güvenlik kayıt`); key/password-like values are masked.
- Modes: `güvenlik mod standart|sıkı|gevşek` (standard / strict / relaxed) · to see a command's level without running it: `güvenlik seviye <command>`.
- **Nothing is deleted automatically.** Cleanup and contradiction resolution move things to an archive; deleting is only up to you (`nokta sil <no> onay`).
- The phone server only answers requests from the local network / loopback / Tailscale addresses (plain HTTP is unencrypted; see below).
- Risk classification is keyword-based, so it is **not perfect**; a disguised command could slip through.
  On a sensitive computer use `güvenlik mod sıkı` first.

### ⚠️ The security monitor is not antivirus

The security scan, Safe mode and attack/monitoring features (`parcalar/020_guvenlik.py`) are **simple threshold-based heuristics**
(e.g. sudden connection/CPU spikes, suspicious process names, open ports). They are **not a replacement for a real antivirus, a firewall or
professional DDoS protection**; they do not guarantee that malware is caught, an attack is blocked, or that there is none; they can raise
false alarms and miss real threats. Keep Windows Security (Defender), the firewall and updates on, and treat Jarvis's warnings only as an extra hint.

### Phone connection encryption (HTTP / HTTPS)

- The `mobil jarvis` address is **plain HTTP** by default. The key (`X-Key`) and the content travel unencrypted; someone who can sniff
  the network could capture the key. So **do not use plain HTTP on shared / public Wi-Fi**.
- Authentication (the key), lock-out after wrong attempts and access only from local-network/loopback/Tailscale addresses still apply, but they are not encryption.
- For sensitive use: `mobil https` (free HTTPS via Tailscale) → then type **`mobil sadece https`**; plain HTTP from the home network is
  closed and connections are accepted only through Tailscale/HTTPS (`tailscale serve`). Undo: `mobil lan aç` · status: `mobil güvenlik`.
- Jarvis does not generate TLS certificates itself; HTTPS comes from Tailscale's certificates.

## Game mode (experimental)

Jarvis can look at the screen and play **slow / turn-based** games with mouse and keyboard (chess, card games, menu-heavy management games…).

```
oyun oyna: play white in the chess game that is open     (keep the game window open on screen)
oyun hızı 5          → at least 5 s between steps
oyun adım 60         → at most 60 steps (cap 300; it also stops after 30 minutes)
oyun durum           → shows the settings
```

- On first use it asks for **approval once**: automating online/competitive games may violate the game's rules and get your account banned. Use it only in single-player/offline games or where it is allowed.
- Every move costs one AI call; it is **not suitable for fast-reflex games**.
- The model remembers the situation through a short "note" it writes itself; it can hold a key down (up to 5 s) for things like walking.
- To stop, move the mouse to the **top-left corner** or press Stop in the Task Center.
- When Gemini's limit is reached, screenshots go to **Groq** (`qwen/qwen3.8-27b`); this asks for a separate approval and, because of the free plan's limit, waits at least 30 s between steps. Accuracy on Groq may be lower; this path has not been tried on a real game.
- **To run without Ollama:** `ajan ollama kapat` → agents use Gemini first, then Groq when its limit is hit (re-enable with `ajan ollama ac`).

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

## Chat or command?

Jarvis checks whether each sentence is an **order or a story** (`parcalar/121_konusma_korumasi.py`). Narrative/chat ("I'm very tired today", "I deleted the message yesterday but…")
skips spelling auto-correct, keyword matching and confirmation prompts and goes straight to chat. In a 2,400-sentence trial none of the real commands was mistaken for chat;
it is still heuristic, so if it misreads a sentence you can add a rule to `parcalar/121_konusma_korumasi.py`.

## Voice

```
ses kadın | ses erkek       ses hızı 10      ses perdesi -5      ses samimi | resmi
sus | sustur                stops speaking immediately (PC and phone)
sesi artır | sesi kıs | sessize al | sonraki şarkı | önceki şarkı | şarkıyı duraklat    (computer volume/media keys)
insansı ses kur             (pip install edge-tts; needs internet; falls back to the Windows voice if missing)
otomatik ses | otomatik ses aç | otomatik ses kapat    (auto voice page at startup, on/off; default: on) — in English mode: auto voice / turn on auto voice / turn off auto voice
```

When started with BASLAT.bat the voice page (a Chrome app window) opens by itself; you do not need to press "START VOICE", and an empty Enter also listens through this page. If the browser asks for microphone access, allow it once. To turn it off: `otomatik ses kapat` / `turn off auto voice` (setting: `~/.jarvis/oto_ses.json`).

(`sus` = shut up, `sesi artır/kıs` = volume up/down, `sessize al` = mute, `sonraki/önceki şarkı` = next/previous song, `şarkıyı duraklat` = pause. `kadın`/`erkek` = female/male voice, `hızı` = speed, `perdesi` = pitch, `samimi|resmi` = casual/formal.)

## English mode (Speak English)

```
speak english | english mode | ingilizce konuş     →  Jarvis switches to English (the choice is remembered)
türkçe konuş | speak turkish                        →  back to Turkish
dil durum | language status                         →  which language is on, translation cache and key status
```

In English mode **everything** is English: written and spoken replies (English neural voice `en-GB-RyanNeural` / `SoniaNeural`), the microphone language (en-US),
the AI instructions ("English, sir"), the phone page labels (the page reloads itself when the language changes), the help center, status labels and English Wikipedia.
English commands are mapped to their Turkish equivalents: `what time is it`, `open chrome`, `volume up`, `take a note: buy milk`, `set a timer for 5 minutes`,
`remind me in 10 minutes to call mom`, `12 times 5`, `take a screenshot`, `lock the computer`, `mute`, `next song`… (about 200 patterns: `parcalar/163_dil_tablo.py`).
Free-form English sentences that match nothing go to the natural-language router and, if it finds no command, to chat. Turkish commands keep working in English mode too.

**How it works and where it stops:** all command handlers stay Turkish; English mode is a translation layer:

1. A hand-written table (~320 translation patterns, works offline): the most frequent replies, personality replies, error/confirmation messages.
2. Turkish replies that are not in the table are translated **if you have a Gemini or Groq key** and stored in `~/.jarvis/ceviri_onbellek.json` (the same sentence is never translated twice).
3. **Without a key** replies that are not in the table stay Turkish; Jarvis says so when you switch. If a translation takes longer than 14 seconds the reply is shown in Turkish and the translation is saved to the cache in the background.

Good to know: diagnostic/log lines in the console stay Turkish; command examples in the help center are shown in Turkish (their descriptions are translated); the Windows fallback voice
(`pyttsx3`/SAPI) may read English text with its own language — for the best result install the Edge voice with `insansı ses kur`. Ultron mode is a separate mode (it has its own English).

## Optional: Unity, ESP32, Android

None of these are needed for the core; if you don't use them, do nothing.

- **Unity** (`unity/JarvisKopru.cs`): `unity kur "C:\Projects\MyGame"` copies it into the project's `Assets/Editor` folder.
  The robots write a JSON "scene recipe"; the bridge only listens on `127.0.0.1`, requires a key and rejects Play mode.
  Commands: `unity` · `unity sahne` · `unity iyileştir` · `unity script <request>` · `unity plan <big request>`
- **ESP32** (`esp32/`): `esp32 kurulum` prepares the Arduino code filled in with your key. Wi-Fi name/password and the wiring
  diagram are explained in `esp32/BAGLANTI.txt`. Buttons/joystick/distance/obstacle sensor can be mapped to commands (`esp32 eşle <event> <command>`).
  **Status lights:** while Jarvis is thinking the yellow LED blinks, green when the answer is ready, red on an error (`esp32 ışık aç|kapat` = lights on/off).
  **Connection lights (firmware 1.1):** yellow blinking = looking for Wi-Fi · steady yellow + short beep = Wi-Fi is up but Jarvis has not been reached yet · steady green + double beep = Jarvis reached · red blinking = Wi-Fi is up but Jarvis cannot be reached.
  If the board will not connect, type `esp32 tanı` (= diagnose): it checks whether the bridge is open, whether the IP/port is right and whether the board ever sent a request (firewall, old code, different network). It changes nothing itself; the firewall command is only suggested.
  Ready-made mappings: joystick 1 = volume/song, button 1 = morning summary, button 2 long press = stop talking, obstacle sensor (hand wave) = pause song.
  Note: the IR obstacle sensor (FC-51/MH-B) cannot learn or send remote-control codes; for a TV remote you need a VS1838B receiver + an IR LED.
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
| 121 | Conversation/command guard (`sohbet_mi`) |
| 150–161 | Main loop, mobile page/control, phone bridge (`main()` is in 160), voice on the phone (161) |
| 162–164 | **Language engine** (162: `speak english`, translation and cache), tables (163: reply patterns, English command mapping), page/help translation (164) |
| 168 | **Auto voice page at startup** (`otomatik ses aç/kapat`) |

The root also holds `kurulum.py` (dependency installer) and `tools/sizinti_tara.py` (pre-release leak scan).

To add a part: create `parcalar/145_my_part.py` → restart → run `testleri çalıştır`.

## Known limitations

- No extensive testing on real Windows, phones, HTTPS/Tailscale or real ntfy; tests mostly ran with mock components.
- The Edge human-like voice was only tried with a mock component (`edge-tts` + internet required).
- The virtual mouse/keyboard and "click there" with Gemini were only tried with a fake `pyautogui`.
- Secure desktops such as UAC / the lock screen cannot be controlled.
- Plan and verification quality with real Ollama/Gemini varies; check the results.
- `JarvisKopru.cs` (v3) has not been compiled in a real Unity; the Arduino sketch has not been compiled.
- Risk classification is keyword-based (see above).
- The chat/command separation is heuristic; it can be wrong on rare sentences.
- Voice on the phone, ESP32 lights, distance/obstacle sensors and HOLO were not tried on real devices.
- The dependency installer was not tried with a real `pip` download (planning, consent and report logic were tested).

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

- Before publishing, `python tools/sizinti_tara.py` looks for keys, e-mails, phone numbers, private IP/MACs, local user paths and unwanted files (you can also pass your own name with `--isim`). Run it before publishing your fork.
- Keys and data stay only on your computer (`%USERPROFILE%\.jarvis`); **no keys or personal data are included in this repository**.
- When you use cloud models (Gemini/Groq), the text you type goes to those services. A screenshot is sent to Google **only with your permission** (it asks every time).
- To work fully locally, use Ollama only.

## Contributing and license

Bug reports and pull requests are welcome. Please include the result of `testleri çalıştır` with a PR.
License: [MIT](LICENSE).
