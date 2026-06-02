import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

for idx, line in enumerate(lines):
    if "renderSBLotes" in line or "function renderSBLotes" in line:
        print(f"Line {idx+1}: {line.strip()[:140]}")
