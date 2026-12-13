#!/usr/bin/env python3
"""
Master Builder: Nima's Arcade with ALL games from the file + all newly requested games,
with thorough debugging, GPU optimization, full 10 Ronin animations, Profile selection on launch,
Syntax Alchemist editor, Attendance Hub, Wheel & Dice, and full teacher customization.
"""
import re
import os

def build_all():
    # Read the clean baseline with full vocabulary
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Ensure Cyber Turf War HTML section exists
    turf_html = """
    <!-- VIEW 2: CYBER TURF WAR -->
    <section id="viewTurfWar" class="view-section">
      <div class="glass-panel edge-magenta" style="padding:24px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:14px;">
          <div>
            <h2 style="font-size:1.6rem; font-weight:900;">⬡ Cyber Turf War · Territory Hex Grid</h2>
            <p style="color:var(--text-dim); font-size:0.85rem;">Conquer glowing hexagonal sectors! Click enemy hexes to launch a high-speed Siege, or link a coast-to-coast Supply Bridge for +30 Pts!</p>
          </div>
          <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
            <label style="font-size:0.8rem; background:rgba(255,255,255,0.06); padding:7px 12px; border-radius:12px; cursor:pointer;">
              <input type="checkbox" id="turfAdjacencyToggle" onchange="TurfWarMod.toggleAdjacencyRule(this.checked)"> 🧭 Frontline Adjacency Rule
            </label>
            <button class="btn-tactile btn-gold" onclick="App.openStudio('questions')">✏️ Edit Arena Bank</button>
            <button class="btn-tactile btn-red" onclick="TurfWarMod.initBoard(true)">🔄 New Hex Map</button>
          </div>
        </div>
        <div class="hex-board-wrapper" id="hexGridContainer"></div>
      </div>
    </section>
    """

    if 'id="viewTurfWar"' not in html:
        html = html.replace('<!-- VIEW 3: RONIN KOMBAT ARENA -->', turf_html + '\n    <!-- VIEW 3: RONIN KOMBAT ARENA -->')

    # 2. Ensure Titan Raid (Overlord Chronos-X) HTML section exists
    titan_html = """
    <!-- VIEW: TITAN RAID (OVERLORD CHRONOS-X) -->
    <section id="viewTitanRaid" class="view-section">
      <div class="glass-panel edge-gold" style="padding:24px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:16px;">
          <div>
            <h2 style="font-size:1.6rem; font-weight:900;">🤖 The Raid Boss · Class Co-op Combat</h2>
            <p style="color:var(--text-dim); font-size:0.85rem;">Unite the classroom against Overlord Chronos-X! Build your Linguistic Combo Chain and protect the Aegis Shield from Breach State.</p>
          </div>
          <div style="display:flex; gap:10px; align-items:center;">
            <span class="perk-badge" id="raidComboBadge" style="font-size:0.9rem; padding:6px 14px;">🔥 COMBO: 1.0x (0 Streak)</span>
            <span class="perk-badge" id="raidPhaseBadge" style="font-size:0.9rem; padding:6px 14px; border-color:var(--neon-cyan); color:var(--neon-cyan);">PHASE 1: NORMAL</span>
            <button class="btn-tactile btn-red" onclick="TitanRaidMod.resetBoss()">🔄 Respawn Titan</button>
          </div>
        </div>

        <div class="raid-stage">
          <div class="boss-arena-box glass-panel" id="titanArenaBox">
            <div style="width:100%; margin-bottom:10px;">
              <div style="display:flex; justify-content:space-between; font-size:0.8rem; font-weight:800; margin-bottom:4px;">
                <span style="color:var(--red);">👹 OVERLORD CHRONOS-X HP</span>
                <span id="bossHpText">1000 / 1000</span>
              </div>
              <div class="hp-track"><div class="hp-fill" id="bossHpFill" style="width:100%;"></div></div>
            </div>

            <div style="width:100%; margin-bottom:10px;">
              <div style="display:flex; justify-content:space-between; font-size:0.8rem; font-weight:800; margin-bottom:4px;">
                <span style="color:var(--neon-cyan);" id="shieldLabelTitle">🛡️ CLASSROOM AEGIS SHIELD</span>
                <span id="classShieldText">300 / 300</span>
              </div>
              <div class="hp-track" style="height:14px;"><div class="shield-fill" id="classShieldFill" style="width:100%;"></div></div>
            </div>

            <canvas id="raidBossCanvas" width="420" height="290"></canvas>
            <div id="titanStatusLog" style="font-size:0.9rem; font-weight:700; color:var(--gold); text-align:center; margin-top:8px;">
              ⚡ Awaiting squad strike command...
            </div>
          </div>

          <div style="display:flex; flex-direction:column; gap:14px;">
            <div class="glass-panel" style="padding:18px; border-color:var(--neon-cyan);">
              <h3 style="color:var(--neon-cyan); margin-bottom:6px;">⚡ Light Plasma Strike (120 Base DMG)</h3>
              <p style="font-size:0.84rem; color:var(--text-dim); margin-bottom:12px;">Standard prompt. Scales with Combo Multiplier and awards +15 Squad Points.</p>
              <button class="btn-tactile btn-cyan" style="width:100%;" onclick="TitanRaidMod.launchAttack('light')">⚔️ Launch Light Strike</button>
            </div>

            <div class="glass-panel" style="padding:18px; border-color:var(--neon-pink);">
              <h3 style="color:var(--neon-pink); margin-bottom:6px;">☄️ Heavy Supernova Spell (280 Base DMG)</h3>
              <p style="font-size:0.84rem; color:var(--text-dim); margin-bottom:12px;">Hard challenge. Deals 280 Base DMG (+35 Pts)! Misses trigger a 75 DMG counter-attack.</p>
              <button class="btn-tactile btn-magenta" style="width:100%;" onclick="TitanRaidMod.launchAttack('heavy')">🔥 Cast Heavy Supernova</button>
            </div>

            <div class="glass-panel" style="padding:18px; border-color:var(--green);">
              <h3 style="color:var(--green); margin-bottom:6px;">🛠️ Recharge Aegis Shield (+100 Shield)</h3>
              <p style="font-size:0.84rem; color:var(--text-dim); margin-bottom:10px;">Restore +100 Classroom Shield, clear Breach State, and earn +10 Squad Points.</p>
              <button class="btn-tactile btn-green" style="width:100%;" onclick="TitanRaidMod.launchAttack('heal')">🛡️ Restore Aegis Shield</button>
            </div>
          </div>
        </div>
      </div>
    </section>
    """

    if 'id="viewTitanRaid"' not in html:
        html = html.replace('<!-- VIEW 4: HIGH ROLLER VAULT -->', titan_html + '\n    <!-- VIEW 4: HIGH ROLLER VAULT -->')

    # 3. Add TurfWarMod JavaScript implementation
    turf_js = """
const TurfWarMod = (function() {
  let hexSectors = [];
  let adjacencyRule = false;
  let bridgeAwarded = { 1: false, 2: false };
  const ROW_SIZES = [5, 4, 5, 5];

  function buildCoordinates() {
    const coords = [];
    let idx = 0;
    for (let r = 0; r < ROW_SIZES.length; r++) {
      for (let c = 0; c < ROW_SIZES[r]; c++) {
        coords.push({ index: idx++, row: r, col: c });
      }
    }
    return coords;
  }

  function areHexesAdjacent(a, b) {
    if (a.row === b.row) return Math.abs(a.col - b.col) === 1;
    if (Math.abs(a.row - b.row) === 1) {
      const aOffset = a.row % 2 === 1;
      if (aOffset) return (b.col === a.col || b.col === a.col + 1);
      return (b.col === a.col - 1 || b.col === a.col);
    }
    return false;
  }

  function isSelectableByActiveTeam(hex) {
    if (!adjacencyRule) return true;
    const act = App.state.activeTeam;
    const owned = hexSectors.filter(h => h.owner === act);
    if (owned.length === 0) {
      if (act === 1) return hex.col === 0;
      if (act === 2) return hex.col === ROW_SIZES[hex.row] - 1;
      return true;
    }
    return owned.some(o => areHexesAdjacent(o, hex));
  }

  function checkCoastToCoastBridge(teamNum) {
    if (bridgeAwarded[teamNum]) return;
    const owned = hexSectors.filter(h => h.owner === teamNum);
    const leftTouch = owned.filter(h => h.col === 0);
    const rightTouch = owned.filter(h => h.col === ROW_SIZES[h.row] - 1);
    if (!leftTouch.length || !rightTouch.length) return;

    const visited = new Set();
    const queue = [...leftTouch];
    while (queue.length) {
      const curr = queue.shift();
      if (visited.has(curr.index)) continue;
      visited.add(curr.index);
      if (curr.col === ROW_SIZES[curr.row] - 1) {
        bridgeAwarded[teamNum] = true;
        FXEngine.burstConfetti();
        App.adjustScore(teamNum, 30, false);
        App.showToast(`🌉 SUPPLY BRIDGE LINKED! ${App.state.teams[teamNum].name} earned +30 Bonus Pts!`);
        return;
      }
      owned.forEach(next => {
        if (!visited.has(next.index) && areHexesAdjacent(curr, next)) queue.push(next);
      });
    }
  }

  function toggleAdjacencyRule(val) {
    adjacencyRule = !!val;
    SoundEngine.chirp();
    renderHexGrid();
    App.showToast(adjacencyRule ? "🧭 Frontline Adjacency Rule ON!" : "🌐 Free-Roam Hex Selection ON!");
  }

  function initBoard(forceReset = false) {
    const pool = App.getFilteredArenaPool();
    if (!hexSectors.length || forceReset) {
      hexSectors = [];
      bridgeAwarded = { 1: false, 2: false };
      const conduits = [null, null, "STEAL", null, "DOUBLE", null, "SHIELD", null];
      const coords = buildCoordinates();
      for (let i = 0; i < 19; i++) {
        const q = pool[i % pool.length];
        hexSectors.push({
          index: i,
          row: coords[i].row,
          col: coords[i].col,
          owner: 0,
          conduit: conduits[i % conduits.length],
          promptId: q.id,
          points: q.points || 20
        });
      }
      if (forceReset) App.showToast("⬡ New Cyber Turf Hex Map generated!");
    }
    renderHexGrid();
  }

  function renderHexGrid() {
    const box = document.getElementById("hexGridContainer"); if (!box) return;
    const rows = [hexSectors.slice(0, 5), hexSectors.slice(5, 9), hexSectors.slice(9, 14), hexSectors.slice(14, 19)];
    const act = App.state.activeTeam;
    box.innerHTML = rows.map((row, rIdx) => `
      <div class="hex-row ${rIdx % 2 === 1 ? "offset" : ""}">
        ${row.map(h => {
          const selectable = isSelectableByActiveTeam(h);
          let cls = h.owner > 0 ? `owner-${h.owner} conquered` : "";
          if (!selectable && h.owner !== act) cls += " fog-locked";
          else if (adjacencyRule && selectable && h.owner !== act) cls += " frontline-target";
          const ic = h.owner === 1 ? "🐉" : h.owner === 2 ? "⚡" : h.owner === 3 ? "👑" : h.owner === 4 ? "🛡️" : "⬡";
          const subLbl = (h.owner !== 0 && h.owner !== act) ? `⚔️ SIEGE` : `+${h.points}`;
          return `<button class="hex-cell ${cls}" onclick="TurfWarMod.selectHex(${h.index})">
            <span style="font-size:0.72rem; color:var(--text-dim);">SEC-${h.index+1}</span>
            <span style="font-size:1.35rem;">${ic}</span>
            <span style="font-size:0.68rem; color:var(--gold);">${subLbl}</span>
          </button>`;
        }).join("")}
      </div>
    `).join("");
  }

  function selectHex(idx) {
    const s = hexSectors[idx]; if (!s) return;
    const act = App.state.activeTeam;
    if (s.owner === act) {
      App.showToast("🛡️ Your squad already controls this sector!");
      return;
    }
    if (!isSelectableByActiveTeam(s)) {
      SoundEngine.wrong();
      App.showToast("🧭 Out of range! Must attack adjacent to your frontline.");
      return;
    }

    const isSiege = s.owner !== 0 && s.owner !== act;
    SoundEngine.chirp();
    const pool = App.getFilteredArenaPool();
    const foundPrompt = pool.find(q => q.id === s.promptId);
    const p = foundPrompt ? foundPrompt : pool[idx % pool.length];
    const siegePrompt = isSiege ? Object.assign({}, p, { timeLimit: 12, category: `⚔️ HEX SIEGE · ${p.category}` }) : p;

    ChallengeEngine.openChallenge(siegePrompt, {
      pointsOverride: isSiege ? s.points + 10 : s.points,
      onResult: (ok, delta) => {
        App.pushHistory();
        const count = App.state.config.activeTeamCount ? App.state.config.activeTeamCount : 2;
        const oth = (act % count) + 1;
        if (ok) {
          s.owner = act;
          App.adjustScore(act, delta, false);
          App.state.teams[act].perks = App.state.teams[act].perks || [];
          if (s.conduit === "STEAL") { SoundEngine.laser(); App.transferPoints(oth, act, 15); s.conduit = null; }
          else if (s.conduit === "DOUBLE") { SoundEngine.laser(); App.state.teams[act].perks.push("⚡ 2x Boost"); App.showToast("⚡ Power Conduit: 2x Boost earned!"); s.conduit = null; }
          else if (s.conduit === "SHIELD") { SoundEngine.laser(); App.state.teams[act].perks.push("🛡️ Shield"); App.showToast("🛡️ Power Conduit: Defensive Shield earned!"); s.conduit = null; }
          checkCoastToCoastBridge(act);
          if (hexSectors.every(h => h.owner !== 0)) FXEngine.burstConfetti();
        }
        App.switchTurn(false); renderHexGrid(); App.updateScoreboardDOM(); App.saveState();
      }
    });
  }

  return {
    initBoard,
    selectHex,
    toggleAdjacencyRule,
    getSnapshot: () => JSON.parse(JSON.stringify(hexSectors)),
    restoreSnapshot: (snap) => { hexSectors = snap; renderHexGrid(); }
  };
})();
    """

    if 'const TurfWarMod =' not in html:
        html = html.replace('// TurfWarMod completely removed per specification', turf_js)

    # 4. Add TitanRaidMod JavaScript implementation
    titan_js = """
const TitanRaidMod = (function() {
  let bossHp = 1000, maxBossHp = 1000, classShield = 300, maxShield = 300;
  let animRunning = false, bossHitFlash = 0, qCursor = 0, comboStreak = 0;

  function getComboMultiplier() {
    if (comboStreak >= 6) return 2.5;
    if (comboStreak >= 4) return 2.0;
    if (comboStreak >= 2) return 1.5;
    return 1.0;
  }

  function getBossPhase() {
    if (bossHp <= 250) return 3;
    if (bossHp <= 600) return 2;
    return 1;
  }

  function updateBars() {
    const hpEl = document.getElementById("bossHpText");
    const hpFill = document.getElementById("bossHpFill");
    const shieldEl = document.getElementById("classShieldText");
    const shieldFill = document.getElementById("classShieldFill");
    if (!hpEl || !hpFill || !shieldEl || !shieldFill) return;

    hpEl.textContent = `${bossHp} / ${maxBossHp}`;
    hpFill.style.width = `${(bossHp / maxBossHp) * 100}%`;
    shieldEl.textContent = `${classShield} / ${maxShield}`;
    shieldFill.style.width = `${(classShield / maxShield) * 100}%`;

    const mult = getComboMultiplier();
    const cBadge = document.getElementById("raidComboBadge");
    if (cBadge) cBadge.textContent = `🔥 COMBO: ${mult.toFixed(1)}x (${comboStreak} Streak)`;

    const phase = getBossPhase();
    const pBadge = document.getElementById("raidPhaseBadge");
    if (pBadge) {
      if (phase === 1) { pBadge.textContent = "PHASE 1: NORMAL"; pBadge.style.color = "var(--neon-cyan)"; }
      else if (phase === 2) { pBadge.textContent = "PHASE 2: SYNTAX DISTORTION"; pBadge.style.color = "var(--gold)"; }
      else { pBadge.textContent = "PHASE 3: ENRAGE OVERDRIVE"; pBadge.style.color = "var(--red)"; }
    }

    const sTitle = document.getElementById("shieldLabelTitle");
    if (sTitle) {
      if (classShield === 0) {
        sTitle.textContent = "🚨 SHIELD BREACHED! (2X PENALTY & BOSS LIFESTEAL)";
        sTitle.style.color = "var(--red)";
      } else {
        sTitle.textContent = "🛡️ CLASSROOM AEGIS SHIELD";
        sTitle.style.color = "var(--neon-cyan)";
      }
    }
  }

  function spawnFloatingNumber(text, color) {
    const box = document.getElementById("titanArenaBox"); if (!box) return;
    const el = document.createElement("div"); el.className = "floating-dmg"; el.style.color = color;
    el.style.left = `${35 + Math.random() * 30}%`; el.style.top = "42%"; el.textContent = text;
    box.appendChild(el); setTimeout(() => el.remove(), 1100);
  }

  function launchAttack(type) {
    if (bossHp <= 0) { App.showToast("🏆 Titan defeated! Click Respawn Titan."); return; }
    SoundEngine.chirp();
    let pool = App.getFilteredArenaPool();
    const phase = getBossPhase();

    if (type === "heavy" || phase === 2) {
      const hardPool = pool.filter(q => q.difficulty === "Hard" || q.type === "scramble" || q.type === "error");
      if (hardPool.length) pool = hardPool;
    }

    const basePrompt = pool[qCursor++ % pool.length];
    const timeLimit = phase === 3 ? Math.max(10, Math.floor((basePrompt.timeLimit || 20) * 0.7)) : (basePrompt.timeLimit || 20);
    const p = Object.assign({}, basePrompt, { timeLimit });
    const basePts = type === "heavy" ? 35 : (type === "light" ? 15 : 10);

    ChallengeEngine.openChallenge(p, {
      pointsOverride: basePts,
      onResult: (ok) => {
        const logEl = document.getElementById("titanStatusLog");
        if (ok) {
          comboStreak++;
          const mult = getComboMultiplier();
          const finalPts = Math.round(basePts * mult);
          App.adjustScore(App.state.activeTeam, finalPts, true);
          if (type === "heal") {
            SoundEngine.laser();
            classShield = Math.min(maxShield, classShield + 100);
            spawnFloatingNumber("+100 SHIELD", "#4cff4c");
            logEl.textContent = `🛡️ Aegis Shield restored by +100! Combo at ${mult.toFixed(1)}x!`;
          } else {
            const baseDmg = type === "heavy" ? 280 : 120;
            const dmg = Math.round(baseDmg * mult);
            bossHp = Math.max(0, bossHp - dmg);
            bossHitFlash = 15;
            SoundEngine.laser();
            spawnFloatingNumber(`-${dmg} HP! (${mult.toFixed(1)}x)`, type === "heavy" ? "#ffd966" : "#00f0ff");
            logEl.textContent = `💥 Dealt ${dmg} DMG (${mult.toFixed(1)}x Combo) to Overlord Chronos-X!`;
            if (bossHp === 0) {
              FXEngine.burstConfetti();
              logEl.textContent = "🏆 VICTORY! Overlord Chronos-X has been vanquished!";
            }
          }
        } else {
          comboStreak = 0;
          const cDmg = type === "heavy" ? 75 : 40;
          FXEngine.triggerErrorShake();
          if (classShield === 0) {
            bossHp = Math.min(maxBossHp, bossHp + 80);
            App.adjustScore(App.state.activeTeam, -20, true);
            spawnFloatingNumber("BREACH! -20 PTS / BOSS +80 HP", "#ff4747");
            logEl.textContent = `🚨 UNSHIELDED BREACH HIT! Squad lost 20 Pts & Chronos-X drained +80 HP!`;
          } else {
            classShield = Math.max(0, classShield - cDmg);
            spawnFloatingNumber(`-${cDmg} SHIELD`, "#ff4747");
            logEl.textContent = `⚠️ Boss Counter-Attack! Depleted ${cDmg} Shield! Combo reset!`;
          }
        }
        App.switchTurn(false);
        updateBars();
      }
    });
  }

  function resetBoss() {
    bossHp = maxBossHp; classShield = maxShield; comboStreak = 0;
    updateBars(); SoundEngine.laser();
    App.showToast("🤖 Overlord Chronos-X Respawned!");
  }

  function startLoop() {
    updateBars(); if (animRunning) return; animRunning = true;
    const canvas = document.getElementById("raidBossCanvas"); if (!canvas) return;
    const ctx = canvas.getContext("2d"); let t = 0;
    function draw() {
      const sec = document.getElementById("viewTitanRaid");
      if (!sec || !sec.classList.contains("active") || document.hidden) {
        animRunning = false;
        return; // GPU optimization: pause loop when not visible
      }
      t += 0.04; ctx.clearRect(0, 0, canvas.width, canvas.height);
      const phase = getBossPhase();
      const cx = canvas.width / 2, cy = canvas.height / 2 + Math.sin(t * phase) * 8;
      ctx.save();
      if (bossHitFlash > 0) { bossHitFlash--; ctx.translate((Math.random() - 0.5) * 10, (Math.random() - 0.5) * 10); }
      const ringColor = phase === 3 ? "rgba(255,71,71,0.75)" : (phase === 2 ? "rgba(255,217,102,0.65)" : "rgba(255,42,133,0.55)");
      ctx.strokeStyle = bossHp > 0 ? ringColor : "rgba(100,116,139,0.3)"; ctx.lineWidth = 3.5;
      ctx.beginPath(); ctx.arc(cx, cy, 90, t, t + Math.PI * 1.4); ctx.stroke();
      ctx.strokeStyle = "rgba(0,240,255,0.65)"; ctx.beginPath(); ctx.arc(cx, cy, 104, -t * 1.2, -t * 1.2 + Math.PI * 1.1); ctx.stroke();
      ctx.fillStyle = bossHitFlash > 0 ? "#fff" : "#161b3d"; ctx.strokeStyle = bossHp > 0 ? "#00f0ff" : "#475569"; ctx.lineWidth = 4;
      ctx.beginPath();
      for (let i = 0; i < 6; i++) { const a = (Math.PI / 3) * i - Math.PI / 6; const rx = cx + Math.cos(a) * 66, ry = cy + Math.sin(a) * 66; if (i === 0) ctx.moveTo(rx, ry); else ctx.lineTo(rx, ry); }
      ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle = bossHp > 0 ? (phase === 3 ? "#ff4747" : "#ff2a85") : "#334155"; ctx.shadowColor = "#ff2a85"; ctx.shadowBlur = bossHp > 0 ? 18 : 0;
      ctx.fillRect(cx - 36, cy - 12, 72, 18);
      ctx.beginPath(); ctx.arc(cx, cy + 26, 11 + Math.sin(t * 3) * 2, 0, Math.PI * 2); ctx.fillStyle = bossHp > 0 ? "#ffd966" : "#475569"; ctx.fill();
      ctx.restore(); requestAnimationFrame(draw);
    }
    draw();
  }

  return { launchAttack, resetBoss, startLoop };
})();
    """

    if 'const TitanRaidMod =' not in html:
        html = html.replace('// Titan Raid removed', titan_js)

    # 5. Update launchView to wire all games
    old_hooks_check = 'if (viewId === "viewBamboozle") BamboozleMod.renderBoard();'
    new_hooks = """      if (viewId === "viewBamboozle") BamboozleMod.renderBoard();
      if (viewId === "viewTurfWar" && typeof TurfWarMod !== "undefined") TurfWarMod.initBoard(false);
      if (viewId === "viewTitanRaid" && typeof TitanRaidMod !== "undefined") TitanRaidMod.startLoop();
      if (viewId === "viewRaidBoss" && window.SamuraiKombatMod) window.SamuraiKombatMod.startLoop();
      if (viewId === "viewHighRoller") HighRollerMod.initVaults(false);
      if (viewId === "viewVocabPro") VocabMod.init();
      if (viewId === "viewPiqTime") PiqMod.init();
      if (viewId === "viewPythonAcademy") PythonMod.init();
      if (viewId === "viewAttendance") AttendanceMod.renderTable();
      if (viewId === "viewWheelAndDice") WheelAndDiceMod.init();
      if (viewId === "viewCyberCodebreaker") CyberCodebreakerMod.startPuzzle();
      if (viewId === "viewMeteorDefense") MeteorDefenseMod.startWave();"""

    # Replace existing launchView block
    html = re.sub(
        r'if \(viewId === "viewBamboozle"\) BamboozleMod\.renderBoard\(\);.*?if \(viewId === "viewMeteorDefense"\) MeteorDefenseMod\.startWave\(\);',
        new_hooks,
        html,
        flags=re.DOTALL
    )

    # 6. Update DEFAULT_APP_CONFIG to include ALL games
    full_lobby_cards = """  lobbyCards: [
    { id: "viewRaidBoss", domain: "ALL", emoji: "⚔️", tag: "10 Animations + Blade Forge", title: "Ronin Kombat Arena", desc: "Hyper-realistic Red Ronin vs. Blue Shogun duel! All 10 distinct martial arts animations, Elemental Katana Forge, combo meters, and parry ripostes." },
    { id: "viewTitanRaid", domain: "ALL", emoji: "🤖", tag: "Co-op Raid + Combos", title: "Titan Raid · Overlord Chronos-X", desc: "Unite the classroom against Overlord Chronos-X! Build up 3x Combo Chains, survive Phase Transitions, and guard against Shield Breach." },
    { id: "viewTurfWar", domain: "ALL", emoji: "⬡", tag: "Hex Territory + Siege", title: "Cyber Turf War", desc: "Conquer glowing hexagonal sectors across the map. Toggle Frontline Adjacency, launch Enemy Hex Sieges, and link Supply Bridges!" },
    { id: "viewWheelAndDice", domain: "ALL", emoji: "🎡", tag: "Neon Wheel + 3D Dice", title: "Wheel of Fortune & Dice", desc: "Unified mini-game: spin the customizable prize wheel, roll physical 3D dice, or trigger high-stakes Spin & Roll Combos with squad multipliers!" },
    { id: "viewCyberCodebreaker", domain: "ALL", emoji: "💻", tag: "Hacker Terminal Cipher", title: "Cyber Codebreaker", desc: "Mainframe decryption terminal! Spot Python glitches, decrypt anagram ciphers, breach firewalls, and use freeze-trace powerups." },
    { id: "viewMeteorDefense", domain: "ALL", emoji: "☄️", tag: "Velocity Laser Defense", title: "Galactic Meteor Defense", desc: "Incoming vocabulary asteroids and coding comets! Lock on to the target definition or output to fire the plasma cannon before shield breach." },
    { id: "viewAttendance", domain: "ALL", emoji: "📋", tag: "Roster + Merits & Notes", title: "Attendance & Behavior Hub", desc: "Track student attendance (present, late, absent, excused), individual XP merits (+5), behavior logs (-2), and teacher notes with CSV export." },
    { id: "viewMysteryBoxCAE", domain: "ESL", emoji: "📦", tag: "CAE 24 Boxes · Keep or Give", title: "Mystery Box [CAE]", desc: "All 24 A–X Mystery Boxes from your CAE PowerPoint! Tackle Meaning, Collocation, Grammar, Phonetics, DVD & 1-Min Talks, then choose: KEEP or GIVE!" },
    { id: "viewBamboozle", domain: "ESL", emoji: "🛸", tag: "Classic 25+4 + Steal Bounce", title: "Bamboooooozle", desc: "Your complete 25-tile + 4 Golden-tile board with Steal-Bounce, Score Swap, Pirate Heist, and ±5 point transfer buttons." },
    { id: "viewSyntaxAlchemist", domain: "ESL", emoji: "🧬", tag: "Custom Types & Editor", title: "Syntax Alchemist", desc: "Filter by question type (Yes/No, Negatives, Inversions, Conditionals) and add/edit your own transformation challenges with kinetic blocks." },
    { id: "viewVocabPro", domain: "ESL", emoji: "📚", tag: "7 Modes + SM-2 SRS", title: "Vocab Pro – Mastery Suite", desc: "7 study modes (including Audio Dictation), SM-2 Spaced Repetition, CEFR Deck selector, POS-matched distractors, and Team Duel mode." },
    { id: "viewHighRoller", domain: "ALL", emoji: "🎰", tag: "Smart Redaction + Intel", title: "High Roller Vault", desc: "Content words are redacted while grammar cues remain! Buy 50% Intel Decryption, take an Underdog Boost, or go ALL-IN." },
    { id: "viewPiqTime", domain: "ESL", emoji: "📋", tag: "3 Sub-Modes + 40 Items", title: "PIQ TIIIIIIME pre-t2", desc: "Switch between Oral Speed Interview, Reverse Jeopardy (Answer ➔ Question), and True/False Q-A Match Trap!" },
    { id: "viewPythonAcademy", domain: "PYTHON", emoji: "🐍", tag: "60 Qs + Red/Blue Haze", title: "Python Space Academy", desc: "All 60 original Py Test V4 questions with explanations, Red/Blue alternating card haze, syntax highlighting, and live Skulpt IDE." },
    { id: "viewPhantomDojo", domain: "ESL", emoji: "🥷", tag: "Memory + Tone Roulette", title: "Phantom Dojo: Vanishing Words", desc: "Drill 8 target words chorally, cloak them one by one, recall the missing word, and spin the Tone & Emotion Roulette for bonus points!" },
    { id: "viewCyberAlibi", domain: "ESL", emoji: "🕵️‍♂️", tag: "Oral Fluency & Taboo", title: "The Detective", desc: "Describe vocabulary without using Forbidden Taboo Words, or weave 3 random words into a live alibi." },
    { id: "viewPhoneticRadar", domain: "ESL", emoji: "🎙️", tag: "Pronunciation Sonar", title: "Phonetic Radar", desc: "Master minimal pairs, syllable stress peaks, and live microphone pronunciation with Web Speech synthesis." }
  ]"""

    html = re.sub(
        r'lobbyCards:\s*\[.*?\]\s*\}',
        full_lobby_cards + '\n};',
        html,
        flags=re.DOTALL
    )

    # 7. Expose all globals
    globals_export = """
window.TurfWarMod = typeof TurfWarMod !== "undefined" ? TurfWarMod : null;
window.TitanRaidMod = typeof TitanRaidMod !== "undefined" ? TitanRaidMod : null;
window.ProfileManager = ProfileManager;
window.AttendanceMod = AttendanceMod;
window.WheelAndDiceMod = WheelAndDiceMod;
window.CyberCodebreakerMod = CyberCodebreakerMod;
window.MeteorDefenseMod = MeteorDefenseMod;
window.SyntaxAlchemistMod = SyntaxAlchemistMod;
"""
    if 'window.TitanRaidMod =' not in html:
        html = html.replace('window.ProfileManager = ProfileManager;', globals_export + '\nwindow.ProfileManager = ProfileManager;')

    print(f"Final all-inclusive HTML length: {len(html)} chars")

    dest_paths = [
        "index.html",
        "public/Nima_s_arcade_V3-4.html",
        "public/assets/aistudio/Nima_s_arcade_V3-4_fa002ee6.html"
    ]
    for p in dest_paths:
        with open(p, "w", encoding="utf-8") as out:
            out.write(html)
        print(f"Updated {p}")

if __name__ == "__main__":
    build_all()
