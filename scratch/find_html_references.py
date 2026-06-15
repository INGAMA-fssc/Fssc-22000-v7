import os

scrape_py = r'c:\ANTIGRAVITY\INGAMA\PPRo\scrape_quality.py'
with open(scrape_py, 'r', encoding='utf-8') as f:
    code = f.read()

print("Occurrences of '.html' in scrape_quality.py:")
for line in code.splitlines():
    if '.html' in line:
        print(line.strip())
