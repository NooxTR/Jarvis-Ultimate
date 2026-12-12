# ------------------------------------------------------------------
# SAFE MOD GÜVENLİK İZLEYİCİSİ (DDoS / flood / şüpheli bağlantı tespiti)
# ------------------------------------------------------------------
import ipaddress
from collections import Counter
RISKY_PORTS = {21: "FTP", 23: "Telnet", 135: "RPC", 139: "NetBIOS", 445: "SMB", 3389: "RDP (Uzak Masaüstü)",
               5900: "VNC", 5985: "WinRM", 1433: "MSSQL", 3306: "MySQL", 27017: "MongoDB"}
SUSPECT_DIRS = ("\\temp\\", "\\downloads\\", "\\appdata\\local\\temp", "\\users\\public\\")

# eşikler (ev bilgisayarı için; gerekirse değiştir)
TH_SYN_RECV = 30          # yarı açık bağlantı → SYN flood
TH_PER_IP = 80            # tek IP'den eşzamanlı bağlantı
TH_TOTAL_CONN = 600       # toplam bağlantı patlaması
TH_PPS = 15000            # saniyede gelen paket
TH_SMALL_PKT = 220        # ortalama paket boyutu (bayt) — flood küçük paket yollar, indirme büyük


def _gps(script, timeout=20):
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                           capture_output=True, text=True, timeout=timeout, encoding="utf-8",
                           errors="replace", creationflags=CNW)
        return (r.stdout or "").strip()
    except Exception:
        return ""


def _gps_json(script, timeout=20):
    out = _gps(script + " | ConvertTo-Json -Compress", timeout)
    try:
        d = json.loads(out) if out else None
        return [d] if isinstance(d, dict) else (d or [])
    except Exception:
        return []


def _is_public(ip):
    try:
        return ipaddress.ip_address(ip).is_global
    except Exception:
        return False


def _conns():
    if psutil is None:
        return []
    try:
        return psutil.net_connections(kind="inet")
    except Exception:
        return []


def research_ip(ip):
    """Şüpheli IP'yi tarayıcıda araştırır (AbuseIPDB + Google)."""
    q = urllib.parse.quote(f'"{ip}" abuse OR malicious OR ddos')
    for url in (f"https://www.abuseipdb.com/check/{ip}", f"https://www.google.com/search?q={q}"):
        try:
            webbrowser.open(url)
        except Exception:
            pass
        time.sleep(0.4)


def top_remote():
    """En çok bağlantı kuran uzak IP → (ip, sayı) veya None."""
    c = Counter(x.raddr.ip for x in _conns() if x.raddr and _is_public(x.raddr.ip))
    return c.most_common(1)[0] if c else None


def full_scan():
    """Tek seferlik güvenlik taraması → (rapor satırları, risk puanı 0-100; yüksek = tehlikeli)."""
    L, risk = [], 0
    fw_off, rdp_on = False, False
    if os.name == "nt":
        d = _gps_json("Get-MpComputerStatus | Select RealTimeProtectionEnabled,AntivirusSignatureAge,AntivirusEnabled")
        if d:
            d = d[0]
            if d.get("RealTimeProtectionEnabled"):
                L.append("✔ Windows Defender gerçek zamanlı koruma: AÇIK")
            else:
                L.append("✖ Defender gerçek zamanlı koruma KAPALI"); risk += 30
            age = d.get("AntivirusSignatureAge")
            if isinstance(age, int) and age > 7:
                L.append(f"⚠ Virüs tanımları {age} gün eski"); risk += 10
        else:
            L.append("• Defender durumu okunamadı (başka antivirüs kullanıyor olabilirsin)")
        fw = _gps_json("Get-NetFirewallProfile | Select Name,Enabled")
        off = [f.get("Name") for f in fw if not f.get("Enabled")]
        if fw and not off:
            L.append("✔ Güvenlik duvarı: tüm profillerde AÇIK")
        elif off:
            fw_off = True
            L.append("✖ Güvenlik duvarı KAPALI: " + ", ".join(map(str, off))); risk += 25
        rdp = _gps("(Get-ItemProperty 'HKLM:\\System\\CurrentControlSet\\Control\\Terminal Server').fDenyTSConnections")
        if rdp.strip() == "0":
            rdp_on = True
            L.append("⚠ Uzak Masaüstü (RDP) AÇIK — kullanmıyorsan kapat"); risk += 15
        th = _gps_json("Get-MpThreatDetection | Select -First 3 InitialDetectionTime,ProcessName")
        if th:
            L.append(f"⚠ Defender son zamanlarda {len(th)} tehdit kaydı tutmuş (Windows Güvenliği → Koruma geçmişi)"); risk += 15
    if psutil is None:
        L.append("• psutil yok → ağ taraması yapılamadı:  pip install psutil")
        return L, risk
    cs = _conns()
    listen = {x.laddr.port for x in cs if x.status == "LISTEN" and x.laddr and x.laddr.ip in ("0.0.0.0", "::")}
    bad = sorted(p for p in listen if p in RISKY_PORTS)
    win_default = [p for p in bad if p in (135, 139, 445)]
    real = [p for p in bad if p not in (135, 139, 445)]
    if win_default and not fw_off:
        L.append("• Windows'un varsayılan portları dinliyor: " + ", ".join(map(str, win_default)) + " — güvenlik duvarı açık, dışarıdan erişilemez (normal)")
    elif win_default:
        real += win_default
    if real:
        L.append("⚠ Dışarıya açık riskli port: " + ", ".join(f"{p} ({RISKY_PORTS[p]})" for p in sorted(real)))
        risk += 10 * len([p for p in real if not (p == 3389 and rdp_on)])   # RDP zaten ayrıca puanlandı
    elif not win_default:
        L.append("✔ Dışarıya açık riskli port yok")
    est = [x for x in cs if x.status == "ESTABLISHED" and x.raddr and _is_public(x.raddr.ip)]
    L.append(f"• Aktif dış bağlantı: {len(est)}")
    syn = sum(1 for x in cs if x.status == "SYN_RECV")
    if syn >= TH_SYN_RECV:
        L.append(f"✖ {syn} yarı açık bağlantı (SYN flood belirtisi)"); risk += 40
    tr = top_remote()
    if tr:
        L.append(f"• En çok bağlantı kuran uzak IP: {tr[0]} ({tr[1]} bağlantı)")
        if tr[1] >= TH_PER_IP:
            risk += 25
    for p in _suspect_procs(cs):
        L.append("⚠ Şüpheli konumdan internete bağlanan program: " + p); risk += 15
    L.append(f"► Risk puanı: {min(100, risk)}/100 — " + ("TEMİZ" if risk < 15 else "DİKKAT" if risk < 40 else "TEHLİKELİ"))
    return L, min(100, risk)


def _suspect_procs(cs):
    out, seen = [], set()
    for x in cs:
        if x.status != "ESTABLISHED" or not x.pid or not x.raddr or not _is_public(x.raddr.ip) or x.pid in seen:
            continue
        seen.add(x.pid)
        try:
            p = psutil.Process(x.pid)
            exe = (p.exe() or "").lower()
        except Exception:
            continue
        if any(d in exe for d in SUSPECT_DIRS):
            out.append(f"{p.name()} (PID {x.pid}) → {x.raddr.ip}")
    return out[:5]


class Guard:
    """Safe mod açıkken arka planda çalışır. notify(mesaj, seviye) çağrısıyla uyarır."""

    def __init__(self, notify, get_mode, interval=3):
        self.notify, self.get_mode, self.interval = notify, get_mode, interval
        self.alive, self.last_alert, self.base_ports, self.prev = False, {}, None, None
        self.thread = None
        self.last_attacker = None
        self.on_enter = None
        self.events, self.hist, self.m, self.scan = deque(maxlen=60), deque(maxlen=120), {}, None

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.alive = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.alive = False

    def _say(self, msg, level="info", short=None):
        self.events.append({"t": int(time.time()), "level": level, "msg": (short or msg.split("\n")[0])[:220]})
        self.notify(msg, level)

    def rescan(self):
        lines, risk = full_scan()
        self.scan = (lines, risk, time.time())
        self._say(f"Yeniden tarama tamamlandı: risk {risk}/100", "info")

    def snapshot(self):
        now = time.time()
        evs = list(self.events)
        lvl = "safe"
        if any(e["level"] == "bad" and now - e["t"] < 120 for e in evs):
            lvl = "attack"
        elif any(e["level"] == "warn" and now - e["t"] < 300 for e in evs) or (self.scan and self.scan[1] >= 40):
            lvl = "watch"
        return {"active": bool(self.alive and self.get_mode() == "safe"), "psutil": psutil is not None, "level": lvl,
                "mode": self.get_mode(), "now": int(now), "m": self.m, "hist": list(self.hist), "events": evs[-30:][::-1],
                "scan": {"lines": self.scan[0], "risk": self.scan[1], "t": int(self.scan[2])} if self.scan else None,
                "th": {"pps": TH_PPS, "per_ip": TH_PER_IP, "syn": TH_SYN_RECV, "total": TH_TOTAL_CONN}}

    def _alert(self, key, msg, level="warn", cooldown=120):
        if time.time() - self.last_alert.get(key, 0) < cooldown:
            return
        self.last_alert[key] = time.time()
        self._say(msg, level)

    def _loop(self):
        was_safe = False
        while self.alive:
            safe = self.get_mode() == "safe"
            if not safe:
                was_safe, self.prev, self.base_ports = False, None, None
                time.sleep(2)
                continue
            if not was_safe:
                was_safe = True
                if self.on_enter:
                    try:
                        self.on_enter()
                    except Exception:
                        pass
                self._say("Güvenlik izleyicisi devrede: saldırı, flood ve şüpheli bağlantılar izleniyor.", "info")
                lines, risk = full_scan()
                self.scan = (lines, risk, time.time())
                self._say("İlk tarama:\n" + "\n".join(lines), "bad" if risk >= 40 else "info", f"İlk tarama tamamlandı: risk {risk}/100")
            try:
                self._tick()
            except Exception:
                pass
            time.sleep(self.interval)

    def _tick(self):
        if psutil is None:
            return
        now = time.time()
        io = psutil.net_io_counters()
        cs = _conns()
        pps_in = in_kbs = out_kbs = avg = 0.0
        # 1) trafik oranı → flood
        if self.prev:
            t0, io0 = self.prev
            dt = max(0.5, now - t0)
            pps_in = (io.packets_recv - io0.packets_recv) / dt
            by_in = io.bytes_recv - io0.bytes_recv
            pk_in = max(1, io.packets_recv - io0.packets_recv)
            avg = by_in / pk_in
            in_kbs = by_in / dt / 1024
            out_kbs = (io.bytes_sent - io0.bytes_sent) / dt / 1024
            out_ratio = (by_in + 1) / (io.bytes_sent - io0.bytes_sent + 1)
            if pps_in > TH_PPS and avg < TH_SMALL_PKT and out_ratio > 5:
                self._alert("flood", f"⚠ DDoS/flood şüphesi: saniyede {int(pps_in)} küçük paket geliyor (ort. {int(avg)} bayt). "
                                     "Bu bir indirme değil, flood'a benziyor.", "bad")
        self.prev = (now, io)
        # 2) bağlantı analizi
        syn = sum(1 for x in cs if x.status == "SYN_RECV")
        if syn >= TH_SYN_RECV:
            self._alert("syn", f"✖ {syn} yarı açık bağlantı: SYN flood saldırısı olabilir.", "bad")
        per_ip = Counter(x.raddr.ip for x in cs if x.raddr and x.status in ("ESTABLISHED", "SYN_RECV", "TIME_WAIT")
                         and _is_public(x.raddr.ip))
        if per_ip:
            ip, n = per_ip.most_common(1)[0]
            if n >= TH_PER_IP:
                self.last_attacker = ip
                self._alert("perip:" + ip, f"⚠ {ip} adresinden {n} eşzamanlı bağlantı var (tek kaynaktan yoğunluk). "
                                           "'ip araştır' de, adresi Google ve AbuseIPDB'de açayım.", "bad")
        if len(cs) >= TH_TOTAL_CONN:
            self._alert("total", f"⚠ Toplam {len(cs)} bağlantı: normalin çok üstünde.", "warn")
        # 3) yeni dinleyen portlar
        listen = {x.laddr.port for x in cs if x.status == "LISTEN" and x.laddr and x.laddr.ip in ("0.0.0.0", "::")}
        if self.base_ports is None:
            self.base_ports = set(listen)
        else:
            for p in sorted(listen - self.base_ports):
                self._alert(f"port{p}", f"⚠ Yeni bir port dışarıya açıldı: {p}"
                                        + (f" ({RISKY_PORTS[p]}) — riskli!" if p in RISKY_PORTS else "."), "warn", 600)
                self.base_ports.add(p)
        # 4) şüpheli süreç
        susp = _suspect_procs(cs)
        for s in susp:
            self._alert("proc:" + s, "⚠ Temp/İndirilenler klasöründen çalışan bir program internete bağlanıyor: " + s, "warn", 600)
        # 5) panel için ölçümler
        est = sum(1 for x in cs if x.status == "ESTABLISHED" and x.raddr and _is_public(x.raddr.ip))
        self.m = {"pps": int(pps_in), "avg": int(avg), "in_kbs": round(in_kbs, 1), "out_kbs": round(out_kbs, 1),
                  "conns": len(cs), "est": est, "syn": syn, "uniq": len(per_ip), "top": per_ip.most_common(6),
                  "listen": sorted(listen)[:40], "risky": sorted(p for p in listen if p in RISKY_PORTS), "susp": susp}
        self.hist.append({"t": int(now), "pps": int(pps_in), "in": round(in_kbs, 1), "out": round(out_kbs, 1),
                          "c": len(cs), "syn": syn})

def _guard_notify(msg, level="info"):
    set_resp(msg, "red" if level == "bad" else "gold" if level == "warn" else None)
    if level in ("bad", "warn"):
        play_alarm()
        send_notif("J.A.R.V.I.S GÜVENLİK", msg.split("\n")[0][:120])
        if level == "bad":
            ntfy_olay("guvenlik", msg.split("\n")[0][:200])
    speak(msg.split("\n")[0])

guard = Guard(_guard_notify, lambda: current_mode)

# ------------------------------------------------------------------
# GÜVENLİK PANELİ (localhost) — Safe mod açılınca otomatik açılır
#  * Yalnızca bu bilgisayardan erişilir (127.0.0.1), dışarıya açık değildir
# ------------------------------------------------------------------
_sec = {"httpd": None, "port": 0}


class _SecHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        b = body if isinstance(body, bytes) else body.encode("utf-8")
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)
        except Exception:
            pass

    def _host_ok(self):
        # DNS-rebinding koruması: sadece localhost/127.0.0.1 adıyla gelen isteklere cevap ver
        return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, "yasak", "text/plain")
        p = self.path.split("?")[0]
        if p == "/":
            return self._send(200, SEC_HTML, "text/html; charset=utf-8")
        if p == "/api/sec":
            return self._send(200, json.dumps(guard.snapshot() if guard else {"active": False, "psutil": False}))
        self._send(404, "yok", "text/plain")

    def do_POST(self):
        if not self._host_ok():
            return self._send(403, "yasak", "text/plain")
        try:
            n = int(self.headers.get("Content-Length") or 0)
            d = json.loads(self.rfile.read(min(n, 2000)).decode("utf-8") or "{}") if n else {}
        except Exception:
            d = {}
        if not _post_ok(self, _sec["port"]):
            return self._send(403, '{"err":"yasak"}')
        if self.path == "/api/rescan" and guard:
            threading.Thread(target=guard.rescan, daemon=True).start()
            return self._send(200, '{"ok":true}')
        if self.path == "/api/research":
            ip = str(d.get("ip", ""))
            if _is_public(ip):
                threading.Thread(target=research_ip, args=(ip,), daemon=True).start()
                return self._send(200, '{"ok":true}')
            return self._send(400, '{"err":"ip"}')
        self._send(404, '{"err":"yok"}')


def sec_panel_start():
    if _sec["httpd"]:
        return _sec["port"]
    for port in range(8790, 8796):
        try:
            h = http.server.ThreadingHTTPServer(("127.0.0.1", port), _SecHandler)
        except OSError:
            continue
        h.daemon_threads = True
        _sec["httpd"], _sec["port"] = h, port
        threading.Thread(target=h.serve_forever, daemon=True).start()
        return port
    return None


def sec_panel_open():
    port = sec_panel_start()
    if not port:
        print(col("✖ Güvenlik paneli için boş port yok.", "red"))
        return None
    url = f"http://127.0.0.1:{port}"
    print(col(f"🛡 Güvenlik paneli → {url}", "grn"))
    open_url(url)
    return url


def sec_panel_stop():
    h = _sec["httpd"]
    if not h:
        return False
    threading.Thread(target=h.shutdown, daemon=True).start()
    _sec["httpd"] = None
    return True


SEC_HTML = r'''<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>J.A.R.V.I.S · Güvenlik Merkezi</title>
<style>
:root{--bg:#04080f;--pn:#0a1422;--pn2:#0d1b2e;--ln:#16304a;--ac:#00d4ff;--tx:#d7ecf7;--dm:#6f8da3;--ok:#3ddc97;--wn:#ffc247;--bad:#ff4d5e;--st:var(--dm)}
*{box-sizing:border-box}html,body{margin:0;min-height:100%}
body{background:radial-gradient(1200px 600px at 70% -10%,#0b2238 0,transparent 60%),var(--bg);color:var(--tx);font:15px/1.45 system-ui,"Segoe UI",Roboto,sans-serif;padding:18px;transition:box-shadow .4s}
body.attack{box-shadow:inset 0 0 0 3px var(--bad),inset 0 0 120px #ff4d5e33;animation:pulse 1.4s ease-in-out infinite}
@keyframes pulse{50%{box-shadow:inset 0 0 0 3px var(--bad),inset 0 0 200px #ff4d5e55}}
.wrap{max-width:1280px;margin:0 auto;display:grid;gap:14px}
header{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.logo{font-weight:700;letter-spacing:.3em;color:var(--ac)}.logo small{letter-spacing:.15em;color:var(--dm);font-weight:500;margin-left:10px}
.pill{font-size:12px;padding:4px 12px;border:1px solid var(--ln);border-radius:99px;color:var(--dm)}.pill.on{color:var(--ok);border-color:var(--ok)}
.card{background:linear-gradient(180deg,var(--pn2),var(--pn));border:1px solid var(--ln);border-radius:16px;padding:16px}
.card h3{margin:0 0 10px;font-size:12px;letter-spacing:.16em;color:var(--dm);font-weight:600;text-transform:uppercase}
.hero{display:grid;grid-template-columns:1.6fr 1fr;gap:14px}
.status{display:flex;align-items:center;gap:22px}
.ring{width:132px;height:132px;flex:none;position:relative}
.ring svg{width:100%;height:100%}.ring .core{position:absolute;inset:0;display:grid;place-items:center;font-size:44px}
.st-t{font-size:30px;font-weight:800;letter-spacing:.04em;color:var(--st)}.st-s{color:var(--tx);opacity:.85;margin-top:2px}.st-e{color:var(--dm);font-size:13px;margin-top:8px}
.gauge{display:flex;align-items:center;gap:18px}.gauge svg{width:120px;height:120px;flex:none}
.g-n{font-size:38px;font-weight:800}.g-l{font-size:13px;color:var(--dm)}
.tiles{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
.tile{padding:14px}.tile .v{font-size:26px;font-weight:700}.tile .l{font-size:11px;letter-spacing:.12em;color:var(--dm);text-transform:uppercase}.tile .h{font-size:11px;color:var(--dm);margin-top:2px}
.tile.warn .v{color:var(--wn)}.tile.bad .v{color:var(--bad)}
.charts{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
canvas{width:100%;height:150px;display:block}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:14px}
table{width:100%;border-collapse:collapse}td{padding:7px 4px;border-bottom:1px solid #12263b;vertical-align:middle}
.bar{height:6px;border-radius:6px;background:#12263b;overflow:hidden;min-width:80px}.bar i{display:block;height:100%;background:var(--ac)}
button{background:transparent;color:var(--ac);border:1px solid var(--ln);border-radius:8px;padding:5px 10px;cursor:pointer;font-size:12px}button:hover{border-color:var(--ac)}
.ev{padding:7px 0;border-bottom:1px solid #12263b;display:flex;gap:10px;font-size:14px}.ev time{color:var(--dm);flex:none;font-variant-numeric:tabular-nums}.ev.warn{color:var(--wn)}.ev.bad{color:var(--bad)}
.list{max-height:300px;overflow:auto}
.sc{padding:4px 0;font-size:14px}.sc.g{color:var(--ok)}.sc.w{color:var(--wn)}.sc.b{color:var(--bad)}
.chips{display:flex;flex-wrap:wrap;gap:6px}.chip{font-size:12px;border:1px solid var(--ln);border-radius:99px;padding:3px 10px;color:var(--dm)}.chip.r{color:var(--bad);border-color:var(--bad)}
.note{font-size:12px;color:var(--dm);text-align:center;padding:6px}
.banner{display:none;padding:12px 16px;border-radius:12px;border:1px solid var(--wn);color:var(--wn);background:#2a2008}
@media(max-width:1000px){.hero,.cols,.charts{grid-template-columns:1fr}.tiles{grid-template-columns:repeat(2,1fr)}}
</style></head><body><div class="wrap">
<header><div class="logo">J.A.R.V.I.S<small>GÜVENLİK MERKEZİ</small></div><div style="display:flex;gap:10px;align-items:center"><span class="pill" id="mode">—</span><span class="pill" id="clock"></span></div></header>
<div class="banner" id="banner"></div>
<section class="hero">
  <div class="card status"><div class="ring"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="54" fill="none" stroke="#12263b" stroke-width="6"/><circle id="ringc" cx="60" cy="60" r="54" fill="none" stroke="var(--st)" stroke-width="6" stroke-dasharray="40 300" stroke-linecap="round" transform="rotate(-90 60 60)"><animateTransform attributeName="transform" type="rotate" from="-90 60 60" to="270 60 60" dur="6s" repeatCount="indefinite"/></circle></svg><div class="core" id="core">🛡</div></div>
  <div><div class="st-t" id="stt">—</div><div class="st-s" id="sts"></div><div class="st-e" id="ste"></div></div></div>
  <div class="card"><h3>Risk puanı (son tarama)</h3><div class="gauge"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" fill="none" stroke="#12263b" stroke-width="10"/><circle id="gc" cx="60" cy="60" r="52" fill="none" stroke="var(--ok)" stroke-width="10" stroke-linecap="round" stroke-dasharray="326.7" stroke-dashoffset="326.7" transform="rotate(-90 60 60)" style="transition:stroke-dashoffset .8s,stroke .4s"/></svg>
  <div><div class="g-n" id="gn">—</div><div class="g-l" id="gl">tarama bekleniyor</div><button id="rescan" style="margin-top:10px">↻ Yeniden tara</button></div></div></div>
</section>
<section class="tiles" id="tiles"></section>
<section class="charts">
  <div class="card"><h3>Gelen paket / sn</h3><canvas id="c1"></canvas></div>
  <div class="card"><h3>Trafik KB/s <span style="color:var(--ac)">● gelen</span> <span style="color:var(--wn)">● giden</span></h3><canvas id="c2"></canvas></div>
  <div class="card"><h3>Bağlantı sayısı <span style="color:var(--bad)">● yarı açık (SYN)</span></h3><canvas id="c3"></canvas></div>
</section>
<section class="cols">
  <div class="card"><h3>En çok bağlanan uzak adresler</h3><table id="top"></table><div class="st-e" id="topn"></div></div>
  <div class="card"><h3>Olay akışı</h3><div class="list" id="ev"></div></div>
</section>
<section class="cols">
  <div class="card"><h3>Tarama sonuçları</h3><div id="scan"></div></div>
  <div class="card"><h3>Dışarıya açık portlar</h3><div class="chips" id="ports"></div><h3 style="margin-top:16px">Şüpheli konumdan bağlanan programlar</h3><div id="susp" class="sc g">Yok</div></div>
</section>
<div class="note">Tespitler sezgiseldir: normal indirme/yayın trafiği ile saldırıyı paket boyutu, bağlantı sayısı ve yarı açık bağlantılarla ayırır. Yanlış alarm olursa eşikleri (TH_...) ayarla.</div>
</div>
<script>
const $=id=>document.getElementById(id);
const css=k=>getComputedStyle(document.documentElement).getPropertyValue(k).trim();
const LV={safe:['var(--ok)','GÜVENLİ','Saldırı belirtisi yok','🛡'],watch:['var(--wn)','DİKKAT','Şüpheli bir hareket görüldü','⚠'],attack:['var(--bad)','SALDIRI ŞÜPHESİ','Yoğun veya anormal trafik tespit edildi','🚨'],off:['var(--dm)','İZLEME KAPALI','Safe modu açınca izleme başlar','⏸']};
const fmt=t=>new Date(t*1000).toLocaleTimeString('tr-TR');
function el(tag,cls,txt){const e=document.createElement(tag);if(cls)e.className=cls;if(txt!=null)e.textContent=txt;return e}
function chart(id,series,thr){
  const c=$(id),r=window.devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;c.width=w*r;c.height=h*r;
  const x=c.getContext('2d');x.setTransform(r,0,0,r,0,0);x.clearRect(0,0,w,h);
  let mx=Math.max(1,...series.flatMap(s=>s.d))*1.3;if(thr&&thr<=mx)mx=Math.max(mx,thr*1.1);
  x.strokeStyle='#12263b';x.fillStyle='#6f8da3';x.font='10px system-ui';x.lineWidth=1;
  for(let i=0;i<=3;i++){const y=4+(h-18)*i/3;x.beginPath();x.moveTo(0,y);x.lineTo(w,y);x.stroke();x.fillText(Math.round(mx*(1-i/3)),2,i?y-2:y+11)}
  if(thr&&thr<=mx){const y=4+(h-18)*(1-thr/mx);x.strokeStyle=css('--bad');x.setLineDash([5,4]);x.beginPath();x.moveTo(0,y);x.lineTo(w,y);x.stroke();x.setLineDash([]);x.fillStyle=css('--bad');x.fillText('eşik '+thr,w-70,y-3)}
  series.forEach((s,k)=>{const n=s.d.length;if(n<2)return;const col=css(s.c);x.strokeStyle=col;x.lineWidth=2;x.beginPath();
    s.d.forEach((v,i)=>{const px=i/(n-1)*(w-4)+2,py=4+(h-18)*(1-v/mx);i?x.lineTo(px,py):x.moveTo(px,py)});x.stroke();
    if(k===0){x.lineTo(w-2,h-14);x.lineTo(2,h-14);x.closePath();const g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,col+'44');g.addColorStop(1,col+'00');x.fillStyle=g;x.fill()}});
}
function tile(l,v,h,cls){const t=el('div','card tile '+(cls||''));t.append(el('div','l',l),el('div','v',v),el('div','h',h||''));return t}
function render(d){
  const m=d.m||{},th=d.th||{},now=d.now||Date.now()/1000;
  const lv=!d.active?'off':d.level;const L=LV[lv];
  document.documentElement.style.setProperty('--st',L[0]);document.body.classList.toggle('attack',lv==='attack');
  $('stt').textContent=L[1];$('sts').textContent=L[2];$('core').textContent=L[3];
  const last=(d.events||[]).find(e=>e.level!=='info');$('ste').textContent=last?('Son uyarı: '+fmt(last.t)+' — '+last.msg.slice(0,110)):(d.active?'Son uyarı yok':'');
  const md={normal:'Normal mod',ultron:'Ultron mod',safe:'Safe mod aktif'}[d.mode]||d.mode;const p=$('mode');p.textContent=md;p.className='pill'+(d.mode==='safe'?' on':'');
  const b=$('banner');if(d.psutil===false){b.style.display='block';b.textContent='psutil kurulu değil, canlı ağ izleme çalışmaz: pip install psutil'}else if(!d.active){b.style.display='block';b.textContent='Safe mod kapalı, izleme duruyor. Jarvis\'e "safe mod aç" de.'}else b.style.display='none';
  const sc=d.scan;if(sc){const r=sc.risk,c=r<15?'var(--ok)':r<40?'var(--wn)':'var(--bad)';$('gn').textContent=r;$('gn').style.color=c;$('gc').style.stroke=c;$('gc').style.strokeDashoffset=326.7*(1-r/100);$('gl').textContent=(r<15?'TEMİZ':r<40?'DİKKAT':'TEHLİKELİ')+' · '+fmt(sc.t);
    const S=$('scan');S.replaceChildren();sc.lines.forEach(t=>{const k=t[0]==='✔'?'g':(t[0]==='⚠'||t[0]==='•')?'w':t[0]==='✖'?'b':'';S.append(el('div','sc '+(t[0]==='•'?'':k),t))})}
  const T=$('tiles');T.replaceChildren(
    tile('Gelen paket/sn',(m.pps??0).toLocaleString('tr-TR'),'eşik '+(th.pps||'').toLocaleString('tr-TR'),m.pps>=th.pps?'bad':m.pps>=th.pps*.5?'warn':''),
    tile('Gelen KB/s',m.in_kbs??0,'ort. paket '+(m.avg??0)+' bayt'),tile('Giden KB/s',m.out_kbs??0,''),
    tile('Toplam bağlantı',m.conns??0,'eşik '+(th.total||''),m.conns>=th.total?'bad':m.conns>=th.total*.5?'warn':''),
    tile('Yarı açık (SYN)',m.syn??0,'eşik '+(th.syn||''),m.syn>=th.syn?'bad':m.syn>=th.syn*.5?'warn':''),
    tile('Benzersiz uzak IP',m.uniq??0,'aktif dış: '+(m.est??0)));
  const H=d.hist||[];chart('c1',[{d:H.map(x=>x.pps),c:'--ac'}],th.pps);chart('c2',[{d:H.map(x=>x.in),c:'--ac'},{d:H.map(x=>x.out),c:'--wn'}]);chart('c3',[{d:H.map(x=>x.c),c:'--ok'},{d:H.map(x=>x.syn),c:'--bad'}],th.syn);
  const tb=$('top');tb.replaceChildren();(m.top||[]).forEach(([ip,n])=>{const tr=el('tr'),a=el('td',null,ip),c=el('td',null,n+' bağlantı'),bt=el('td'),bar=el('div','bar'),i=el('i');i.style.width=Math.min(100,n/th.per_ip*100)+'%';if(n>=th.per_ip)i.style.background='var(--bad)';bar.append(i);bt.append(bar);
    const bb=el('td'),bn=el('button',null,'Araştır');bn.onclick=()=>fetch('/api/research',{method:'POST',headers:{'X-Jarvis':'1'},body:JSON.stringify({ip})});bb.append(bn);tr.append(a,c,bt,bb);tb.append(tr)});
  $('topn').textContent=(m.top||[]).length?('Bir adresten '+th.per_ip+'+ eşzamanlı bağlantı = uyarı. "Araştır" Google ve AbuseIPDB\'yi açar.'):'Henüz veri yok';
  const E=$('ev');E.replaceChildren();(d.events||[]).forEach(e=>{const r=el('div','ev '+e.level);r.append(el('time',null,fmt(e.t)),el('span',null,e.msg));E.append(r)});if(!(d.events||[]).length)E.append(el('div','st-e','Henüz olay yok'));
  const P=$('ports');P.replaceChildren();(m.listen||[]).forEach(p=>P.append(el('span','chip'+((m.risky||[]).includes(p)?' r':''),p)));if(!(m.listen||[]).length)P.append(el('span','st-e','—'));
  const S2=$('susp');S2.textContent=(m.susp||[]).length?m.susp.join('\n'):'Yok';S2.className='sc '+((m.susp||[]).length?'w':'g');S2.style.whiteSpace='pre-wrap';
}
async function tick(){try{const r=await fetch('/api/sec');render(await r.json())}catch(e){$('banner').style.display='block';$('banner').textContent='Jarvis ile bağlantı koptu (Jarvis kapanmış olabilir).'}setTimeout(tick,2000)}
$('rescan').onclick=async()=>{$('gl').textContent='taranıyor…';try{await fetch('/api/rescan',{method:'POST',headers:{'X-Jarvis':'1'}})}catch(e){}};
setInterval(()=>{$('clock').textContent=new Date().toLocaleTimeString('tr-TR')},1000);
tick();
</script></body></html>'''


guard.on_enter = sec_panel_open

def cam_diag():
    def ok(m): print(col("  ✔ " + m, "grn"))
    def bad(m): print(col("  ✖ " + m, "red"))
    print(col("── 📷 KAMERA TANILAMA ──", "b"))
    print(col(f"  • {platform.system()} {platform.release()}  |  Python {platform.python_version()}", "dim"))
    if not HAVE_CV:
        bad("OpenCV/numpy yok →  pip install opencv-python numpy")
        return
    ok(f"OpenCV {cv2.__version__}, numpy {np.__version__}")
    try:
        e = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml").empty()
        (bad if e else ok)("Yüz tanıma modeli " + ("bulunamadı" if e else "hazır"))
    except Exception:
        bad("Yüz tanıma modeli yüklenemedi")
    if cam_hud.run:
        ok("Kamera şu an açık (test için önce 'kamera kapat' yaz)")
        return
    found = False
    for i in range(3):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW) if IS_WIN else cv2.VideoCapture(i)
        if cap.isOpened():
            good, fr = cap.read()
            (ok if good else bad)(f"Kamera {i}: " + (f"çalışıyor ({fr.shape[1]}x{fr.shape[0]})" if good else "açıldı ama görüntü yok"))
            found = found or good
        cap.release()
    if not found:
        bad("Çalışan kamera bulunamadı.")
        print(col("  → Ayarlar → Gizlilik ve güvenlik → Kamera: 'Masaüstü uygulamalarının kameraya erişmesine izin ver' AÇIK olmalı.", "gold"))
        print(col("  → Zoom/Teams/Discord gibi kamerayı kullanan programları kapat.", "gold"))
        print(col("  → Dizüstü değilsen USB webcam takılı mı?", "gold"))

