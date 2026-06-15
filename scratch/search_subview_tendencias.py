import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

# Search for quality-subview-tendencias div in HTML
m = re.search(r'id="calidad-subview-tendencias".*?(?=<div id="|\Z)', content, re.DOTALL)
if m:
    print(m.group(0)[:1500])
else:
    print("calidad-subview-tendencias not found")
