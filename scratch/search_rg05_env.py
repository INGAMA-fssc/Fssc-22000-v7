import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

matches = [m.start() for m in re.finditer(r"RG 05-CV", content)]
for idx, m_pos in enumerate(matches):
    print(f"\n--- MATCH {idx+1} ---")
    line_no = content.count("\n", 0, m_pos) + 1
    lines = content.split("\n")
    start_line = max(1, line_no - 15)
    end_line = min(len(lines), line_no + 15)
    for l_idx in range(start_line, end_line + 1):
        print(f"{l_idx}: {lines[l_idx-1]}")
