#!/usr/bin/env python3
"""
Fix all remaining placeholder issues and missing metaphors in q_*.json files.
This script directly patches each problematic question with appropriate content.
"""
import json
import glob
import os

PLACEHOLDER = "（※データから自動生成された用語です）"

# Full enrichment for ALL terms that still need fixing
ENRICHMENT = {
    # 企業経営理論 - 比喩なし用語
    "経営戦略の3つの階層": {
        "def": "企業戦略（全社）・事業戦略（競争）・機能別戦略の3段階で戦略を整理する考え方です。",
        "metaphor": "「軍の指揮系統」。「どの戦場で戦うか（企業戦略）」→「その戦場でどう勝つか（事業戦略）」→「現場がどう動くか（機能別戦略）」という階層の命令系統です。",
        "case": "大手食品メーカーが「健康食品市場に参入する（企業戦略）」→「機能性表示で差別化する（事業戦略）」→「研究開発費を増やす（機能別戦略）」と3つの階層で戦略を整合させた。"
    },
    "ポーターの3つの基本戦略": {
        "def": "コスト・リーダーシップ戦略、差別化戦略、集中戦略の3つの競争戦略の基本型です。",
        "metaphor": "「ラーメン店の生存戦略」。①業界最安値（コストリーダー）、②絶品スープで他と差別化、③特定の地域だけに絞り込む（集中）のどれかに徹することが重要です。中途半端は共倒れになります。",
        "case": "地方の中小メーカーが「大手と真正面から戦わず、特定の精密部品のみに集中する」集中戦略を選択し、その分野のトップシェアを獲得した。"
    },
    "組織デザインの5原則": {
        "def": "専門化・権限責任一致・統制範囲・命令一元化・例外の5つの、効率的な組織を作るための原則です。",
        "metaphor": "「優秀なシェフが率いるレストランのキッチン」。それぞれが専門の持ち場（専門化）を持ち、各料理長が担当範囲の責任を持ち（権限責任一致）、1人の料理長が見られる部下の数には限界があり（統制範囲）、スタッフは1人の上司の指示に従う（命令一元化）ルールです。",
        "case": "急成長したITスタートアップが、「誰が誰に報告するか」が曖昧になったため、5原則を意識した組織設計を実施。混乱が解消され、意思決定のスピードが戻った。"
    },
    "機能別組織": {
        "def": "製造・営業・人事などの職能（機能）ごとに部門を分けた組織形態です。",
        "metaphor": "「大病院の診療科」。内科・外科・眼科など、それぞれの専門ごとに分かれており、専門性は高いが、患者（全体最適）より科ごとの都合が優先されることがあるような組織です。",
        "case": "中小メーカーが、社長1人で全部門を管理していた状態から、「製造部・営業部・総務部」を設けることで専門化が進み、各部門の効率が向上した。"
    },
    "事業部制組織": {
        "def": "製品別や地域別に分けた事業部が、利益責任を持って独立的に運営する組織形態です。",
        "metaphor": "「フランチャイズチェーンの各店舗」。本部（トップ）の傘下にありながらも、各店長（事業部長）は自分の店の売上や利益に責任を持つ、独立採算の仕組みです。",
        "case": "菓子・飲料・冷凍食品を扱う食品メーカーが、各商品カテゴリーごとに事業部を設置。各事業部長が市場変化に迅速に対応できるようになった。"
    },
    "チーム組織・ネットワーク組織": {
        "def": "プロジェクトごとに柔軟に編成される組織や、外部リソースとも連携する緩やかな組織形態です。",
        "metaphor": "「映画の撮影チーム」。監督を中心に、撮影・音響・衣装・照明の専門家が1本の映画のためだけに集まり、完成したら解散。次のプロジェクトでは別のメンバーと組む、という柔軟な形です。",
        "case": "中小のソフトウェア会社が、案件ごとに社内外のエンジニアをつなぎ合わせたプロジェクトチームを編成。固定人員を抱えずに多様な案件をこなしている。"
    },
    "組織デザインの5原則 (バーナード・組織論)": {
        "def": "専門化・権限責任一致・統制範囲・命令一元化・例外の5つの原則です。",
        "metaphor": "「優秀なシェフが率いるレストランのキッチン」。専門の持ち場を持ち、上司からの命令は一本化され、混乱なく機能します。",
        "case": "急成長したIT企業が5原則に基づき組織を再設計。意思決定の混乱が解消された。"
    },
    "代表的な組織形態": {
        "def": "機能別組織・事業部制組織・マトリックス組織などの主要な組織の形のことです。",
        "metaphor": "「家の間取りの選択肢」。1LDK（機能別）は安価で効率的だが個室が曖昧。2LDK（事業部制）は各部屋が独立。複合型（マトリックス）はお互いを行き来できるが複雑になります。",
        "case": "成長に伴い組織形態の見直しが必要になった企業が、機能別から事業部制に移行し、意思決定スピードと顧客対応力を大幅に改善した。"
    },
    # 運営管理 - 比喩なし用語
    "生産形態の分類": {
        "def": "個別生産・ロット生産・連続生産という、生産の繰り返し方やまとまり方による分類です。",
        "metaphor": "「料理の仕方」。①注文を受けてから作る（個別生産・オーダーメイド）、②まとめて何個か作る（ロット生産・まとめ炊き）、③ずっと同じものを作り続ける（連続生産・コンビニおでん）の3種類です。",
        "case": "多品種少量の特注品（個別生産）から、一定量の受注が見込めるようになったため、ロット生産に切り替えてコストを下げることに成功した。"
    },
    "生産能力": {
        "def": "一定期間内に生産できる最大数量のことです。",
        "metaphor": "「道路の最大交通量」。道路（設備・人員）の幅と車の速さが決まれば、1時間に通れる車の数（生産能力）の上限が決まります。これ以上は渋滞（遅延）になります。",
        "case": "急受注が入った工場が、自社の生産能力を計算したところ3ヶ月での納期が無理だと判明。外注先を確保して対応した。"
    },
    "生産統制": {
        "def": "生産計画通りに進んでいるか監視し、問題があれば修正する管理活動です。",
        "metaphor": "「カーナビのルート再計算」。目的地（生産計画）を設定して走り出しても、渋滞（遅延・不良）が起きたらリアルタイムで別ルートを提示（修正指示）するものです。",
        "case": "製造ラインで部品の遅延が発生。生産統制の仕組みがあったため、すぐに後工程にアラートが出て、段取り替えを行い損害を最小化した。"
    },
    # 経済学 - 比喩なし用語
    "標的市場の設定": {
        "def": "セグメンテーションで分けた市場の中から、自社が狙うべきターゲットを選ぶことです。",
        "metaphor": "「釣りの場所選び」。川・湖・海・池（市場細分化）の中から、自分の道具と腕前で一番釣れそうな池（ターゲット）を選んで竿を下ろすイメージです。",
        "case": "全国展開を目指したIT会社が、「まず地方の中小製造業」に絞ってアプローチし、そのターゲットで実績を積んだ後に横展開に成功した。"
    },
    "需要価格設定法": {
        "def": "顧客がどれくらいの価格なら買ってくれるかという需要側の視点で価格を決める方法です。",
        "metaphor": "「オークションの落札価格」。売る側ではなく、買う側が「この値段なら欲しい」と思う最大金額で価格が決まるイメージです。原価は関係ありません。",
        "case": "高機能な農業用ドローンのメーカーが、農家がどれくらいの節約効果を感じるかを調査し、その「感じる価値」から逆算して価格を設定し、高い利益率を確保した。"
    },
    "日本経済における中小企業の存在": {
        "def": "日本の企業数の99%以上、雇用の約70%を占める、経済の根幹をなす存在です。",
        "metaphor": "「森の生態系」。巨大な木（大企業）が目立つが、実際には無数の草や低木（中小企業）が土を作り、水分を保ち、生態系全体を支えているようなものです。",
        "case": "大企業1社が撤退しても地域経済が維持されるのは、多数の中小企業が多様な産業・雇用を支えているためです。"
    },
    "マーケティング・ミックス（4P）": {
        "def": "Product（製品）、Price（価格）、Place（流通）、Promotion（促進）の4つの要素で構成されるマーケティング戦略の枠組みです。",
        "metaphor": "「料理のレシピ」。食材（製品）、値段の付け方（価格）、どこで売るか（流通）、どう宣伝するか（プロモーション）を組み合わせて、最高の料理（マーケティング）を完成させます。",
        "case": "中小の食品メーカーが、高品質な素材（Product）を使い、プレミアム価格（Price）で、デパートの食品売り場（Place）に絞り、試食販売（Promotion）で認知を広げて成功した。"
    },
    # 経営情報システム - 比喩なし用語
    "システム開発ライフサイクル": {
        "def": "ITシステムの企画・要件定義から設計、開発、テスト、運用、廃棄まで一連の工程です。",
        "metaphor": "「家の建築プロセス」。土地探し（企画）→設計図（要件定義・設計）→建築（開発）→完成検査（テスト）→居住（運用）→建て替え（廃棄）という一生です。",
        "case": "SDLCの各フェーズでレビューを入れることで、完成直前に「仕様が違う」という大きな手戻りを防ぎ、プロジェクトを納期通りに完了させた。"
    },
    "セキュリティの3要素 (CIA)": {
        "def": "機密性（Confidentiality）・完全性（Integrity）・可用性（Availability）の3つの情報セキュリティの基本要件です。",
        "metaphor": "「金庫の3条件」。①見てはいけない人には見せない（機密性）、②中身を誰かが勝手に書き換えていない（完全性）、③必要なときに必ず開けられる（可用性）の3つが揃って信頼できる金庫になります。",
        "case": "病院の電子カルテシステムは、患者以外には見せない（機密性）、データを改ざんさせない（完全性）、緊急時でも必ず参照できる（可用性）の3つすべてが必須です。"
    },
    "ネットワーク上の脅威と防御": {
        "def": "マルウェア・フィッシング・DoS攻撃などの脅威と、ファイアウォール・暗号化などの防御手段の総称です。",
        "metaphor": "「城の防衛」。城に攻め込む敵（ハッカー・マルウェア）が多様な方法（フィッシング・DoS攻撃）を使ってくるのに対し、堀（ファイアウォール）・門番（認証）・暗号（暗号化）で守るイメージです。",
        "case": "取引先を装ったフィッシングメールで従業員が不正なリンクをクリックし、情報漏洩が発生。その後、多要素認証と従業員教育を導入して再発を防いだ。"
    }
}

def apply_enrichment_to_all_files():
    json_files = glob.glob("/Users/tangemasashi/Documents/app/中小企業診断士/q_*.json")
    
    total_fixed = 0
    
    for file_path in sorted(json_files):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            file_changed = False
            for q in data:
                if not isinstance(q, dict):
                    continue
                
                terms = q.get('terms', {})
                if not isinstance(terms, dict):
                    continue
                
                for term_name, term_info in terms.items():
                    if not isinstance(term_info, dict):
                        continue
                    
                    # Apply enrichment if this term needs a metaphor
                    if term_name in ENRICHMENT:
                        enriched = ENRICHMENT[term_name]
                        changed = False
                        
                        if not term_info.get('metaphor') or PLACEHOLDER in term_info.get('metaphor', ''):
                            term_info['metaphor'] = enriched['metaphor']
                            changed = True
                        if not term_info.get('case') or PLACEHOLDER in term_info.get('case', ''):
                            term_info['case'] = enriched['case']
                            changed = True
                        if not term_info.get('def') or PLACEHOLDER in term_info.get('def', ''):
                            term_info['def'] = enriched['def']
                            changed = True
                        
                        if changed:
                            total_fixed += 1
                            file_changed = True
                
                # Fix question text that still has placeholder
                if PLACEHOLDER in q.get('text', ''):
                    # Use the first term's metaphor as text hint
                    for term_name, term_info in terms.items():
                        if isinstance(term_info, dict) and term_info.get('metaphor'):
                            hint = term_info['metaphor'][:80] + '...'
                            q['text'] = q['text'].replace(PLACEHOLDER, hint)
                            file_changed = True
                            break
                    else:
                        # Fallback
                        q['text'] = q['text'].replace(PLACEHOLDER, 'この概念')
                        file_changed = True
                
                # Fix 'why' field that still has placeholder
                if PLACEHOLDER in q.get('why', ''):
                    q['why'] = q['why'].replace(PLACEHOLDER, '')
                    # Remove empty metaphor sections
                    import re
                    q['why'] = re.sub(r'【身近な比喩】\s*\n\s*\n', '\n', q['why'])
                    q['why'] = re.sub(r'\n{3,}', '\n\n', q['why'])
                    file_changed = True
                    total_fixed += 1
            
            if file_changed:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                print(f"  Fixed: {os.path.basename(file_path)}")
                
        except Exception as e:
            print(f"  Error: {file_path}: {e}")
    
    print(f"\nDone. Total issues fixed: {total_fixed}")

if __name__ == "__main__":
    apply_enrichment_to_all_files()
