import re
import sys

def trace():
    sys.stdout.reconfigure(encoding='utf-8')
    html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", content, re.DOTALL)
    s_code = scripts[8]
    
    in_string = None
    in_comment = None
    escaped = False
    
    braces = []
    parentheses = []
    
    i = 0
    n = len(s_code)
    while i < n:
        char = s_code[i]
        
        if escaped:
            escaped = False
            i += 1
            continue
            
        if in_comment == '//':
            if char == '\n':
                in_comment = None
            i += 1
            continue
            
        if in_comment == '/*':
            if i + 1 < n and char == '*' and s_code[i+1] == '/':
                in_comment = None
                i += 2
            else:
                i += 1
            continue
            
        if in_string:
            if char == '\\':
                escaped = True
            elif char == in_string:
                in_string = None
            i += 1
            continue
            
        if char in ("'", '"', '`'):
            in_string = char
            i += 1
            continue
            
        if i + 1 < n and char == '/' and s_code[i+1] == '/':
            in_comment = '//'
            i += 2
            continue
            
        if i + 1 < n and char == '/' and s_code[i+1] == '*':
            in_comment = '/*'
            i += 2
            continue
            
        if char == '{':
            braces.append(i)
        elif char == '}':
            if braces:
                braces.pop()
            else:
                print(f"Mismatched close brace at {i}")
        elif char == '(':
            parentheses.append(i)
        elif char == ')':
            if parentheses:
                parentheses.pop()
            else:
                print(f"Mismatched close parenthesis at {i}")
        i += 1
        
    print(f"Unclosed braces count: {len(braces)}")
    for b in braces:
        print(f"  Brace opened at position {b}. Context:")
        print(s_code[b:min(n, b+100)].replace('\n', ' '))
        
    print(f"Unclosed parentheses count: {len(parentheses)}")
    for p in parentheses:
        print(f"  Parenthesis opened at position {p}. Context:")
        print(s_code[p:min(n, p+100)].replace('\n', ' '))

if __name__ == "__main__":
    trace()
