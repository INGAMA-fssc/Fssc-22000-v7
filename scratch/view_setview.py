import sys
from pathlib import Path

# Set console encoding to UTF-8
sys.stdout.reconfigure(encoding="utf-8")

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

start_idx = None
for idx, line in enumerate(lines):
    if "function setView" in line:
        start_idx = idx
        break

if start_idx is not None:
    print(f"setView found at line {start_idx+1}")
    for idx in range(start_idx, start_idx + 60):
        if idx < len(lines):
            print(f"{idx+1}: {lines[idx]}")
else:
    print("setView function not found")
