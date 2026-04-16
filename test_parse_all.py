import re
import json

with open('shindanshi_study_app.html', 'r', encoding='utf-8') as f:
    text = f.read()

pattern = r'(const [A-Z_a-zA-Z0-9]+\s*=\s*)(\[\{.*?\}\])(;)'
matches = re.findall(pattern, text, flags=re.DOTALL)

for i, m in enumerate(matches):
    try:
        data = json.loads(m[1])
        print(f"Match {i} parse: OK (Length: {len(data)})")
    except Exception as e:
        print(f"Match {i} parse error:", e)

