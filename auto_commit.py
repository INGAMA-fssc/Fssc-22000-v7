import time
import subprocess
import os

# Loop until git status shows the json files are modified
while True:
    result = subprocess.run(['git', 'status'], capture_output=True, text=True)
    if 'datos_generados_calidad_rc_cc.json' in result.stdout:
        break
    time.sleep(5)

# Commit and push
subprocess.run(['git', 'add', 'backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.js', 'backend/src/core/memoria_calculos/datos_generados_calidad_rc_cc.json'])
subprocess.run(['git', 'commit', '-m', 'Update static JSON data with newly extracted container and shipping fields for TR.05'])
subprocess.run(['git', 'push'])
print("Auto-commit finished!")
