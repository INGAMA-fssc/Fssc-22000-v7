import re
from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
content = html_path.read_text(encoding="utf-8")

print("--- Searching for tblLotesProduccion ---")
lines = content.splitlines()
for idx, line in enumerate(lines):
    if "tblLotesProduccion" in line:
        print(f"Line {idx+1}: {line.strip()}")

print("\n--- Searching for LOTE_INFO_PD02 ---")
for idx, line in enumerate(lines):
    if "LOTE_INFO_PD02" in line or "lote_info_pd02" in line:
        print(f"Line {idx+1}: {line.strip()[:140]}")
