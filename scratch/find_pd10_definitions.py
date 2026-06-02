import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open('sheets_config.py', 'r', encoding='utf-8') as f:
        content = f.read()

    # Find where RC.PD.10 appears in column definitions or similar mapping
    # Let's search for "RC.PD.10"
    idx = 0
    while True:
        idx = content.find("RC.PD.10", idx)
        if idx == -1:
            break
        print(f"Match found at position {idx}:")
        # Print 200 chars before and after
        start = max(0, idx - 100)
        end = min(len(content), idx + 200)
        print(content[start:end])
        print("-" * 50)
        idx += len("RC.PD.10")

if __name__ == '__main__':
    main()
