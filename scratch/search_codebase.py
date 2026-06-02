import os
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    search_term = 'RC.PD.10'
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.py') or file.endswith('.js') or file.endswith('.html'):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        for i, line in enumerate(f, 1):
                            if search_term in line:
                                print(f"{path}:{i}: {line.strip()[:100]}")
                except Exception:
                    pass

if __name__ == '__main__':
    main()
