import re

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

m = re.search(r"function\s+status\b.*?\n", content)
if m:
    start_char = m.start()
    line_no = content.count("\n", 0, start_char) + 1
    print(f"status found at line {line_no}: {m.group(0).strip()}")
else:
    print("status function not found")
