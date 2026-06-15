import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

m = re.search(r"function\s+getLotObject\b.*?\n\s*return\s+L;\s*\}", content, re.DOTALL)
if m:
    print("MATCH LENGTH:", len(m.group(0)))
    print(m.group(0))
else:
    print("getLotObject not found")
