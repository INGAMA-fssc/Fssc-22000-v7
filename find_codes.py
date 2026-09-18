import codecs, sys, re
sys.stdout.reconfigure(encoding='utf-8')

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()
    lines = content.splitlines()

# Find all def.code references
pattern = re.compile(r"def\.code === '(RC\.[A-Z0-9\.]+)'")
codes_found = set()
for i, line in enumerate(lines):
    for m in pattern.finditer(line):
        codes_found.add(m.group(1))

for c in sorted(codes_found):
    print(c)
