with open('INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f, start=1):
        if 'AGGREGATES_BY_TAB_GENERATED' in line:
            print(f"Line {i}: {line.strip()[:120]}")
