#!/usr/bin/env python3
"""
Fix truncated def/text/why fields in q_*.json.
- Replaces truncated def (ending in ...) with full text from FULL_DEFS
- Regenerates question text for truncated cases
- Cleans up why field
"""
import json, glob, os, re

# Full definitions for all truncated terms
FULL_DEFS = {
    "経営戦略の3つの階層": "企業戦略（全社）・事業戦略（競争）・機能別戦略の3段階で戦略を整理する考え方です。企業全体の方向性から個別機能の実施まで、階層的に戦略を整合させます。",
    "ポーターの3つの基本戦略": "5フォース（競争要因）に対抗し、業界内で競争優位を確立するための3つの基本戦略。①コスト・リーダーシップ戦略（業界最低コストを実現）、②差別化戦略（独自の価値で高価格を設定）、③集中戦略（特定市場に絞り込む）。",
    "組織デザインの5原則": "合理的で効率的な組織を作るための5つの基本原則。①専門化の原則（業務を細分化）、②権限・責任一致の原則、③統制範囲の原則（1人の上司が管理できる部下数には限界）、④命令一元化の原則（指示系統は1本）、⑤例外の原則（定型業務は部下に委任）。",
    "機能別組織": "製造・営業・人事・財務などの職能（機能）ごとに部門を分けた組織形態。専門性が高まるが、部門間の壁（セクショナリズム）が生じやすい。",
    "事業部制組織": "製品別・地域別・顧客別などで事業部を分け、それぞれに利益責任（P&L責任）を持たせる組織形態。現場の意思決定が速いが、経営資源が重複するデメリットがある。",
    "代表的な組織形態": "機能別組織・事業部制組織・マトリックス組織の3つが代表的。機能別は専門性に優れ、事業部制は意思決定が速く、マトリックスは両者を組み合わせた複雑な形態。",
    "PPM (プロダクト・ポートフォリオ・マネジメント)": "市場成長率（縦軸）と相対的市場占有率（横軸）の2軸で、事業や製品を「花形・金のなる木・問題児・負け犬」の4象限に分類し、経営資源の最適配分を決定する手法。",
    "ポーターの3つの基本戦略 (後半)": "集中戦略は特定の顧客層・地域に絞り込み、コストか差別化のいずれかを徹底する戦略。スタックインザミドル（中途半端）は避けるべきとされる。",
    "チーム組織・ネットワーク組織": "プロジェクトごとに柔軟に編成され、社内外のリソースも活用する境界が曖昧な組織形態。変化への対応力は高いが、調整コストが増す場合がある。",
    "地域密着型の組織": "特定地域の顧客ニーズに深く応え、地域との信頼関係を競争優位の源泉とする組織形態。大手との価格競争を避け、地域密着サービスで差別化できる。",
}

# Regenerate proper question texts
def make_def_question_text(term_name, full_def):
    """Make a proper definition question text."""
    snippet = full_def[:80] + '...' if len(full_def) > 80 else full_def
    return f'「{snippet}」...といった説明が最も適切に当てはまる用語はどれか？'

def make_metaphor_question_text(metaphor):
    """Make a proper metaphor question text (truncated to 60 chars)."""
    snippet = metaphor[:60] + '...' if len(metaphor) > 60 else metaphor
    return f'「{snippet}」という比喩で説明される経営用語はどれか？'

def make_why_text(term_name, full_def, metaphor, case):
    """Make a proper why/explanation text."""
    parts = [f'正解は「{term_name}」です。', '', '【概要】', full_def]
    if metaphor:
        parts += ['', '【身近な比喩】', metaphor]
    if case:
        parts += ['', '【中小企業の事例】', case]
    return '\n'.join(parts)

def fix_truncated():
    json_files = sorted(glob.glob('/Users/tangemasashi/Documents/app/中小企業診断士/q_*.json'))
    total_def_fixed = 0
    total_text_fixed = 0
    total_why_fixed = 0

    for fpath in json_files:
        try:
            data = json.load(open(fpath, encoding='utf-8'))
        except Exception as e:
            print(f"  skip: {e}")
            continue

        changed = False

        for q in data:
            if not isinstance(q, dict): continue
            terms = q.get('terms', {})
            if not isinstance(terms, dict): continue

            for tname, tinfo in terms.items():
                if not isinstance(tinfo, dict): continue

                # Step 1: Fix truncated def
                current_def = tinfo.get('def', '')
                full_def = None
                if current_def.endswith('...') or current_def.endswith('---'):
                    if tname in FULL_DEFS:
                        full_def = FULL_DEFS[tname]
                        tinfo['def'] = full_def
                        total_def_fixed += 1
                        changed = True
                    # else: def is truncated but we don't have full - leave as is
                else:
                    full_def = current_def

                metaphor = tinfo.get('metaphor', '')
                case = tinfo.get('case', '')

                # Fix case ending with ---
                if isinstance(case, str) and case.endswith('---'):
                    tinfo['case'] = case[:-3].strip()
                    changed = True

                # Step 2: Fix text field
                text = q.get('text', '')
                section = q.get('section', '')

                if section == '用語定義' and full_def:
                    # Check if text has truncated def
                    if '...' in text and tname in FULL_DEFS:
                        q['text'] = make_def_question_text(tname, full_def)
                        total_text_fixed += 1
                        changed = True
                elif section == '比喩・直感' and metaphor:
                    # Check if text has truncated metaphor or placeholder
                    if ('...' in text and '「' in text) or 'この概念' in text:
                        new_text = make_metaphor_question_text(metaphor)
                        if new_text != text:
                            q['text'] = new_text
                            total_text_fixed += 1
                            changed = True

                # Step 3: Fix why field
                why = q.get('why', '')
                if why and '...' in why and '【概要】' in why and full_def:
                    # Reconstruct from scratch
                    correct_term = tname
                    new_why = make_why_text(correct_term, full_def, metaphor, case)
                    q['why'] = new_why
                    total_why_fixed += 1
                    changed = True

        if changed:
            with open(fpath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"  Fixed: {os.path.basename(fpath)}")

    print(f"\nDone.")
    print(f"  def fields fixed:  {total_def_fixed}")
    print(f"  text fields fixed: {total_text_fixed}")
    print(f"  why fields fixed:  {total_why_fixed}")
    print(f"  Total:             {total_def_fixed + total_text_fixed + total_why_fixed}")

if __name__ == '__main__':
    fix_truncated()
