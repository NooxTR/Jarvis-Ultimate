# -*- coding: utf-8 -*-
# 095 — ORTAK TEMA: Görev Merkezi + Tasarım / Unity / Hata salonları aynı görsel dili kullanır.
#   jv_tema(html, aktif)  → sayfaya ortak CSS'yi ekler, __NAV__ yerine gezinme çubuğunu koyar.
#   aktif: "gorev" | "tasarim" | "unity" | "hata"
# Salt görsel katman: hiçbir veri/komut mantığına dokunmaz. Sayfa HTML'inin kendi stilleri önce gelir,
# bu katman EN SONA eklenir ve üzerine yazar (böylece eski sayfalar bozulmadan güzelleşir).

JV_SAYFALAR = [
    ("gorev", "/", "◈", "Görev Merkezi"),
    ("tasarim", "/toplanti", "✦", "Tasarım Salonu"),
    ("unity", "/unity", "⬢", "Unity Salonu"),
    ("hata", "/hata", "⚠", "Hata Odası"),
]


def jv_nav(aktif):
    p = ['<nav class="jvnav">']
    for k, yol, ik, ad in JV_SAYFALAR:
        p.append(f'<a href="{yol}" class="{"on" if k == aktif else ""}" data-k="{k}"><i>{ik}</i><span>{ad}</span></a>')
    p.append("</nav>")
    return "".join(p)


JV_TEMA_CSS = r"""
/* ===== 095 ortak tema ===== */
:root{--jv1:#00d4ff;--jv2:#8d7bff;--glass:#0a1626b8;--edge:#1f4a70}
body[data-mod="gorev"]{--ac:#00d4ff;--jv1:#00d4ff;--jv2:#7b8cff}
body[data-mod="tasarim"]{--ac:#b48cff;--jv1:#b48cff;--jv2:#ff7ad9}
body[data-mod="unity"]{--ac:#7df9ff;--jv1:#7df9ff;--jv2:#4d8cff}
body[data-mod="hata"]{--ac:#ffa45c;--jv1:#ffa45c;--jv2:#ff5d73}
a{text-decoration:none}
.logo small{display:none!important}
html{scrollbar-color:#1d4a6e transparent;scrollbar-width:thin}
body{background:
  radial-gradient(900px 480px at 12% -8%,color-mix(in srgb,var(--jv1) 16%,transparent),transparent 62%),
  radial-gradient(800px 420px at 92% 6%,color-mix(in srgb,var(--jv2) 14%,transparent),transparent 60%),
  linear-gradient(#ffffff05 1px,transparent 1px) 0 0/100% 46px,
  linear-gradient(90deg,#ffffff05 1px,transparent 1px) 0 0/46px 100%,
  #040813!important;background-attachment:fixed!important;
  font-family:"Segoe UI Variable","Segoe UI",Inter,system-ui,-apple-system,Roboto,sans-serif;-webkit-font-smoothing:antialiased}
::selection{background:color-mix(in srgb,var(--jv1) 40%,transparent)}
::-webkit-scrollbar{width:9px;height:9px}::-webkit-scrollbar-thumb{background:#1b3f5e;border-radius:9px}::-webkit-scrollbar-track{background:transparent}
/* --- başlık / gezinme --- */
header{position:sticky;top:0;z-index:20;gap:14px 22px!important;padding:10px 22px!important;background:linear-gradient(180deg,#050b17f2,#050b17c8)!important;backdrop-filter:blur(14px) saturate(140%);border-bottom:1px solid #12304c!important}
header::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:1px;background:linear-gradient(90deg,transparent,var(--jv1),var(--jv2),transparent);background-size:200% 100%;animation:jvline 7s linear infinite;opacity:.85}
@keyframes jvline{to{background-position:200% 0}}
.logo{display:flex;align-items:center;gap:10px;font-weight:800!important;letter-spacing:.32em!important;color:var(--jv1)!important;text-shadow:0 0 18px color-mix(in srgb,var(--jv1) 55%,transparent)}
.logo small{letter-spacing:.2em!important;font-size:11px;padding:3px 9px;border:1px solid color-mix(in srgb,var(--jv1) 45%,transparent);border-radius:20px;color:var(--jv1)!important;background:color-mix(in srgb,var(--jv1) 9%,transparent);text-shadow:none}
.mark{width:18px;height:18px;perspective:80px;display:inline-block}.mark i{display:block;width:100%;height:100%;border:2px solid var(--jv1);box-shadow:0 0 10px var(--jv1),inset 0 0 6px var(--jv1);animation:jvcube 9s linear infinite;transform-style:preserve-3d}
@keyframes jvcube{to{transform:rotateX(360deg) rotateY(360deg)}}
.jvnav{display:flex;gap:4px;padding:4px;border-radius:14px;background:#06101d99;border:1px solid #143454;order:2}
.jvnav a{display:flex;align-items:center;gap:7px;padding:6px 13px;border-radius:10px;color:#8fb2c8;font-size:13px;font-weight:600;letter-spacing:.03em;transition:all .18s;white-space:nowrap}
.jvnav a i{font-style:normal;font-size:14px;opacity:.85}
.jvnav a:hover{color:#e6f6ff;background:#0e2a45}
.jvnav a.on{color:#04121c;background:linear-gradient(135deg,var(--jv1),var(--jv2));box-shadow:0 0 18px color-mix(in srgb,var(--jv1) 50%,transparent)}
.jvnav a[data-k="hata"]:not(.on):hover{color:#ffb98a}
@media(max-width:860px){.jvnav{order:5;width:100%;overflow:auto}.jvnav a span{font-size:12px}}
/* --- kartlar --- */
.card{position:relative;background:linear-gradient(180deg,#0e2036e8,#091423f2)!important;border:1px solid #17365a!important;border-radius:18px!important;padding:16px 18px!important;box-shadow:0 14px 34px #0007,inset 0 1px 0 #ffffff0d;animation:jvin .5s both}
.card::before{content:"";position:absolute;left:18px;right:18px;top:-1px;height:2px;border-radius:2px;background:linear-gradient(90deg,transparent,var(--jv1),var(--jv2),transparent);opacity:.55}
@keyframes jvin{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.layout>div>.card:nth-child(2){animation-delay:.06s}.layout>div>.card:nth-child(3){animation-delay:.12s}.layout>div>.card:nth-child(4){animation-delay:.18s}
h3{display:flex;align-items:center;gap:9px;color:#8fb2c8!important;font-size:11.5px!important;letter-spacing:.2em!important}
h3::before{content:"";width:7px;height:7px;transform:rotate(45deg);background:var(--jv1);box-shadow:0 0 10px var(--jv1);flex:none}
.rep h3,.rep h1,.rep h2{display:block}.rep h3::before,.rep h1::before,.rep h2::before{display:none}
/* --- girişler / düğmeler --- */
textarea,input,select{background:#050f1ccc!important;border:1px solid #1a3d5f!important;border-radius:12px!important;transition:border-color .15s,box-shadow .15s}
textarea:focus,input:focus,select:focus{outline:none!important;border-color:var(--jv1)!important;box-shadow:0 0 0 3px color-mix(in srgb,var(--jv1) 22%,transparent),0 0 22px color-mix(in srgb,var(--jv1) 18%,transparent)}
button{border-radius:11px!important;transition:all .16s!important;letter-spacing:.01em}
button:hover:not(:disabled){box-shadow:0 0 16px color-mix(in srgb,var(--jv1) 28%,transparent);border-color:var(--jv1)!important}
button.go,button.pri{background:linear-gradient(135deg,var(--jv1),var(--jv2))!important;color:#03121b!important;border:0!important;font-weight:800;box-shadow:0 6px 22px color-mix(in srgb,var(--jv1) 38%,transparent)!important}
button.go:hover:not(:disabled),button.pri:hover:not(:disabled){transform:translateY(-1px);filter:brightness(1.1)}
button.no{background:#2a0e15!important;border-color:#6e1d2a!important;color:#ff8d9a!important}
button.ok{background:#0c2a20!important}
.tabs button.on,.seg button.on{background:linear-gradient(135deg,var(--jv1),var(--jv2))!important;color:#03121b!important;font-weight:700}
.seg{border-radius:12px!important;background:#050f1c}.seg button{padding:8px 6px!important;font-size:12.5px!important;line-height:1.25}
.chip{display:inline-flex;align-items:center;gap:5px;background:#07131fcc!important;backdrop-filter:blur(4px);border:1px solid #16304a;border-radius:20px;padding:3px 11px;font-size:12px;color:#6f8da3}.chip.on{color:#3ddc97;border-color:#1f5b45}.chip.off{color:#ff6b7a;border-color:#5b1f28}
.chip.on{box-shadow:0 0 12px #3ddc9722}.chip.off{box-shadow:0 0 12px #ff4d5e18}
.ideas button{background:#0b2036!important;border:1px solid #1d4a6e!important;transition:all .15s!important}.ideas button:hover{transform:translateY(-2px);background:#0f2f4d!important}
/* --- salon --- */
.room{height:520px!important;border-radius:22px!important;border:1px solid #214a72!important;box-shadow:0 30px 70px #000b,0 0 0 1px #ffffff08,inset 0 0 120px color-mix(in srgb,var(--jv1) 7%,transparent)!important}
.room::before{content:var(--roomtag,"SALON");position:absolute;left:16px;top:12px;z-index:12;font-size:10px;letter-spacing:.34em;color:var(--jv1);padding:4px 10px;border:1px solid color-mix(in srgb,var(--jv1) 40%,transparent);border-radius:14px;background:#050c18bb;backdrop-filter:blur(4px)}
body[data-mod="tasarim"]{--roomtag:"● CANLI · TASARIM SALONU"}body[data-mod="unity"]{--roomtag:"● CANLI · UNITY SALONU"}body[data-mod="hata"]{--roomtag:"● CANLI · HATA ODASI"}
.room .hud{position:absolute;inset:10px;z-index:11;pointer-events:none;border-radius:16px;
  background:linear-gradient(var(--jv1),var(--jv1)) 0 0/22px 2px no-repeat,linear-gradient(var(--jv1),var(--jv1)) 0 0/2px 22px no-repeat,
  linear-gradient(var(--jv1),var(--jv1)) 100% 0/22px 2px no-repeat,linear-gradient(var(--jv1),var(--jv1)) 100% 0/2px 22px no-repeat,
  linear-gradient(var(--jv1),var(--jv1)) 0 100%/22px 2px no-repeat,linear-gradient(var(--jv1),var(--jv1)) 0 100%/2px 22px no-repeat,
  linear-gradient(var(--jv1),var(--jv1)) 100% 100%/22px 2px no-repeat,linear-gradient(var(--jv1),var(--jv1)) 100% 100%/2px 22px no-repeat;opacity:.55}
.plate{padding:4px 12px!important;background:linear-gradient(180deg,#0a1a2eee,#061020ee)!important;box-shadow:0 4px 16px #0008,0 0 14px color-mix(in srgb,var(--c) 22%,transparent)}
.plate b{color:var(--c)}
.bubble{border-radius:16px!important;background:linear-gradient(180deg,#0a1b30f2,#071426f2)!important}
.panel{border-radius:12px!important;background:linear-gradient(135deg,#0b2a4aaa,#0a162bb0)!important}
.stepper{gap:6px!important}
.stp{border-radius:12px!important;background:#06101ccc!important;font-weight:600}
.stp.now{background:linear-gradient(135deg,var(--jv1),var(--jv2))!important;box-shadow:0 0 22px color-mix(in srgb,var(--jv1) 55%,transparent)!important}
.stp.done{background:#0b2a20cc!important}
/* --- konuşma günlüğü --- */
.log{gap:10px!important}
.msg{border-radius:14px!important;background:linear-gradient(180deg,#0a1d31,#08172a)!important;border-left-width:4px!important;box-shadow:0 4px 14px #0005;animation:jvin .35s both}
.msg.gemini{border-left-color:#ffc247!important}.msg.groq{border-left-color:#8d7bff!important}.msg.qwen{border-left-color:#3ddc97!important}
.msg b{letter-spacing:.14em!important}
.msg.sis{background:transparent!important;box-shadow:none}
.msg.user{background:linear-gradient(135deg,#0e2f4c,#0b2238)!important}
pre.code{border-radius:12px!important;background:#040d18!important}
iframe{border-radius:14px!important;border-color:#1d4263!important}
.hrow{border-radius:14px!important;border-left:3px solid var(--jv1)!important;background:linear-gradient(180deg,#0a1a2c,#07111e)!important}
.hrow.now{box-shadow:0 0 22px color-mix(in srgb,var(--jv1) 25%,transparent)}
/* --- Görev Merkezi --- */
.task{border-radius:14px!important;background:linear-gradient(180deg,#0a1a2c,#07111d)!important;transition:all .16s;position:relative;overflow:hidden}
.task::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--dm)}
.task:hover,.task.sel{transform:translateX(2px);box-shadow:0 0 18px color-mix(in srgb,var(--jv1) 22%,transparent)}
.task.sel::before,.task:hover::before{background:var(--jv1)}
.st{font-weight:600}.st.çalışıyor{animation:jvpulse 1.4s infinite}
@keyframes jvpulse{50%{box-shadow:0 0 12px var(--ac)}}
.step{border-bottom-color:#12263b!important}
.apv{border-radius:14px!important;box-shadow:0 0 28px #ffc24722}
.empty{padding:0!important}
.lobby{padding:34px 8px 20px;animation:jvin .6s both}
.lob-h{font-size:34px;font-weight:800;letter-spacing:-.01em;background:linear-gradient(90deg,var(--jv1),var(--jv2) 60%,#ff7ad9);-webkit-background-clip:text;background-clip:text;color:transparent}
.lob-s{color:var(--dm);margin:6px 0 26px;font-size:16px;max-width:620px}
.rooms{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}
.room-card{position:relative;display:flex;flex-direction:column;gap:6px;padding:20px 20px 22px;border-radius:20px;border:1px solid color-mix(in srgb,var(--c) 35%,#17365a);background:linear-gradient(160deg,color-mix(in srgb,var(--c) 13%,#0b1c30),#08111f 70%);color:var(--tx);overflow:hidden;transition:transform .2s,box-shadow .2s}
.room-card::after{content:"";position:absolute;right:-40px;top:-40px;width:140px;height:140px;border-radius:50%;background:radial-gradient(closest-side,color-mix(in srgb,var(--c) 40%,transparent),transparent);opacity:.7}
.room-card:hover{transform:translateY(-4px);box-shadow:0 18px 40px #0008,0 0 34px color-mix(in srgb,var(--c) 30%,transparent)}
.room-card .ri{width:46px;height:46px;border-radius:14px;display:grid;place-items:center;font-size:22px;color:var(--c);border:1px solid color-mix(in srgb,var(--c) 55%,transparent);background:#050d19;box-shadow:0 0 18px color-mix(in srgb,var(--c) 35%,transparent);margin-bottom:6px;position:relative;z-index:1}
.room-card b{font-size:17px;letter-spacing:.02em;position:relative;z-index:1}.room-card span{color:#8fb2c8;font-size:13.5px;line-height:1.45;position:relative;z-index:1}
.room-card .go2{margin-top:10px;color:var(--c);font-size:12.5px;font-weight:700;letter-spacing:.12em;position:relative;z-index:1}
.crew{display:flex;gap:10px;flex-wrap:wrap;margin-top:26px}
.crew div{display:flex;align-items:center;gap:8px;padding:7px 14px;border-radius:30px;background:#07131fcc;border:1px solid #17365a;font-size:13px;color:#a9c8dc}
.crew i{width:9px;height:9px;border-radius:50%;background:var(--c);box-shadow:0 0 10px var(--c)}
.crew b{color:var(--c)}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def jv_tema(html, aktif):
    html = html.replace("__NAV__", jv_nav(aktif))
    if "</style>" in html:
        html = html.replace("</style>", JV_TEMA_CSS + "</style>", 1)
    return html.replace("<body>", f'<body data-mod="{aktif}">', 1)
