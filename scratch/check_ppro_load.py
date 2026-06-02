from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\PPRo\index.html")
if html_path.exists():
    content = html_path.read_text(encoding="utf-8")
    for idx, line in enumerate(content.splitlines()):
        if "lote_info_pd02" in line:
            print(f"Line {idx+1}: {line.strip()}")
else:
    print("PPRo/index.html not found")
