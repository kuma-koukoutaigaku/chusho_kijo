import os
import json

base_dir = '/Users/tangemasashi/Documents/app/中小企業診断士'

# Safe names mapping
mapping = {
    "企業経営理論": "q_01_mgmt.json",
    "財務・会計": "q_02_finance.json",
    "財務_会計": "q_02_finance.json",
    "運営管理": "q_03_ops.json",
    "経済学": "q_04_econ.json",
    "経営法務": "q_05_legal.json",
    "経営情報システム": "q_06_it.json",
    "中小企業経営_政策": "q_07_policy.json",
    "中小企業政策": "q_07_policy.json",
    "中小企業経営・政策": "q_07_policy.json"
}

files = [f for f in os.listdir(base_dir) if f.startswith('questions_99_auto_') and f.endswith('.json')]

safe_files = []
for f in files:
    # Try to identify subject from filename
    renamed = False
    for jp_name, safe_name in mapping.items():
        if jp_name in f:
            old_path = os.path.join(base_dir, f)
            new_path = os.path.join(base_dir, safe_name)
            os.replace(old_path, new_path)
            safe_files.append(safe_name)
            print(f"Renamed: {f} -> {safe_name}")
            renamed = True
            break
    if not renamed:
        print(f"Skipped/Unknown: {f}")

print("\nUpdated File List for JS:")
print(json.dumps(list(set(safe_files)), ensure_ascii=False, indent=2))
