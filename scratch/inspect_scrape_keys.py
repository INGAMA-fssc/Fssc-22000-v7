import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open('Produccion/scrape_produccion.py', 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            if 'sheet' in line.lower() or 'config' in line.lower() or 'build_' in line.lower():
                print(f"{i}: {line.strip()[:120]}")

if __name__ == '__main__':
    main()
