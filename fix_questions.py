#!/usr/bin/env python3
"""Fix bad question data in q_*.json files."""

import json
import os
import re
import glob

BASE_DIR = "/Users/tangemasashi/Documents/app/中小企業診断士"
PLACEHOLDER_MARKER = "（※データから自動生成された用語です）"

# Subject-specific distractor pools for placeholder choice replacement
# These are plausible-sounding wrong answers per subject area
DISTRACTORS = {
    "企業経営理論": [
        "SWOT分析における外部環境の評価手法",
        "バランスト・スコアカードの財務指標の設定方法",
        "リーダーシップの状況適合理論の適用条件",
        "組織のライフサイクルにおける衰退期の特徴",
        "競争優位を維持するための差別化戦略の要件",
        "マズローの欲求段階説における自己実現欲求",
        "ポーターの5フォース分析における代替品の脅威",
        "アンゾフの成長マトリクスにおける多角化戦略",
        "コア・コンピタンスの3要件（模倣困難性・汎用性・顧客価値）",
        "ドメインの定義と事業領域の決定プロセス",
        "組織スラックの機能と逆機能",
        "コンティンジェンシー理論における環境適応",
    ],
    "財務・会計": [
        "損益分岐点売上高の計算方法",
        "NPV（正味現在価値）法による投資判断基準",
        "自己資本比率の算出と安全性分析",
        "キャッシュフロー計算書における営業活動の区分",
        "加重平均資本コスト（WACC）の構成要素",
        "CVP分析における貢献利益率の活用",
        "連結財務諸表における少数株主持分の扱い",
        "原価計算における配賦基準の選択方法",
        "デュポン分析によるROEの分解",
        "減価償却方法の選択が利益に与える影響",
        "流動比率と当座比率の違い",
        "有価証券の時価評価と簿価評価の使い分け",
    ],
    "運営管理（オペレーション・マネジメント）": [
        "ジャストインタイム方式における在庫管理の原則",
        "品質管理におけるQC7つ道具の使い分け",
        "生産計画における負荷計画と日程計画の関係",
        "店舗レイアウトにおける動線設計の原則",
        "ABC分析による在庫の重点管理手法",
        "TOC（制約条件の理論）におけるボトルネック管理",
        "MRP（資材所要量計画）の入力情報と計算手順",
        "SCM（サプライチェーンマネジメント）の効率化手法",
        "カンバン方式の運用ルールと適用条件",
        "設備総合効率（OEE）の算出方法",
        "POSシステムのデータ活用と発注最適化",
        "工程分析における稼働分析と余力管理",
    ],
    "経済学・経済政策": [
        "需要の価格弾力性が高い財の特徴",
        "IS-LM分析における金融政策の効果",
        "比較優位の原理に基づく貿易理論",
        "GDP（国内総生産）の三面等価の原則",
        "消費者余剰と生産者余剰の最大化条件",
        "完全競争市場における長期均衡の特徴",
        "フィリップス曲線とインフレ・失業のトレードオフ",
        "マネーサプライと金利の関係（流動性選好説）",
        "外部不経済に対するピグー税の効果",
        "独占的競争市場における製品差別化の意義",
        "乗数効果のメカニズムと限界消費性向の関係",
        "為替レートの決定理論（購買力平価説）",
    ],
    "経営法務": [
        "株式会社の機関設計における取締役会の権限",
        "特許出願から登録までの審査プロセス",
        "会社法における少数株主権の行使条件",
        "商標権の存続期間と更新手続き",
        "民法上の債務不履行と損害賠償請求の要件",
        "事業譲渡と合併の法的手続きの違い",
        "著作権の保護期間と権利制限規定",
        "独占禁止法における不公正な取引方法の類型",
        "会社分割における債権者保護手続き",
        "知的財産権の侵害に対する差止請求権",
        "取締役の善管注意義務と忠実義務",
        "契約の成立要件と無効・取消しの違い",
    ],
    "経営情報システム": [
        "データベースの正規化における第3正規形の条件",
        "ネットワークのOSI参照モデル7層の役割",
        "クラウドコンピューティングにおけるSaaSの特徴",
        "情報セキュリティにおける暗号化方式の種類",
        "システム開発におけるウォーターフォールモデルの工程",
        "ERPパッケージ導入のメリットとデメリット",
        "TCP/IPプロトコルの階層構造と役割",
        "データマイニングにおけるクラスター分析の手法",
        "SQLにおけるSELECT文の基本構文",
        "仮想化技術とコンテナ技術の違い",
        "アジャイル開発におけるスクラムの進め方",
        "ファイアウォールの種類と防御範囲",
    ],
    "中小企業経営・政策": [
        "中小企業基本法における中小企業の定義基準",
        "小規模事業者持続化補助金の対象要件",
        "中小企業の事業承継における3つの類型",
        "ものづくり補助金の申請要件と補助率",
        "経営革新計画の承認要件と支援措置",
        "中小企業の資金調達における信用保証制度",
        "事業再構築補助金の対象となる事業類型",
        "中小企業診断士の役割と倫理規程",
        "中小企業の海外展開支援策の種類",
        "商工会議所と商工会の設置基準の違い",
        "中小企業のIT導入補助金の対象経費",
        "下請代金支払遅延等防止法の適用範囲",
    ],
}

# Map file names to subjects
FILE_SUBJECTS = {
    "q_01_mgmt.json": "企業経営理論",
    "q_02_finance.json": "財務・会計",
    "q_03_ops.json": "運営管理（オペレーション・マネジメント）",
    "q_04_econ.json": "経済学・経済政策",
    "q_05_legal.json": "経営法務",
    "q_06_it.json": "経営情報システム",
    "q_07_policy.json": "中小企業経営・政策",
}

stats = {
    "placeholder_choices_fixed": 0,
    "markdown_bold_stripped": 0,
    "why_placeholder_cleaned": 0,
    "metaphor_placeholder_cleaned": 0,
    "question_text_placeholder_cleaned": 0,
}


def get_distractors(subject, correct_answer, existing_choices, count=3):
    """Get plausible distractor choices for a subject."""
    pool = DISTRACTORS.get(subject, DISTRACTORS["企業経営理論"])
    # Filter out anything too similar to the correct answer
    distractors = [d for d in pool if d != correct_answer and d not in existing_choices]
    return distractors[:count]


def strip_markdown_bold(text):
    """Remove ** markers from text."""
    if "**" in text:
        return text.replace("**", "")
    return text


def clean_placeholder_from_why(why_text):
    """Remove placeholder text from why field."""
    if not why_text:
        return why_text

    original = why_text

    # Remove the placeholder marker line
    why_text = why_text.replace("（※データから自動生成された用語です）", "")

    # Clean up resulting empty sections like "【身近な比喩】\n\n"
    why_text = re.sub(r'【身近な比喩】\s*\n\s*\n', '', why_text)

    # Clean up multiple blank lines
    why_text = re.sub(r'\n{3,}', '\n\n', why_text)

    return why_text


def fix_file(filepath, subject):
    """Fix all issues in a single JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        questions = json.load(f)

    distractor_idx = 0

    for q in questions:
        # --- Fix 1: Placeholder choices ---
        placeholder_choices = {"他概念Aの解説", "他概念Bの解説", "他概念Cの解説"}
        has_placeholders = any(c in placeholder_choices for c in q["choices"])

        if has_placeholders:
            correct_idx = q["correct"]
            correct_answer = q["choices"][correct_idx]

            # Get the term name from the question
            term_names = list(q.get("terms", {}).keys())

            distractors = get_distractors(subject, correct_answer, [correct_answer], count=3)
            # Rotate through distractors to avoid repeats across questions
            if distractor_idx > 0:
                distractors = distractors[distractor_idx % len(distractors):] + distractors[:distractor_idx % len(distractors)]
            distractor_idx += 1

            d_iter = iter(distractors)
            new_choices = []
            for i, c in enumerate(q["choices"]):
                if c in placeholder_choices:
                    try:
                        new_choices.append(next(d_iter))
                    except StopIteration:
                        new_choices.append(c)  # fallback
                else:
                    new_choices.append(c)
            q["choices"] = new_choices
            stats["placeholder_choices_fixed"] += 1

        # --- Fix 2: Strip ** from choices ---
        for i, choice in enumerate(q["choices"]):
            if "**" in choice:
                q["choices"][i] = strip_markdown_bold(choice)
                stats["markdown_bold_stripped"] += 1

        # --- Fix 3: Clean placeholder from why field ---
        if PLACEHOLDER_MARKER in q.get("why", ""):
            q["why"] = clean_placeholder_from_why(q["why"])
            stats["why_placeholder_cleaned"] += 1

        # --- Fix 4: Clean placeholder from terms metaphor ---
        for term_name, term_data in q.get("terms", {}).items():
            if term_data.get("metaphor") == PLACEHOLDER_MARKER:
                term_data["metaphor"] = ""
                stats["metaphor_placeholder_cleaned"] += 1

        # --- Fix 5: Clean placeholder from question text ---
        if PLACEHOLDER_MARKER in q.get("text", ""):
            # For questions like "「（※データから自動生成された用語です）...」という比喩で..."
            # Replace the placeholder with the term's def (truncated) as a hint
            term_names = list(q.get("terms", {}).keys())
            if term_names:
                term_data = q["terms"][term_names[0]]
                term_def = term_data.get("def", "")
                if term_def and term_def != PLACEHOLDER_MARKER:
                    hint = term_def[:60] + "..." if len(term_def) > 60 else term_def
                    q["text"] = q["text"].replace(PLACEHOLDER_MARKER, hint)
                else:
                    # Use the term name itself as hint
                    q["text"] = q["text"].replace(PLACEHOLDER_MARKER, term_names[0] + "の概念")
            stats["question_text_placeholder_cleaned"] += 1

    # Write back
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)

    return len(questions)


def main():
    json_files = sorted(glob.glob(os.path.join(BASE_DIR, "q_*.json")))

    total_questions = 0
    for filepath in json_files:
        filename = os.path.basename(filepath)
        subject = FILE_SUBJECTS.get(filename, "企業経営理論")
        count = fix_file(filepath, subject)
        total_questions += count
        print(f"  Fixed: {filename} ({count} questions)")

    print(f"\n=== Summary ===")
    print(f"Total questions processed: {total_questions}")
    print(f"Questions with placeholder choices fixed: {stats['placeholder_choices_fixed']}")
    print(f"Choices with **markdown** stripped: {stats['markdown_bold_stripped']}")
    print(f"Questions with placeholder in 'why' cleaned: {stats['why_placeholder_cleaned']}")
    print(f"Terms with placeholder metaphor cleaned: {stats['metaphor_placeholder_cleaned']}")
    print(f"Questions with placeholder in text cleaned: {stats['question_text_placeholder_cleaned']}")


if __name__ == "__main__":
    main()
