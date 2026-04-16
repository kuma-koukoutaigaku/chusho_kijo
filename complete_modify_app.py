import re

with open('shindanshi_study_app_modified.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Make question text highlight with new function
old_qtext_logic = """  // Question text with term highlights
  let text = currentQ.text;
  if (currentQ.terms) {
    Object.keys(currentQ.terms).forEach(term => {
      // まず【】があれば消す
      text = text.replace(new RegExp(`【${term}】`, 'g'), term);
      // 単語そのものをハイライト
      const escapedTerm = term.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&');
      // HTMLタグの中を置換しない簡単なハック（この要件ならこれでも大抵動く）
      const regex = new RegExp(`(?<!<[^>]*)(${escapedTerm})`, 'g');
      text = text.replace(regex, `<span class="term-hl" onclick="showTermPopup('${term.replace(/'/g,"\\\\'")}')">$1</span>`);
    });
  }
  document.getElementById('qText').innerHTML = text;"""

new_qtext_logic = """  // Question text with term highlights
  let text = currentQ.text;
  // 【】があれば消す
  text = text.replace(/【/g, '').replace(/】/g, '');
  const res = highlightTerms(text);
  document.getElementById('qText').innerHTML = res.html;
  currentQ.matchedTermsSet = new Set(res.matched);"""

html = html.replace(old_qtext_logic, new_qtext_logic)

# Make choices highlight
old_choices_logic = """  // Choices
  const labels = ['A','B','C','D','E'];
  document.getElementById('choices').innerHTML = currentQ.choices.map((c, i) =>
    `<button class="choice-btn" onclick="selectChoice(${i})">
      <span class="choice-label">${labels[i]}</span>
      <span>${c}</span>
    </button>`
  ).join('');"""

new_choices_logic = """  // Choices
  const labels = ['A','B','C','D','E'];
  document.getElementById('choices').innerHTML = currentQ.choices.map((c, i) => {
    let cleanC = c.replace(/【/g, '').replace(/】/g, '');
    let resC = highlightTerms(cleanC);
    resC.matched.forEach(t => currentQ.matchedTermsSet.add(t));
    return `<button class="choice-btn" onclick="selectChoice(${i})">
      <span class="choice-label">${labels[i]}</span>
      <span style="flex:1;text-align:left;">${resC.html}</span>
    </button>`;
  }).join('');"""

html = html.replace(old_choices_logic, new_choices_logic)

# Explain logic: also highlight explainText and aggregate examples
old_explain = """  // Show explanation
  if (currentQ.why) {
    document.getElementById('explainText').textContent = currentQ.why;
    
    // === NEW: 関連用語の具体例をすべて解説の下に展開表示 ===
    let examplesHtml = '';
    if (currentQ.terms) {
      Object.keys(currentQ.terms).forEach(term => {"""

new_explain = """  // Show explanation
  if (currentQ.why) {
    let cleanWhy = currentQ.why.replace(/【/g, '').replace(/】/g, '');
    let resW = highlightTerms(cleanWhy);
    document.getElementById('explainText').innerHTML = resW.html;
    resW.matched.forEach(t => currentQ.matchedTermsSet.add(t));
    
    // === NEW: 関連用語の具体例をすべて解説の下に展開表示 ===
    let examplesHtml = '';
    if (currentQ.matchedTermsSet && currentQ.matchedTermsSet.size > 0) {
      Array.from(currentQ.matchedTermsSet).forEach(term => {"""

html = html.replace(old_explain, new_explain)

# And close the array iteration correctly if necessary
# Because we replaced `Object.keys(currentQ.terms).forEach` with `Array.from(currentQ.matchedTermsSet).forEach`, the rest of the code is unchanged and matches!

# History recording in showResult
old_result = """    document.getElementById('statPct').textContent = Math.round((statCorrect/filteredQ.length)*100) + '%';
  }
}"""
new_result = """    const pct = Math.round((statCorrect/filteredQ.length)*100);
    document.getElementById('statPct').textContent = pct + '%';
    
    // Record history
    sessionHistory.push({
        date: new Date().toISOString().split('T')[0],
        subject: currentSubject,
        total: filteredQ.length,
        correct: statCorrect
    });
    localStorage.setItem('sme_history', JSON.stringify(sessionHistory));
  }
}"""
html = html.replace(old_result, new_result)

# Hide analysisScreen on renderHome
html = html.replace("document.getElementById('quizScreen').classList.add('hidden');", "document.getElementById('quizScreen').classList.add('hidden');\n  const a = document.getElementById('analysisScreen'); if(a) a.classList.add('hidden');")
# Same for showQuestion
html = html.replace("document.getElementById('resultCard').classList.remove('show');", "document.getElementById('resultCard').classList.remove('show');\n  const a = document.getElementById('analysisScreen'); if(a) a.classList.add('hidden');")

with open('shindanshi_study_app.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("HTML logic updated.")
