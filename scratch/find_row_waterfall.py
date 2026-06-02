from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

start_line = None
end_line = None
for idx, line in enumerate(lines):
    if 'class="prod-grid-row-waterfall"' in line:
        start_line = idx + 1
        print(f"Starts at line {start_line}: {line.strip()}")
    if start_line is not None and idx > start_line - 1:
        if "</div>" in line and end_line is None:
            # Let's count divs to find the matching closing div
            pass
        if 'class="prod-grid-row-2"' in line:
            end_line = idx
            print(f"Next row starts at line {end_line+1}: {line.strip()}")
            break

# Print surrounding lines
for i in range(start_line - 2, end_line + 2):
    if i < len(lines):
        print(f"{i+1}: {lines[i]}")
