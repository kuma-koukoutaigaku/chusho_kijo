
import json
import glob
import os

def scan_terms_to_fix():
    base_path = os.path.join(os.path.dirname(__file__), "..")
    json_files = glob.glob(os.path.join(base_path, "questions_*.json"))
    json_files += glob.glob(os.path.join(base_path, "q_*.json"))
    
    terms_to_fix = {} # {term_name: {"subject": set(), "has_def": bool, "has_metaphor": bool, "has_case": bool}}
    placeholder = "（※データから自動生成された用語です）"
    
    for file_path in sorted(json_files):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for q in data:
                subject = q.get('subject', '不明')
                terms = q.get('terms', {})
                
                for term_name, term_info in terms.items():
                    if term_name not in terms_to_fix:
                        terms_to_fix[term_name] = {"subjects": {subject}, "def": "", "metaphor": "", "case": "", "status": "ok"}
                    
                    terms_to_fix[term_name]["subjects"].add(subject)
                    
                    # Handle different formats
                    d, m, c = "", "", ""
                    if isinstance(term_info, str):
                        d = term_info
                    elif isinstance(term_info, dict):
                        d = term_info.get('def', '')
                        m = term_info.get('metaphor', '')
                        c = term_info.get('case', '')
                    
                    # Store if we find a good one
                    if d and not placeholder in d: terms_to_fix[term_name]["def"] = d
                    if m and not placeholder in m: terms_to_fix[term_name]["metaphor"] = m
                    if c and not placeholder in c: terms_to_fix[term_name]["case"] = c
                    
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            
    # Filter for terms needing fix
    fix_list = []
    for name, info in terms_to_fix.items():
        if not info["def"] or not info["metaphor"] or not info["case"] or placeholder in str(info):
            fix_list.append({
                "term": name,
                "subjects": list(info["subjects"]),
                "missing": [k for k in ["def", "metaphor", "case"] if not info[k] or placeholder in info[k]]
            })
            
    return fix_list

if __name__ == "__main__":
    results = scan_terms_to_fix()
    # Sort by subject
    results.sort(key=lambda x: x["subjects"][0] if x["subjects"] else "")
    
    print(f"Total unique terms in database: {len(results)}")
    print(json.dumps(results[:50], ensure_ascii=False, indent=2)) # Show first 50
