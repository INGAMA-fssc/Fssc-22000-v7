import sys
from pathlib import Path

# Set console encoding to UTF-8
sys.stdout.reconfigure(encoding="utf-8")

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\PPRo\index.html")
if html_path.exists():
    content = html_path.read_text(encoding="utf-8")
    lines = content.splitlines()

    print("--- Searching in PPRo/index.html ---")
    print("--- Searching for tblLotesProduccion ---")
    for idx, line in enumerate(lines):
        if "tblLotesProduccion" in line:
            print(f"Line {idx+1}: {line.strip()}")

    print("\n--- Searching for LOTE_INFO_PD02 ---")
    for idx, line in enumerate(lines):
        if "LOTE_INFO_PD02" in line or "lote_info_pd02" in line:
            print(f"Line {idx+1}: {line.strip()[:140]}")
else:
    print("PPRo/index.html not found")
