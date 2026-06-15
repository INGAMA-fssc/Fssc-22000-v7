import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

m = re.search(r"function\s+drawGeneralRCCCChart\b.*?(?=function|\Z)", content, re.DOTALL)
if m:
    start_char = m.start()
    line_no = content.count("\n", 0, start_char) + 1
    print(f"drawGeneralRCCCChart found at line {line_no}:")
    print(m.group(0)[:1500])
else:
    print("drawGeneralRCCCChart not found")
