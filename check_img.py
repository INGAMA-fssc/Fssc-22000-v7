import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

for match in re.finditer(r'<img[^>]+src=[\"\']([^\"\']+)[\"\']', html):
    print(match.group(1))
