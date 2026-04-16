import re

def fix_json_string(match_obj):
    prefix = match_obj.group(1)
    json_str = match_obj.group(2)
    suffix = match_obj.group(3)

    out = []
    in_string = False
    escape = False

    for c in json_str:
        if c == '"' and not escape:
            in_string = not in_string
            out.append(c)
        elif c == '\\' and not escape:
            escape = True
            out.append(c)
        else:
            if escape:
                escape = False
                
            if in_string:
                if c == '\n':
                    out.append('\\n')
                elif c == '\r':
                    out.append('\\r')
                elif c == '\u2028':
                    out.append('\\u2028')
                elif c == '\u2029':
                    out.append('\\u2029')
                else:
                    out.append(c)
            else:
                out.append(c)

    return prefix + "".join(out) + suffix

with open('shindanshi_study_app.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 全てのオブジェクト配列の初期化 const NAME = [{...}]; を対象にする
pattern = r'(const [A-Z_a-zA-Z0-9]+\s*=\s*)(\[\{.*?\}\])(;)'
new_text = re.sub(pattern, fix_json_string, text, flags=re.DOTALL)

if text != new_text:
    with open('shindanshi_study_app.html', 'w', encoding='utf-8') as f:
        f.write(new_text)
    print("Fixed multiple JSON definitions in HTML.")
else:
    print("No additional raw newlines found or already fixed.")
