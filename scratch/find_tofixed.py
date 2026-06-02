import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open('INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            if '.toFixed' in line:
                print(f"{i}: {line.strip()}")

if __name__ == '__main__':
    main()
