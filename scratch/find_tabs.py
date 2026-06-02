import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open('INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            if 'class="tab' in line or 'class="nav' in line or 'id="tab' in line or 'setview' in line.lower():
                print(f"{i}: {line.strip()[:120]}")

if __name__ == '__main__':
    main()
