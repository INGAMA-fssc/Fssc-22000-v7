import sys
from pathlib import Path

# Set console encoding to UTF-8
sys.stdout.reconfigure(encoding="utf-8")

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

def show_lines(start, end):
    print(f"\n--- Lines {start} to {end} ---")
    for i in range(start - 1, min(end, len(lines))):
        print(f"{i+1}: {lines[i]}")

show_lines(9910, 10030)
