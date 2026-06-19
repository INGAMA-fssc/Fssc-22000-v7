import json

trans_path = r"C:\Users\Ingama\.gemini\antigravity\brain\cabe847d-b48d-40a2-a4a6-1aab08b6ef8d\.system_generated\logs\transcript.jsonl"
with open(trans_path, "r", encoding="utf-8") as f:
    for line in f:
        try:
            data = json.loads(line)
            if data.get("source") == "USER_EXPLICIT":
                print(f"=== STEP {data.get('step_index')} ===")
                print(data.get("content"))
                print()
        except Exception as e:
            pass
