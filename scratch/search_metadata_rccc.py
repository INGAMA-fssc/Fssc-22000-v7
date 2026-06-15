import json
import os

def check_meta():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    meta_path = os.path.join(root, "PPRo", "dashboard_meta_generated.json")
    
    if not os.path.exists(meta_path):
        print("meta file not found")
        return
        
    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
        
    print("ALL LOT AUDIT ITEMS:")
    for idx, item in enumerate(meta.get("lotAudit", [])):
        print(f"  {item.get('tab')}: present={item.get('present')}")
            
if __name__ == "__main__":
    check_meta()
