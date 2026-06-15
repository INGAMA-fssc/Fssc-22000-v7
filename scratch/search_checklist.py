import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

m = re.search(r"function\s+renderPccChecklist\b.*?(?=function|\Z)", content, re.DOTALL)
if m:
    print(m.group(0)[:1500])
else:
    # Let's search for "tblPccChecklist"
    print("tblPccChecklist occurrences:")
    for m in re.finditer(r"\btblPccChecklist\b", content):
        line_no = content.count("\n", 0, m.start()) + 1
        start = max(0, m.start() - 100)
        end = min(len(content), m.end() + 100)
        print(f"Line {line_no}: ... {content[start:end].strip().replace('\n', ' ')} ...")
