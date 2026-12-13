#!/usr/bin/env python3
import re
import sys

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Loaded index.html: {len(html)} bytes")

    # 1. Remove the "💾 Download HTML" button from top navigation bar as requested by user
    old_download_btn_pattern = r'<button class="btn-tactile btn-cyan" onclick="App\.exportSingleHTML\(\)"[^>]*>💾 Download HTML</button>\s*'
    if re.search(old_download_btn_pattern, html):
        html = re.sub(old_download_btn_pattern, '', html, count=1)
        print("Successfully removed '💾 Download HTML' button from top navigation bar.")
    else:
        print("Notice: Download HTML button not matched by regex, searching literal...")
        literal_btn = '<button class="btn-tactile btn-cyan" onclick="App.exportSingleHTML()" title="Download entire self-contained app as a single standalone HTML file">💾 Download HTML</button>\n        '
        if literal_btn in html:
            html = html.replace(literal_btn, '')
            print("Removed literal Download HTML button.")

    # 2. Increase meteor stage height in CSS and canvas tag for high-resolution cinematic view
    html = html.replace(
        '.meteor-stage-wrap { position: relative; width: 100%; height: 380px; border-radius: 22px; overflow: hidden; border: 2px solid var(--neon-pink); background: radial-gradient(circle at center, #0e0416 0%, #030106 100%); }',
        '.meteor-stage-wrap { position: relative; width: 100%; height: 480px; border-radius: 24px; overflow: hidden; border: 2px solid rgba(0, 240, 255, 0.45); box-shadow: 0 25px 60px rgba(0,0,0,0.85), inset 0 0 50px rgba(0, 240, 255, 0.1); background: radial-gradient(circle at 50% 30%, #0e0724 0%, #040817 60%, #02030a 100%); }'
    )

    html = html.replace(
        '<canvas id="meteorCanvas" width="910" height="380"></canvas>',
        '<canvas id="meteorCanvas" width="910" height="480"></canvas>'
    )

    # 3. Ensure header buttons in viewMeteorDefense include Edit Comets & Cycle Preset
    old_meteor_header_check = """          <div style="display:flex; gap:8px; align-items:center;">
            <span class="perk-badge" id="meteorStreakBadge">🔥 Streak: 0</span>
            <span class="perk-badge" id="meteorShieldBadge" style="border-color:var(--neon-cyan); color:var(--neon-cyan);">🛡️ Shield: 100%</span>
            <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.triggerEMP()">💣 EMP Bomb</button>
            <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.startWave()">🔄 Restart Wave</button>
          </div>"""

    new_meteor_header_enhanced = """          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
            <span class="perk-badge" id="meteorStreakBadge">🔥 Streak: 0</span>
            <span class="perk-badge" id="meteorShieldBadge" style="border-color:var(--neon-cyan); color:var(--neon-cyan);">🛡️ Shield: 100%</span>
            <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.openEditor()">✏️ Edit Comets &amp; Targets</button>
            <button class="btn-tactile btn-cyan" onclick="MeteorDefenseMod.cyclePreset()">📚 Cycle Preset</button>
            <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.triggerEMP()">💣 EMP Bomb</button>
            <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.startWave()">🔄 Restart Wave</button>
          </div>"""

    if old_meteor_header_check in html:
        html = html.replace(old_meteor_header_check, new_meteor_header_enhanced)
        print("Updated viewMeteorDefense header with Edit and Preset buttons.")

    # 4. Replace MeteorDefenseMod with Hyper-Realistic Models, Enhanced Size, and Zero Truncation
    # We will locate const MeteorDefenseMod = (function() { ... })();
    mod_start_idx = html.find("const MeteorDefenseMod = (function() {")
    if mod_start_idx == -1:
        print("Error: Could not find MeteorDefenseMod!")
        sys.exit(1)

    mod_end_idx = html.find("})();", mod_start_idx)
    if mod_end_idx == -1:
        print("Error: Could not find end of MeteorDefenseMod!")
        sys.exit(1)

    hyper_realistic_meteor_mod = """const MeteorDefenseMod = (function() {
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
      { target: "print(2 ** 3)", prompt: "What is the output of print(2 ** 3) in Python?", options: ["8", "6", "9", "5"], correct: 0 },
      { target: "int('15') + 5", prompt: "What does int('15') + 5 evaluate to in Python?", options: ["20", "'155'", "Error", "15.5"], correct: 0 },
      { target: "len([1, 2, 3, 4])", prompt: "What is the result of len([1, 2, 3, 4])?", options: ["4", "3", "5", "0"], correct: 0 },
      { target: "type([])", prompt: "What is the output of type([]) in Python?", options: ["<class 'list'>", "<class 'dict'>", "<class 'tuple'>", "<class 'set'>"], correct: 0 },
      { target: "'python'[0:2].upper()", prompt: "What does 'python'[0:2].upper() evaluate to in Python?", options: ["'PY'", "'py'", "'PYTHON'", "'P'"], correct: 0 },
      { target: "bool(0)", prompt: "What is the boolean value of bool(0) in Python?", options: ["False", "True", "None", "Error"], correct: 0 }
    ],
    idioms: [
      { target: "BITE THE BULLET", prompt: "Which idiom means: To bravely face a painful or difficult situation?", options: ["Bite the bullet", "Spill the beans", "Break a leg", "Jump the gun"], correct: 0 },
      { target: "BREAK A LEG", prompt: "Which idiom is used to wish performers good luck before a show?", options: ["Break a leg", "Bite the dust", "Call it a day", "Hit the road"], correct: 0 },
      { target: "SPILL THE BEANS", prompt: "Which idiom means: To disclose a secret or reveal confidential info prematurely?", options: ["Spill the beans", "Bark up wrong tree", "Cut corners", "Blow hot & cold"], correct: 0 },
      { target: "HIT THE SACK", prompt: "Which idiom means: To go to bed or go to sleep?", options: ["Hit the sack", "Hit the ceiling", "Bite the bullet", "Hit the fan"], correct: 0 },
      { target: "BURN MIDNIGHT OIL", prompt: "Which idiom means: To work or study late into the night?", options: ["Burn the midnight oil", "See eye to eye", "Under the weather", "Miss the boat"], correct: 0 }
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

  // Hyper-Realistic Simulation Entities
  let comets = [];
  let particles = [];
  let rockShards = [];
  let laserBeams = [];
  let shockwaves = [];
  let turretAngle = -Math.PI / 2;
  let targetTurretAngle = -Math.PI / 2;
  let turretRecoil = 0;
  let shieldPulse = 0;
  let reticlePulse = 0;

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
    laserBeams = [];
    rockShards = [];
    shockwaves = [];
    particles = [];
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
      shEl.style.borderColor = shieldHp > 30 ? "var(--neon-cyan)" : "var(--red)";
    }
  }

  /* -------------------------------------------------------------
     HYPER-REALISTIC ASTEROID PROCEDURAL GENERATOR
     Dynamic sizing so words are 100% visible with zero truncation!
     ------------------------------------------------------------- */
  function spawnNextComet() {
    if (!waveList.length) init();
    const item = waveList[currentWaveIdx % waveList.length];
    currentWaveIdx++;

    // Calculate dimensions based on target text length so it never clips!
    const textLen = item.target.length;
    // Base half-width: comfortable margin for text + HUD border
    const rx = Math.max(90, Math.min(180, textLen * 7.5 + 44));
    const ry = 52;

    // 20-point organic rocky silhouette points
    const points = [];
    const numPoints = 20;
    for (let i = 0; i < numPoints; i++) {
      const ang = (i / numPoints) * Math.PI * 2;
      // Organic pseudo-noise for jagged craters and volcanic ridges
      const variance = 0.82 + Math.sin(i * 3.4) * 0.12 + Math.cos(i * 5.7) * 0.08;
      points.push({ ang, radRatio: variance });
    }

    // Impact craters with 3D rim lighting
    const craters = [
      { ox: -0.36 * rx, oy: -0.22 * ry, r: 14 + Math.random() * 8 },
      { ox: 0.32 * rx, oy: 0.2 * ry, r: 16 + Math.random() * 9 },
      { ox: -0.05 * rx, oy: 0.3 * ry, r: 11 + Math.random() * 6 },
      { ox: 0.18 * rx, oy: -0.3 * ry, r: 12 + Math.random() * 6 }
    ];

    // Molten magma veins / fissures
    const magmaVeins = [
      [[-0.5 * rx, -0.1 * ry], [-0.2 * rx, 0.05 * ry], [0.1 * rx, -0.08 * ry], [0.45 * rx, 0.18 * ry]],
      [[-0.15 * rx, -0.38 * ry], [0.0, -0.1 * ry], [0.22 * rx, 0.28 * ry]]
    ];

    comets = [{
      x: 160 + Math.random() * 580,
      y: -60, // starts smoothly above canvas
      vy: (0.58 + Math.random() * 0.35) * cometSpeedMultiplier,
      vx: (Math.random() - 0.5) * 0.4,
      angle: (Math.random() - 0.5) * 0.2,
      rotSpeed: (Math.random() - 0.5) * 0.006,
      rx,
      ry,
      points,
      craters,
      magmaVeins,
      label: item.target,
      item: item,
      altitudeKm: 2400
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

    if (comets.length > 0) {
      const c = comets[0];
      // Fire railgun turret at the comet!
      fireRailgunTurret(c.x, c.y, isOk);
    }

    if (isOk) {
      streak++;
      if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
      if (window.App) window.App.adjustScore(activeTeam, 20, true);
      updateHUD();
    } else {
      streak = 0;
      shieldHp = Math.max(0, shieldHp - 25);
      if (typeof SoundEngine !== "undefined" && typeof SoundEngine.wrong === "function") SoundEngine.wrong();
      if (typeof FXEngine !== "undefined" && typeof FXEngine.triggerErrorShake === "function") FXEngine.triggerErrorShake();
      updateHUD();
      if (shieldHp <= 0) {
        if (window.App) window.App.showToast("🚨 PLANETARY SHIELD BREACHED! Emergency capacitor reset.");
        shieldHp = maxShieldHp;
      }
    }
  }

  /* -------------------------------------------------------------
     HYPER-REALISTIC RAILGUN FIRING SEQUENCE
     ------------------------------------------------------------- */
  function fireRailgunTurret(tx, ty, isDestroy) {
    const canvas = document.getElementById("meteorCanvas");
    const W = canvas ? canvas.width : 910;
    const H = canvas ? canvas.height : 480;
    const bx = W / 2;
    const by = H - 28;

    turretRecoil = 18; // Kickback animation

    // Play synthesized heavy railgun discharge sound
    playRailgunSFX();

    // Spawn twin high-energy plasma beams
    laserBeams.push({
      x1: bx, y1: by,
      x2: tx, y2: ty,
      life: 1.0,
      width: isDestroy ? 9 : 4,
      color: isDestroy ? "#00f0ff" : "#ff4747",
      isDestroy: isDestroy
    });

    if (isDestroy) {
      // Slight delay so the laser visually strikes the asteroid before detonation!
      setTimeout(() => {
        if (comets.length > 0) {
          const c = comets[0];
          triggerCatastrophicAsteroidDestruction(c);
          comets = [];
          setTimeout(spawnNextComet, 900);
        }
      }, 90);
    }
  }

  function triggerEMP() {
    playRailgunSFX();
    if (comets.length > 0) {
      const c = comets[0];
      // Massive radial orbital shockwave
      shockwaves.push({
        x: c.x, y: c.y,
        r: 10,
        maxR: 350,
        color: "#ffd966",
        life: 1.0
      });
      triggerCatastrophicAsteroidDestruction(c);
      comets = [];
    }
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;
    if (window.App) window.App.adjustScore(activeTeam, 10, true);
    setTimeout(spawnNextComet, 800);
  }

  /* -------------------------------------------------------------
     CATASTROPHIC MULTI-STAGE ASTEROID DETONATION
     Jagged tumbling rock shards, molten magma debris & shockwaves
     ------------------------------------------------------------- */
  function triggerCatastrophicAsteroidDestruction(c) {
    // 1. Primary atmospheric shockwave ring
    shockwaves.push({
      x: c.x, y: c.y,
      r: 15,
      maxR: 260,
      color: "#00f0ff",
      life: 1.0
    });

    // 2. Secondary thermal fire shockwave ring
    shockwaves.push({
      x: c.x, y: c.y,
      r: 8,
      maxR: 190,
      color: "#ff6600",
      life: 1.0
    });

    // 3. 16–22 realistic jagged tumbling basalt rock fragments with gravity and spin
    const shardCount = 18;
    for (let i = 0; i < shardCount; i++) {
      const angle = (i / shardCount) * Math.PI * 2 + (Math.random() - 0.5) * 0.4;
      const speed = 3.5 + Math.random() * 8.5;
      rockShards.push({
        x: c.x,
        y: c.y,
        vx: Math.cos(angle) * speed + c.vx * 0.5,
        vy: Math.sin(angle) * speed - 2.5,
        rot: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 0.18,
        size: 9 + Math.random() * 16,
        life: 1.0,
        decay: 0.016 + Math.random() * 0.012,
        isBurning: i % 2 === 0
      });
    }

    // 4. Over 60 high-velocity sparks, plasma embers, and glowing smoke puffs
    for (let i = 0; i < 65; i++) {
      const a = Math.random() * Math.PI * 2;
      const sp = 2 + Math.random() * 11;
      particles.push({
        x: c.x + (Math.random() - 0.5) * c.rx * 0.8,
        y: c.y + (Math.random() - 0.5) * c.ry * 0.8,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp,
        r: 2.5 + Math.random() * 4.5,
        color: i % 3 === 0 ? "#ffffff" : (i % 3 === 1 ? "#00f0ff" : "#ff5500"),
        alpha: 1.0,
        decay: 0.02 + Math.random() * 0.03
      });
    }

    // Play catastrophic explosion sound
    playExplosionCrunchSFX();
  }

  /* -------------------------------------------------------------
     SYNTHESIZED HEAVY SFX (Web Audio API)
     ------------------------------------------------------------- */
  function playRailgunSFX() {
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "sawtooth";
      osc.frequency.setValueAtTime(420, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(45, ctx.currentTime + 0.32);
      gain.gain.setValueAtTime(0.35, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.35);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.36);
    } catch(e) {}
  }

  function playExplosionCrunchSFX() {
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(140, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(24, ctx.currentTime + 0.65);
      gain.gain.setValueAtTime(0.48, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.7);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.72);
    } catch(e) {}
  }

  /* -------------------------------------------------------------
     60 FPS CANVAS ENGINE: HYPER-REALISTIC RENDERING PIPELINE
     ------------------------------------------------------------- */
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

    shieldPulse += 0.04;
    reticlePulse += 0.08;
    if (turretRecoil > 0) turretRecoil *= 0.85;

    const baseTurretX = W / 2;
    const baseTurretY = H - 24;

    // 1. Planetary Hexagonal Energy Shield Dome at Outpost Perimeter
    drawPlanetaryShieldDome(ctx, W, H);

    // 2. Render & Update Descending Asteroids
    for (let i = comets.length - 1; i >= 0; i--) {
      const c = comets[i];
      c.y += c.vy;
      c.x += c.vx;
      c.angle += c.rotSpeed;
      c.altitudeKm = Math.max(12, c.altitudeKm - c.vy * 5.8);

      // Smooth turret tracking aiming toward asteroid
      targetTurretAngle = Math.atan2(c.y - baseTurretY, c.x - baseTurretX);
      turretAngle += (targetTurretAngle - turretAngle) * 0.12;

      // Draw Atmospheric Re-Entry Fiery Wake & Ionization Shockwave
      drawHyperRealisticFlamePlume(ctx, c);

      // Draw Detailed 3D Asteroid Hull with Volcanic Craters & Magma Veins
      drawHyperRealisticAsteroidHull(ctx, c);

      // Draw High-Contrast Armored Tactical HUD Plate showing full word completely!
      drawAsteroidTacticalBadge(ctx, c);

      // Draw Holographic Targeting Reticle and Lock-on Laser
      drawHolographicTargetLock(ctx, baseTurretX, baseTurretY, c);

      // Shed hot re-entry embers and smoke trail
      if (Math.random() < 0.65) {
        particles.push({
          x: c.x + (Math.random() - 0.5) * c.rx * 1.1,
          y: c.y - c.ry * 0.7 - Math.random() * 20,
          vx: (Math.random() - 0.5) * 1.2 - c.vx * 0.3,
          vy: - (1.5 + Math.random() * 3.5),
          r: 2 + Math.random() * 3.5,
          color: Math.random() > 0.4 ? "#ff6600" : "#ffd966",
          alpha: 0.9,
          decay: 0.024
        });
      }

      // Planetary Shield Boundary Breach Check
      if (c.y >= H - 85) {
        shieldHp = Math.max(0, shieldHp - 25);
        triggerCatastrophicAsteroidDestruction(c);
        comets.splice(i, 1);
        updateHUD();
        setTimeout(spawnNextComet, 900);
      }
    }

    // 3. Render High-Energy Laser Beams from Railgun
    for (let i = laserBeams.length - 1; i >= 0; i--) {
      const b = laserBeams[i];
      b.life -= 0.08;
      if (b.life <= 0) {
        laserBeams.splice(i, 1);
        continue;
      }
      ctx.save();
      ctx.globalAlpha = Math.max(0, b.life);
      ctx.strokeStyle = b.color;
      ctx.lineWidth = b.width * b.life;
      ctx.shadowColor = b.color;
      ctx.shadowBlur = 18;
      ctx.beginPath();
      ctx.moveTo(b.x1, b.y1);
      ctx.lineTo(b.x2, b.y2);
      ctx.stroke();

      // White-hot core beam center
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = Math.max(1.5, b.width * 0.35 * b.life);
      ctx.stroke();
      ctx.restore();
    }

    // 4. Render Expanding Radial Plasma Shockwaves
    for (let i = shockwaves.length - 1; i >= 0; i--) {
      const sw = shockwaves[i];
      sw.r += (sw.maxR - sw.r) * 0.15 + 4;
      sw.life -= 0.035;
      if (sw.life <= 0 || sw.r >= sw.maxR) {
        shockwaves.splice(i, 1);
        continue;
      }
      ctx.save();
      ctx.globalAlpha = Math.max(0, sw.life * 0.85);
      ctx.strokeStyle = sw.color;
      ctx.lineWidth = 4 * sw.life;
      ctx.shadowColor = sw.color;
      ctx.shadowBlur = 16;
      ctx.beginPath();
      ctx.arc(sw.x, sw.y, sw.r, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    // 5. Render Tumbling Realistic Basalt Rock Shards with 3D Gravity
    for (let i = rockShards.length - 1; i >= 0; i--) {
      const rk = rockShards[i];
      rk.x += rk.vx;
      rk.y += rk.vy;
      rk.vy += 0.22; // Gravity
      rk.rot += rk.rotSpeed;
      rk.life -= rk.decay;
      if (rk.life <= 0 || rk.y > H + 50) {
        rockShards.splice(i, 1);
        continue;
      }
      ctx.save();
      ctx.translate(rk.x, rk.y);
      ctx.rotate(rk.rot);
      ctx.globalAlpha = Math.max(0, rk.life);

      // Jagged polygon rock shard
      ctx.fillStyle = rk.isBurning ? "#ff5500" : "#2a3148";
      ctx.strokeStyle = rk.isBurning ? "#ffd000" : "#5d6b8f";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      const s = rk.size;
      ctx.moveTo(-s * 0.5, -s * 0.6);
      ctx.lineTo(s * 0.6, -s * 0.4);
      ctx.lineTo(s * 0.5, s * 0.5);
      ctx.lineTo(-s * 0.4, s * 0.6);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    // 6. Render Particles (Smoke, Sparks & Plasma embers)
    for (let i = particles.length - 1; i >= 0; i--) {
      const p = particles[i];
      p.x += p.vx;
      p.y += p.vy;
      p.alpha -= p.decay;
      if (p.alpha <= 0 || p.y > H + 40) {
        particles.splice(i, 1);
        continue;
      }
      ctx.save();
      ctx.globalAlpha = Math.max(0, p.alpha);
      ctx.fillStyle = p.color;
      ctx.shadowColor = p.color;
      ctx.shadowBlur = 6;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // 7. Render Heavy Ground Railgun Cannon Battery & Outpost Bunker
    drawHyperRealisticGroundTurret(ctx, baseTurretX, baseTurretY, turretAngle, turretRecoil);

    requestAnimationFrame(renderCanvasLoop);
  }

  /* -------------------------------------------------------------
     RENDERER COMPONENT: HYPER-REALISTIC FLAME & PLUME
     ------------------------------------------------------------- */
  function drawHyperRealisticFlamePlume(ctx, c) {
    ctx.save();
    ctx.translate(c.x, c.y);

    // Multi-stage fiery exhaust plumes shooting behind the descending asteroid
    const plumeLength = 160 + c.vy * 45;

    // 1. Outer incandescent crimson smoke wake
    const gradOuter = ctx.createLinearGradient(0, -c.ry * 0.5, 0, -c.ry * 0.5 - plumeLength);
    gradOuter.addColorStop(0, "rgba(255, 60, 0, 0.75)");
    gradOuter.addColorStop(0.35, "rgba(255, 110, 0, 0.45)");
    gradOuter.addColorStop(1, "rgba(255, 20, 80, 0)");

    ctx.fillStyle = gradOuter;
    ctx.beginPath();
    ctx.moveTo(-c.rx * 0.9, -c.ry * 0.2);
    ctx.quadraticCurveTo(-c.rx * 0.7, -c.ry - plumeLength * 0.6, 0, -c.ry - plumeLength);
    ctx.quadraticCurveTo(c.rx * 0.7, -c.ry - plumeLength * 0.6, c.rx * 0.9, -c.ry * 0.2);
    ctx.closePath();
    ctx.fill();

    // 2. Core fiery orange combustion cone
    const gradCore = ctx.createLinearGradient(0, -c.ry * 0.4, 0, -c.ry * 0.4 - plumeLength * 0.65);
    gradCore.addColorStop(0, "rgba(255, 210, 0, 0.9)");
    gradCore.addColorStop(0.5, "rgba(255, 120, 0, 0.65)");
    gradCore.addColorStop(1, "rgba(255, 60, 0, 0)");

    ctx.fillStyle = gradCore;
    ctx.beginPath();
    ctx.moveTo(-c.rx * 0.6, -c.ry * 0.3);
    ctx.quadraticCurveTo(-c.rx * 0.4, -c.ry - plumeLength * 0.4, 0, -c.ry - plumeLength * 0.65);
    ctx.quadraticCurveTo(c.rx * 0.4, -c.ry - plumeLength * 0.4, c.rx * 0.6, -c.ry * 0.3);
    ctx.closePath();
    ctx.fill();

    // 3. White-hot thermal core jet
    const gradHot = ctx.createLinearGradient(0, -c.ry * 0.3, 0, -c.ry * 0.3 - plumeLength * 0.35);
    gradHot.addColorStop(0, "rgba(255, 255, 255, 0.95)");
    gradHot.addColorStop(0.6, "rgba(255, 240, 160, 0.7)");
    gradHot.addColorStop(1, "rgba(255, 180, 0, 0)");

    ctx.fillStyle = gradHot;
    ctx.beginPath();
    ctx.moveTo(-c.rx * 0.35, -c.ry * 0.4);
    ctx.lineTo(0, -c.ry - plumeLength * 0.35);
    ctx.lineTo(c.rx * 0.35, -c.ry * 0.4);
    ctx.closePath();
    ctx.fill();

    // 4. Forward re-entry bow shock arc across leading bottom edge
    ctx.strokeStyle = "rgba(0, 240, 255, 0.55)";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.arc(0, c.ry * 0.3, c.rx * 1.08, Math.PI * 0.1, Math.PI * 0.9);
    ctx.stroke();

    ctx.restore();
  }

  /* -------------------------------------------------------------
     RENDERER COMPONENT: HYPER-REALISTIC ASTEROID HULL & CRATERS
     ------------------------------------------------------------- */
  function drawHyperRealisticAsteroidHull(ctx, c) {
    ctx.save();
    ctx.translate(c.x, c.y);
    ctx.rotate(c.angle);

    // 1. Base 3D Shaded Volcanic Basalt Rock Body
    const rockGrad = ctx.createRadialGradient(-c.rx * 0.35, -c.ry * 0.3, c.ry * 0.2, 0, 0, c.rx * 1.1);
    rockGrad.addColorStop(0, "#48536f"); // Sunlit specular basalt highlight
    rockGrad.addColorStop(0.45, "#252b3d"); // Dense iron-rock crust
    rockGrad.addColorStop(0.85, "#131724"); // Deep shadow side
    rockGrad.addColorStop(1, "#0a0c14"); // Space rim occlusion

    ctx.fillStyle = rockGrad;
    ctx.strokeStyle = "#6d7b9f";
    ctx.lineWidth = 2.5;

    ctx.beginPath();
    for (let i = 0; i < c.points.length; i++) {
      const p = c.points[i];
      const px = Math.cos(p.ang) * c.rx * p.radRatio;
      const py = Math.sin(p.ang) * c.ry * p.radRatio;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // 2. 3D Impact Craters with Specular Rim & Depression Shadow
    for (let cr of c.craters) {
      // Crater inner dark pit
      ctx.fillStyle = "#0c0e17";
      ctx.beginPath();
      ctx.arc(cr.ox, cr.oy, cr.r, 0, Math.PI * 2);
      ctx.fill();

      // Crater sunlit specular rim
      ctx.strokeStyle = "rgba(128, 145, 185, 0.65)";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(cr.ox - 1.5, cr.oy - 1.5, cr.r, Math.PI * 0.7, Math.PI * 1.8);
      ctx.stroke();
    }

    // 3. Glowing Magma Fissures / Basalt Cracks
    ctx.save();
    ctx.strokeStyle = "#ff6600";
    ctx.shadowColor = "#ffaa00";
    ctx.shadowBlur = 8;
    ctx.lineWidth = 1.8;
    for (let vein of c.magmaVeins) {
      ctx.beginPath();
      for (let j = 0; j < vein.length; j++) {
        const pt = vein[j];
        if (j === 0) ctx.moveTo(pt[0], pt[1]);
        else ctx.lineTo(pt[0], pt[1]);
      }
      ctx.stroke();
    }
    ctx.restore();

    ctx.restore();
  }

  /* -------------------------------------------------------------
     RENDERER COMPONENT: ARMORED TACTICAL HUD BADGE
     Renders full target word/phrase with zero truncation!
     ------------------------------------------------------------- */
  function drawAsteroidTacticalBadge(ctx, c) {
    ctx.save();
    ctx.translate(c.x, c.y);

    const txt = c.label;
    ctx.font = "900 16px 'Fira Code', monospace";
    const textWidth = ctx.measureText(txt).width;
    const badgeW = Math.max(textWidth + 36, c.rx * 1.45);
    const badgeH = 44;

    // Dark Crystalline HUD Plate Backing
    ctx.fillStyle = "rgba(6, 11, 28, 0.88)";
    ctx.strokeStyle = "rgba(0, 240, 255, 0.85)";
    ctx.lineWidth = 2;
    ctx.shadowColor = "#00f0ff";
    ctx.shadowBlur = 12;

    const r = 10;
    const bx = -badgeW / 2;
    const by = -badgeH / 2;

    ctx.beginPath();
    ctx.moveTo(bx + r, by);
    ctx.lineTo(bx + badgeW - r, by);
    ctx.quadraticCurveTo(bx + badgeW, by, bx + badgeW, by + r);
    ctx.lineTo(bx + badgeW, by + badgeH - r);
    ctx.quadraticCurveTo(bx + badgeW, by + badgeH, bx + badgeW - r, by + badgeH);
    ctx.lineTo(bx + r, by + badgeH);
    ctx.quadraticCurveTo(bx, by + badgeH, bx, by + badgeH - r);
    ctx.lineTo(bx, by + r);
    ctx.quadraticCurveTo(bx, by, bx + r, by);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Corner Tactical Brackets
    ctx.strokeStyle = "#ffd966";
    ctx.lineWidth = 2.5;
    const clen = 8;
    // Top-Left corner
    ctx.beginPath(); ctx.moveTo(bx, by + clen); ctx.lineTo(bx, by); ctx.lineTo(bx + clen, by); ctx.stroke();
    // Top-Right corner
    ctx.beginPath(); ctx.moveTo(bx + badgeW - clen, by); ctx.lineTo(bx + badgeW, by); ctx.lineTo(bx + badgeW, by + clen); ctx.stroke();
    // Bottom-Left corner
    ctx.beginPath(); ctx.moveTo(bx, by + badgeH - clen); ctx.lineTo(bx, by + badgeH); ctx.lineTo(bx + clen, by + badgeH); ctx.stroke();
    // Bottom-Right corner
    ctx.beginPath(); ctx.moveTo(bx + badgeW - clen, by + badgeH); ctx.lineTo(bx + badgeW, by + badgeH); ctx.lineTo(bx + badgeW, by + badgeH - clen); ctx.stroke();

    // High-Contrast Bold Text Label (Full Word Always Shown Completely!)
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.shadowColor = "#00f0ff";
    ctx.shadowBlur = 14;
    ctx.fillText(txt, 0, by + 18);

    // Tactical Telemetry Status Line Below Word
    ctx.font = "800 9px 'Fira Code', monospace";
    ctx.fillStyle = "#ffd966";
    ctx.shadowBlur = 0;
    ctx.fillText(`ALT: ${Math.round(c.altitudeKm)} KM · TARGET LOCK`, 0, by + 34);

    ctx.restore();
  }

  /* -------------------------------------------------------------
     RENDERER COMPONENT: HOLOGRAPHIC TARGET LOCK RETICLE & LASER
     ------------------------------------------------------------- */
  function drawHolographicTargetLock(ctx, bx, by, c) {
    ctx.save();

    // 1. Ultra-fine pulsing cyan tracking laser from turret muzzle to asteroid
    const alphaPulse = 0.45 + Math.sin(reticlePulse * 2) * 0.25;
    ctx.strokeStyle = `rgba(0, 240, 255, ${alphaPulse})`;
    ctx.lineWidth = 1.5;
    ctx.setLineDash([8, 6]);
    ctx.beginPath();
    ctx.moveTo(bx, by - 20);
    ctx.lineTo(c.x, c.y);
    ctx.stroke();
    ctx.setLineDash([]);

    // 2. Rotating holographic lock reticle around asteroid
    ctx.translate(c.x, c.y);
    ctx.rotate(reticlePulse);

    ctx.strokeStyle = "rgba(0, 240, 255, 0.75)";
    ctx.lineWidth = 1.8;
    ctx.shadowColor = "#00f0ff";
    ctx.shadowBlur = 10;

    const reticleR = Math.max(c.rx, 80) + 18;

    // Reticle circular quadrant arcs
    ctx.beginPath(); ctx.arc(0, 0, reticleR, 0, Math.PI * 0.35); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, 0, reticleR, Math.PI * 0.5, Math.PI * 0.85); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, 0, reticleR, Math.PI, Math.PI * 1.35); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, 0, reticleR, Math.PI * 1.5, Math.PI * 1.85); ctx.stroke();

    ctx.restore();
  }

  /* -------------------------------------------------------------
     RENDERER COMPONENT: HYPER-REALISTIC GROUND RAILGUN BATTERY
     ------------------------------------------------------------- */
  function drawHyperRealisticGroundTurret(ctx, bx, by, angle, recoil) {
    ctx.save();

    // 1. Armored Bunker Base Pedestal
    const baseW = 150;
    const baseH = 26;

    const bunkerGrad = ctx.createLinearGradient(bx - baseW / 2, by, bx + baseW / 2, by);
    bunkerGrad.addColorStop(0, "#101626");
    bunkerGrad.addColorStop(0.5, "#253152");
    bunkerGrad.addColorStop(1, "#101626");

    ctx.fillStyle = bunkerGrad;
    ctx.strokeStyle = "#00f0ff";
    ctx.lineWidth = 2;
    ctx.shadowColor = "#00f0ff";
    ctx.shadowBlur = 10;

    ctx.beginPath();
    ctx.moveTo(bx - baseW / 2, by + baseH);
    ctx.lineTo(bx - baseW * 0.36, by);
    ctx.lineTo(bx + baseW * 0.36, by);
    ctx.lineTo(bx + baseW / 2, by + baseH);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Caution hazard stripes on bunker base
    ctx.save();
    ctx.clip();
    ctx.fillStyle = "#ffd966";
    for (let x = bx - baseW / 2; x < bx + baseW / 2; x += 18) {
      ctx.fillRect(x, by + 12, 8, 14);
    }
    ctx.restore();

    // 2. Rotating Turret Head & Heavy Dual Accelerator Barrels
    ctx.save();
    ctx.translate(bx, by);
    ctx.rotate(angle);

    // Barrel recoil translation along aim axis
    ctx.translate(-recoil, 0);

    // Twin Magnetic Accelerator Barrels
    const barrelL = 54;
    const barrelSpacing = 9;

    // Top Barrel
    ctx.fillStyle = "#162038";
    ctx.strokeStyle = "#495d88";
    ctx.lineWidth = 1.5;
    ctx.fillRect(0, -barrelSpacing - 4, barrelL, 7);
    ctx.strokeRect(0, -barrelSpacing - 4, barrelL, 7);

    // Bottom Barrel
    ctx.fillRect(0, barrelSpacing - 3, barrelL, 7);
    ctx.strokeRect(0, barrelSpacing - 3, barrelL, 7);

    // Glowing Cyan Magnetic Coil Slits on Barrels
    ctx.fillStyle = "#00f0ff";
    ctx.shadowColor = "#00f0ff";
    ctx.shadowBlur = 8;
    for (let step = 10; step < barrelL - 6; step += 12) {
      ctx.fillRect(step, -barrelSpacing - 3, 4, 5);
      ctx.fillRect(step, barrelSpacing - 2, 4, 5);
    }

    // Heavy Armored Turret Chassis Dome
    const turretGrad = ctx.createRadialGradient(-6, 0, 4, 0, 0, 24);
    turretGrad.addColorStop(0, "#485b82");
    turretGrad.addColorStop(0.65, "#1e2840");
    turretGrad.addColorStop(1, "#0d1322");

    ctx.fillStyle = turretGrad;
    ctx.strokeStyle = "#00f0ff";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(0, 0, 22, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Turret Glowing Plasma Power Core
    ctx.fillStyle = "#00f0ff";
    ctx.beginPath();
    ctx.arc(0, 0, 7, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
    ctx.restore();
  }

  /* -------------------------------------------------------------
     RENDERER COMPONENT: PLANETARY HEX ENERGY SHIELD DOME
     ------------------------------------------------------------- */
  function drawPlanetaryShieldDome(ctx, W, H) {
    ctx.save();
    const isLow = shieldHp <= 30;
    const shieldColor = isLow ? "rgba(255, 60, 60, 0.75)" : "rgba(0, 240, 255, 0.75)";
    const shieldCoreCol = isLow ? "#ff4747" : "#00f0ff";

    ctx.strokeStyle = shieldColor;
    ctx.lineWidth = 5;
    ctx.shadowColor = shieldCoreCol;
    ctx.shadowBlur = 18;

    const arcRadius = 320;
    const arcCenterY = H + 230;

    // Glowing Planetary Shield Arc
    ctx.beginPath();
    ctx.arc(W / 2, arcCenterY, arcRadius, Math.PI * 1.18, Math.PI * 1.82);
    ctx.stroke();

    // Shimmering Hexagonal Nodes along the perimeter
    ctx.fillStyle = isLow ? "rgba(255, 71, 71, 0.65)" : "rgba(0, 240, 255, 0.65)";
    const nodeCount = 14;
    for (let i = 0; i <= nodeCount; i++) {
      const a = Math.PI * 1.2 + (i / nodeCount) * (Math.PI * 0.6);
      const nx = W / 2 + Math.cos(a) * arcRadius;
      const ny = arcCenterY + Math.sin(a) * arcRadius;
      ctx.beginPath();
      ctx.arc(nx, ny, 3.5 + Math.sin(shieldPulse + i) * 1.5, 0, Math.PI * 2);
      ctx.fill();
    }

    // Left and Right Shield Generator Emitters
    ctx.fillStyle = "#121b32";
    ctx.strokeStyle = shieldCoreCol;
    ctx.lineWidth = 2;
    ctx.fillRect(24, H - 38, 48, 28);
    ctx.strokeRect(24, H - 38, 48, 28);
    ctx.fillRect(W - 72, H - 38, 48, 28);
    ctx.strokeRect(W - 72, H - 38, 48, 28);

    // Glowing Emitter Orbs
    ctx.fillStyle = shieldCoreCol;
    ctx.beginPath(); ctx.arc(48, H - 38, 7, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(W - 48, H - 38, 7, 0, Math.PI * 2); ctx.fill();

    ctx.restore();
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
        <div style="display:grid; grid-template-columns:220px 1fr; gap:10px;">
          <div>
            <label style="font-size:0.75rem; color:var(--text-dim);">Target Name / Formula (Shown Completely on Meteor):</label>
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

    html = html[:mod_start_idx] + hyper_realistic_meteor_mod + html[mod_end_idx + 5:]
    print("Replaced MeteorDefenseMod with hyper-realistic models & enlarged display.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    import shutil
    shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
    shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
    print("Updated index.html, Nima_s_arcade_V3-4.html, and public/Nima_s_arcade_V3-4.html.")

if __name__ == "__main__":
    main()
