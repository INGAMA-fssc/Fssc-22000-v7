import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

print("--- Radar Chart logic (around line 6797) ---")
for idx in range(6785, 6825):
    if idx < len(lines):
        print(f"{idx+1}: {lines[idx]}")

print("\n--- Donut Chart logic (around line 7767) ---")
for idx in range(7755, 7785):
    if idx < len(lines):
        print(f"{idx+1}: {lines[idx]}")
