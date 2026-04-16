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

# EMBEDDED_QUESTIONS
pattern = r'(const EMBEDDED_QUESTIONS\s*=\s*)(\[.*?\])(;)'
text = re.sub(pattern, fix_json_string, text, flags=re.DOTALL)

with open('shindanshi_study_app.html', 'w', encoding='utf-8') as f:
    f.write(text)

