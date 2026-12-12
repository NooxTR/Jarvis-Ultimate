# ------------------------------------------------------------------
# 22. AÇILIŞ / ANA DÖNGÜ
# ------------------------------------------------------------------
def intro():
    print(col(r"""
        ╔═══════════════════════════════════╗
        ║     J . A . R . V . I . S         ║
        ║    Stark Industries — """ + VERSION + r"""   ║
        ╚═══════════════════════════════════╝""", "b"))
    for label, c in (("AI ÇEKİRDEĞİ", "b"), ("SENSÖR AĞI", "gold"), ("GÜVENLİK PROTOKOLÜ", "grn")):
        sys.stdout.write(f"  {label:<22}")
        for _ in range(22):
            sys.stdout.write(col("█", c))
            sys.stdout.flush()
            time.sleep(0.035)
        print()
    print(col("\n  SİSTEM HAZIR\n", "grn"))

def prompt():
    m = current_mode.upper()
    mc = {"NORMAL": "b", "ULTRON": "red", "SAFE": "grn"}[m]
    tgm = col(" TG", "pu") if tg_mode else ""
    return col(f"JARVIS[{m}]", mc) + tgm + col(f" ● {status['txt']} › ", status["c"])

