import os
import re

def search():
    patterns = [
        re.compile(r'ORG\.\s*\d+', re.I),
        re.compile(r'CONV\.\s*\d+', re.I),
        re.compile(r'BSI\s*\d+', re.I),
        re.compile(r'AA\s*\d+', re.I),
    ]
    
    workspace = r"C:\ANTIGRAVITY\INGAMA"
    for root, dirs, files in os.walk(workspace):
        if '.git' in root or '__pycache__' in root or '.kilo' in root or 'node_modules' in root:
            continue
        for file in files:
            if not file.endswith(('.py', '.json', '.js', '.md', '.txt', '.html')):
                continue
            path = os.path.join(root, file)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # Search for specific mappings
                found = False
                for pattern in patterns:
                    matches = pattern.findall(content)
                    if matches:
                        # Let's print file name and some matches
                        print(f"File {os.path.relpath(path, workspace)}: matches {set(matches[:5])}")
                        found = True
                        break
            except Exception:
                pass

if __name__ == '__main__':
    search()
