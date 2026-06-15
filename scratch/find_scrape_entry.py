with open(r'c:\ANTIGRAVITY\INGAMA\PPRo\scrape_quality.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
found_main = False
for i, line in enumerate(lines):
    if "if __name__ ==" in line:
        found_main = True
        start = max(0, i - 10)
        end = min(len(lines), i + 40)
        print("=== Main entry block ===")
        for j in range(start, end):
            print(f"{j+1}: {lines[j]}")
        break

if not found_main:
    print("Could not find __name__ == '__main__' block.")
