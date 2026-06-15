import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

m_compute = re.search(r"function\s+computeSheets\b.*?(?=function|\Z)", content, re.DOTALL)
if m_compute:
    print("--- computeSheets ---")
    print(m_compute.group(0)[:1500])
else:
    print("computeSheets not found")

m_render = re.search(r"function\s+renderRegistros\b.*?(?=function|\Z)", content, re.DOTALL)
if m_render:
    print("\n--- renderRegistros ---")
    print(m_render.group(0)[:1500])
else:
    print("renderRegistros not found")
