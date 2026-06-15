import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

# Force stdout to use utf-8
sys.stdout.reconfigure(encoding='utf-8')

print("Occurrences of 'TAB_REFERENCE':")
for m in re.finditer(r"\bTAB_REFERENCE\b", content):
    line_no = content.count("\n", 0, m.start()) + 1
    start = max(0, m.start() - 150)
    end = min(len(content), m.end() + 150)
    snippet = content[start:end].strip().replace('\n', ' ')
    print(f"Line {line_no}: ... {snippet} ...")
