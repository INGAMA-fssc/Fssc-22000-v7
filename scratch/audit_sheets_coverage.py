import os
import sys
import json
import sqlite3

sys.stdout.reconfigure(encoding='utf-8')

def audit_coverage():
    root = r"c:\ANTIGRAVITY\INGAMA"
    
    # 1. Load config
    sys.path.insert(0, root)
    import sheets_config
    
    rc_cc_configs = sheets_config.RC_CC_SHEETS
    rc_pd_configs = sheets_config.RC_PD_SHEETS
    
    # 2. Check quality scraper coverage
    quality_scraper_path = os.path.join(root, "PPRo", "scrape_quality.py")
    quality_scraped = []
    if os.path.exists(quality_scraper_path):
        with open(quality_scraper_path, "r", encoding="utf-8") as f:
            code = f.read()
        # Look for code arrays
        for code_key in rc_cc_configs.keys():
            if f"'{code_key}'" in code or f'"{code_key}"' in code:
                quality_scraped.append(code_key)
                
    # 3. Check production scraper coverage
    prod_scraper_path = os.path.join(root, "Produccion", "scrape_produccion.py")
    prod_scraped = []
    if os.path.exists(prod_scraper_path):
        with open(prod_scraper_path, "r", encoding="utf-8") as f:
            code = f.read()
        for code_key in rc_pd_configs.keys():
            if f"'{code_key}'" in code or f'"{code_key}"' in code:
                prod_scraped.append(code_key)
                
    # 4. Check database data
    db_path = os.path.join(root, "ingama.db")
    db_quality_keys = []
    db_prod_keys = []
    
    if os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Read calidad payload
            cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name = 'calidad'")
            row = cursor.fetchone()
            if row and row[0]:
                cal_data = json.loads(row[0])
                aggs = cal_data.get("aggregates", {})
                # Look inside lots
                keys_found = set()
                for lot_name, regs in aggs.items():
                    for r_code in regs.keys():
                        keys_found.add(r_code)
                db_quality_keys = list(keys_found)
                
            # Read produccion payload
            cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name = 'produccion'")
            row = cursor.fetchone()
            if row and row[0]:
                prod_data = json.loads(row[0])
                db_prod_keys = list(prod_data.keys())
                
            conn.close()
        except Exception as e:
            print(f"Error reading DB: {e}")
            
    # 5. Check HTML visualization
    html_path = os.path.join(root, "INGAMA_Dashboar Oficial.html")
    html_mentions = []
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            html_content = f.read()
        for k in list(rc_cc_configs.keys()) + list(rc_pd_configs.keys()):
            if k in html_content:
                html_mentions.append(k)
                
    print("=== AUDIT OF QUALITY REGISTERS (RC.CC) ===")
    print(f"{'Código':<12} | {'Scraped?':<8} | {'In DB?':<8} | {'In HTML?':<8} | {'Status/Action'}")
    print("-" * 75)
    for code, sheet_id in rc_cc_configs.items():
        is_scraped = "SÍ" if code in quality_scraped else "NO"
        in_db = "SÍ" if code in db_quality_keys else "NO"
        in_html = "SÍ" if code in html_mentions else "NO"
        
        status = "OK (Completado)"
        if is_scraped == "NO":
            status = "No configurado en el scraper"
        elif in_db == "NO":
            status = "Sin datos en DB (Sheets vacíos o error)"
        elif in_html == "NO":
            status = "No visualizado en HTML"
            
        print(f"{code:<12} | {is_scraped:<8} | {in_db:<8} | {in_html:<8} | {status}")
        
    print("\n=== AUDIT OF PRODUCTION REGISTERS (RC.PD) ===")
    print(f"{'Código':<12} | {'Scraped?':<8} | {'In DB?':<8} | {'In HTML?':<8} | {'Status/Action'}")
    print("-" * 75)
    for code, sheet_id in rc_pd_configs.items():
        # Exclude folders or config files
        if not code.startswith("RC.PD"):
            continue
        is_scraped = "SÍ" if code in prod_scraped else "NO"
        in_db = "SÍ" if code in db_prod_keys else "NO"
        in_html = "SÍ" if code in html_mentions else "NO"
        
        status = "OK (Completado)"
        if is_scraped == "NO":
            status = "No configurado en el scraper"
        elif in_db == "NO":
            status = "Sin datos en DB (Sheets vacíos o error)"
        elif in_html == "NO":
            status = "No visualizado en HTML"
            
        print(f"{code:<12} | {is_scraped:<8} | {in_db:<8} | {in_html:<8} | {status}")

if __name__ == '__main__':
    audit_coverage()
