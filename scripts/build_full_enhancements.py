#!/usr/bin/env python3
import json
import re
import sys

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Loaded index.html: {len(html)} bytes")

    # 1. Update DEFAULT_APP_CONFIG.lobbyCards with the two new games
    cards_hook = '{ id: "viewMeteorDefense", domain: "ALL", emoji: "☄️", tag: "Velocity Cannon + EMP", title: "Galactic Meteor Defense", desc: "Defend your classroom outpost from descending vocabulary asteroids! Blast correct linguistic comets and trigger EMP shields." },'
    
    new_cards_insert = """{ id: "viewMeteorDefense", domain: "ALL", emoji: "☄️", tag: "Velocity Cannon + EMP", title: "Galactic Meteor Defense", desc: "Defend your classroom outpost from descending vocabulary asteroids! Blast correct linguistic comets and trigger EMP shields." },
    { id: "viewTicTacToe", domain: "ALL", emoji: "❌", tag: "Numbered 1–9 · Zero Questions", title: "Galactic Tic-Tac-Toe", desc: "Giant glowing 1–9 grid for CEFR A1! Includes Classic 3-in-a-Row, Infinity 3-Mark Mode (no ties!), and Mystery Power-Blocks." },
    { id: "viewFootballArena", domain: "ALL", emoji: "⚽", tag: "Saved 4-Pass Chain · Zones 1–6", title: "Galactic Striker Football", desc: "Answer 4 questions to pass across your animated allies (progress stays saved on turnovers!), then shout a Goal Corner (1–6)!" },"""

    if cards_hook in html and "viewTicTacToe" not in html[:html.find("DEFAULT_APP_CONFIG") + 3000]:
        html = html.replace(cards_hook, new_cards_insert, 1)
        print("Added viewTicTacToe and viewFootballArena to DEFAULT_APP_CONFIG.lobbyCards.")

    # 2. Add handlers into launchView
    old_launch_checks = """      if (viewId === "viewCyberCodebreaker") CyberCodebreakerMod.startPuzzle();
      if (viewId === "viewMeteorDefense") MeteorDefenseMod.startWave();"""

    new_launch_checks = """      if (viewId === "viewCyberCodebreaker") CyberCodebreakerMod.startPuzzle();
      if (viewId === "viewMeteorDefense") MeteorDefenseMod.startWave();
      if (viewId === "viewTicTacToe") TicTacToeMod.render();
      if (viewId === "viewFootballArena") { FootballArenaMod.syncPitchToActiveTeam(); FootballArenaMod.renderHUD(); FootballArenaMod.startLoop(); }"""

    if old_launch_checks in html:
        html = html.replace(old_launch_checks, new_launch_checks, 1)
        print("Updated launchView with TicTacToe and FootballArena hooks.")

    # 3. Add StudioUI tab switch cases for meteor, ttt, football, codebreaker
    old_studio_switch_end = """      if (tabId === "backup") {
        html = `
          <div class="glass-panel" style="padding:16px; border-color:var(--gold);">"""

    new_studio_switch_cases = """      if (tabId === "meteor") {
        html = `
          <div class="glass-panel" style="padding:18px; border-color:var(--gold);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
              <h3 style="font-size:1.15rem; font-weight:900; color:var(--gold);">☄️ Galactic Meteor Defense · Wave Customizer</h3>
              <div style="display:flex; gap:8px;">
                <button class="btn-tactile btn-cyan" onclick="MeteorDefenseMod.loadPreset('c1_vocab')">C1 Vocab</button>
                <button class="btn-tactile btn-cyan" onclick="MeteorDefenseMod.loadPreset('python')">Python</button>
                <button class="btn-tactile btn-cyan" onclick="MeteorDefenseMod.loadPreset('idioms')">Idioms</button>
                <button class="btn-tactile btn-green" onclick="MeteorDefenseMod.openEditor()">Open Full Editor</button>
              </div>
            </div>
            <p style="font-size:0.82rem; color:var(--text-dim); margin-bottom:12px;">Manage celestial target comets, prompt questions, multiple choice options, and comet velocity.</p>
            <div style="display:flex; gap:10px;">
              <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.openEditor()">✏️ Launch Dedicated Wave Editor</button>
              <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.restoreDefaultTargets()">↺ Restore Defaults</button>
            </div>
          </div>
        `;
      }
      if (tabId === "ttt") {
        html = `
          <div class="glass-panel" style="padding:18px; border-color:var(--neon-pink);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
              <h3 style="font-size:1.15rem; font-weight:900; color:var(--neon-pink);">❌ Galactic Tic-Tac-Toe · Rule &amp; Perk Customizer</h3>
              <button class="btn-tactile btn-gold" onclick="TicTacToeMod.openEditor()">Open Full Editor</button>
            </div>
            <p style="font-size:0.82rem; color:var(--text-dim); margin-bottom:12px;">Configure Classic, Infinity 3-Mark Mode, Mystery Power-Block Perks, and A1 Oral Task phrases.</p>
            <button class="btn-tactile btn-pink" onclick="TicTacToeMod.openEditor()">✏️ Configure Tic-Tac-Toe Settings</button>
          </div>
        `;
      }
      if (tabId === "football") {
        html = `
          <div class="glass-panel" style="padding:18px; border-color:var(--green);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
              <h3 style="font-size:1.15rem; font-weight:900; color:var(--green);">⚽ Galactic Football Arena · Match &amp; Kit Customizer</h3>
              <button class="btn-tactile btn-gold" onclick="FootballArenaMod.openEditor()">Open Full Editor</button>
            </div>
            <p style="font-size:0.82rem; color:var(--text-dim); margin-bottom:12px;">Customize 3–5 passes required before shootout, goal zone point values 1–6, and team jersey colors.</p>
            <button class="btn-tactile btn-green" onclick="FootballArenaMod.openEditor()">✏️ Configure Football Arena Settings</button>
          </div>
        `;
      }
      if (tabId === "codebreaker") {
        html = `
          <div class="glass-panel" style="padding:18px; border-color:var(--neon-cyan);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
              <h3 style="font-size:1.15rem; font-weight:900; color:var(--neon-cyan);">💻 Cyber Codebreaker · Cipher &amp; Glitch Editor</h3>
              <button class="btn-tactile btn-cyan" onclick="CyberCodebreakerMod.openEditor()">Open Full Editor</button>
            </div>
            <p style="font-size:0.82rem; color:var(--text-dim); margin-bottom:12px;">Customize terminal anagrams, glitch code snippets, hints, and multiple-choice options.</p>
            <button class="btn-tactile btn-cyan" onclick="CyberCodebreakerMod.openEditor()">✏️ Edit Codebreaker Puzzles</button>
          </div>
        `;
      }
      if (tabId === "backup") {
        html = `
          <div class="glass-panel" style="padding:16px; border-color:var(--gold);">"""

    if old_studio_switch_end in html:
        html = html.replace(old_studio_switch_end, new_studio_switch_cases, 1)
        print("Added new Studio tabs handlers.")

    # 4. Enhance MeteorDefenseMod with full customizable wave editor, presets, and optimized RAF
    old_meteor_mod_pattern = r'const MeteorDefenseMod = \(function\(\) \{.*?return \{\s*init,\s*startWave,\s*chooseDefenseTarget,\s*triggerEMP\s*\};\s*\}\)\(\);'

    enhanced_meteor_mod = """const MeteorDefenseMod = (function() {
  const PRESET_PACKS = {
    c1_vocab: [
      { target: "RESILIENT", prompt: "Which word means: Able to recover quickly from difficult conditions?", options: ["Resilient", "Fragile", "Obsolete", "Sedentary"], correct: 0 },
      { target: "UNPRECEDENTED", prompt: "Which word means: Never done or known before?", options: ["Unprecedented", "Predictable", "Routine", "Ancient"], correct: 0 },
      { target: "UBIQUITOUS", prompt: "Which word means: Present, appearing, or found everywhere?", options: ["Ubiquitous", "Scarce", "Fleeting", "Obscure"], correct: 0 },
      { target: "EPHEMERAL", prompt: "Which word means: Lasting for a very short time?", options: ["Ephemeral", "Eternal", "Perpetual", "Enduring"], correct: 0 },
      { target: "PERNICIOUS", prompt: "Which word means: Having a harmful effect, especially in a gradual way?", options: ["Pernicious", "Beneficial", "Innocuous", "Salubrious"], correct: 0 },
      { target: "EQUANIMITY", prompt: "Which word means: Mental calmness and composure in a difficult situation?", options: ["Equanimity", "Hysteria", "Agitation", "Trepidation"], correct: 0 },
      { target: "METICULOUS", prompt: "Which word means: Showing great attention to detail; very careful?", options: ["Meticulous", "Sloppy", "Cursory", "Negligent"], correct: 0 }
    ],
    python: [
      { target: "print(2**3)", prompt: "What is the output of print(2 ** 3) in Python?", options: ["8", "6", "9", "5"], correct: 0 },
      { target: "int('15')", prompt: "What does int('15') + 5 evaluate to in Python?", options: ["20", "'155'", "Error", "15.5"], correct: 0 },
      { target: "len([1,2,3,4])", prompt: "What is the result of len([1, 2, 3, 4])?", options: ["4", "3", "5", "0"], correct: 0 },
      { target: "type([])", prompt: "What is the output of type([]) in Python?", options: ["<class 'list'>", "<class 'dict'>", "<class 'tuple'>", "<class 'set'>"], correct: 0 },
      { target: "'py'.upper()", prompt: "What does 'python'[0:2].upper() evaluate to?", options: ["'PY'", "'py'", "'PYTHON'", "'P'"], correct: 0 },
      { target: "bool(0)", prompt: "What is the boolean value of bool(0) in Python?", options: ["False", "True", "None", "Error"], correct: 0 }
    ],
    idioms: [
      { target: "BITE THE BULLET", prompt: "Which idiom means: To bravely face a painful or difficult situation?", options: ["Bite the bullet", "Spill the beans", "Break a leg", "Jump the gun"], correct: 0 },
      { target: "BREAK A LEG", prompt: "Which idiom is used to wish performers good luck before a show?", options: ["Break a leg", "Bite the dust", "Call it a day", "Hit the road"], correct: 0 },
      { target: "SPILL THE BEANS", prompt: "Which idiom means: To disclose a secret or reveal confidential info prematurely?", options: ["Spill the beans", "Bark up wrong tree", "Cut corners", "Blow hot & cold"], correct: 0 },
      { target: "HIT THE SACK", prompt: "Which idiom means: To go to bed or go to sleep?", options: ["Hit the sack", "Hit the ceiling", "Bite the bullet", "Hit the fan"], correct: 0 },
      { target: "MIDNIGHT OIL", prompt: "Which idiom means: To work or study late into the night?", options: ["Burn the midnight oil", "See eye to eye", "Under the weather", "Miss the boat"], correct: 0 }
    ]
  };

  let waveList = [];
  let currentWaveIdx = 0;
  let streak = 0;
  let shieldHp = 100;
  let maxShieldHp = 100;
  let cometSpeedMultiplier = 0.75;
  let currentPresetKey = "c1_vocab";
  let animLoop = false;
  let comets = [];
  let particles = [];

  function init() {
    try {
      const saved = localStorage.getItem("nexus_meteor_targets_v4");
      if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed) && parsed.length > 0) {
          waveList = parsed;
        } else {
          waveList = JSON.parse(JSON.stringify(PRESET_PACKS.c1_vocab));
        }
      } else {
        waveList = JSON.parse(JSON.stringify(PRESET_PACKS.c1_vocab));
      }
      const savedSpeed = localStorage.getItem("nexus_meteor_speed_v4");
      if (savedSpeed) cometSpeedMultiplier = parseFloat(savedSpeed) || 0.75;
      const savedShield = localStorage.getItem("nexus_meteor_shield_v4");
      if (savedShield) {
        maxShieldHp = parseInt(savedShield, 10) || 100;
        shieldHp = maxShieldHp;
      }
    } catch (e) {
      waveList = JSON.parse(JSON.stringify(PRESET_PACKS.c1_vocab));
    }
  }

  function startWave() {
    if (!waveList || !waveList.length) init();
    shieldHp = maxShieldHp;
    streak = 0;
    updateHUD();
    spawnNextComet();
    if (!animLoop) {
      animLoop = true;
      requestAnimationFrame(renderCanvasLoop);
    }
  }

  function updateHUD() {
    const stEl = document.getElementById("meteorStreakBadge");
    const shEl = document.getElementById("meteorShieldBadge");
    if (stEl) stEl.textContent = `🔥 Streak: ${streak}`;
    if (shEl) {
      shEl.textContent = `🛡️ Shield: ${shieldHp}%`;
      shEl.style.color = shieldHp > 30 ? "var(--neon-cyan)" : "var(--red)";
    }
  }

  function spawnNextComet() {
    if (!waveList.length) init();
    const item = waveList[currentWaveIdx % waveList.length];
    currentWaveIdx++;

    comets = [{
      x: 120 + Math.random() * 660,
      y: 30,
      vy: (0.65 + Math.random() * 0.45) * cometSpeedMultiplier,
      r: 28,
      label: item.target,
      item: item
    }];

    const pText = document.getElementById("meteorPromptText");
    const gBox = document.getElementById("meteorOptionsGrid");
    if (pText) pText.textContent = item.prompt;
    if (gBox) {
      const opts = shuffleArray([...item.options]);
      gBox.innerHTML = opts.map((opt, i) => `
        <button class="btn-tactile btn-cyan" style="padding:14px; font-size:1.05rem;" onclick="MeteorDefenseMod.chooseDefenseTarget('${escapeHtml(opt)}', '${escapeHtml(item.options[item.correct])}')">
          <span class="keycap-badge">${i + 1}</span> ${escapeHtml(opt)}
        </button>
      `).join("");
    }
  }

  function chooseDefenseTarget(selected, correct) {
    const isOk = selected.toLowerCase() === correct.toLowerCase();
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;

    if (isOk) {
      streak++;
      if (typeof SoundEngine !== "undefined") SoundEngine.laser();
      if (comets.length) {
        const c = comets[0];
        spawnCometExplosion(c.x, c.y, "#ff5e9c", "#00f0ff");
      }
      comets = [];
      if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
      if (window.App) window.App.adjustScore(activeTeam, 20, true);
      updateHUD();
      setTimeout(spawnNextComet, 700);
    } else {
      streak = 0;
      shieldHp = Math.max(0, shieldHp - 25);
      if (typeof SoundEngine !== "undefined") SoundEngine.wrong();
      if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
      updateHUD();
      if (shieldHp <= 0) {
        if (window.App) window.App.showToast("🚨 PLANETARY SHIELD BREACHED! Emergency reset.");
        shieldHp = maxShieldHp;
      }
    }
  }

  function triggerEMP() {
    if (typeof SoundEngine !== "undefined") SoundEngine.laser();
    if (comets.length) {
      const c = comets[0];
      spawnCometExplosion(c.x, c.y, "#ffd966", "#ffffff");
      comets = [];
    }
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;
    if (window.App) window.App.adjustScore(activeTeam, 10, true);
    setTimeout(spawnNextComet, 600);
  }

  function spawnCometExplosion(x, y, col1, col2) {
    for (let i = 0; i < 30; i++) {
      const a = Math.random() * Math.PI * 2;
      const sp = 2 + Math.random() * 7;
      particles.push({
        x, y,
        vx: Math.cos(a) * sp, vy: Math.sin(a) * sp,
        r: 3 + Math.random() * 4,
        color: i % 2 === 0 ? col1 : col2,
        alpha: 1
      });
    }
  }

  function renderCanvasLoop() {
    const canvas = document.getElementById("meteorCanvas");
    const parent = document.getElementById("viewMeteorDefense");
    if (!canvas || !parent || !parent.classList.contains("active") || document.hidden) {
      animLoop = false;
      return;
    }

    const ctx = canvas.getContext("2d");
    const W = canvas.width, H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    // Planetary Shield Arc at Bottom
    ctx.save();
    ctx.strokeStyle = shieldHp > 30 ? "rgba(0, 240, 255, 0.65)" : "rgba(255, 71, 71, 0.75)";
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.arc(W / 2, H + 180, 260, Math.PI * 1.15, Math.PI * 1.85);
    ctx.stroke();
    ctx.restore();

    // Render & Move Comets
    for (let i = comets.length - 1; i >= 0; i--) {
      const c = comets[i];
      c.y += c.vy;

      // Comet tail
      ctx.save();
      const grad = ctx.createLinearGradient(c.x, c.y, c.x, c.y - 70);
      grad.addColorStop(0, "#ff5e9c");
      grad.addColorStop(1, "transparent");
      ctx.strokeStyle = grad;
      ctx.lineWidth = 8;
      ctx.beginPath();
      ctx.moveTo(c.x, c.y);
      ctx.lineTo(c.x, c.y - 65);
      ctx.stroke();

      // Comet Head
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.arc(c.x, c.y, c.r, 0, Math.PI * 2);
      ctx.fill();

      // Label
      ctx.fillStyle = "#050814";
      ctx.font = "900 12px 'Fira Code', monospace";
      ctx.textAlign = "center";
      ctx.fillText(c.label.slice(0, 14), c.x, c.y + 4);
      ctx.restore();

      // Breach check
      if (c.y >= H - 50) {
        shieldHp = Math.max(0, shieldHp - 25);
        spawnCometExplosion(c.x, c.y, "#ff4747", "#ff9900");
        comets.splice(i, 1);
        updateHUD();
        setTimeout(spawnNextComet, 800);
      }
    }

    // Render Particles
    for (let p of particles) {
      p.x += p.vx;
      p.y += p.vy;
      p.alpha -= 0.028;
      if (p.alpha > 0) {
        ctx.save();
        ctx.globalAlpha = p.alpha;
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }
    particles = particles.filter(p => p.alpha > 0);

    requestAnimationFrame(renderCanvasLoop);
  }

  /* -------------------------------------------------------------
     METEOR DEFENSE CUSTOMIZER & WAVE EDITOR METHODS
     ------------------------------------------------------------- */
  let editorTargetDraft = [];

  function openEditor() {
    if (!waveList.length) init();
    editorTargetDraft = JSON.parse(JSON.stringify(waveList));

    const spEl = document.getElementById("meteorSpeedSelect");
    const shEl = document.getElementById("meteorShieldSelect");
    if (spEl) spEl.value = String(cometSpeedMultiplier);
    if (shEl) shEl.value = String(maxShieldHp);

    renderEditorList();
    const modal = document.getElementById("meteorEditorModal");
    if (modal) modal.classList.add("active");
  }

  function closeEditor() {
    const modal = document.getElementById("meteorEditorModal");
    if (modal) modal.classList.remove("active");
    const bBox = document.getElementById("meteorBulkBox");
    if (bBox) bBox.style.display = "none";
  }

  function renderEditorList() {
    const container = document.getElementById("meteorEditorTargetList");
    if (!container) return;

    if (!editorTargetDraft.length) {
      container.innerHTML = '<div style="color:var(--text-dim); text-align:center; padding:20px;">No comets yet! Click "+ Add Comet" or "Load Preset" above.</div>';
      return;
    }

    container.innerHTML = editorTargetDraft.map((item, idx) => `
      <div style="padding:14px; border-radius:14px; background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.1); display:flex; flex-direction:column; gap:8px;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="font-weight:900; color:var(--neon-pink); font-size:0.9rem;">☄️ Comet #${idx + 1}</span>
          <button class="btn-tactile btn-red" style="padding:4px 10px; font-size:0.75rem;" onclick="MeteorDefenseMod.deleteTarget(${idx})">🗑️ Delete</button>
        </div>
        <div style="display:grid; grid-template-columns:180px 1fr; gap:10px;">
          <div>
            <label style="font-size:0.75rem; color:var(--text-dim);">Target Name / Formula:</label>
            <input type="text" class="studio-input" value="${escapeHtml(item.target)}" onchange="MeteorDefenseMod.updateTargetField(${idx}, 'target', this.value)" style="margin-top:2px;">
          </div>
          <div>
            <label style="font-size:0.75rem; color:var(--text-dim);">Mission Question / Prompt:</label>
            <input type="text" class="studio-input" value="${escapeHtml(item.prompt)}" onchange="MeteorDefenseMod.updateTargetField(${idx}, 'prompt', this.value)" style="margin-top:2px;">
          </div>
        </div>
        <div>
          <label style="font-size:0.75rem; color:var(--text-dim);">Options (Select radio for correct answer):</label>
          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:8px; margin-top:4px;">
            ${item.options.map((opt, optIdx) => `
              <div style="display:flex; align-items:center; gap:6px; background:rgba(0,0,0,0.3); padding:4px 8px; border-radius:8px;">
                <input type="radio" name="opt_corr_${idx}" ${item.correct === optIdx ? "checked" : ""} onchange="MeteorDefenseMod.updateTargetField(${idx}, 'correct', ${optIdx})">
                <input type="text" class="studio-input" value="${escapeHtml(opt)}" onchange="MeteorDefenseMod.updateOptionField(${idx}, ${optIdx}, this.value)" style="font-size:0.8rem; padding:4px 8px;">
              </div>
            `).join("")}
          </div>
        </div>
      </div>
    `).join("");
  }

  function updateTargetField(idx, field, val) {
    if (editorTargetDraft[idx]) {
      editorTargetDraft[idx][field] = val;
    }
  }

  function updateOptionField(idx, optIdx, val) {
    if (editorTargetDraft[idx] && editorTargetDraft[idx].options) {
      editorTargetDraft[idx].options[optIdx] = val;
    }
  }

  function addBlankTarget() {
    editorTargetDraft.push({
      target: "NEW_WORD",
      prompt: "What does this target mean?",
      options: ["Correct Definition", "Wrong Option 1", "Wrong Option 2", "Wrong Option 3"],
      correct: 0
    });
    renderEditorList();
  }

  function deleteTarget(idx) {
    editorTargetDraft.splice(idx, 1);
    renderEditorList();
  }

  function loadPreset(presetKey) {
    if (PRESET_PACKS[presetKey]) {
      editorTargetDraft = JSON.parse(JSON.stringify(PRESET_PACKS[presetKey]));
      currentPresetKey = presetKey;
      renderEditorList();
      if (window.App) window.App.showToast(`Loaded ${presetKey.toUpperCase()} preset pack!`);
    }
  }

  function cyclePreset() {
    const keys = Object.keys(PRESET_PACKS);
    const nextIdx = (keys.indexOf(currentPresetKey) + 1) % keys.length;
    currentPresetKey = keys[nextIdx];
    waveList = JSON.parse(JSON.stringify(PRESET_PACKS[currentPresetKey]));
    try {
      localStorage.setItem("nexus_meteor_targets_v4", JSON.stringify(waveList));
    } catch (e) {}
    startWave();
    if (window.App) window.App.showToast(`☄️ Meteor Defense switched to ${currentPresetKey.toUpperCase()} preset!`);
  }

  function toggleBulkImportBox() {
    const box = document.getElementById("meteorBulkBox");
    if (box) {
      box.style.display = box.style.display === "none" ? "block" : "none";
      if (box.style.display === "block") {
        document.getElementById("meteorBulkTextarea").value = JSON.stringify(editorTargetDraft, null, 2);
      }
    }
  }

  function applyBulkJSON() {
    try {
      const txt = document.getElementById("meteorBulkTextarea").value;
      const parsed = JSON.parse(txt);
      if (Array.isArray(parsed) && parsed.length > 0) {
        editorTargetDraft = parsed;
        renderEditorList();
        document.getElementById("meteorBulkBox").style.display = "none";
        if (window.App) window.App.showToast(`Applied ${parsed.length} comets from JSON!`);
      } else {
        alert("Invalid JSON format. Must be an array of objects.");
      }
    } catch (e) {
      alert("JSON parse error: " + e.message);
    }
  }

  function exportTargetsJSON() {
    const jsonStr = JSON.stringify(editorTargetDraft, null, 2);
    try {
      navigator.clipboard.writeText(jsonStr);
      if (window.App) window.App.showToast("Copied Comet JSON to clipboard!");
    } catch (e) {
      prompt("Copy Comet JSON:", jsonStr);
    }
  }

  function restoreDefaultTargets() {
    editorTargetDraft = JSON.parse(JSON.stringify(PRESET_PACKS.c1_vocab));
    renderEditorList();
    if (window.App) window.App.showToast("Restored C1 Vocab default comets.");
  }

  function saveEditorTargets() {
    if (!editorTargetDraft.length) {
      alert("Please add at least one comet target!");
      return;
    }

    const spEl = document.getElementById("meteorSpeedSelect");
    const shEl = document.getElementById("meteorShieldSelect");
    if (spEl) cometSpeedMultiplier = parseFloat(spEl.value) || 0.75;
    if (shEl) maxShieldHp = parseInt(shEl.value, 10) || 100;

    waveList = JSON.parse(JSON.stringify(editorTargetDraft));

    try {
      localStorage.setItem("nexus_meteor_targets_v4", JSON.stringify(waveList));
      localStorage.setItem("nexus_meteor_speed_v4", String(cometSpeedMultiplier));
      localStorage.setItem("nexus_meteor_shield_v4", String(maxShieldHp));
    } catch (e) {}

    closeEditor();
    startWave();
    if (window.App) window.App.showToast(`🚀 Deployed ${waveList.length} Comets at ${cometSpeedMultiplier}x speed!`);
  }

  return {
    init,
    startWave,
    chooseDefenseTarget,
    triggerEMP,
    openEditor,
    closeEditor,
    addBlankTarget,
    deleteTarget,
    updateTargetField,
    updateOptionField,
    loadPreset,
    cyclePreset,
    toggleBulkImportBox,
    applyBulkJSON,
    exportTargetsJSON,
    restoreDefaultTargets,
    saveEditorTargets
  };
})();"""

    if re.search(old_meteor_mod_pattern, html, flags=re.DOTALL):
        html = re.sub(old_meteor_mod_pattern, enhanced_meteor_mod, html, flags=re.DOTALL)
        print("Upgraded MeteorDefenseMod with customizable editor.")
    else:
        print("Notice: regex match for MeteorDefenseMod not found, replacing via direct anchor...")
        idx = html.find("const MeteorDefenseMod = (function() {")
        if idx != -1:
            end_idx = html.find("})();", idx)
            if end_idx != -1:
                html = html[:idx] + enhanced_meteor_mod + html[end_idx + 5:]
                print("Replaced MeteorDefenseMod via anchor substring.")

    # 5. Enhance CyberCodebreakerMod with real interactive codebreakerEditorModal
    old_codebreaker_openEditor = """  function openEditor() {
    alert("Teacher Puzzle Editor available in Studio ➔ 💻 Cyber Codebreaker tab!");
  }"""

    new_codebreaker_editor = """  let editorPuzzleDraft = [];

  function openEditor() {
    editorPuzzleDraft = JSON.parse(JSON.stringify(PUZZLE_BANK));
    renderEditorList();
    const modal = document.getElementById("codebreakerEditorModal");
    if (modal) modal.classList.add("active");
  }

  function renderEditorList() {
    const container = document.getElementById("codebreakerEditorList");
    if (!container) return;
    container.innerHTML = editorPuzzleDraft.map((p, idx) => `
      <div style="padding:14px; border-radius:14px; background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.1); display:flex; flex-direction:column; gap:8px;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="font-weight:900; color:var(--neon-cyan); font-size:0.9rem;">💻 Puzzle #${idx + 1} (${p.type})</span>
          <button class="btn-tactile btn-red" style="padding:4px 10px; font-size:0.75rem;" onclick="CyberCodebreakerMod.deletePuzzle(${idx})">🗑️ Delete</button>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
          <div>
            <label style="font-size:0.75rem; color:var(--text-dim);">Cipher Snippet / Scrambled Word:</label>
            <input type="text" class="studio-input" value="${escapeHtml(p.snippet || p.scrambled || '')}" onchange="CyberCodebreakerMod.updatePuzzle(${idx}, 'snippet', this.value)">
          </div>
          <div>
            <label style="font-size:0.75rem; color:var(--text-dim);">Correct Fix / Unscrambled Word:</label>
            <input type="text" class="studio-input" value="${escapeHtml(p.solution || p.word || '')}" onchange="CyberCodebreakerMod.updatePuzzle(${idx}, 'solution', this.value)">
          </div>
        </div>
        <div>
          <label style="font-size:0.75rem; color:var(--text-dim);">Teacher Hint:</label>
          <input type="text" class="studio-input" value="${escapeHtml(p.hint || '')}" onchange="CyberCodebreakerMod.updatePuzzle(${idx}, 'hint', this.value)">
        </div>
      </div>
    `).join("");
  }

  function addBlankPuzzle() {
    editorPuzzleDraft.push({
      type: "GLITCH",
      snippet: "def greet()\\n  print('Hi')",
      solution: "def greet():\\n  print('Hi')",
      hint: "Missing colon after function signature!",
      options: ["Add colon ':'", "Change print", "Remove def", "Capitalize Def"],
      correct: 0
    });
    renderEditorList();
  }

  function deletePuzzle(idx) {
    editorPuzzleDraft.splice(idx, 1);
    renderEditorList();
  }

  function updatePuzzle(idx, field, val) {
    if (editorPuzzleDraft[idx]) {
      editorPuzzleDraft[idx][field] = val;
    }
  }

  function saveEditorPuzzles() {
    PUZZLE_BANK.length = 0;
    editorPuzzleDraft.forEach(p => PUZZLE_BANK.push(p));
    try {
      localStorage.setItem("nexus_codebreaker_puzzles_v4", JSON.stringify(PUZZLE_BANK));
    } catch(e) {}
    document.getElementById("codebreakerEditorModal")?.classList.remove("active");
    startPuzzle();
    if (window.App) window.App.showToast(`Saved ${PUZZLE_BANK.length} Codebreaker puzzles!`);
  }"""

    if old_codebreaker_openEditor in html:
        html = html.replace(old_codebreaker_openEditor, new_codebreaker_editor, 1)
        # Also expose the new functions
        html = html.replace(
            "return { init, startPuzzle, checkMC, checkAnagram, powerupFreeze, powerupBypass, openEditor };",
            "return { init, startPuzzle, checkMC, checkAnagram, powerupFreeze, powerupBypass, openEditor, addBlankPuzzle, deletePuzzle, updatePuzzle, saveEditorPuzzles };",
            1
        )
        print("Replaced CyberCodebreakerMod alert with full interactive modal editor.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Step 3 complete.")

if __name__ == "__main__":
    main()
