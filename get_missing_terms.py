import json, glob, re

all_terms = set()
for f in sorted(glob.glob('questions_*.json')):
    with open(f, encoding='utf-8') as fp:
        data = json.load(fp)
        for q in data:
            if 'terms' in q:
                for k, v in q['terms'].items():
                    all_terms.add((k, q.get('subject', '')))

with open('concrete_examples.json', encoding='utf-8') as fp:
    examples = json.load(fp)

covered_terms = set()
for e in examples:
    covered_terms.add(e['term'])
    for a in e.get('aliases', []):
        covered_terms.add(a)

missing_terms = {}
for term, subject in all_terms:
    if term not in covered_terms:
        if subject not in missing_terms:
            missing_terms[subject] = []
        missing_terms[subject].append(term)

for subject, terms in missing_terms.items():
    print(f"[{subject}]")
    for t in sorted(terms):
        print(f"  - {t}")
