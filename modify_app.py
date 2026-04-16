import re

with open('shindanshi_study_app.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. 絵文字の削除
emoji_pattern = re.compile(
    "[\U0001f600-\U0001f64f\U0001f300-\U0001f5ff\U0001f680-\U0001f6ff\U0001f700-\U0001f77f\U0001f780-\U0001f7ff\U0001f800-\U0001f8ff\U0001f900-\U0001f9ff\U0001fa00-\U0001faff\u2600-\u26ff\u2700-\u27bf\u2300-\u23ff\u2b50\u2b06\u2934\u2935\u25b6\u25c0\u21aa\u21a9\u2194\u2195\u2190\u2192\u2191\u2193\u21c4\u21c6]+",
    re.UNICODE)
html = emoji_pattern.sub('', html)

# fix spaces left behind
html = html.replace('  ', ' ')
html = html.replace('> ', '>')
html = html.replace(' <', '<')
# specific hardcoded icon maps
html = html.replace('const subjectIcons = {\n  "企業経営理論": "", "財務・会計": "", "運営管理": "",\n  "経済学": "", "経営法務": "", "経営情報システム": "",\n  "中小企業政策": ""\n};', 'const subjectIcons = {};')

# 2. Add Analysis Tab HTML
nav_html = """
    <button class="nav-item" id="navAnalysis" onclick="showAnalysis()">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/></svg>
      <span class="nav-label">分析</span>
    </button>
  </div>
"""
if 'id="navAnalysis"' not in html:
    html = html.replace('  </div>\n</div>\n\n<script>', nav_html + '</div>\n\n<script>')

analysis_screen_html = """
  <!-- Analysis Screen -->
  <div id="analysisScreen" class="hidden" style="padding: 20px; padding-bottom: 80px;">
    <h2 style="font-size:18px; font-weight:700; color:var(--primary-dark); margin-bottom:20px; border-bottom:2px solid var(--primary-light); padding-bottom:8px;">学習データ分析</h2>
    
    <div style="background:#fff; border-radius:12px; padding:16px; box-shadow:0 2px 8px rgba(0,0,0,0.05); margin-bottom:20px;">
      <h3 style="font-size:14px; color:var(--text-muted); margin-bottom:10px;">総チャレンジ回数</h3>
      <div style="font-size:32px; font-weight:800; color:var(--primary);" id="analysisTotalPlayed">0<span style="font-size:16px; color:var(--text-muted); font-weight:500;"> 回</span></div>
    </div>
    
    <div style="background:#fff; border-radius:12px; padding:16px; box-shadow:0 2px 8px rgba(0,0,0,0.05); margin-bottom:20px;">
      <h3 style="font-size:14px; color:var(--text-muted); margin-bottom:16px;">科目別正答率</h3>
      <div id="analysisBars" style="display:flex; flex-direction:column; gap:12px;"></div>
    </div>
  </div>
"""
if 'id="analysisScreen"' not in html:
    html = html.replace('<!-- Loading Screen -->', analysis_screen_html + '\n  <!-- Loading Screen -->')

# 3. Add JS for Auto-Linking all terms and Analysis tracking
js_inject = """
// ===== Terms Auto-Linking =====
function highlightTerms(inputText) {
  if (!inputText) return '';
  let res = inputText;
  // Sort by length descending to match longest terms first
  const sortedTerms = concreteExamples.map(e => e.term).sort((a,b) => b.length - a.length);
  const matchedTerms = new Set();

  sortedTerms.forEach(term => {
    // Avoid double matching or matching inside HTML tags
    const escapedTerm = term.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&');
    const regex = new RegExp(`(?<!<[^>]*)(?<!>[^<]*)(${escapedTerm})`, 'g');
    if (regex.test(res)) {
      matchedTerms.add(term);
      res = res.replace(regex, `<span class="term-hl" onclick="showTermPopup('${term.replace(/'/g,"\\\\'")}')">$1</span>`);
    }
  });
  return { html: res, matched: Array.from(matchedTerms) };
}

let sessionHistory = JSON.parse(localStorage.getItem('sme_history') || '[]');

function showAnalysis() {
  currentScreen = 'analysis';
  document.getElementById('homeScreen').classList.add('hidden');
  document.getElementById('quizScreen').classList.add('hidden');
  document.getElementById('analysisScreen').classList.remove('hidden');
  document.getElementById('progressWrap').style.display = 'none';
  document.getElementById('headerTitle').textContent = '診断士マスター';
  document.getElementById('headerCounter').textContent = '';
  
  setActiveNav('navAnalysis');

  // Calculate stats
  document.getElementById('analysisTotalPlayed').textContent = sessionHistory.length;
  
  const subjStats = {};
  sessionHistory.forEach(h => {
    if(!subjStats[h.subject]) subjStats[h.subject] = {total:0, correct:0};
    subjStats[h.subject].total += h.total;
    subjStats[h.subject].correct += h.correct;
  });

  const barsContainer = document.getElementById('analysisBars');
  let barsHtml = '';
  Object.keys(subjStats).forEach(s => {
    const pct = Math.round((subjStats[s].correct / subjStats[s].total) * 100) || 0;
    barsHtml += `
      <div>
        <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px; font-weight:600;">
          <span style="color:var(--text);">${s}</span>
          <span style="${pct < 60 ? 'color:#E17055;' : 'color:var(--primary);'}">${pct}%</span>
        </div>
        <div style="height:8px; background:var(--bg); border-radius:4px; overflow:hidden;">
          <div style="height:100%; width:${pct}%; background:${pct < 60 ? '#E17055' : 'var(--primary)'}; transition:width 0.5s;"></div>
        </div>
      </div>
    `;
  });
  if(Object.keys(subjStats).length === 0) barsHtml = '<div style="font-size:13px; color:var(--text-muted);">まだプレイ履歴がありません</div>';
  barsContainer.innerHTML = barsHtml;
}

// Track history on completion
const origRestartQuiz = restartQuiz;
const origGoHome = goHome;

"""

with open('shindanshi_study_app_modified.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Processed basic HTML removal.")
