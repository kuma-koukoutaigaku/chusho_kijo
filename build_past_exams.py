import os
import json
import re
import time
import requests
from bs4 import BeautifulSoup

try:
    import google.generativeai as genai
except ImportError:
    print("google-generativeai がインストールされていません。")
    print("実行前にターミナルで以下を実行してください: pip install google-generativeai")
    exit(1)

# ==========================================
# 設定（ここを使用環境に合わせて変更します）
# ==========================================
# Gemini APIキー。環境変数から取得するか、直接記述してください
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "ここにあなたのGEMINI_API_KEYを貼り付けてください")

# 今回取り込む過去問の属性
TARGET_SUBJECT = "企業経営理論"
TARGET_YEAR = "令和5年度"
TARGET_SECTION = "オリジナル過去問改変"

# 抽出したいWebサイトのURLリスト（ここに過去問サイトの解説ページURL等を入れます）
# または、ローカルの `input_raw.txt` に過去問のテキストをコピペして実行することも可能です。
URLS_TO_FETCH = [
    # 例: "https://example.com/questions/1"
]

# ==========================================
# AI プロンプト設定
# ==========================================
SYSTEM_PROMPT = f"""
あなたは中小企業診断士試験の最高峰の問題作成専門家です。
投げられた過去問の【生テキスト（問題文・選択肢・解答・解説など）】を解析し、以下の厳格なJSONフォーマットに変換してください。

【厳守ルール】
1. アプリの仕様上、図表やグラフの画像は使えません。もし元の過去問に図表がある場合は、AIの力で「文章や表組み(テキスト)」だけで解けるように問題を最適化・改変してください。どうしても表現不可能な画像必須問題はスキップし、出力リストに含めないでください。
2. 選択肢は必ず4つ。本試験レベルの紛らわしいダミー選択肢を維持、または補強してください。
3. すべての選択肢の内容を検証し、正解の理由と【他の選択肢がなぜ誤りか】を「why」フィールドに詳細に記述してください。
4. 問題に登場する重要な専門用語（1〜4つ）を抽出し、「terms」フィールドに簡潔な定義（30〜80文字）とともに登録してください。
5. 出力は純粋なJSON配列(`[...]`)のみとしてください。Markdownのバッククォート(```json等)は出力しないでください。

【出力JSONフォーマット】
[
  {{
    "id": "自動付与します（空白で可）",
    "subject": "{TARGET_SUBJECT}",
    "section": "{TARGET_SECTION}",
    "year": "{TARGET_YEAR}",
    "text": "問題文をここに書く（図表を文章表現に最適化したもの）",
    "choices": ["選択肢A", "選択肢B", "選択肢C", "選択肢D"],
    "correct": 0,
    "why": "正解の理由と他の選択肢が誤りの理由の詳細な解説",
    "terms": {{
      "用語名1": "用語の定義（30〜80文字）",
      "用語名2": "用語の定義（30〜80文字）"
    }}
  }}
]
"""

def extract_text_from_url(url):
    """Webサイトからテキストを抽出する"""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        # 意味のないスクリプトやスタイルを除外
        for script in soup(["script", "style", "header", "footer", "nav"]):
            script.extract()
        text = soup.get_text(separator='\n', strip=True)
        return text
    except Exception as e:
        print(f"URL取得エラー ({url}): {e}")
        return ""

def generate_json_with_gemini(raw_text):
    """Gemini APIを呼び出してテキストを高品質JSONに変換する"""
    genai.configure(api_key=GEMINI_API_KEY)
    
    # Gemini 1.5 Pro または Flash を使用（長文と高度な論理推論に優れる）
    model = genai.GenerativeModel('gemini-1.5-pro')
    
    prompt = f"以下のテキストデータを解析し、指示された通りにJSON配列を出力してください。\n\n【入力データ】\n{raw_text}"
    
    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.2, # 創造性より正確性を重視
                # response_mime_type="application/json", # 最新SDK対応なら使用推奨
            ),
            # system_instruction パラメータがサポートされている場合は使用
        )
        
        # 応答から JSON 文字列を抽出 (バッククォートの除去など)
        result_text = response.text.strip()
        result_text = re.sub(r'^```json\s*', '', result_text)
        result_text = re.sub(r'^```\s*', '', result_text)
        result_text = re.sub(r'\s*```$', '', result_text)
        
        return json.loads(result_text)
    
    except Exception as e:
        print(f"Gemini API 変換エラー: {e}")
        if hasattr(response, 'text'):
            print(f"APIからの生の応答: {response.text}")
        return None

def main():
    if GEMINI_API_KEY == "ここにあなたのGEMINI_API_KEYを貼り付けてください":
        print("エラー: スクリプト内の GEMINI_API_KEY が設定されていません。")
        return

    all_generated_questions = []
    
    # 1. URLリストから取得
    for url in URLS_TO_FETCH:
        print(f"URLからテキストを取得中: {url}")
        text = extract_text_from_url(url)
        if text:
            print("GeminiによるAI解析とJSON生成を開始...")
            questions = generate_json_with_gemini(SYSTEM_PROMPT + "\n\n" + text)
            if questions and isinstance(questions, list):
                all_generated_questions.extend(questions)
            time.sleep(3) # APIレートリミット対策
            
    # 2. ローカルファイル input_raw.txt から取得（クリップボードから貼った過去問など）
    if os.path.exists('input_raw.txt'):
        with open('input_raw.txt', 'r', encoding='utf-8') as f:
            local_text = f.read().strip()
            
        if local_text:
            print("ローカルファイル (input_raw.txt) からのテキスト解析を開始...")
            # 長すぎる場合は分割が必要ですが、今回は一括で送信
            questions = generate_json_with_gemini(SYSTEM_PROMPT + "\n\n" + local_text)
            if questions and isinstance(questions, list):
                all_generated_questions.extend(questions)
    
    if not all_generated_questions:
        print("有効な問題が生成されませんでした。URLリストを確認するか、input_raw.txt に過去問のテキストを貼り付けてください。")
        return

    # IDの付与と保存
    output_filename = f"generated_past_exams_{int(time.time())}.json"
    
    for i, q in enumerate(all_generated_questions):
        q["id"] = f"past_auto_{int(time.time())}_{i}"
        
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(all_generated_questions, f, ensure_ascii=False, indent=2)
        
    print(f"\n✅ 完了！合計 {len(all_generated_questions)} 問の超高品質JSONデータが {output_filename} に保存されました。")
    print("このファイルの内容をコピーして、アプリの『同期』画面から貼り付けて追加してください。")

if __name__ == "__main__":
    main()
