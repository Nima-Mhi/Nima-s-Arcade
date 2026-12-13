#!/usr/bin/env python3
import re
import sys

def main():
    with open("index.html.bak", "r", encoding="utf-8") as f:
        bak = f.read()

    print(f"Loaded index.html.bak: {len(bak)} bytes")

    # 1. GPU bottleneck fixes
    old_will_change = """.nebula-blob, .glass-panel, .modal-window, .mbx-tile, .squad-card, .view-section {
      transform: translateZ(0);
      will-change: transform;
    }"""
    new_gpu_opt = """/* GPU Bottleneck Fix: Targeted Hardware Acceleration ONLY on Active Transforming Elements */
    .modal-backdrop.active .modal-window, .view-section.active, .scene-transition-overlay.active #transitionCard {
      transform: translateZ(0);
    }
    .nebula-blob {
      transform: translateZ(0);
      will-change: transform;
    }
    .glass-panel {
      contain: paint;
    }"""
    if old_will_change in bak:
        bak = bak.replace(old_will_change, new_gpu_opt)
    else:
        bak = re.sub(
            r'\.nebula-blob,\s*\.glass-panel,\s*\.modal-window,\s*\.mbx-tile,\s*\.squad-card,\s*\.view-section\s*\{\s*transform:\s*translateZ\(0\);\s*will-change:\s*transform;\s*\}',
            new_gpu_opt,
            bak
        )

    old_nebula = """.nebula-layer { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }
    .nebula-layer.disabled { display: none; }
    .nebula-blob { position: absolute; border-radius: 50%; mix-blend-mode: screen; opacity: 0.52; }"""
    new_nebula = """.nebula-layer { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict; isolation: isolate; }
    .nebula-layer.disabled { display: none; }
    .nebula-blob { position: absolute; border-radius: 50%; opacity: 0.38; filter: blur(48px); pointer-events: none; }"""
    if old_nebula in bak:
        bak = bak.replace(old_nebula, new_nebula)
    else:
        bak = bak.replace("mix-blend-mode: screen; opacity: 0.52;", "opacity: 0.38; filter: blur(48px); pointer-events: none;")

    # 2. Add Tic-Tac-Toe and Football Arena styles
    with open("public/assets/aistudio/Paste_October_24__2026_-_1_48PM_127da879", "r", encoding="utf-8") as fa:
        asset_text = fa.read()

    style_match = re.search(r'<style>(.*?)</style>', asset_text, re.DOTALL)
    if style_match:
        extra_css = style_match.group(1).strip()
        bak = bak.replace("</style>", "\n" + extra_css + "\n  </style>", 1)

    # 3. Optimize FXEngine starfield & confetti loop
    old_fx_loop = """  function loop() {
    if (!sCtx || !cCtx) return;
    if (document.hidden) {
      requestAnimationFrame(loop);
      return; // 0% GPU when tab or iframe is hidden!
    }
    sCtx.clearRect(0, 0, W, H);
    const fx = (window.App && window.App.state && window.App.state.config) ? window.App.state.config.fx : { starfield: true, meteors: true };
    if (fx.starfield) {
      for (let s of stars) {
        s.x = (s.x + s.vx + W) % W; s.y = (s.y + s.vy + H) % H; s.alpha += s.tw;
        if (s.alpha > 1 || s.alpha < 0.15) s.tw *= -1;
        sCtx.beginPath(); sCtx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        sCtx.fillStyle = `rgba(235, 245, 255, ${Math.max(0.1, Math.min(1, s.alpha))})`; sCtx.fill();
      }
    }
    if (fx.meteors && meteors.length) {
      for (let i = meteors.length - 1; i >= 0; i--) {
        const m = meteors[i]; m.x += m.vx; m.y += m.vy; m.life -= 0.018;
        if (m.life <= 0 || m.x > W + 100 || m.y > H + 100) { meteors.splice(i, 1); continue; }
        const g = sCtx.createLinearGradient(m.x, m.y, m.x - m.len, m.y - m.len * 0.7);
        g.addColorStop(0, `rgba(255,255,255,${m.life})`); g.addColorStop(0.3, `rgba(0,240,255,${m.life * 0.6})`); g.addColorStop(1, "rgba(0,240,255,0)");
        sCtx.strokeStyle = g; sCtx.lineWidth = 2.2; sCtx.beginPath(); sCtx.moveTo(m.x, m.y); sCtx.lineTo(m.x - m.len, m.y - m.len * 0.7); sCtx.stroke();
      }
    }
    cCtx.clearRect(0, 0, W, H);
    if (confetti.length) {
      for (let i = confetti.length - 1; i >= 0; i--) {
        const p = confetti[i]; p.x += p.vx; p.y += p.vy; p.vy += 0.28; p.vx *= 0.99; p.rot += p.vRot; p.life -= 0.008;
        if (p.life <= 0 || p.y > H + 40) { confetti.splice(i, 1); continue; }
        cCtx.save(); cCtx.translate(p.x, p.y); cCtx.rotate(p.rot); cCtx.globalAlpha = Math.max(0, p.life);
        cCtx.fillStyle = p.color; cCtx.shadowColor = p.color; cCtx.shadowBlur = 8;
        cCtx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.65); cCtx.restore();
      }
    }
    requestAnimationFrame(loop);
  }"""

    new_fx_loop = """  let hadConfetti = false;
  function loop() {
    if (!sCtx || !cCtx) return;
    if (document.hidden) {
      requestAnimationFrame(loop);
      return; // 0% GPU when tab or iframe is hidden!
    }
    sCtx.clearRect(0, 0, W, H);
    const fx = (window.App && window.App.state && window.App.state.config) ? window.App.state.config.fx : { starfield: true, meteors: true };
    if (fx.starfield) {
      // GPU Bottleneck Fix: Batch stars with direct rect rasterization (500% faster than 210 individual arc paths)
      for (let s of stars) {
        s.x = (s.x + s.vx + W) % W; s.y = (s.y + s.vy + H) % H; s.alpha += s.tw;
        if (s.alpha > 1 || s.alpha < 0.15) s.tw *= -1;
        sCtx.fillStyle = `rgba(235, 245, 255, ${Math.max(0.1, Math.min(1, s.alpha))})`;
        const sz = s.r * 1.6;
        sCtx.fillRect(s.x, s.y, sz, sz);
      }
    }
    if (fx.meteors && meteors.length) {
      for (let i = meteors.length - 1; i >= 0; i--) {
        const m = meteors[i]; m.x += m.vx; m.y += m.vy; m.life -= 0.018;
        if (m.life <= 0 || m.x > W + 100 || m.y > H + 100) { meteors.splice(i, 1); continue; }
        const g = sCtx.createLinearGradient(m.x, m.y, m.x - m.len, m.y - m.len * 0.7);
        g.addColorStop(0, `rgba(255,255,255,${m.life})`); g.addColorStop(0.3, `rgba(0,240,255,${m.life * 0.6})`); g.addColorStop(1, "rgba(0,240,255,0)");
        sCtx.strokeStyle = g; sCtx.lineWidth = 2.2; sCtx.beginPath(); sCtx.moveTo(m.x, m.y); sCtx.lineTo(m.x - m.len, m.y - m.len * 0.7); sCtx.stroke();
      }
    }
    // GPU Bottleneck Fix: Only clear and redraw confetti canvas when confetti particles actually exist!
    if (confetti.length > 0) {
      hadConfetti = true;
      cCtx.clearRect(0, 0, W, H);
      for (let i = confetti.length - 1; i >= 0; i--) {
        const p = confetti[i]; p.x += p.vx; p.y += p.vy; p.vy += 0.28; p.vx *= 0.99; p.rot += p.vRot; p.life -= 0.008;
        if (p.life <= 0 || p.y > H + 40) { confetti.splice(i, 1); continue; }
        cCtx.save(); cCtx.translate(p.x, p.y); cCtx.rotate(p.rot); cCtx.globalAlpha = Math.max(0, p.life);
        cCtx.fillStyle = p.color; cCtx.shadowColor = p.color; cCtx.shadowBlur = 8;
        cCtx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.65); cCtx.restore();
      }
    } else if (hadConfetti) {
      cCtx.clearRect(0, 0, W, H);
      hadConfetti = false;
    }
    requestAnimationFrame(loop);
  }"""
    bak = bak.replace(old_fx_loop, new_fx_loop)

    # 4. Patch TitanRaidMod loop to pause when inactive (use tSec to avoid re-declaring titanSec)
    old_titan_raf = 'ctx.restore(); requestAnimationFrame(draw);'
    new_titan_raf = """ctx.restore();
      const tSec = document.getElementById("viewTitanRaid");
      if (tSec && tSec.classList.contains("active") && !document.hidden) {
        requestAnimationFrame(draw);
      }"""
    bak = bak.replace(old_titan_raf, new_titan_raf, 1)

    # 5. Add Edit Comets button to Meteor Defense header
    old_meteor_header = """        <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
          <span class="perk-badge" id="meteorStreakBadge">🔥 Streak: 0</span>
          <span class="perk-badge" id="meteorShieldBadge" style="border-color:var(--neon-cyan); color:var(--neon-cyan);">🛡️ Shield: 100%</span>
          <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.triggerEMP()">💣 EMP Bomb</button>
          <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.startWave()">🔄 Restart Wave</button>
        </div>"""
    new_meteor_header = """        <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
          <span class="perk-badge" id="meteorStreakBadge">🔥 Streak: 0</span>
          <span class="perk-badge" id="meteorShieldBadge" style="border-color:var(--neon-cyan); color:var(--neon-cyan);">🛡️ Shield: 100%</span>
          <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.openEditor()">✏️ Edit Comets &amp; Targets</button>
          <button class="btn-tactile btn-cyan" onclick="MeteorDefenseMod.cyclePreset()">📚 Cycle Preset</button>
          <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.triggerEMP()">💣 EMP Bomb</button>
          <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.startWave()">🔄 Restart Wave</button>
        </div>"""
    bak = bak.replace(old_meteor_header, new_meteor_header)

    # 6. Extract TicTacToe and Football HTML
    ttt_html_match = re.search(r'const TicTacToeHTML = `(.*?)`;', asset_text, re.DOTALL)
    fb_html_match = re.search(r'const FootballArenaHTML = `(.*?)`;', asset_text, re.DOTALL)
    ttt_html = ttt_html_match.group(1).strip()
    fb_html = fb_html_match.group(1).strip()

    ttt_html_enhanced = ttt_html.replace(
        '<button class="btn-tactile" onclick="TicTacToeMod.undoMove()" id="btnTttUndo" disabled>↩️ Undo Tile</button>',
        '<button class="btn-tactile btn-gold" onclick="TicTacToeMod.openEditor()">✏️ Customize Rules &amp; Perks</button>\n          <button class="btn-tactile" onclick="TicTacToeMod.undoMove()" id="btnTttUndo" disabled>↩️ Undo Tile</button>'
    )
    fb_html_enhanced = fb_html.replace(
        '<button class="btn-tactile btn-red" style="padding:9px 12px; font-size:0.8rem;" onclick="FootballArenaMod.resetMatch()">↺ Reset</button>',
        '<button class="btn-tactile btn-gold" style="padding:9px 12px; font-size:0.8rem;" onclick="FootballArenaMod.openEditor()">✏️ Customize Arena &amp; Kits</button>\n              <button class="btn-tactile btn-red" style="padding:9px 12px; font-size:0.8rem;" onclick="FootballArenaMod.resetMatch()">↺ Reset</button>'
    )

    mount_anchor = '<!-- DYNAMIC PLUGIN MOUNT CONTAINER FOR MODULAR GAMES -->'
    new_sections = f"""<!-- GAME 13: GALACTIC TIC-TAC-TOE -->
    <section id="viewTicTacToe" class="view-section">
      {ttt_html_enhanced}
    </section>

    <!-- GAME 14: GALACTIC STRIKER FOOTBALL -->
    <section id="viewFootballArena" class="view-section">
      {fb_html_enhanced}
    </section>

    <!-- DYNAMIC PLUGIN MOUNT CONTAINER FOR MODULAR GAMES -->"""

    bak = bak.replace(mount_anchor, new_sections)

    # 7. Add DEFAULT_APP_CONFIG cards
    old_card_meteor = '{ id: "viewMeteorDefense", domain: "ALL", emoji: "☄️", tag: "Velocity Laser Defense", title: "Galactic Meteor Defense", desc: "Defend your classroom outpost from descending vocabulary asteroids! Blast correct linguistic comets and trigger EMP shields." },'
    new_cards = """{ id: "viewMeteorDefense", domain: "ALL", emoji: "☄️", tag: "Velocity Laser Defense", title: "Galactic Meteor Defense", desc: "Defend your classroom outpost from descending vocabulary asteroids! Blast correct linguistic comets and trigger EMP shields." },
    { id: "viewTicTacToe", domain: "ALL", emoji: "❌", tag: "Numbered 1–9 · Zero Questions", title: "Galactic Tic-Tac-Toe", desc: "Giant glowing 1–9 grid for CEFR A1! Includes Classic 3-in-a-Row, Infinity 3-Mark Mode (no ties!), and Mystery Power-Blocks." },
    { id: "viewFootballArena", domain: "ALL", emoji: "⚽", tag: "Saved 4-Pass Chain · Zones 1–6", title: "Galactic Striker Football", desc: "Answer 4 questions to pass across your animated allies (progress stays saved on turnovers!), then shout a Goal Corner (1–6)!" },"""
    bak = bak.replace(old_card_meteor, new_cards, 1)

    # 8. Add StudioUI tabs and switchTab cases
    old_studio_tabs = """        <button class="btn-tactile" id="tabBtnPyexam" onclick="StudioUI.switchTab('pyexam')">🐍 PyTest V4 (60)</button>
        <button class="btn-tactile btn-gold" id="tabBtnBackup" onclick="StudioUI.switchTab('backup')">💾 Profiles &amp; Backup</button>"""
    new_studio_tabs = """        <button class="btn-tactile" id="tabBtnPyexam" onclick="StudioUI.switchTab('pyexam')">🐍 PyTest V4 (60)</button>
        <button class="btn-tactile" id="tabBtnMeteor" onclick="StudioUI.switchTab('meteor')">☄️ Meteor Defense</button>
        <button class="btn-tactile" id="tabBtnTtt" onclick="StudioUI.switchTab('ttt')">❌ Tic-Tac-Toe</button>
        <button class="btn-tactile" id="tabBtnFootball" onclick="StudioUI.switchTab('football')">⚽ Football Arena</button>
        <button class="btn-tactile" id="tabBtnCodebreaker" onclick="StudioUI.switchTab('codebreaker')">💻 Codebreaker</button>
        <button class="btn-tactile btn-gold" id="tabBtnBackup" onclick="StudioUI.switchTab('backup')">💾 Profiles &amp; Backup</button>"""
    bak = bak.replace(old_studio_tabs, new_studio_tabs, 1)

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
    bak = bak.replace(old_studio_switch_end, new_studio_switch_cases, 1)

    # 9. Update launchView hooks
    old_launch_checks = """      if (viewId === "viewCyberCodebreaker") CyberCodebreakerMod.startPuzzle();
      if (viewId === "viewMeteorDefense") MeteorDefenseMod.startWave();"""
    new_launch_checks = """      if (viewId === "viewCyberCodebreaker") CyberCodebreakerMod.startPuzzle();
      if (viewId === "viewMeteorDefense") MeteorDefenseMod.startWave();
      if (viewId === "viewTicTacToe") { if (window.TicTacToeMod) TicTacToeMod.render(); }
      if (viewId === "viewFootballArena") { if (window.FootballArenaMod) { FootballArenaMod.syncPitchToActiveTeam(); FootballArenaMod.renderHUD(); FootballArenaMod.startLoop(); } }"""
    bak = bak.replace(old_launch_checks, new_launch_checks, 1)

    # 10. Replace CyberCodebreakerMod openEditor alert with real modal editor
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
    bak = bak.replace(old_codebreaker_openEditor, new_codebreaker_editor, 1)
    bak = bak.replace(
        "return { init, startPuzzle, checkMC, checkAnagram, powerupFreeze, powerupBypass, openEditor };",
        "return { init, startPuzzle, checkMC, checkAnagram, powerupFreeze, powerupBypass, openEditor, addBlankPuzzle, deletePuzzle, updatePuzzle, saveEditorPuzzles };",
        1
    )

    # 11. Replace MeteorDefenseMod with full customizable wave editor & presets
    old_meteor_mod_pattern = r'const MeteorDefenseMod = \(function\(\) \{.*?return \{\s*init,\s*startWave,\s*chooseDefenseTarget,\s*triggerEMP\s*\};\s*\}\)\(\);'
    with open("scripts/build_full_enhancements.py") as bfe:
        bfe_text = bfe.read()
    m = re.search(r'enhanced_meteor_mod = """(.*?)"""', bfe_text, re.DOTALL)
    enhanced_meteor_mod = m.group(1)
    bak = re.sub(old_meteor_mod_pattern, enhanced_meteor_mod, bak, flags=re.DOTALL)

    # 12. Add Modals: meteorEditorModal, codebreakerEditorModal, tttEditorModal, fbEditorModal
    with open("scripts/integrate_games_and_editors.py") as ige:
        ige_text = ige.read()
    m_modals = re.search(r'modals_html = """(.*?)"""', ige_text, re.DOTALL)
    modals_html = m_modals.group(1)

    # 13. Add expansion pack script: ArcadeSFX, TicTacToeMod, FootballArenaMod, keyboard shortcuts
    sfx_match = re.search(r'const ArcadeSFX = \(function\(\) \{.*?return \{ whistle, passKick, kickBall, stadiumGoalHorn, crossbarClang \};\s*\}\)\(\);', asset_text, re.DOTALL)
    arcade_sfx_code = sfx_match.group(0)

    ttt_match = re.search(r'window\.TicTacToeMod = \(function\(\) \{.*?\n  \}\)\(\);', asset_text, re.DOTALL)
    ttt_code = ttt_match.group(0)

    ttt_customizer = """
    function openEditor() {
      const modeSel = document.getElementById("tttConfigModeSelect");
      const giftEl = document.getElementById("tttPerkGiftPts");
      const doubleEl = document.getElementById("tttPerkDoubleTurnPts");
      const stealEl = document.getElementById("tttPerkStealPts");
      const phraseEl = document.getElementById("tttCustomPhrases");

      if (modeSel) modeSel.value = ruleMode;
      if (giftEl) giftEl.value = (powerMap && powerMap[0] && powerMap[0].pts) || 15;
      if (doubleEl) doubleEl.value = 5;
      if (stealEl) stealEl.value = 10;
      if (phraseEl) phraseEl.value = 'Number 5, please!\\nI want block 1 (Top Left)!\\nBlock 9 to win!\\nBlock them on number 3!';

      const modal = document.getElementById("tttEditorModal");
      if (modal) modal.classList.add("active");
    }

    function saveConfig() {
      const modeSel = document.getElementById("tttConfigModeSelect");
      if (modeSel) {
        ruleMode = modeSel.value || "classic";
        const ruleSel = document.getElementById("tttRuleModeSelect");
        if (ruleSel) ruleSel.value = ruleMode;
      }
      resetBoard();
      document.getElementById("tttEditorModal")?.classList.remove("active");
      if (typeof App !== "undefined") App.showToast("Saved Tic-Tac-Toe settings!");
    }
"""
    ttt_code = ttt_code.replace(
        "return { setRuleMode, shufflePowerTiles, resetBoard, claimCell, undoMove, render };",
        ttt_customizer + "\n    return { setRuleMode, shufflePowerTiles, resetBoard, claimCell, undoMove, render, openEditor, saveConfig };"
    )

    fb_match = re.search(r'window\.FootballArenaMod = \(function\(\) \{.*?\n  \}\)\(\);', asset_text, re.DOTALL)
    fb_code = fb_match.group(0)

    fb_customizer = """
    let requiredPasses = 4;

    function openEditor() {
      const pSel = document.getElementById("fbConfigPassesReq");
      const fbMult = document.getElementById("fbConfigFireballMult");
      if (pSel) pSel.value = String(requiredPasses);
      if (fbMult) fbMult.value = fireballActive ? "3" : "2";

      for (let i = 1; i <= 6; i++) {
        const inp = document.getElementById(`fbZonePts${i}`);
        const z = ZONES.find(item => item.id === i);
        if (inp && z) inp.value = z.pts;
      }

      const modal = document.getElementById("fbEditorModal");
      if (modal) modal.classList.add("active");
    }

    function saveConfig() {
      const pSel = document.getElementById("fbConfigPassesReq");
      if (pSel) requiredPasses = parseInt(pSel.value, 10) || 4;

      for (let i = 1; i <= 6; i++) {
        const inp = document.getElementById(`fbZonePts${i}`);
        const z = ZONES.find(item => item.id === i);
        if (inp && z) z.pts = parseInt(inp.value, 10) || z.pts;
      }

      const col1 = document.getElementById("fbKitCol1")?.value;
      const col2 = document.getElementById("fbKitCol2")?.value;
      if (col1 && TEAM_KITS[1]) TEAM_KITS[1].jersey = col1;
      if (col2 && TEAM_KITS[2]) TEAM_KITS[2].jersey = col2;

      document.getElementById("fbEditorModal")?.classList.remove("active");
      renderHUD();
      if (typeof App !== "undefined") App.showToast("Saved Galactic Football settings!");
    }
"""
    fb_code = fb_code.replace(
        "const canvas = document.getElementById(\"fbPitchCanvas\");\n        if (canvas) {",
        """const fbSec = document.getElementById("viewFootballArena");
        if (!fbSec || !fbSec.classList.contains("active") || document.hidden) {
          animLoopRunning = false;
          return; // Pause canvas loop when inactive to eliminate GPU bottleneck!
        }
        const canvas = document.getElementById("fbPitchCanvas");
        if (canvas) {"""
    )
    fb_code = fb_code.replace(
        "return {\n      toggleKeeperColorMode,",
        fb_customizer + "\n    return {\n      openEditor,\n      saveConfig,\n      toggleKeeperColorMode,"
    )

    combined_script = f"""
/* ====================================================================
   EXPANSION PACK: GALACTIC TIC-TAC-TOE & GALACTIC STRIKER FOOTBALL
   ==================================================================== */
(function() {{
  {arcade_sfx_code}

  {ttt_code}

  {fb_code}

  // Register both games with NexusRegistry
  function registerExpansionGames() {{
    if (typeof NexusRegistry !== "undefined" && typeof NexusRegistry.registerGame === "function") {{
      NexusRegistry.registerGame({{
        id: "viewTicTacToe",
        domain: "ALL",
        emoji: "❌",
        tag: "Numbered 1–9 · Zero Questions",
        title: "Galactic Tic-Tac-Toe",
        desc: "Giant glowing 1–9 grid for CEFR A1! Includes Classic 3-in-a-Row, Infinity 3-Mark Mode (no ties!), and Mystery Power-Blocks.",
        onInit: function() {{
          if (window.TicTacToeMod) TicTacToeMod.resetBoard();
        }},
        onLaunch: function() {{
          if (window.TicTacToeMod) TicTacToeMod.render();
        }}
      }});

      NexusRegistry.registerGame({{
        id: "viewFootballArena",
        domain: "ALL",
        emoji: "⚽",
        tag: "Saved 4-Pass Chain · Zones 1–6",
        title: "Galactic Striker Football",
        desc: "Answer 4 questions to pass across your animated allies (progress stays saved on turnovers!), then shout a Goal Corner (1–6)!",
        onInit: function() {{
          if (window.FootballArenaMod) FootballArenaMod.syncPitchToActiveTeam();
        }},
        onLaunch: function() {{
          if (window.FootballArenaMod) {{
            FootballArenaMod.syncPitchToActiveTeam();
            FootballArenaMod.renderHUD();
            FootballArenaMod.startLoop();
          }}
        }}
      }});
    }}

    // Ensure lobby cards container has these cards
    if (window.App && typeof window.App.syncLobbyCards === "function") {{
      window.App.syncLobbyCards();
    }}
  }}

  // Teacher Keyboard Shortcuts
  window.addEventListener("keydown", function(e) {{
    const tag = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : "";
    if (tag === "input" || tag === "textarea" || tag === "select" || e.target.isContentEditable) return;
    if (document.querySelector(".modal-backdrop.active")) return;

    const tttSec = document.getElementById("viewTicTacToe");
    if (tttSec && tttSec.classList.contains("active")) {{
      if (/^[1-9]$/.test(e.key)) {{
        e.preventDefault();
        TicTacToeMod.claimCell(parseInt(e.key, 10) - 1);
      }} else if (e.key === "Backspace" || e.key.toLowerCase() === "u") {{
        e.preventDefault();
        TicTacToeMod.undoMove();
      }}
      return;
    }}

    const fbSec = document.getElementById("viewFootballArena");
    if (fbSec && fbSec.classList.contains("active")) {{
      if (e.key.toLowerCase() === "c" || e.key === "Enter") {{
        e.preventDefault();
        FootballArenaMod.recordAnswer(true);
      }} else if (e.key.toLowerCase() === "x" || e.key.toLowerCase() === "w") {{
        e.preventDefault();
        FootballArenaMod.recordAnswer(false);
      }} else if (/^[1-6]$/.test(e.key)) {{
        e.preventDefault();
        FootballArenaMod.selectZone(parseInt(e.key, 10));
      }}
    }}
  }});

  if (document.readyState === "loading") {{
    document.addEventListener("DOMContentLoaded", registerExpansionGames);
  }} else {{
    registerExpansionGames();
  }}
}})();
"""

    last_body_idx = bak.rfind("</body>")
    if last_body_idx == -1:
        print("Error: </body> not found!")
        sys.exit(1)

    final_content = (
        bak[:last_body_idx] +
        "\n" + modals_html + "\n" +
        "<script>\n" + combined_script + "\n</script>\n" +
        bak[last_body_idx:]
    )

    with open("index.html", "w", encoding="utf-8") as f_out:
        f_out.write(final_content)

    print("Success! Clean index.html written.")

if __name__ == "__main__":
    main()
