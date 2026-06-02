from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

print("--- Canvas elements ---")
for idx, line in enumerate(lines):
    if "<canvas" in line:
        print(f"Line {idx+1}: {line.strip()[:140]}")

print("\n--- Chart instantiation ---")
for idx, line in enumerate(lines):
    if "new Chart" in line:
        print(f"Line {idx+1}: {line.strip()[:140]}")
