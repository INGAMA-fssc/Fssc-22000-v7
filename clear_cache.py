import codecs
import re

with codecs.open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Increment version numbers in script tags to break cache
def increment_version(match):
    prefix = match.group(1)
    version = int(match.group(2)) + 1
    suffix = match.group(3)
    return f"{prefix}{version}{suffix}"

content = re.sub(r'(<script src="[^"]+\?v=)(\d+)("></script>)', increment_version, content)

with codecs.open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
