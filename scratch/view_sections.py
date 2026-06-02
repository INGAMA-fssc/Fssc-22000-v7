from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

def show_lines(start, end):
    print(f"\n--- Lines {start} to {end} ---")
    for i in range(start - 1, min(end, len(lines))):
        print(f"{i+1}: {lines[i]}")

show_lines(5260, 5290)
show_lines(8580, 8620)
show_lines(9895, 9915)
