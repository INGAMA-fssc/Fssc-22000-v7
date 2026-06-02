def main():
    with open('INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
        html = f.read()

    # Find the script blocks
    # We want to check brackets balance for all scripts, especially the ones near renderProdCharts
    start_tag = '<script>'
    end_tag = '</script>'
    
    idx = 0
    script_count = 0
    while True:
        start_idx = html.find(start_tag, idx)
        if start_idx == -1:
            break
        end_idx = html.find(end_tag, start_idx)
        if end_idx == -1:
            print("Unclosed script tag!")
            break
            
        script_code = html[start_idx + len(start_tag):end_idx]
        script_count += 1
        
        # Check bracket balancing
        stack = []
        mapping = {')': '(', '}': '{', ']': '['}
        lines = script_code.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            for col_num, char in enumerate(line, 1):
                if char in '({[':
                    stack.append((char, line_num, col_num))
                elif char in ')}]':
                    if not stack:
                        print(f"Script {script_count}: Unmatched closing char '{char}' at line {line_num}, col {col_num}: '{line.strip()}'")
                    else:
                        top, l_num, c_num = stack.pop()
                        if mapping[char] != top:
                            print(f"Script {script_count}: Mismatched closing char '{char}' at line {line_num}, col {col_num} (matches '{top}' from line {l_num}, col {c_num}): '{line.strip()}'")
                            
        if stack:
            print(f"Script {script_count}: Unclosed brackets left at end:")
            for item in stack[:5]:
                print(f"  Unclosed '{item[0]}' from line {item[1]}, col {item[2]}")
        else:
            print(f"Script {script_count}: All brackets balanced!")
            
        idx = end_idx + len(end_tag)

if __name__ == '__main__':
    main()
