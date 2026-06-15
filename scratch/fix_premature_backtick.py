import os

def fix():
    html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # We want to replace line 8269 context.
    # Let's search for the exact block around renderRegistros
    target = """        <span style="font-family:var(--mono);font-size:9px;font-weight:600;color:${st==='alert'?COLORS.fail:st==='warn'?COLORS.warn:st==='nd'?COLORS.nd:COLORS.ok}">${stTxt}</span>
      </div>`
      ${m&&!s.noData&&!s.listadoMaestro?s.controles.map(c=>{"""
      
    replacement = """        <span style="font-family:var(--mono);font-size:9px;font-weight:600;color:${st==='alert'?COLORS.fail:st==='warn'?COLORS.warn:st==='nd'?COLORS.nd:COLORS.ok}">${stTxt}</span>
      </div>
      ${m&&!s.noData&&!s.listadoMaestro?s.controles.map(c=>{"""

    content = content.replace("\r\n", "\n")
    target = target.replace("\r\n", "\n")
    replacement = replacement.replace("\r\n", "\n")
    
    if target in content:
        content = content.replace(target, replacement)
        print("Premature backtick removed successfully.")
    else:
        print("Target block not found. Checking if there is a minor variance.")
        # Let's try matching with regex
        pattern = r'(\s*<span style="font-family:var\(--mono\);font-size:9px;font-weight:600;color:\$\{st===\'alert\'\?COLORS\.fail:st===\'warn\'\?COLORS\.warn:st===\'nd\'\?COLORS\.nd:COLORS\.ok\}">\$\{stTxt\}</span>\s*</div>)`(\s*\$\{m&&!s\.noData)'
        content, count = re.subn(pattern, r'\1\2', content)
        print(f"Regex replacements made: {count}")
        
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(content)

if __name__ == "__main__":
    fix()
