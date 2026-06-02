import re
import subprocess

def main():
    with open('INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
        html = f.read()

    # Regex to find all script blocks
    pattern = re.compile(r'<script\b[^>]*>(.*?)</script>', re.DOTALL)
    scripts = pattern.findall(html)
    
    print(f"Found {len(scripts)} script blocks.")
    
    # We will write each script block to a temporary file and run node --check
    for idx, script in enumerate(scripts, 1):
        # We need to mock some browser globals if they are used at top-level
        # But node --check only checks syntax, so it doesn't execute the code! It doesn't care about undefined variables.
        filename = f'scratch/temp_script_{idx}.js'
        with open(filename, 'w', encoding='utf-8') as f_out:
            f_out.write(script)
            
        # Run node --check
        res = subprocess.run(['node', '--check', filename], capture_output=True, text=True)
        if res.returncode != 0:
            print(f"\n--- ERROR IN SCRIPT {idx} ---")
            print(res.stderr)
            # Print the lines around the error if we can find line numbers
            # The line numbers from node check correspond to the temp file
            lines = script.split('\n')
            # Let's print some lines to help debug
            m = re.search(r'temp_script_\d+\.js:(\d+)', res.stderr)
            if m:
                err_line = int(m.group(1))
                print(f"Error line in script {idx} (temp file line {err_line}):")
                start = max(0, err_line - 5)
                end = min(len(lines), err_line + 5)
                for l_idx in range(start, end):
                    marker = '>>>' if l_idx + 1 == err_line else '   '
                    print(f"{marker} {l_idx + 1}: {lines[l_idx]}")
        else:
            print(f"Script {idx}: Syntax OK")

if __name__ == '__main__':
    main()
