import os
import difflib

html1_path = r'c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html'
html2_path = r'c:\ANTIGRAVITY\INGAMA\PPRo\index.html'

if os.path.exists(html1_path) and os.path.exists(html2_path):
    size1 = os.path.getsize(html1_path)
    size2 = os.path.getsize(html2_path)
    print(f"INGAMA_Dashboar Oficial.html size: {size1} bytes")
    print(f"PPRo/index.html size: {size2} bytes")
    
    with open(html1_path, 'r', encoding='utf-8') as f:
        lines1 = f.readlines()
    with open(html2_path, 'r', encoding='utf-8') as f:
        lines2 = f.readlines()
        
    print(f"Line counts: {len(lines1)} vs {len(lines2)}")
else:
    print("One of the files does not exist.")
