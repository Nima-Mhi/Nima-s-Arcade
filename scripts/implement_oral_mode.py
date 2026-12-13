import os
import re

INDEX_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "index.html"))

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add CSS for .oral-mode-toggle
oral_css = """
    /* 🗣️ TEACHER ORAL QUESTIONS MODE TOGGLE STYLES */
    .oral-mode-toggle {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(10, 15, 35, 0.75);
      border: 1.5px solid rgba(255, 217, 102, 0.45);
      border-radius: 20px;
      padding: 4px 12px 4px 6px;
      cursor: pointer;
      user-select: none;
      font-size: 0.82rem;
      font-weight: 800;
      color: #ffd966;
      transition: all 0.25s ease;
      vertical-align: middle;
    }
    .oral-mode-toggle:hover {
      border-color: #ffd966;
      box-shadow: 0 0 14px rgba(255, 217, 102, 0.35);
      background: rgba(255, 217, 102, 0.12);
    }
    .oral-mode-toggle input {
      display: none;
    }
    .oral-slider {
      width: 32px;
      height: 18px;
      background: rgba(255, 255, 255, 0.18);
      border-radius: 20px;
      position: relative;
      transition: all 0.25s ease;
      display: inline-block;
    }
    .oral-slider::after {
      content: '';
      position: absolute;
      width: 14px;
      height: 14px;
      background: #ffffff;
      border-radius: 50%;
      top: 2px;
      left: 2px;
      transition: all 0.25s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .oral-mode-toggle input:checked + .oral-slider {
      background: var(--gold);
    }
    .oral-mode-toggle input:checked + .oral-slider::after {
      left: 16px;
      background: #111;
    }
    .oral-mode-toggle.active, .oral-mode-toggle:has(input:checked) {
      border-color: #ffd966;
      background: rgba(255, 217, 102, 0.18);
      color: #fff;
      box-shadow: 0 0 12px rgba(255, 217, 102, 0.45);
    }
"""

css_anchor = "/* Glass Panels, Progress Bars & Tactile Buttons */"
assert css_anchor in content, "css_anchor not found"
content = content.replace(css_anchor, oral_css + "\n    " + css_anchor, 1)

# 2. Update DEFAULT_APP_CONFIG to include oral mode settings
config_anchor = 'fx: { starfield: true, meteors: true, nebula: true, glassBlur: true, screenShake: true, confetti: true, soundMuted: false },'
new_config_line = 'fx: { starfield: true, meteors: true, nebula: true, glassBlur: true, screenShake: true, confetti: true, soundMuted: false },\n  masterOralMode: false,\n  oralModeGames: {},\n'
assert config_anchor in content, "config_anchor not found"
content = content.replace(config_anchor, new_config_line, 1)

# 3. Add Oral Mode management methods to App
app_methods_anchor = "  function cycleTheme() {"
new_app_methods = """  // 🗣️ TEACHER ORAL QUESTIONS MODE
  function getActiveGameKey() {
    const activeSec = document.querySelector(".view-section.active");
    if (!activeSec) return "general";
    const id = activeSec.id;
    if (id === "viewRaidBoss") return "ronin";
    if (id === "viewTitanRaid") return "titan";
    if (id === "viewBamboozle") return "bamboozle";
    if (id === "viewPythonAcademy") return "python";
    if (id === "viewVocabPro") return "vocab";
    if (id === "viewMeteorDefense") return "meteor";
    if (id === "viewSyntaxAlchemist") return "syntax";
    if (id === "viewCyberCodebreaker") return "codebreaker";
    if (id === "viewPiqTime") return "piq";
    if (id === "viewMysteryBoxCAE") return "mysterybox";
    if (id === "viewTurfWar") return "turfwar";
    if (id === "viewHighRoller") return "highroller";
    return "general";
  }

  function isOralMode(gameKey) {
    if (state.config && state.config.masterOralMode) return true;
    const key = gameKey || getActiveGameKey();
    if (!state.config || !state.config.oralModeGames) return false;
    return !!state.config.oralModeGames[key];
  }

  function toggleOralMode(gameKey, enabled) {
    const key = gameKey || getActiveGameKey();
    if (!state.config) return;
    if (!state.config.oralModeGames) state.config.oralModeGames = {};
    if (typeof enabled === "boolean") {
      state.config.oralModeGames[key] = enabled;
    } else {
      state.config.oralModeGames[key] = !state.config.oralModeGames[key];
    }
    saveState();
    syncOralModeDOM();
    const isActive = !!state.config.oralModeGames[key];
    showToast(`🗣️ Oral Questions Mode (${key.toUpperCase()}): ${isActive ? "ACTIVATED" : "DEACTIVATED"}`);
    SoundEngine.chirp();

    // Trigger re-render of active question if open
    if (key === "python" && typeof PythonMod !== "undefined") PythonMod.renderQuestion();
    if (key === "syntax" && typeof SyntaxAlchemistMod !== "undefined") SyntaxAlchemistMod.renderAlchemist();
    if (key === "meteor" && typeof MeteorDefenseMod !== "undefined") MeteorDefenseMod.renderCurrentCometPrompt();
  }

  function toggleMasterOralMode(enabled) {
    if (!state.config) return;
    state.config.masterOralMode = typeof enabled === "boolean" ? enabled : !state.config.masterOralMode;
    saveState();
    syncOralModeDOM();
    showToast(`🗣️ Master Oral Mode (ALL GAMES): ${state.config.masterOralMode ? "ENABLED" : "DISABLED"}`);
    SoundEngine.chirp();
  }

  function syncOralModeDOM() {
    const isMaster = !!(state.config && state.config.masterOralMode);
    const games = ["ronin", "titan", "bamboozle", "python", "vocab", "meteor", "syntax", "codebreaker", "piq", "mysterybox", "turfwar", "highroller"];
    games.forEach(g => {
      const active = isMaster || !!(state.config && state.config.oralModeGames && state.config.oralModeGames[g]);
      const inps = document.querySelectorAll(`.oral-toggle-${g}, #oralToggle_${g}`);
      inps.forEach(inp => {
        inp.checked = active;
        const parent = inp.closest('.oral-mode-toggle');
        if (parent) parent.classList.toggle('active', active);
      });
    });
    const masterInp = document.getElementById("masterOralModeToggle");
    if (masterInp) masterInp.checked = isMaster;
  }

"""

assert app_methods_anchor in content, "app_methods_anchor not found"
content = content.replace(app_methods_anchor, new_app_methods + app_methods_anchor, 1)

# In App.applyConfigToDOM: call syncOralModeDOM()
content = content.replace(
    "function applyConfigToDOM() {\n    const c = state.config;",
    "function applyConfigToDOM() {\n    syncOralModeDOM();\n    const c = state.config;",
    1
)

# Export App methods
content = content.replace(
    "return { state, init: () => {}, goLobby, launchView,",
    "return { state, init: () => {}, goLobby, launchView, isOralMode, toggleOralMode, toggleMasterOralMode, syncOralModeDOM, getActiveGameKey,",
    1
)

# 4. ChallengeEngine: Support Oral Questions Mode
old_challenge_render = """    if (p.type === "reveal") {
      document.getElementById("chAnswerRevealText").textContent = p.answer;
      if (parsed.body.includes("/")) {
        const parts = parsed.body.split("/").map(s => s.trim());
        area.innerHTML = `<div style="display:flex; gap:8px; justify-content:center; flex-wrap:wrap; margin-top:8px;">
          ${parts.map(tok => `<span class="scramble-chip" onclick="this.style.borderColor='var(--gold)'; this.style.background='rgba(255,217,102,0.22)'; SoundEngine.chirp();">${escapeHtml(tok)}</span>`).join("")}
        </div>`;
      }
      footer.innerHTML = `
        <button class="btn-tactile btn-magenta" id="btnStealBounce" onclick="ChallengeEngine.triggerStealBounce()">⚡ Miss ➔ Pass for Steal!</button>
        <button class="btn-tactile btn-cyan" onclick="ChallengeEngine.revealOralAnswer()">👁️ Check Answer [Enter]</button>
      `;
    } else if (p.type === "mc") {"""

new_challenge_render = """    // Check if Oral Questions Mode is active for this game or globally
    const isOral = App.isOralMode(p.gameKey || App.getActiveGameKey());
    if (isOral) {
      document.getElementById("chTaskBadgeArea").innerHTML = `<span class="task-badge-pill" style="background:var(--gold); color:#000; font-weight:800;">🗣️ TEACHER ORAL QUESTION</span>`;
      document.getElementById("chPromptText").innerHTML = `
        <div style="text-align:center; padding:12px 6px;">
          <div style="font-size:1.4rem; color:#ffd966; font-weight:900; margin-bottom:6px;">🗣️ Spoken Question in Progress...</div>
          <p style="font-size:0.86rem; color:var(--text-dim); margin:0;">Listen carefully to the teacher’s spoken prompt! (Written question is hidden on screen)</p>
        </div>
      `;
      area.innerHTML = `
        <div style="display:flex; gap:12px; justify-content:center; flex-wrap:wrap; margin-top:14px;">
          <button class="btn-tactile btn-green" style="padding:16px 28px; font-size:1.15rem; font-weight:800; flex:1; min-width:200px;" onclick="ChallengeEngine.verifySubmission(true)">
            ✅ Correct (+${activePoints} Pts / Hit)
          </button>
          <button class="btn-tactile btn-gold" style="padding:16px 22px; font-size:1.05rem; font-weight:800; flex:1; min-width:180px;" onclick="ChallengeEngine.grantPartial()">
            ½ Partial Strike (+${Math.ceil(activePoints / 2)} Pts)
          </button>
          <button class="btn-tactile btn-red" style="padding:16px 28px; font-size:1.15rem; font-weight:800; flex:1; min-width:200px;" onclick="ChallengeEngine.verifySubmission(false)">
            ❌ Miss / Riposte (${negativeOnMiss ? "-" + lossPoints : "0"})
          </button>
        </div>
      `;
      footer.innerHTML = `
        <button class="btn-tactile btn-cyan" style="font-size:0.85rem;" onclick="const b=document.getElementById('chAnswerRevealBox'); b.style.display=(b.style.display==='none'?'block':'none'); document.getElementById('chAnswerRevealText').textContent=currentPrompt.answer;">
          👁️ Peek Answer (Teacher Only)
        </button>
      `;
      return;
    }

    if (p.type === "reveal") {
      document.getElementById("chAnswerRevealText").textContent = p.answer;
      if (parsed.body.includes("/")) {
        const parts = parsed.body.split("/").map(s => s.trim());
        area.innerHTML = `<div style="display:flex; gap:8px; justify-content:center; flex-wrap:wrap; margin-top:8px;">
          ${parts.map(tok => `<span class="scramble-chip" onclick="this.style.borderColor='var(--gold)'; this.style.background='rgba(255,217,102,0.22)'; SoundEngine.chirp();">${escapeHtml(tok)}</span>`).join("")}
        </div>`;
      }
      footer.innerHTML = `
        <button class="btn-tactile btn-magenta" id="btnStealBounce" onclick="ChallengeEngine.triggerStealBounce()">⚡ Miss ➔ Pass for Steal!</button>
        <button class="btn-tactile btn-cyan" onclick="ChallengeEngine.revealOralAnswer()">👁️ Check Answer [Enter]</button>
      `;
    } else if (p.type === "mc") {"""

assert old_challenge_render in content, "old_challenge_render not found"
content = content.replace(old_challenge_render, new_challenge_render, 1)

# 5. Python Space Academy: Add Oral Mode handler
old_py_render = """    if (q.type === "mc") {
      const shuffled = shuffleArray([...q.opts]);"""

new_py_render = """    // Oral Question Mode support for Python Space Academy
    if (App.isOralMode("python")) {
      codeBlock.innerHTML = `
        <div style="text-align:center; padding:18px; font-size:1.15rem; font-weight:800; color:var(--gold); font-family:'Fira Code',monospace; background:rgba(0,0,0,0.4); border-radius:12px; border:1px solid rgba(255,217,102,0.3);">
          🗣️ Teacher Oral Question #${qNum} (Code Hidden)
        </div>
      `;
      qText.textContent = `🤔 Question ${qNum} / ${total}: Teacher will ask the Python question orally.`;
      ansArea.innerHTML = `
        <div style="display:flex; justify-content:center; gap:14px; flex-wrap:wrap; margin-top:8px;">
          <button class="btn-tactile btn-green" style="padding:14px 26px; font-size:1.05rem;" onclick="PythonMod.handleOralGrade(true)">
            ✅ Correct (+10 Pts)
          </button>
          <button class="btn-tactile btn-red" style="padding:14px 26px; font-size:1.05rem;" onclick="PythonMod.handleOralGrade(false)">
            ❌ Incorrect (0 Pts)
          </button>
          <button class="btn-tactile btn-cyan" style="padding:14px 18px; font-size:0.95rem;" onclick="PythonMod.toggleOralPeek()">
            👁️ Peek Code &amp; Answer
          </button>
        </div>
        <div id="pyOralPeekBox" style="display:none; margin-top:14px; padding:12px; background:rgba(0,0,0,0.55); border-radius:10px; border:1px solid rgba(255,217,102,0.3); font-size:0.9rem; color:#ffd966; text-align:left; max-width:620px; margin-left:auto; margin-right:auto;">
          <div><strong>Prompt:</strong> ${escapeHtml(q.q || '')}</div>
          <div style="margin:4px 0;"><strong>Code:</strong> <code>${escapeHtml(q.code || '')}</code></div>
          <div><strong>Expected Answer:</strong> <span style="color:var(--neon-cyan);">${escapeHtml(q.type === 'mc' ? (q.opts[q.correct] || '') : (q.correctAnswers || []).join(' / '))}</span></div>
          <div style="font-size:0.8rem; color:var(--text-dim); margin-top:4px;"><em>${escapeHtml(q.expl || '')}</em></div>
        </div>
      `;
      return;
    }

    if (q.type === "mc") {
      const shuffled = shuffleArray([...q.opts]);"""

assert old_py_render in content, "old_py_render not found"
content = content.replace(old_py_render, new_py_render, 1)

# Add handleOralGrade and toggleOralPeek to PythonMod
py_return_anchor = "return { init, switchTab, restartExam, handleFill, runPlayground };"
new_py_return = """  function handleOralGrade(isOk) {
    if (answered) return;
    const q = activeQuestions[currentQ];
    handleMC(isOk, q.expl || "Oral evaluation recorded.");
  }

  function toggleOralPeek() {
    const el = document.getElementById("pyOralPeekBox");
    if (el) el.style.display = (el.style.display === "none" ? "block" : "none");
  }

  return { init, switchTab, restartExam, handleFill, runPlayground, renderQuestion, handleOralGrade, toggleOralPeek };"""

assert py_return_anchor in content, "py_return_anchor not found"
content = content.replace(py_return_anchor, new_py_return, 1)

# 6. Vocab Pro: Add Oral Mode support
old_vocab_render = """    if (stepType === "flashcard") {"""
new_vocab_render = """    // Oral Question Mode support for Vocab Pro
    if (App.isOralMode("vocab") && stepType !== "flashcard") {
      stage.innerHTML = `
        <div style="display:flex; justify-content:space-between; font-size:0.85rem; margin-bottom:10px;">
          <span>🗣️ Oral Vocab Challenge ${idx + 1} / ${sessionWords.length} · ${turnLabel}</span>
          <span>Score: ${score}</span>
        </div>
        <div class="glass-panel" style="padding:30px; text-align:center;">
          <div style="font-size:1.45rem; font-weight:900; color:var(--gold); margin-bottom:8px;">
            🗣️ Spoken Vocabulary Prompt #${idx + 1}
          </div>
          <p style="color:var(--text-dim); font-size:0.88rem; margin-bottom:18px;">
            Teacher orally prompts definition, synonym, or cloze sentence. Grade response below:
          </p>
          <div style="display:flex; justify-content:center; gap:14px; flex-wrap:wrap; margin-top:12px;">
            <button class="btn-tactile btn-green" style="padding:14px 26px; font-size:1.05rem;" onclick="VocabMod.handleOralGrade(true)">
              ✅ Mastered / Correct (+10 Pts)
            </button>
            <button class="btn-tactile btn-red" style="padding:14px 26px; font-size:1.05rem;" onclick="VocabMod.handleOralGrade(false)">
              ❌ Needs Review (SRS Queue)
            </button>
            <button class="btn-tactile btn-cyan" style="padding:14px 18px; font-size:0.95rem;" onclick="VocabMod.toggleOralPeek()">
              👁️ Peek Word &amp; Definition
            </button>
          </div>
          <div id="vpOralPeekBox" style="display:none; margin-top:16px; padding:12px; background:rgba(0,0,0,0.5); border-radius:10px; border:1px solid rgba(255,217,102,0.3); font-size:0.92rem; color:#ffd966; text-align:left; max-width:600px; margin-left:auto; margin-right:auto;">
            <div><strong>Target Word:</strong> <span style="color:var(--neon-cyan); font-size:1.1rem; font-weight:900;">${escapeHtml(w.word)}</span> (${escapeHtml(w.deck || 'B2_C1')})</div>
            <div style="margin:4px 0;"><strong>Definition:</strong> ${escapeHtml(w.definition)}</div>
            <div><em>Example: "${escapeHtml(w.example)}"</em></div>
          </div>
          <div id="vpFeedbackInline" style="margin-top:12px; font-weight:800; min-height:22px;"></div>
        </div>
      `;
      return;
    }

    if (stepType === "flashcard") {"""

assert old_vocab_render in content, "old_vocab_render not found"
content = content.replace(old_vocab_render, new_vocab_render, 1)

# Add handleOralGrade and toggleOralPeek to VocabMod
vocab_export_anchor = 'return { init, showMenu, setSettings, start, renderQuizStep, submitOption, submitAns,'
new_vocab_export = """  function handleOralGrade(isOk) {
    if (vTimer) clearInterval(vTimer);
    const w = sessionWords[idx];
    submitAns(isOk ? w.word : "___wrong___");
  }

  function toggleOralPeek() {
    const el = document.getElementById("vpOralPeekBox");
    if (el) el.style.display = (el.style.display === "none" ? "block" : "none");
  }

  return { init, showMenu, setSettings, start, renderQuizStep, handleOralGrade, toggleOralPeek, submitOption, submitAns,"""

assert vocab_export_anchor in content, "vocab_export_anchor not found"
content = content.replace(vocab_export_anchor, new_vocab_export, 1)

# 7. Galactic Meteor Defense: Add Oral Mode support
old_meteor_render = """    const pText = document.getElementById("meteorPromptText");
    const gBox = document.getElementById("meteorOptionsGrid");
    if (pText) pText.textContent = item.prompt;
    if (gBox) {
      const opts = shuffleArray([...item.options]);
      gBox.innerHTML = opts.map((opt, i) => `
        <button class="btn-tactile btn-cyan" style="padding:14px; font-size:1.05rem;" onclick="MeteorDefenseMod.chooseDefenseTarget('${escapeHtml(opt)}', '${escapeHtml(item.options[item.correct])}')">
          <span class="keycap-badge">${i + 1}</span> ${escapeHtml(opt)}
        </button>
      `).join("");
    }"""

new_meteor_render = """    renderCurrentCometPrompt();
  }

  function renderCurrentCometPrompt() {
    if (!comets.length) return;
    const item = comets[0].item;
    const pText = document.getElementById("meteorPromptText");
    const gBox = document.getElementById("meteorOptionsGrid");
    if (!pText || !gBox) return;

    if (App.isOralMode("meteor")) {
      pText.innerHTML = `<span style="color:var(--gold);">🗣️ Oral Defense Challenge: Teacher asks comet target orally!</span>`;
      gBox.innerHTML = `
        <div style="display:flex; justify-content:center; gap:16px; flex-wrap:wrap; grid-column:1 / -1; margin-top:6px;">
          <button class="btn-tactile btn-green" style="padding:16px 28px; font-size:1.1rem; font-weight:800;" onclick="MeteorDefenseMod.chooseDefenseTarget('${escapeHtml(item.options[item.correct])}', '${escapeHtml(item.options[item.correct])}')">
            🚀 Fire Plasma Cannon! (Defense Success)
          </button>
          <button class="btn-tactile btn-red" style="padding:16px 28px; font-size:1.1rem; font-weight:800;" onclick="MeteorDefenseMod.chooseDefenseTarget('__WRONG__', '${escapeHtml(item.options[item.correct])}')">
            💥 Meteor Impact! (Shield Loss)
          </button>
          <button class="btn-tactile btn-gold" style="padding:16px 20px; font-size:0.95rem;" onclick="MeteorDefenseMod.toggleOralPeek()">
            👁️ Peek Comet Target
          </button>
        </div>
        <div id="meteorOralPeek" style="display:none; grid-column:1 / -1; margin-top:8px; padding:8px 12px; background:rgba(0,0,0,0.6); border-radius:8px; color:#ffd966; font-size:0.9rem;">
          <strong>Comet Target:</strong> ${escapeHtml(item.target)} | <strong>Solution:</strong> <span style="color:var(--neon-cyan);">${escapeHtml(item.options[item.correct])}</span> | <strong>Prompt:</strong> ${escapeHtml(item.prompt)}
        </div>
      `;
      return;
    }

    pText.textContent = item.prompt;
    const opts = shuffleArray([...item.options]);
    gBox.innerHTML = opts.map((opt, i) => `
      <button class="btn-tactile btn-cyan" style="padding:14px; font-size:1.05rem;" onclick="MeteorDefenseMod.chooseDefenseTarget('${escapeHtml(opt)}', '${escapeHtml(item.options[item.correct])}')">
        <span class="keycap-badge">${i + 1}</span> ${escapeHtml(opt)}
      </button>
    `).join("");"""

assert old_meteor_render in content, "old_meteor_render not found"
content = content.replace(old_meteor_render, new_meteor_render, 1)

# Add toggleOralPeek and renderCurrentCometPrompt export to MeteorDefenseMod
meteor_export_anchor = "chooseDefenseTarget,\n    triggerEMP,"
new_meteor_export = """chooseDefenseTarget,
    triggerEMP,
    renderCurrentCometPrompt,
    toggleOralPeek: () => {
      const el = document.getElementById("meteorOralPeek");
      if (el) el.style.display = (el.style.display === "none" ? "block" : "none");
    },"""

assert meteor_export_anchor in content, "meteor_export_anchor not found"
content = content.replace(meteor_export_anchor, new_meteor_export, 1)

# 8. Syntax Alchemist: Add Oral Mode support
old_alch_render = """    const item = deck[currentIdx % deck.length];
    const tokens = item.tokens && item.tokens.length ? item.tokens : item.target.split(" ");
    const shuffled = shuffleArray([...tokens]);

    stage.innerHTML = `
      <div style="text-align:center; margin-bottom:14px;">"""

new_alch_render = """    const item = deck[currentIdx % deck.length];
    const tokens = item.tokens && item.tokens.length ? item.tokens : item.target.split(" ");
    const shuffled = shuffleArray([...tokens]);

    if (App.isOralMode("syntax")) {
      stage.innerHTML = `
        <div style="text-align:center; padding:20px 10px;">
          <div style="display:flex; justify-content:center; align-items:center; gap:10px; margin-bottom:12px; flex-wrap:wrap;">
            <span class="task-badge-pill" style="background:var(--gold); color:#000; font-weight:800;">🗣️ ORAL TRANSFORMATION CHALLENGE</span>
            <span class="perk-badge">${escapeHtml(item.type.toUpperCase())}</span>
          </div>
          <div style="font-size:1.35rem; font-weight:900; color:#ffd966; margin:14px 0 6px;">
            Spoken Syntax Transmutation in Progress
          </div>
          <p style="color:var(--text-dim); font-size:0.88rem; margin-bottom:18px;">
            Teacher gives the base sentence and target task verbally. Grade response below:
          </p>
          <div style="display:flex; justify-content:center; gap:14px; flex-wrap:wrap;">
            <button class="btn-tactile btn-green" style="padding:14px 28px; font-size:1.1rem; font-weight:800;" onclick="SyntaxAlchemistMod.handleOralGrade(true)">
              ⚗️ Transmutation Success (+20 Pts)
            </button>
            <button class="btn-tactile btn-red" style="padding:14px 28px; font-size:1.1rem; font-weight:800;" onclick="SyntaxAlchemistMod.handleOralGrade(false)">
              💥 Failed Transmutation (0 Pts)
            </button>
            <button class="btn-tactile btn-cyan" style="padding:14px 20px; font-size:1rem;" onclick="SyntaxAlchemistMod.toggleOralPeek()">
              👁️ Peek Base &amp; Target
            </button>
          </div>
          <div id="alchOralPeek" style="display:none; margin-top:16px; padding:12px; background:rgba(0,0,0,0.55); border-radius:10px; border:1px solid rgba(255,217,102,0.3); font-size:0.92rem; color:#ffd966; text-align:left; max-width:580px; margin-left:auto; margin-right:auto;">
            <div><strong>Task:</strong> ${escapeHtml(item.task)}</div>
            <div style="margin:4px 0;"><strong>Base Sentence:</strong> "${escapeHtml(item.base)}"</div>
            <div><strong>Target Transmutation:</strong> <span style="color:var(--neon-cyan);">${escapeHtml(item.target)}</span></div>
          </div>
          <div id="alchFeedback" style="text-align:center; font-weight:800; margin-top:12px; min-height:24px;"></div>
        </div>
      `;
      return;
    }

    stage.innerHTML = `
      <div style="text-align:center; margin-bottom:14px;">"""

assert old_alch_render in content, "old_alch_render not found"
content = content.replace(old_alch_render, new_alch_render, 1)

# Add handleOralGrade and toggleOralPeek to SyntaxAlchemistMod
alch_export_anchor = """  return {
    init,
    renderAlchemist,"""
new_alch_export = """  function handleOralGrade(isOk) {
    const fb = document.getElementById("alchFeedback");
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;
    if (isOk) {
      if (typeof SoundEngine !== "undefined") SoundEngine.correct();
      if (typeof FXEngine !== "undefined") FXEngine.burstConfetti();
      if (window.App) window.App.adjustScore(activeTeam, 20, true);
      if (fb) {
        fb.style.color = "var(--green)";
        fb.textContent = "✨ Brilliant Transmutation! +20 Squad Points!";
      }
      setTimeout(nextPrompt, 1600);
    } else {
      if (typeof SoundEngine !== "undefined") SoundEngine.wrong();
      if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
      if (fb) {
        fb.style.color = "var(--red)";
        fb.textContent = "💥 Transmutation fizzled! Try again or spin next.";
      }
    }
  }

  function toggleOralPeek() {
    const el = document.getElementById("alchOralPeek");
    if (el) el.style.display = (el.style.display === "none" ? "block" : "none");
  }

  return {
    init,
    renderAlchemist,
    handleOralGrade,
    toggleOralPeek,"""

assert alch_export_anchor in content, "alch_export_anchor not found"
content = content.replace(alch_export_anchor, new_alch_export, 1)

# 9. Cyber Codebreaker: Add Oral Mode support
old_cb_render = """    let bodyHtml = "";
    if (p.type === "python_bug" || p.type === "syntax") {"""

new_cb_render = """    let bodyHtml = "";
    if (App.isOralMode("codebreaker")) {
      bodyHtml = `
        <div style="text-align:center; padding:18px;">
          <div style="display:inline-block; margin-bottom:8px;">
            <span class="task-badge-pill" style="background:var(--gold); color:#000; font-weight:800;">🗣️ ORAL CIPHER CHALLENGE</span>
          </div>
          <div style="font-size:1.35rem; color:#ffd966; font-weight:900; margin:10px 0 6px;">
            Spoken Node Decryption in Progress
          </div>
          <p style="color:var(--text-dim); font-size:0.86rem; margin-bottom:16px;">
            Teacher states cipher anagram or bug verbally. Grade terminal breach attempt below:
          </p>
          <div style="display:flex; justify-content:center; gap:12px; flex-wrap:wrap;">
            <button class="btn-tactile btn-green" style="padding:14px 24px; font-size:1.05rem;" onclick="CyberCodebreakerMod.checkMC(true, 'Oral breach verified!')">
              🔓 Cipher Breached (+30 Pts)
            </button>
            <button class="btn-tactile btn-red" style="padding:14px 24px; font-size:1.05rem;" onclick="CyberCodebreakerMod.checkMC(false, 'Firewall lockout!')">
              🚨 Firewall Lockout (-10 Pts)
            </button>
            <button class="btn-tactile btn-cyan" style="padding:14px 18px; font-size:0.95rem;" onclick="CyberCodebreakerMod.toggleOralPeek()">
              👁️ Peek Node Key
            </button>
          </div>
          <div id="cbOralPeek" style="display:none; margin-top:14px; padding:10px; background:rgba(0,0,0,0.6); border-radius:8px; color:var(--neon-cyan); font-size:0.88rem; text-align:left; max-width:540px; margin-left:auto; margin-right:auto;">
            <div><strong>Node Cipher/Code:</strong> <code>${escapeHtml(p.code || p.cipher || '')}</code></div>
            <div><strong>Expected Solution:</strong> <span style="color:var(--gold);">${escapeHtml(p.type === 'python_bug' ? (p.options && p.options[p.correct]) : (p.answer || p.solution || ''))}</span></div>
            <div><em>Hint: ${escapeHtml(p.hint || '')}</em></div>
          </div>
        </div>
      `;
    } else if (p.type === "python_bug" || p.type === "syntax") {"""

assert old_cb_render in content, "old_cb_render not found"
content = content.replace(old_cb_render, new_cb_render, 1)

# Add toggleOralPeek to CyberCodebreakerMod
cb_export_anchor = "return { init, startPuzzle, checkMC, checkAnagram, powerupFreeze, powerupBypass, openEditor, addBlankPuzzle, deletePuzzle, updatePuzzle, saveEditorPuzzles };"
new_cb_export = """  function toggleOralPeek() {
    const el = document.getElementById("cbOralPeek");
    if (el) el.style.display = (el.style.display === "none" ? "block" : "none");
  }

  return { init, startPuzzle, checkMC, checkAnagram, powerupFreeze, powerupBypass, openEditor, addBlankPuzzle, deletePuzzle, updatePuzzle, saveEditorPuzzles, toggleOralPeek };"""

assert cb_export_anchor in content, "cb_export_anchor not found"
content = content.replace(cb_export_anchor, new_cb_export, 1)

# 10. PIQ Time: Add Oral Mode support
old_piq_render = """    document.getElementById("piqButtonsRow").style.display = "flex";
    document.getElementById("piqCounter").textContent = `Item ${current + 1} / ${total} · ${App.state.teams[App.state.activeTeam].name}`;
    document.getElementById("piqPromptText").textContent = curItem.prompt;"""

new_piq_render = """    document.getElementById("piqButtonsRow").style.display = "flex";
    document.getElementById("piqCounter").textContent = `Item ${current + 1} / ${total} · ${App.state.teams[App.state.activeTeam].name}`;

    if (App.isOralMode("piq")) {
      document.getElementById("piqPromptText").innerHTML = `<span style="color:var(--gold);">🗣️ Oral Interview Challenge: Listen to the teacher's verbal prompt!</span>`;
      document.getElementById("piqScaffoldBox").innerHTML = `
        <div style="display:flex; justify-content:center; gap:10px; margin-top:4px;">
          <button class="btn-tactile btn-cyan" style="font-size:0.78rem; padding:6px 14px;" onclick="const d=this.nextElementSibling; d.style.display=(d.style.display==='none'?'block':'none');">👁️ Peek Target Answer / Scaffold</button>
          <div style="display:none; color:var(--gold); font-weight:700; font-size:0.95rem; padding:6px 10px; background:rgba(0,0,0,0.5); border-radius:8px;">${escapeHtml(curItem.scaffold)}</div>
        </div>
      `;
    } else {
      document.getElementById("piqPromptText").textContent = curItem.prompt;
    }"""

assert old_piq_render in content, "old_piq_render not found"
content = content.replace(old_piq_render, new_piq_render, 1)

# 10b. Mystery Box CAE: Add Oral Mode prompt hiding
old_mbx_prompt_set = 'document.getElementById("mbxPromptText").textContent = currentPromptObj.q;'
new_mbx_prompt_set = """if (App.isOralMode("mysterybox")) {
        document.getElementById("mbxPromptText").innerHTML = `<div style="color:var(--gold); font-size:1.2rem; font-weight:800;">🗣️ Spoken Classroom Task in Progress</div><div style="color:var(--text-dim); font-size:0.85rem; margin-top:4px;">Listen to teacher prompt. Written task is hidden on screen.</div>`;
      } else {
        document.getElementById("mbxPromptText").textContent = currentPromptObj.q;
      }"""

assert old_mbx_prompt_set in content, "old_mbx_prompt_set not found"
content = content.replace(old_mbx_prompt_set, new_mbx_prompt_set, 2)  # replace in openBoxModal and generateSmartPrompt

# 11. Add header toggle switches into view HTMLs
# A) Ronin Kombat Arena header
old_ronin_btns = '<button class="btn-tactile btn-gold" onclick="SamuraiKombatMod.toggleForgeShop()">'
new_ronin_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode (Hides written questions and shows teacher grading buttons)">
              <input type="checkbox" id="oralToggle_ronin" class="oral-toggle-ronin" onchange="App.toggleOralMode('ronin', this.checked)">
              <span class="oral-slider"></span>
              <span class="oral-label">🗣️ Oral Mode</span>
            </label>
            <button class="btn-tactile btn-gold" onclick="SamuraiKombatMod.toggleForgeShop()">"""

assert old_ronin_btns in content, "old_ronin_btns not found"
content = content.replace(old_ronin_btns, new_ronin_btns, 1)

# B) Titan Raid header
old_titan_btns = '<button class="btn-tactile btn-red" onclick="TitanRaidMod.resetBoss()">🔄 Respawn Titan</button>'
new_titan_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode">
              <input type="checkbox" id="oralToggle_titan" class="oral-toggle-titan" onchange="App.toggleOralMode('titan', this.checked)">
              <span class="oral-slider"></span>
              <span class="oral-label">🗣️ Oral Mode</span>
            </label>
            <button class="btn-tactile btn-red" onclick="TitanRaidMod.resetBoss()">🔄 Respawn Titan</button>"""

assert old_titan_btns in content, "old_titan_btns not found"
content = content.replace(old_titan_btns, new_titan_btns, 1)

# C) Bamboozle header
old_bam_btns = '<button class="btn-tactile btn-gold" onclick="App.openStudio(\'bamboozle\')">✏️ Edit Tiles</button>'
new_bam_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode">
              <input type="checkbox" id="oralToggle_bamboozle" class="oral-toggle-bamboozle" onchange="App.toggleOralMode('bamboozle', this.checked)">
              <span class="oral-slider"></span>
              <span class="oral-label">🗣️ Oral Mode</span>
            </label>
            <button class="btn-tactile btn-gold" onclick="App.openStudio('bamboozle')">✏️ Edit Tiles</button>"""

assert old_bam_btns in content, "old_bam_btns not found"
content = content.replace(old_bam_btns, new_bam_btns, 1)

# D) Python Space Academy header
old_py_btns = '<button class="btn-tactile btn-gold" onclick="App.openStudio(\'pyexam\')">✏️ Edit 60 Qs</button>'
new_py_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode">
              <input type="checkbox" id="oralToggle_python" class="oral-toggle-python" onchange="App.toggleOralMode('python', this.checked); PythonMod.renderQuestion();">
              <span class="oral-slider"></span>
              <span class="oral-label">🗣️ Oral Mode</span>
            </label>
            <button class="btn-tactile btn-gold" onclick="App.openStudio('pyexam')">✏️ Edit 60 Qs</button>"""

assert old_py_btns in content, "old_py_btns not found"
content = content.replace(old_py_btns, new_py_btns, 1)

# E) Vocab Pro header
old_vp_btns = '<button class="btn-tactile btn-cyan" onclick="VocabMod.showMenu()">'
new_vp_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode">
              <input type="checkbox" id="oralToggle_vocab" class="oral-toggle-vocab" onchange="App.toggleOralMode('vocab', this.checked); VocabMod.renderQuizStep();">
              <span class="oral-slider"></span>
              <span class="oral-label">🗣️ Oral Mode</span>
            </label>
            <button class="btn-tactile btn-cyan" onclick="VocabMod.showMenu()">"""

assert old_vp_btns in content, "old_vp_btns not found"
content = content.replace(old_vp_btns, new_vp_btns, 1)

# F) Meteor Defense header
old_met_btns = '<button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.openEditor()">'
new_met_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode">
              <input type="checkbox" id="oralToggle_meteor" class="oral-toggle-meteor" onchange="App.toggleOralMode('meteor', this.checked); MeteorDefenseMod.renderCurrentCometPrompt();">
              <span class="oral-slider"></span>
              <span class="oral-label">🗣️ Oral Mode</span>
            </label>
            <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.openEditor()">"""

assert old_met_btns in content, "old_met_btns not found"
content = content.replace(old_met_btns, new_met_btns, 1)

# G) Syntax Alchemist header
old_syn_btns = '<button class="btn-tactile btn-gold" onclick="SyntaxAlchemistMod.openManagerModal()">'
new_syn_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode">
              <input type="checkbox" id="oralToggle_syntax" class="oral-toggle-syntax" onchange="App.toggleOralMode('syntax', this.checked); SyntaxAlchemistMod.renderAlchemist();">
              <span class="oral-slider"></span>
              <span class="oral-label">🗣️ Oral Mode</span>
            </label>
            <button class="btn-tactile btn-gold" onclick="SyntaxAlchemistMod.openManagerModal()">"""

assert old_syn_btns in content, "old_syn_btns not found"
content = content.replace(old_syn_btns, new_syn_btns, 1)

# H) Cyber Codebreaker header
old_cb_btns = '<button class="btn-tactile btn-gold" onclick="CyberCodebreakerMod.openEditor()">'
new_cb_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode">
              <input type="checkbox" id="oralToggle_codebreaker" class="oral-toggle-codebreaker" onchange="App.toggleOralMode('codebreaker', this.checked); CyberCodebreakerMod.startPuzzle();">
              <span class="oral-slider"></span>
              <span class="oral-label">🗣️ Oral Mode</span>
            </label>
            <button class="btn-tactile btn-gold" onclick="CyberCodebreakerMod.openEditor()">"""

assert old_cb_btns in content, "old_cb_btns not found"
content = content.replace(old_cb_btns, new_cb_btns, 1)

# I) PIQ Time header
old_piq_btns = '<button class="btn-tactile btn-gold" onclick="App.openStudio(\'piq\')">✏️ Edit</button>'
new_piq_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode">
              <input type="checkbox" id="oralToggle_piq" class="oral-toggle-piq" onchange="App.toggleOralMode('piq', this.checked); PiqMod.renderItem();">
              <span class="oral-slider"></span>
              <span class="oral-label">🗣️ Oral Mode</span>
            </label>
            <button class="btn-tactile btn-gold" onclick="App.openStudio('piq')">✏️ Edit</button>"""

assert old_piq_btns in content, "old_piq_btns not found"
content = content.replace(old_piq_btns, new_piq_btns, 1)

# J) Mystery Box CAE controls cluster
old_mbx_btns = '<button class="btn-tactile" id="mbxBtnScale"'
new_mbx_btns = """<label class="oral-mode-toggle" title="Toggle Oral Questions Mode">
            <input type="checkbox" id="oralToggle_mysterybox" class="oral-toggle-mysterybox" onchange="App.toggleOralMode('mysterybox', this.checked)">
            <span class="oral-slider"></span>
            <span class="oral-label">🗣️ Oral Mode</span>
          </label>
          <button class="btn-tactile" id="mbxBtnScale" """

assert old_mbx_btns in content, "old_mbx_btns not found"
content = content.replace(old_mbx_btns, new_mbx_btns, 1)

# 12. Add Master Oral Mode switch in Studio Tab 1
studio_fx_anchor = '<div class="glass-panel" style="padding:16px; margin-bottom:14px; border:2px solid var(--neon-cyan);">'
new_studio_oral_card = """<div class="glass-panel" style="padding:16px; margin-bottom:14px; border:1.5px solid rgba(255, 217, 102, 0.45); background:rgba(20,15,5,0.45);">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
              <div>
                <h4 style="color:var(--gold); margin:0 0 4px 0; font-size:1.05rem;">🗣️ Master Oral Questions Mode (All Games)</h4>
                <p style="color:var(--text-dim); font-size:0.8rem; margin:0;">
                  When active, question-based games (Ronin Kombat, Titan Raid, Bamboozle, Python, Vocab Pro, Meteors, Syntax, etc.) hide on-screen questions so the teacher can ask them verbally, revealing 2+ grading buttons.
                </p>
              </div>
              <label class="oral-mode-toggle" style="font-size:0.95rem; padding:6px 14px 6px 8px;">
                <input type="checkbox" id="masterOralModeToggle" ${c.masterOralMode ? 'checked' : ''} onchange="App.toggleMasterOralMode(this.checked)">
                <span class="oral-slider" style="width:38px; height:20px;"></span>
                <span class="oral-label">Master Oral Mode</span>
              </label>
            </div>
          </div>

          """

assert studio_fx_anchor in content, "studio_fx_anchor not found"
content = content.replace(studio_fx_anchor, new_studio_oral_card + studio_fx_anchor, 1)

# Write to file
with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Successfully implemented Teacher Oral Questions Mode across all games in index.html!")
