import sys

def search():
    html_path = 'INGAMA_Dashboar Oficial.html'
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    lines = content.split('\n')
    
    # Let's search for "Lotes con datos reales" or the chart generation functions
    for idx, line in enumerate(lines):
        if 'datos reales importados' in line or 'drawGeneralChart' in line or 'renderTendenciasRCCC' in line or 'lotsWithData' in line:
            print(f"Line {idx+1}: {line.strip()[:150]}")
            # Print surrounding lines
            print("--- Surrounding lines ---")
            for offset in range(-5, 10):
                if 0 <= idx + offset < len(lines):
                    print(f"  {idx+offset+1}: {lines[idx+offset]}")
            print("="*60)

if __name__ == '__main__':
    search()
