import re
import sys

def validate():
    sys.stdout.reconfigure(encoding='utf-8')
    html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", content, re.DOTALL)
    print(f"Found {len(scripts)} scripts. Validating syntax ignoring strings and comments...")
    
    for idx, s_code in enumerate(scripts):
        # We need to strip comments and strings to validate braces/parentheses balancing
        # A simple state machine:
        in_string = None # None, "'", '"', '`'
        in_comment = None # None, '//', '/*'
        escaped = False
        
        braces = 0
        brackets = 0
        parentheses = 0
        
        i = 0
        n = len(s_code)
        while i < n:
            char = s_code[i]
            
            # Escape handling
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
                
            # Check for strings and comments start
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
                
            # Syntax validation
            if char == '{':
                braces += 1
            elif char == '}':
                braces -= 1
                if braces < 0:
                    print(f"[ERROR] Script {idx} has mismatched close brace at index {i}. Context:")
                    print(s_code[max(0, i-50):min(n, i+50)].replace('\n', ' '))
                    break
            elif char == '[':
                brackets += 1
            elif char == ']':
                brackets -= 1
                if brackets < 0:
                    print(f"[ERROR] Script {idx} has mismatched close bracket at index {i}. Context:")
                    print(s_code[max(0, i-50):min(n, i+50)].replace('\n', ' '))
                    break
            elif char == '(':
                parentheses += 1
            elif char == ')':
                parentheses -= 1
                if parentheses < 0:
                    print(f"[ERROR] Script {idx} has mismatched close parenthesis at index {i}. Context:")
                    print(s_code[max(0, i-50):min(n, i+50)].replace('\n', ' '))
                    break
            i += 1
            
        if braces != 0:
            print(f"[WARN] Script {idx} has unclosed braces: count is {braces}")
        if brackets != 0:
            print(f"[WARN] Script {idx} has unclosed brackets: count is {brackets}")
        if parentheses != 0:
            print(f"[WARN] Script {idx} has unclosed parentheses: count is {parentheses}")
            
    print("Verification complete.")

if __name__ == "__main__":
    validate()
