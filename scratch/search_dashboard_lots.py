import re

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

# Let's search for "RG 05-CV" and how it appears in the script
print("Occurrences of 'RG 05-CV':")
for m in re.finditer(r"RG 05-CV", content):
    start = max(0, m.start() - 100)
    end = min(len(content), m.end() + 100)
    print("MATCH:", content[start:end].replace("\n", " "))

# Let's search for the function "updateLotsList" or how lots list is generated
print("\nSearch for updateLotsList:")
m = re.search(r"function\s+updateLotsList\b.*?(?=function|\Z)", content, re.DOTALL)
if m:
    print(m.group(0)[:1000])
else:
    print("updateLotsList not found")

# Let's search for where the quality lots are drawn or selected
print("\nSearch for active lot selection / filtering in Tendencias:")
m_trends = re.search(r"function\s+renderTendenciasRCCC\b.*?(?=function|\Z)", content, re.DOTALL)
if m_trends:
    print(m_trends.group(0)[:1000])
else:
    print("renderTendenciasRCCC not found")
