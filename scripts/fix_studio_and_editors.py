#!/usr/bin/env python3
import re
import sys
import shutil

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Loaded index.html: {len(html)} bytes")

    # 1. Add CSS rule so all sub-editor modals stack on top of #studioModal (z-index: 3500)
    z_index_fix = """
    /* Ensure sub-editor modals and manager sheets float above StudioModal */
    #wheelEditorModal,
    #alchManagerModal,
    #meteorEditorModal,
    #codebreakerEditorModal,
    #tttEditorModal,
    #fbEditorModal,
    #mbxEditorModal,
    #teamEditModal,
    #challengeModal {
      z-index: 3500 !important;
    }
"""
    if "#wheelEditorModal" not in html or "z-index: 3500 !important" not in html:
        css_anchor = ".modal-backdrop {"
        idx_css = html.find(css_anchor)
        if idx_css != -1:
            html = html[:idx_css] + z_index_fix + "\n    " + html[idx_css:]
            print("Added sub-editor modal z-index: 3500 stacking fix.")

    # 2. Add window aliases for CodebreakerMod and LinguisticEvaluator
    alias_fix = """
window.CodebreakerMod = CyberCodebreakerMod;
window.CyberCodebreakerMod = CyberCodebreakerMod;
if (typeof LinguisticEvaluator !== "undefined") window.LinguisticEvaluator = LinguisticEvaluator;
"""
    if "window.CodebreakerMod = CyberCodebreakerMod;" not in html:
        anchor_win = "window.CyberCodebreakerMod = CyberCodebreakerMod;"
        if anchor_win in html:
            html = html.replace(anchor_win, anchor_win + "\nwindow.CodebreakerMod = CyberCodebreakerMod;\nif (typeof LinguisticEvaluator !== 'undefined') window.LinguisticEvaluator = LinguisticEvaluator;")
            print("Added window.CodebreakerMod and window.LinguisticEvaluator aliases.")

    # 3. Update StudioUI to fully support all 14 tabs and provide inline editors
    studio_start = html.find("const StudioUI = (function() {")
    if studio_start == -1:
        print("Error: Could not find StudioUI start!")
        sys.exit(1)

    studio_end = html.find("})();", studio_start)
    if studio_end == -1:
        print("Error: Could not find StudioUI end!")
        sys.exit(1)

    new_studio_ui = """const StudioUI = (function() {
  let currentTab = "branding";
  let vocabSearchQuery = "";

  const ALL_TABS = [
    "branding", "questions", "bamboozle", "vocab", "syntax", "wheel",
    "attendance", "piq", "pyexam", "meteor", "ttt", "football", "codebreaker", "backup"
  ];

  function switchTab(tab) {
    if (!tab) tab = "branding";
    tab = tab.toLowerCase();
    if (tab === "tictactoe") tab = "ttt";
    currentTab = tab;

    // Toggle active tab highlight
    ALL_TABS.forEach(t => {
      const btnId = "tabBtn" + t.charAt(0).toUpperCase() + t.slice(1);
      const btn = document.getElementById(btnId);
      if (btn) {
        btn.classList.toggle("btn-cyan", t === currentTab);
      }
    });

    renderTab();
  }

  function bulkImportVocab() {
    const raw = document.getElementById("bulkVocabTextarea")?.value || "";
    const deck = document.getElementById("bulkVocabDeck")?.value || "B2_C1";
    if (!raw.trim()) {
      alert("Please paste lines in format: word | definition | example sentence");
      return;
    }
    const lines = raw.split("\\n").filter(l => l.trim().length > 0);
    let added = 0;
    lines.forEach(line => {
      const parts = line.split("|").map(s => s.trim());
      if (parts.length >= 2) {
        const word = parts[0];
        const definition = parts[1];
        const example = parts[2] || `Can you use ${LinguisticEvaluator.stripParenthetical(word)} in a sentence?`;
        const cleanW = LinguisticEvaluator.stripParenthetical(word);
        const exampleBlank = parts[3] || example.replace(new RegExp(cleanW, "gi"), "___");
        App.state.vocabBank.unshift({ word, deck, definition, example, exampleBlank, active: true });
        added++;
      }
    });
    App.saveState();
    renderTab();
    App.showToast(`✨ Imported ${added} vocabulary words!`);
  }

  function renderTab() {
    const box = document.getElementById("studioContentArea");
    if (!box) return;
    const c = App.state.config;

    // 1. BRANDING & SENSORY FX
    if (currentTab === "branding") {
      box.innerHTML = `
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px;">
          <div class="glass-panel" style="padding:16px;">
            <h4 style="color:var(--neon-cyan); margin-bottom:8px;">🏷️ Titles, Emojis &amp; Tile Counts</h4>
            <label style="font-size:0.75rem; color:var(--text-dim);">App Emoji</label>
            <input class="studio-input" value="${escapeHtml(c.appEmoji)}" oninput="App.state.config.appEmoji=this.value; App.applyConfigToDOM(); App.saveState();">
            <label style="font-size:0.75rem; color:var(--text-dim); display:block; margin-top:8px;">Main Title</label>
            <input class="studio-input" value="${escapeHtml(c.appTitle)}" oninput="App.state.config.appTitle=this.value; App.applyConfigToDOM(); App.saveState();">
            <label style="font-size:0.75rem; color:var(--text-dim); display:block; margin-top:8px;">Subtitle</label>
            <input class="studio-input" value="${escapeHtml(c.appSubtitle)}" oninput="App.state.config.appSubtitle=this.value; App.applyConfigToDOM(); App.saveState();">
            <label style="font-size:0.75rem; color:var(--text-dim); display:block; margin-top:8px;">Bamboozle Active Tile Count (5 - 40)</label>
            <input type="number" min="5" max="40" class="studio-input" value="${c.bamboozleTileCount}" onchange="BamboozleMod.setTileCount(this.value)">
          </div>
          <div class="glass-panel" style="padding:16px; display:flex; flex-direction:column; gap:8px;">
            <h4 style="color:var(--neon-pink);">✨ Sensory Effects &amp; Animation Toggles</h4>
            ${renderToggle("starfield", "🌌 Drifting Starfield", c.fx.starfield)}
            ${renderToggle("meteors", "☄️ Shooting Meteors", c.fx.meteors)}
            ${renderToggle("nebula", "🔮 Cosmic Nebula Blobs", c.fx.nebula)}
            ${renderToggle("glassBlur", "💎 Heavy Glassmorphism Blur", c.fx.glassBlur)}
            ${renderToggle("screenShake", "💥 2px Screen Shake &amp; Crimson Vignette", c.fx.screenShake)}
            ${renderToggle("confetti", "🎉 90-Particle Confetti &amp; Holo Glint", c.fx.confetti)}
          </div>
        </div>
        <div class="glass-panel" style="padding:16px; margin-top:14px;">
          <h4 style="color:var(--gold); margin-bottom:10px;">🚪 Lobby Cards Editor (${c.lobbyCards.length} Registered Modules)</h4>
          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:10px;">
            ${c.lobbyCards.map((card, i) => `
              <div style="padding:10px; background:rgba(255,255,255,0.03); border-radius:12px;">
                <div style="display:flex; gap:6px; margin-bottom:6px;">
                  <input class="studio-input" style="width:60px; text-align:center;" value="${escapeHtml(card.emoji)}" oninput="App.state.config.lobbyCards[${i}].emoji=this.value; App.renderLobbyCards(); App.saveState();">
                  <input class="studio-input" value="${escapeHtml(card.title)}" oninput="App.state.config.lobbyCards[${i}].title=this.value; App.renderLobbyCards(); App.saveState();">
                </div>
                <input class="studio-input" style="font-size:0.78rem;" value="${escapeHtml(card.desc)}" oninput="App.state.config.lobbyCards[${i}].desc=this.value; App.renderLobbyCards(); App.saveState();">
              </div>
            `).join("")}
          </div>
        </div>
      `;
    }

    // 2. ARENA QUESTION BANK
    else if (currentTab === "questions") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; align-items:center;">
          <h4>🧠 Arena Question Bank (${App.state.arenaBank.length} Prompts)</h4>
          <button class="btn-tactile btn-green" onclick="App.state.arenaBank.unshift({id:'esl_'+Date.now(), domain:'ESL', type:'fill', category:'ESL · Custom', difficulty:'Medium', points:20, timeLimit:20, question:'New prompt...', answer:'answer'}); StudioUI.renderTab(); App.saveState();">➕ Add Question</button>
        </div>
        ${App.state.arenaBank.map((q, i) => `
          <div style="display:grid; grid-template-columns:1fr 1fr auto; gap:8px; margin-bottom:8px; padding:10px; background:rgba(255,255,255,0.03); border-radius:12px;">
            <textarea class="studio-input" rows="2" oninput="App.state.arenaBank[${i}].question=this.value; App.saveState();">${escapeHtml(q.question)}</textarea>
            <div>
              <div style="display:flex; gap:6px; margin-bottom:4px;">
                <select class="studio-input" onchange="App.state.arenaBank[${i}].type=this.value; App.saveState();">
                  <option value="mc" ${q.type==="mc"?"selected":""}>Multiple Choice</option>
                  <option value="fill" ${q.type==="fill"?"selected":""}>Fill / Typing</option>
                  <option value="scramble" ${q.type==="scramble"?"selected":""}>Scramble</option>
                  <option value="error" ${q.type==="error"?"selected":""}>Error Detection</option>
                </select>
                <input class="studio-input" value="${escapeHtml(q.category)}" oninput="App.state.arenaBank[${i}].category=this.value; App.saveState();">
              </div>
              <input class="studio-input" value="${escapeHtml(q.answer || "")}" oninput="App.state.arenaBank[${i}].answer=this.value; App.saveState();">
            </div>
            <button class="btn-tactile btn-red" onclick="App.state.arenaBank.splice(${i},1); StudioUI.renderTab(); App.saveState();">🗑️</button>
          </div>
        `).join("")}
      `;
    }

    // 3. BAMBOOZLE TILES
    else if (currentTab === "bamboozle") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; align-items:center;">
          <h4>🛸 Bamboozle Tiles (${App.state.bamboozleTiles.length})</h4>
          <button class="btn-tactile btn-green" onclick="const maxId=App.state.bamboozleTiles.filter(t=>!t.golden).reduce((m,t)=>Math.max(m,t.id||0),0); App.state.bamboozleTiles.push({id:maxId+1, type:'question', golden:false, points:10, timeLimit:10, question:'New Tile?', answer:'Answer'}); StudioUI.renderTab(); App.saveState();">➕ Add Tile</button>
        </div>
        ${App.state.bamboozleTiles.map((t, i) => `
          <div style="display:grid; grid-template-columns:80px 1fr 1fr auto; gap:8px; margin-bottom:6px; align-items:center;">
            <span style="font-weight:800; color:${t.golden?"var(--gold)":"var(--neon-cyan)"};">${t.golden?"★ Gold":"#"+t.id}</span>
            <textarea class="studio-input" rows="2" oninput="if(App.state.bamboozleTiles[${i}].type==='powerup') App.state.bamboozleTiles[${i}].title=this.value; else App.state.bamboozleTiles[${i}].question=this.value; App.saveState();">${escapeHtml(t.question || t.title || "")}</textarea>
            <textarea class="studio-input" rows="2" oninput="if(App.state.bamboozleTiles[${i}].type==='powerup') App.state.bamboozleTiles[${i}].instruction=this.value; else App.state.bamboozleTiles[${i}].answer=this.value; App.saveState();">${escapeHtml(t.answer || t.instruction || "")}</textarea>
            <button class="btn-tactile btn-red" onclick="App.state.bamboozleTiles.splice(${i},1); StudioUI.renderTab(); App.saveState();">🗑️</button>
          </div>
        `).join("")}
      `;
    }

    // 4. VOCABULARY & BULK PASTE
    else if (currentTab === "vocab") {
      const filteredVocab = App.state.vocabBank.filter(w => {
        if (!vocabSearchQuery.trim()) return true;
        const q = vocabSearchQuery.toLowerCase();
        return w.word.toLowerCase().includes(q) || (w.definition || "").toLowerCase().includes(q);
      });
      box.innerHTML = `
        <div class="glass-panel" style="padding:14px; margin-bottom:14px;">
          <h4 style="color:var(--gold); margin-bottom:6px;">📋 Quick Bulk Paste Parser (Auto-Generates Cloze Blanks)</h4>
          <p style="font-size:0.76rem; color:var(--text-dim); margin-bottom:8px;">Paste lines formatted as: <code>word | definition | example sentence</code></p>
          <textarea id="bulkVocabTextarea" class="studio-input" rows="3" placeholder="ephemeral | Lasting for a very short time. | Fashion trends are often ephemeral."></textarea>
          <div style="display:flex; gap:10px; margin-top:8px; align-items:center;">
            <select id="bulkVocabDeck" class="studio-input" style="width:180px;">
              <option value="B2_C1">Deck: Academic (B2-C1)</option>
              <option value="IDIOMS">Deck: Idioms &amp; Phrases</option>
              <option value="A1_VISUAL">Deck: Visual / Young (A1)</option>
            </select>
            <button class="btn-tactile btn-gold" onclick="StudioUI.bulkImportVocab()">⚡ Parse &amp; Import Lines</button>
          </div>
        </div>

        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:10px;">
          <h4>📚 Vocab Bank (${filteredVocab.length} / ${App.state.vocabBank.length})</h4>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <input type="text" class="studio-input" style="width:210px;" placeholder="🔎 Search wordbank..." value="${escapeHtml(vocabSearchQuery)}" oninput="StudioUI.setVocabSearch(this.value)">
            <button class="btn-tactile btn-green" onclick="App.state.vocabBank.unshift({word:'new word', deck:'B2_C1', definition:'Meaning', example:'Example sentence.', exampleBlank:'___ sentence.', active:true}); StudioUI.renderTab(); App.saveState();">➕ Add 1 Word</button>
          </div>
        </div>
        ${filteredVocab.slice(0, 80).map((w) => {
          const realIdx = App.state.vocabBank.indexOf(w);
          return `
            <div class="vocab-word-row ${w.active === false ? "crossed-out" : ""}">
              <input class="studio-input" style="max-width:170px;" value="${escapeHtml(w.word || "")}" oninput="App.state.vocabBank[${realIdx}].word=this.value; App.saveState();">
              <input class="studio-input" style="flex:1;" value="${escapeHtml(w.definition || "")}" oninput="App.state.vocabBank[${realIdx}].definition=this.value; App.saveState();">
              <button class="btn-tactile ${w.active===false?"btn-green":"btn-red"}" onclick="App.state.vocabBank[${realIdx}].active=(App.state.vocabBank[${realIdx}].active===false); StudioUI.renderTab(); App.saveState();">${w.active===false?"↩ Restore":"✂️ Cross Out"}</button>
              <button class="btn-tactile btn-red" onclick="App.state.vocabBank.splice(${realIdx},1); StudioUI.renderTab(); App.saveState();">🗑️</button>
            </div>
          `;
        }).join("")}
      `;
    }

    // 5. SYNTAX ALCHEMIST
    else if (currentTab === "syntax") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>🧬 Syntax Alchemist Transformation Manager</h4>
          <div style="display:flex; gap:8px;">
            <button class="btn-tactile btn-cyan" onclick="SyntaxAlchemistMod.openManagerModal()">✏️ Open Questions Manager Modal</button>
            <button class="btn-tactile btn-red" onclick="SyntaxAlchemistMod.resetDefaults()">↺ Reset Presets</button>
          </div>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">The interactive question manager allows you to configure base sentences, mutated transformation targets, task badges, and tokens.</p>
          <button class="btn-tactile btn-green" style="padding:12px 20px; font-size:0.95rem;" onclick="SyntaxAlchemistMod.openManagerModal()">🚀 Launch Full Syntax Manager</button>
        </div>
      `;
    }

    // 6. WHEEL & DICE
    else if (currentTab === "wheel") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>🎡 Wheel of Fortune &amp; Neon 3D Dice Customizer</h4>
          <div style="display:flex; gap:8px;">
            <button class="btn-tactile btn-gold" onclick="WheelAndDiceMod.openSectorEditor()">✏️ Edit Wheel Sectors Modal</button>
            <button class="btn-tactile btn-red" onclick="WheelAndDiceMod.restoreDefaultSectors()">↺ Defaults</button>
          </div>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">Customize sector slice points, neon colors, challenge triggers, turn swaps, and multiplier bonuses.</p>
          <button class="btn-tactile btn-cyan" style="padding:12px 20px; font-size:0.95rem;" onclick="WheelAndDiceMod.openSectorEditor()">🚀 Launch Wheel Sector Editor</button>
        </div>
      `;
    }

    // 7. ATTENDANCE & BEHAVIOR
    else if (currentTab === "attendance") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>📋 Attendance &amp; Classroom Conduct Hub</h4>
          <button class="btn-tactile btn-green" onclick="App.launchView('viewAttendance'); App.closeStudio();">🚀 Open Full Attendance Page</button>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">Manage student presence rosters, positive participation merits (+5), disciplinary docks (-2), and session log exports.</p>
          <button class="btn-tactile btn-cyan" style="padding:12px 20px;" onclick="App.launchView('viewAttendance'); App.closeStudio();">Go to Attendance View ➔</button>
        </div>
      `;
    }

    // 8. PIQ TIME
    else if (currentTab === "piq") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; align-items:center;">
          <h4>📋 PIQ TIIIIIIME Items (${App.state.piqItems.length})</h4>
          <button class="btn-tactile btn-green" onclick="App.state.piqItems.unshift({text:'New question?', pairAnswer:'Matching answer.', correct:true}); StudioUI.renderTab(); App.saveState();">➕ Add Item</button>
        </div>
        ${App.state.piqItems.map((item, i) => `
          <div style="display:grid; grid-template-columns:1fr 1fr auto; gap:8px; margin-bottom:6px;">
            <input class="studio-input" value="${escapeHtml(item.text || "")}" oninput="App.state.piqItems[${i}].text=this.value; App.saveState();">
            <input class="studio-input" placeholder="Paired Q or A..." value="${escapeHtml(item.pairAnswer || item.pairQuestion || "")}" oninput="if(App.state.piqItems[${i}].text.trim().endsWith('?')) App.state.piqItems[${i}].pairAnswer=this.value; else App.state.piqItems[${i}].pairQuestion=this.value; App.saveState();">
            <button class="btn-tactile btn-red" onclick="App.state.piqItems.splice(${i},1); StudioUI.renderTab(); App.saveState();">🗑️</button>
          </div>
        `).join("")}
      `;
    }

    // 9. PYTEST EXAM (60 QS)
    else if (currentTab === "pyexam") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; align-items:center;">
          <h4>🐍 PyTest V4 Exam Questions (${App.state.pyExamBank.length})</h4>
          <button class="btn-tactile btn-green" onclick="App.state.pyExamBank.unshift({type:'fill', concept:'Custom', code:'print(1+1)', q:'What is printed?', correctAnswers:['2'], expl:'1+1 is 2.'}); StudioUI.renderTab(); App.saveState();">➕ Add Py Question</button>
        </div>
        ${App.state.pyExamBank.map((q, i) => `
          <div style="display:grid; grid-template-columns:120px 1fr 1fr auto; gap:8px; margin-bottom:6px; align-items:center;">
            <input class="studio-input" value="${escapeHtml(q.concept || "")}" oninput="App.state.pyExamBank[${i}].concept=this.value; App.saveState();">
            <textarea class="studio-input" rows="2" style="font-family:'Fira Code',monospace;" oninput="App.state.pyExamBank[${i}].code=this.value; App.saveState();">${escapeHtml(q.code || "")}</textarea>
            <input class="studio-input" value="${escapeHtml(q.expl || "")}" oninput="App.state.pyExamBank[${i}].expl=this.value; App.saveState();">
            <button class="btn-tactile btn-red" onclick="App.state.pyExamBank.splice(${i},1); StudioUI.renderTab(); App.saveState();">🗑️</button>
          </div>
        `).join("")}
      `;
    }

    // 10. METEOR DEFENSE
    else if (currentTab === "meteor") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>☄️ Galactic Meteor Defense · Preset &amp; Comet Targets</h4>
          <div style="display:flex; gap:8px;">
            <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.openEditor()">✏️ Launch Comets Editor Modal</button>
            <button class="btn-tactile btn-cyan" onclick="MeteorDefenseMod.cyclePreset()">📚 Cycle Preset</button>
          </div>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">Customize target comet vocabulary/code formulas, question prompts, multiple-choice options, comet speed multiplier, and planetary shield HP.</p>
          <div style="display:flex; gap:10px; flex-wrap:wrap;">
            <button class="btn-tactile btn-magenta" onclick="MeteorDefenseMod.openEditor()">🚀 Open Full Comet &amp; Target Editor</button>
            <button class="btn-tactile btn-green" onclick="MeteorDefenseMod.loadPreset('c1_vocab')">Load C1 Vocab</button>
            <button class="btn-tactile btn-cyan" onclick="MeteorDefenseMod.loadPreset('python')">Load Python</button>
            <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.loadPreset('idioms')">Load Idioms</button>
          </div>
        </div>
      `;
    }

    // 11. TIC-TAC-TOE
    else if (currentTab === "ttt") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>❌ Galactic Tic-Tac-Toe · Rules &amp; Perks</h4>
          <button class="btn-tactile btn-cyan" onclick="TicTacToeMod.openEditor()">✏️ Customize Rules Modal</button>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">Select rule modes (Classic 3-in-a-Row, Infinity 3-Marks, or Mystery Power-Blocks), configure point rewards, and edit oral classroom prompts.</p>
          <button class="btn-tactile btn-magenta" onclick="TicTacToeMod.openEditor()">🚀 Open Rules &amp; Perks Customizer</button>
        </div>
      `;
    }

    // 12. FOOTBALL ARENA
    else if (currentTab === "football") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>⚽ Galactic Football Arena · Match &amp; Kit Customizer</h4>
          <button class="btn-tactile btn-cyan" onclick="FootballArenaMod.openEditor()">✏️ Customize Arena &amp; Kits Modal</button>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">Configure required build-up passes (3 to 5), fireball scoring multipliers (2x/3x), points for all 6 goal zones, and custom squad kit colors.</p>
          <button class="btn-tactile btn-green" onclick="FootballArenaMod.openEditor()">🚀 Open Match &amp; Kit Customizer</button>
        </div>
      `;
    }

    // 13. CYBER CODEBREAKER
    else if (currentTab === "codebreaker") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>💻 Cyber Codebreaker · Cipher &amp; Glitch Editor</h4>
          <button class="btn-tactile btn-cyan" onclick="CyberCodebreakerMod.openEditor()">✏️ Open Puzzle Editor Modal</button>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">Customize codebreaker python glitches, anagram ciphers, teacher hints, and exact solution phrases.</p>
          <button class="btn-tactile btn-gold" onclick="CyberCodebreakerMod.openEditor()">🚀 Open Codebreaker Editor</button>
        </div>
      `;
    }

    // 14. PROFILES & BACKUP
    else if (currentTab === "backup") {
      box.innerHTML = `
        <div class="glass-panel" style="padding:24px; text-align:center;">
          <h3>💾 Export, Import or Reset All Configurations</h3>
          <p style="color:var(--text-dim); margin:10px auto 18px; max-width:540px; font-size:0.88rem;">All changes persist automatically in localStorage. Export a JSON file anytime to back up your custom setups.</p>
          <div style="display:flex; justify-content:center; gap:12px; flex-wrap:wrap;">
            <button class="btn-tactile btn-green" onclick="StudioUI.exportJSON()">📥 Export JSON</button>
            <button class="btn-tactile btn-cyan" onclick="document.getElementById('importFileInp').click()">📂 Import JSON</button>
            <input type="file" id="importFileInp" accept=".json" style="display:none;" onchange="StudioUI.importJSON(event)">
            <button class="btn-tactile btn-red" onclick="App.resetAll()">↺ Factory Reset</button>
          </div>
        </div>
      `;
    }
  }

  function setVocabSearch(val) { vocabSearchQuery = val; renderTab(); }

  function renderToggle(key, label, on) {
    return `<div class="toggle-row"><span style="font-size:0.85rem; font-weight:600;">${label}</span><div class="switch-toggle ${on?"on":""}" onclick="App.state.config.fx['${key}']=!App.state.config.fx['${key}']; App.applyConfigToDOM(); App.saveState(); StudioUI.renderTab();"></div></div>`;
  }

  function exportJSON() {
    const b = new Blob([JSON.stringify(App.state, null, 2)], { type: "application/json" });
    const u = URL.createObjectURL(b), a = document.createElement("a");
    a.href = u; a.download = "NexusClassroomSuite_Backup.json"; a.click(); URL.revokeObjectURL(u);
  }

  function importJSON(e) {
    const f = e.target.files[0]; if (!f) return;
    const r = new FileReader();
    r.onload = (ev) => {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(JSON.parse(ev.target.result)));
        App.loadState();
        renderTab();
        App.showToast("📂 Imported successfully!");
      } catch (_) {
        App.showToast("⚠️ Invalid backup JSON file");
      }
    };
    r.readAsText(f);
  }

  return { switchTab, renderTab, setVocabSearch, bulkImportVocab, exportJSON, importJSON };
})();"""

    html = html[:studio_start] + new_studio_ui + html[studio_end + 5:]
    print("Replaced StudioUI with full 14-tab implementation and modal triggers.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
    shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
    print("Synced index.html, Nima_s_arcade_V3-4.html, and public/Nima_s_arcade_V3-4.html.")

if __name__ == "__main__":
    main()
