import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

print("Occurrences of ficha:")
for m in re.finditer(r"ficha|ficha-tecnica|renderFicha|getFicha", content, re.IGNORECASE):
    line_no = content.count("\n", 0, m.start()) + 1
    start = max(0, m.start() - 120)
    end = min(len(content), m.end() + 120)
    print(f"Line {line_no}: ... {content[start:end].strip().replace('\n', ' ')} ...")
