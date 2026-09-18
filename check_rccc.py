import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# Search for 1.1
match_1_1 = re.findall(r'RC\.CC\.[0-9]*1\.1', html)
print('Found 1.1 references:', set(match_1_1))

# Search for PPRO / PCC in RCCC_METADATA or similar structures
metadata_idx = html.find('const RCCC_METADATA = {')
if metadata_idx != -1:
    end_idx = html.find('};', metadata_idx)
    metadata_block = html[metadata_idx:end_idx+2]
    
    # print all titles to identify PPRO/PCC
    titles = re.findall(r'\"(RC\.CC\.[^\"]+)\":\s*\{\s*titulo:\s*\"([^\"]+)\"', metadata_block)
    for code, title in titles:
        print(f'{code}: {title}')
