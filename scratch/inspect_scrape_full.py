import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open('Produccion/scrape_produccion.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Search for sheet ID
    sheet_id = "1IadQ8KERDI8rvKLBKervoSyaotP2Opdtu_n3FmgTJT4"
    idx = content.find(sheet_id)
    if idx != -1:
        print(f"Sheet ID found at position {idx}!")
        print(content[max(0, idx - 100):min(len(content), idx + 200)])
    else:
        print("Sheet ID not found directly in scrape_produccion.py.")
        
    # Let's search for "sheets_config"
    if "sheets_config" in content:
        print("Imports sheets_config.")
        
if __name__ == '__main__':
    main()
