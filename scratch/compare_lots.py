import json

def compare():
    # Load parser audit results (what is actually in Google Sheets with real data)
    with open('scratch/audit_real_parsers_results.json', 'r', encoding='utf-8') as f:
        audit = json.load(f)
        
    # Load current generated aggregates (what is currently used by database)
    with open('PPRo/aggregates_by_tab_generated.json', 'r', encoding='utf-8') as f:
        current = json.load(f)

    # We want to know, for each lot and each register:
    # 1. Is it in current?
    # 2. Is there real data for it in the audit?
    
    all_lots = set(current.keys())
    for code, tabs in audit.items():
        for t in tabs:
            if t['detected_lot']:
                all_lots.add(t['detected_lot'])
                
    sorted_lots = sorted(list(all_lots))
    codes = sorted(list(audit.keys()))
    
    print("=== LOTS VS REGISTER DATA PRESENCE COMPARISON ===")
    print(f"{'Lot Name':<15} | " + " | ".join(f"{c[-2:]}" for c in codes))
    print("-" * 80)
    
    discrepancies = []
    
    for lot in sorted_lots:
        row_str = f"{lot:<15} | "
        cols = []
        for code in codes:
            # Check if current has it
            in_current = lot in current and code in current[lot]
            
            # Check if audit has it with real data
            has_real = False
            tabs_found = 0
            for t in audit[code]:
                if t['detected_lot'] == lot:
                    tabs_found += 1
                    if t['has_real_data']:
                        has_real = True
            
            status_char = " "
            if in_current and has_real:
                status_char = "OK"  # Present in both and has real data
            elif in_current and not has_real:
                status_char = "FI"  # Fictitious (in DB but no real data in sheet)
                discrepancies.append((lot, code, "Fictitious (in DB but empty/no data in Google Sheet)"))
            elif not in_current and has_real:
                status_char = "MI"  # Missing (has real data in sheet but not in DB)
                discrepancies.append((lot, code, "Missing (has real data in Google Sheet but not in DB)"))
            elif not in_current and not has_real and tabs_found > 0:
                status_char = "EP"  # Empty Present (has empty tabs in sheet, not in DB)
                
            cols.append(f"{status_char:^4}")
        row_str += " | ".join(cols)
        print(row_str)
        
    print("\nLegend:")
    print("  OK: Present in DB and has real data in Google Sheet")
    print("  FI: Fictitious (in DB but has no real data in Google Sheet)")
    print("  MI: Missing (has real data in Google Sheet but not in DB)")
    print("  EP: Empty tabs present in Google Sheet but not in DB (Correctly omitted)")
    
    print(f"\nFound {len(discrepancies)} discrepancies:")
    for lot, code, desc in discrepancies:
        print(f"  - {lot:<12} in {code:<9}: {desc}")
        
    # Let's save the report
    with open('scratch/compare_out.txt', 'w', encoding='utf-8') as out_f:
        out_f.write(f"Found {len(discrepancies)} discrepancies:\n")
        for lot, code, desc in discrepancies:
            out_f.write(f"  - {lot:<12} in {code:<9}: {desc}\n")

if __name__ == '__main__':
    compare()
