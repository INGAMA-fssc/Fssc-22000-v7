import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

# Search for fichatecnica or ficha-tecnica subview
print("Fichatecnica matches:")
for m in re.finditer(r"fichatecnica|ficha-tecnica", content, re.IGNORECASE):
    line_no = content.count("\n", 0, m.start()) + 1
    start = max(0, m.start() - 150)
    end = min(len(content), m.end() + 150)
    print(f"Line {line_no}: ... {content[start:end].strip().replace('\n', ' ')} ...")
