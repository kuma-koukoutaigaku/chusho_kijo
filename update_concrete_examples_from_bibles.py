import os
import json
import re

def parse_bible_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split by "---" which separates terms
    sections = re.split(r'---', content)
    terms_data = []
    
    for section in sections:
        # Extract term name: e.g., "## 1. PPM (プロダクト・ポートフォリオ・マネジメント)"
        match = re.search(r'## \d+\.?\s*(.+)', section)
        if not match:
            continue
        
        term = match.group(1).strip()
        
        # Extract oneliner
        oneliner_match = re.search(r'### 【一言で言うと？】\n(.*?)(?=\n###|\n---|$)', section, re.DOTALL)
        oneliner = oneliner_match.group(1).strip() if oneliner_match else ""
        
        # Extract metaphor
        metaphor_match = re.search(r'### 【身近な比喩.*?】\n(.*?)(?=\n###|\n---|$)', section, re.DOTALL)
        metaphor = metaphor_match.group(1).strip() if metaphor_match else ""
        
        # Extract case
        case_match = re.search(r'### 【中小企業.*?】\n(.*?)(?=\n###|\n---|$)', section, re.DOTALL)
        case = case_match.group(1).strip() if case_match else ""
        
        # Clean up Markdown bolding etc if needed, but keeping it for now
        
        terms_data.append({
            "term": term,
            "oneliner": oneliner,
            "metaphor": metaphor,
            "case": case
        })
    
    return terms_data

def main():
    base_dir = '.'
    json_path = os.path.join(base_dir, 'concrete_examples.json')
    
    # Load existing data
    if os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            examples = json.load(f)
    else:
        examples = []
    
    # Track existing terms
    existing_terms = {e['term']: i for i, e in enumerate(examples)}
    
    bible_files = [f for f in os.listdir(base_dir) if f.startswith('SME_Concrete_Example_Bible') and f.endswith('.md')]
    
    added_count = 0
    updated_count = 0
    
    for bf in bible_files:
        path = os.path.join(base_dir, bf)
        new_data = parse_bible_file(path)
        
        for item in new_data:
            term_name = item['term']
            
            # Simplified matching (check for exact or inclusion)
            matched = False
            for ex_term in list(existing_terms.keys()):
                if term_name in ex_term or ex_term in term_name:
                    idx = existing_terms[ex_term]
                    examples[idx].update(item)
                    updated_count += 1
                    matched = True
                    break
            
            if not matched:
                examples.append(item)
                existing_terms[term_name] = len(examples) - 1
                added_count += 1
                
    # Save back
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(examples, f, ensure_ascii=False, indent=2)
        
    print(f"Done! Added {added_count} new terms, updated {updated_count} terms.")

if __name__ == "__main__":
    main()
