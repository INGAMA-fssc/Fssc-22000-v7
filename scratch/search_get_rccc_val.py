import re
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

sys.stdout.reconfigure(encoding='utf-8')

m_val = re.search(r"function\s+getRCCCValForLot\b.*?(?=function|\Z)", content, re.DOTALL)
if m_val:
    print("--- getRCCCValForLot ---")
    print(m_val.group(0)[:1000])
else:
    print("getRCCCValForLot not found")

m_metric = re.search(r"function\s+getRCCCValueForMetric\b.*?(?=function|\Z)", content, re.DOTALL)
if m_metric:
    print("\n--- getRCCCValueForMetric ---")
    print(m_metric.group(0)[:1000])
else:
    print("getRCCCValueForMetric not found")
