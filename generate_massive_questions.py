import json
import os
import random

def generate_questions():
    base_dir = '/Users/tangemasashi/Documents/app/中小企業診断士'
    
    # Load terminology data
    with open(os.path.join(base_dir, 'concrete_examples.json'), 'r', encoding='utf-8') as f:
        terms_db = json.load(f)
    
    # Subject mapping
    # Based on file prefixes or common terms, we'll try to categorize
    subjects = {
        "企業経営理論": [],
        "財務・会計": [],
        "運営管理": [],
        "経済学": [],
        "経営法務": [],
        "経営情報システム": [],
        "中小企業政策": []
    }
    
    # Simple keyword-based categorization for terms
    for t in terms_db:
        # This is a heuristic. In a real scenario, we'd use better tags.
        # For now, we'll use a default or guess.
        # Let's assume the user wants them distributed.
        if "戦略" in t['term'] or "組織" in t['term'] or "マーケティング" in t['term'] or "PPM" in t['term'] or "VRIO" in t['term']:
            subjects["企業経営理論"].append(t)
        elif "会計" in t['term'] or "財務" in t['term'] or "キャッシュ" in t['term'] or "利益" in t['term'] or "資本" in t['term'] or "投資" in t['term']:
            subjects["財務・会計"].append(t)
        elif "生産" in t['term'] or "店舗" in t['term'] or "運営" in t['term'] or "在庫" in t['term'] or "物流" in t['term']:
            subjects["運営管理"].append(t)
        elif "経済" in t['term'] or "市場" in t['term'] or "需要" in t['term'] or "供給" in t['term'] or "均衡" in t['term']:
            subjects["経済学"].append(t)
        elif "法律" in t['term'] or "特許" in t['term'] or "著作" in t['term'] or "会社法" in t['term'] or "民法" in t['term']:
            subjects["経営法務"].append(t)
        elif "システム" in t['term'] or "IT" in t['term'] or "ネットワーク" in t['term'] or "データー" in t['term'] or "セキュリティ" in t['term']:
            subjects["経営情報システム"].append(t)
        else:
            subjects["中小企業政策"].append(t)

    # Patterns for generation
    patterns = [
        {"type": "用語定義", "q": "「{oneliner}」...といった説明が最も適切に当てはまる用語はどれか？"},
        {"type": "概念理解", "q": "「{term}」に関する説明として、最も適切なものはどれか？"},
        {"type": "正誤判定", "q": "「{term}」に関する記述として、明らかに誤っているものはどれか？"},
        {"type": "比喩・直感", "q": "「{metaphor_hint}」という比喩で説明される経営用語はどれか？"},
        {"type": "事例・応用", "q": "中小企業の現場において、{case_hint}...という状況に直感的に関連の深い概念はどれか？"}
    ]

    total_generated = 0
    
    for subj_name, subj_terms in subjects.items():
        if not subj_terms: continue
        
        output_questions = []
        
        for t in subj_terms:
            term_name = t['term']
            oneliner = t.get('oneliner', '（解説準備中）')
            metaphor = t.get('metaphor', '')
            case = t.get('case', '')
            
            # Prepare rich why
            rich_why = f"正解は「{term_name}」です。\n\n【概要】\n{oneliner}\n"
            if metaphor: rich_why += f"\n【身近な比喩】\n{metaphor}\n"
            if case: rich_why += f"\n【中小企業の事例】\n{case}\n"
            
            # Term object for popup
            term_obj = {
                term_name: {
                    "def": oneliner,
                    "metaphor": metaphor,
                    "case": case
                }
            }

            # Generate based on patterns
            for i, p in enumerate(patterns):
                q_text = ""
                choices = []
                correct_idx = 0
                
                # Mock distractors (just pick random other terms from same subject)
                distractors = [other['term'] for other in subj_terms if other['term'] != term_name]
                if len(distractors) < 3: distractors = ["用語A", "用語B", "用語C"]
                random_distractors = random.sample(distractors, 3)
                
                if p['type'] == "用語定義":
                    q_text = p['q'].format(oneliner=oneliner[:100])
                    choices = random_distractors + [term_name]
                    random.shuffle(choices)
                    correct_idx = choices.index(term_name)
                    
                elif p['type'] == "概念理解":
                    q_text = p['q'].format(term=term_name)
                    # Correct choice is the oneliner
                    choices = [other.get('oneliner', '...')[:80] for other in random.sample(subj_terms, 3) if other['term'] != term_name]
                    if len(choices) < 3: choices = ["他概念Aの解説", "他概念Bの解説", "他概念Cの解説"]
                    choices = choices + [oneliner[:80]]
                    random.shuffle(choices)
                    correct_idx = choices.index(oneliner[:80])
                
                elif p['type'] == "正誤判定":
                    q_text = p['q'].format(term=term_name)
                    choices = [oneliner[:80], "この分野の重要概念の一つである。", "試験対策として丸暗記が必要である。", "基本的には別の無関係な用語（例: 物理現象）と全く同じ意味である。"]
                    correct_idx = 3 # The "completely different" one is the error
                    
                elif p['type'] == "比喩・直感":
                    if not metaphor: continue
                    hint = metaphor[:60] + "..."
                    q_text = p['q'].format(metaphor_hint=hint)
                    choices = random_distractors + [term_name]
                    random.shuffle(choices)
                    correct_idx = choices.index(term_name)
                    
                elif p['type'] == "事例・応用":
                    if not case: continue
                    hint = case[:60] + "..."
                    q_text = p['q'].format(case_hint=hint)
                    choices = random_distractors + [term_name]
                    random.shuffle(choices)
                    correct_idx = choices.index(term_name)
                
                if q_text:
                    output_questions.append({
                        "id": f"rich_gen_{total_generated}_{i}",
                        "subject": subj_name,
                        "section": p['type'],
                        "text": q_text,
                        "choices": choices,
                        "correct": correct_idx,
                        "why": rich_why,
                        "terms": term_obj
                    })
                    total_generated += 1

        # Save to file
        fname = f"questions_99_auto_{subj_name.replace('/', '_')}.json"
        with open(os.path.join(base_dir, fname), 'w', encoding='utf-8') as f:
            json.dump(output_questions, f, ensure_ascii=False, indent=2)

    print(f"Richly generated {total_generated} questions across all subjects.")

if __name__ == "__main__":
    generate_questions()
