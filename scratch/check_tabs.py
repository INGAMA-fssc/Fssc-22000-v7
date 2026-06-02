from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

print("--- Tabs or navigation elements ---")
for idx, line in enumerate(lines):
    if "setView(" in line or 'class="tab-btn' in line or "class=\"nav-btn" in line or "role=\"tab\"" in line:
        if idx < 1000 or idx > 8000: # filter out inside logic if it's too repetitive
            print(f"Line {idx+1}: {line.strip()[:140]}")
