import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

# Search for where Quality registers are rendered or handled in the JS/UI
print("Occurrences of 'RC.CC.01':")
for m in re.finditer(r"\bRC\.CC\.01\b", content):
    line_no = content.count("\n", 0, m.start()) + 1
    start = max(0, m.start() - 150)
    end = min(len(content), m.end() + 150)
    print(f"Line {line_no}: ... {content[start:end].strip().replace('\n', ' ')} ...")
