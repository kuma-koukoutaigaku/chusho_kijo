import json
import re

with open('shindanshi_study_app.html', 'r', encoding='utf-8') as f:
    text = f.read()

# EMBEDDED_QUESTIONSを探す
m = re.search(r'const EMBEDDED_QUESTIONS = (\[.*?\]);', text, re.DOTALL)
if m:
    json_str = m.group(1)
    
    # ダブルクオート内の生の改行を探す実験
    in_string = False
    escape = False
    bad_newlines = 0
    for i, c in enumerate(json_str):
        if c == '"' and not escape:
            in_string = not in_string
        elif c == '\\' and not escape:
            escape = True
            continue
        elif c in ('\n', '\r', '\u2028', '\u2029') and in_string:
            bad_newlines += 1
            # print(f"Bad newline at index {i}")
        escape = False

    print(f"Bad newlines in EMBEDDED_QUESTIONS string literals: {bad_newlines}")
    
    try:
        data = json.loads(json_str)
        print("Python json parsing: SUCCESS")
    except Exception as e:
        print("Python json parsing:", e)

