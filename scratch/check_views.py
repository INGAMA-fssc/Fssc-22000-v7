from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

print("--- View panels in HTML ---")
for idx, line in enumerate(lines):
    if 'class="view' in line or 'class="view active"' in line or 'id="view-' in line:
        print(f"Line {idx+1}: {line.strip()[:140]}")
