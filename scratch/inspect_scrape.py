import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open('Produccion/scrape_produccion.py', 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            if 'RC.PD.10' in line or 'PD.10' in line:
                print(f"{i}: {line.strip()}")

if __name__ == '__main__':
    main()
