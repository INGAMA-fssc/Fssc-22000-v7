import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

m = re.search(r"function\s+getTabAggregates\b.*?(?=function|\Z)", content, re.DOTALL)
if m:
    print(m.group(0)[:1000])
else:
    print("getTabAggregates not found")
