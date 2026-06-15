with open(r'c:\ANTIGRAVITY\INGAMA\PPRo\scrape_quality.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
found_func = False
for i, line in enumerate(lines):
    if "def build_all(" in line:
        found_func = True
        start = max(0, i - 2)
        end = min(len(lines), i + 45)
        print("=== build_all definition ===")
        for j in range(start, end):
            print(f"{j+1}: {lines[j]}")
        break

if not found_func:
    print("Could not find build_all function definition.")
