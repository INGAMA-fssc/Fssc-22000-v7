import os

root_dir = r"c:\ANTIGRAVITY\INGAMA"
for root, dirs, files in os.walk(root_dir):
    if ".git" in root or ".venv" in root or "__pycache__" in root:
        continue
    for file in files:
        if file.endswith((".py", ".js", ".html", ".gs")):
            path = os.path.join(root, file)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                if "RC.CC.2.1" in content:
                    print(f"Found RC.CC.2.1 in: {path}")
            except Exception as e:
                pass
