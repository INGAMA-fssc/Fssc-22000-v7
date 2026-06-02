import sys
from pathlib import Path

# Set console encoding to UTF-8
sys.stdout.reconfigure(encoding="utf-8")

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\PPRo\index.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

for idx in range(5400, 5440):
    if idx < len(lines):
        print(f"{idx+1}: {lines[idx]}")
