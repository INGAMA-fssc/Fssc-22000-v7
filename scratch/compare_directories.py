import os
import sys
from datetime import datetime

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    root_dir = '.'
    
    # We want to scan the folders and print a summary
    subdirs = ['PPR', 'PPRo', 'TRAZABILIDAD', 'Produccion', 'backend', 'scratch']
    
    print("=== DIRECTORY SUMMARY ===")
    for subdir in subdirs:
        path = os.path.join(root_dir, subdir)
        if os.path.exists(path):
            files = []
            for r, d, f in os.walk(path):
                for file in f:
                    full_path = os.path.join(r, file)
                    stat = os.stat(full_path)
                    mtime = datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                    files.append((os.path.relpath(full_path, path), stat.st_size, mtime))
            
            print(f"\nFolder '{subdir}': {len(files)} files found.")
            # Print first 5 files
            for rel_path, size, mtime in sorted(files)[:8]:
                print(f"  - {rel_path} ({size:,} bytes, modified: {mtime})")
            if len(files) > 8:
                print(f"  - ... and {len(files) - 8} more files.")
        else:
            print(f"\nFolder '{subdir}': DOES NOT EXIST.")

if __name__ == '__main__':
    main()
