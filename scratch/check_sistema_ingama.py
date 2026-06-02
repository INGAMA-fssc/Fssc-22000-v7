from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\Sistema INGAMA - FSSC 22000 v6 (1).html")
if html_path.exists():
    content = html_path.read_text(encoding="utf-8")
    if "LOTE_INFO_PD02" in content:
        print("Found LOTE_INFO_PD02 in Sistema INGAMA")
    else:
        print("NOT found in Sistema INGAMA")
else:
    print("Sistema INGAMA not found")
