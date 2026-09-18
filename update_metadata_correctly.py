import re
import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# Extract the registers array from renderSBTendencias
match_regs = re.search(r'const registers = \[.*?\];', html, re.DOTALL)
if not match_regs:
    print('Registers array not found')
    exit(1)

regs_text = match_regs.group(0)

# Extract code and fullTitle pairs
mappings = {}
blocks = re.findall(r'\{[^\}]+\}', regs_text)
for b in blocks:
    code_m = re.search(r'code:\s*"([^"]+)"', b)
    full_m = re.search(r'fullTitle:\s*"([^"]+)"', b)
    if code_m and full_m:
        mappings[code_m.group(1)] = full_m.group(1)

# Now update RCCC_METADATA
match_meta = re.search(r'(const RCCC_METADATA = \{)(.*?)(\};)', html, re.DOTALL)
if not match_meta:
    print('RCCC_METADATA not found')
    exit(1)

prefix = match_meta.group(1)
body = match_meta.group(2)
suffix = match_meta.group(3)

# For each code in mappings, update its titulo in RCCC_METADATA
for code, full_title in mappings.items():
    pattern = r'("' + code.replace('.', '\.') + r'":\s*\{[^}]*?titulo:\s*")[^"]*(")'
    def replacer(m):
        return m.group(1) + code + " - " + full_title + m.group(2)
    body = re.sub(pattern, replacer, body)

new_html = html[:match_meta.start()] + prefix + body + suffix + html[match_meta.end():]

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(new_html)

print('Successfully mapped full titles from renderSBTendencias into RCCC_METADATA.')
