import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

def find_block(filepath):
    print(f"\n=== Finding block in {filepath.name} ===")
    lines = filepath.read_text(encoding="utf-8").splitlines()
    start_line = None
    end_line = None
    bracket_count = 0
    for idx, line in enumerate(lines):
        if "window.LOTE_INFO_PD02 =" in line:
            start_line = idx + 1
            print(f"Starts at line {start_line}: {line.strip()}")
            bracket_count = line.count("{") - line.count("}")
            continue
        if start_line is not None and end_line is None:
            bracket_count += line.count("{") - line.count("}")
            if bracket_count == 0 and "};" in line:
                end_line = idx + 1
                print(f"Ends at line {end_line}: {line.strip()}")
                break
    return start_line, end_line

find_block(Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html"))
find_block(Path(r"c:\ANTIGRAVITY\INGAMA\PPRo\index.html"))
