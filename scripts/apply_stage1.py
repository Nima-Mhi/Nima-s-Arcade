import re

def update_index():
    with open('index.html', 'r', encoding='utf-8') as f:
        content = f.read()

    print(f"Initial length: {len(content)}")

    # -------------------------------------------------------------
    # 1. PIQ TIME ORAL MODE FIX
    # -------------------------------------------------------------
    # Prevent overwriting piqScaffoldBox when oral mode is on, and make answer(val) authoritative in oral mode
    piq_old = '''    if (App.isOralMode("piq")) {
      document.getElementById("piqPromptText").innerHTML = `<span style="color:var(--gold);">🗣️ Oral Interview Challenge: Listen to the teacher's verbal prompt!</span>`;
      document.getElementById("piqScaffoldBox").innerHTML = `
        <div style="display:flex; justify-content:center; gap:10px; margin-top:4px;">
          <button class="btn-tactile btn-cyan" style="font-size:0.78rem; padding:6px 14px;" onclick="const d=this.nextElementSibling; d.style.display=(d.style.display==='none'?'block':'none');">👁️ Peek Target Answer / Scaffold</button>
          <div style="display:none; color:var(--gold); font-weight:700; font-size:0.95rem; padding:6px 10px; background:rgba(0,0,0,0.5); border-radius:8px;">${escapeHtml(curItem.scaffold)}</div>
        </div>
      `;
    } else {
      document.getElementById("piqPromptText").textContent = curItem.prompt;
    }

    if (subMode === "trap") {
      document.getElementById("piqScaffoldBox").innerHTML = `<span style="font-size:0.8rem; color:var(--gold);">⚖️ Evaluate whether the Q &amp; A pair match!</span>`;
    } else {
      document.getElementById("piqScaffoldBox").innerHTML = `
        <button class="btn-tactile" style="font-size:0.76rem; padding:5px 12px;" onclick="this.nextElementSibling.style.display='block'; this.style.display='none';">👁️ Show Target Scaffold</button>
        <div style="display:none; color:var(--gold); font-weight:700; font-size:0.95rem; margin-top:6px;">${escapeHtml(curItem.scaffold)}</div>
      `;
    }'''

    piq_new = '''    if (App.isOralMode("piq")) {
      document.getElementById("piqPromptText").innerHTML = `<span style="color:var(--gold); font-weight:800;">🗣️ Oral Interview Challenge: Listen to the teacher's verbal prompt!</span>`;
      document.getElementById("piqScaffoldBox").innerHTML = `
        <div style="display:flex; justify-content:center; gap:10px; margin-top:4px;">
          <button class="btn-tactile btn-cyan" style="font-size:0.82rem; padding:6px 14px;" onclick="const d=this.nextElementSibling; d.style.display=(d.style.display==='none'?'block':'none');">👁️ Peek Target Answer / Scaffold</button>
          <div style="display:none; color:var(--gold); font-weight:700; font-size:0.95rem; padding:6px 10px; background:rgba(0,0,0,0.5); border-radius:8px;">${escapeHtml(curItem.scaffold)}</div>
        </div>
      `;
    } else {
      document.getElementById("piqPromptText").textContent = curItem.prompt;
      if (subMode === "trap") {
        document.getElementById("piqScaffoldBox").innerHTML = `<span style="font-size:0.8rem; color:var(--gold);">⚖️ Evaluate whether the Q &amp; A pair match!</span>`;
      } else {
        document.getElementById("piqScaffoldBox").innerHTML = `
          <button class="btn-tactile" style="font-size:0.76rem; padding:5px 12px;" onclick="this.nextElementSibling.style.display='block'; this.style.display='none';">👁️ Show Target Scaffold</button>
          <div style="display:none; color:var(--gold); font-weight:700; font-size:0.95rem; margin-top:6px;">${escapeHtml(curItem.scaffold)}</div>
        `;
      }
    }'''

    if piq_old in content:
        content = content.replace(piq_old, piq_new)
        print("Replaced PIQ scaffold logic")
    else:
        print("WARN: PIQ scaffold snippet not found directly")

    piq_ans_old = '''  function answer(val) {
    if (current >= items.length) return;
    const curItem = items[current];
    const ok = (val === curItem.expectedBool);'''

    piq_ans_new = '''  function answer(val) {
    if (current >= items.length) return;
    const curItem = items[current];
    const isOral = (typeof App !== "undefined" && App.isOralMode) ? App.isOralMode("piq") : false;
    const ok = isOral ? Boolean(val) : (val === curItem.expectedBool);'''

    if piq_ans_old in content:
        content = content.replace(piq_ans_old, piq_ans_new)
        print("Replaced PIQ answer evaluation logic")

    # -------------------------------------------------------------
    # 2. CHALLENGE ENGINE ORAL MODE TIMER PAUSE
    # -------------------------------------------------------------
    ch_timer_old = '''  function startCountdown(seconds) {
    stopTimer();
    maxSec = seconds; remainingSec = seconds; paused = false;
    updateTimerArc();
    timerInterval = setInterval(() => {
      if (paused || resolved) return;
      remainingSec--;
      updateTimerArc();
      if (remainingSec > 0) SoundEngine.tick(remainingSec <= 5);
      else { stopTimer(); handleTimeout(); }
    }, 1000);
  }'''

    ch_timer_new = '''  function startCountdown(seconds) {
    stopTimer();
    const isOral = (typeof App !== "undefined" && App.isOralMode) ? App.isOralMode((currentPrompt && currentPrompt.gameKey) || (App.getActiveGameKey && App.getActiveGameKey())) : false;
    maxSec = seconds; remainingSec = seconds; paused = isOral;
    updateTimerArc();
    timerInterval = setInterval(() => {
      if (paused || resolved) return;
      const oralCheck = (typeof App !== "undefined" && App.isOralMode) ? App.isOralMode((currentPrompt && currentPrompt.gameKey) || (App.getActiveGameKey && App.getActiveGameKey())) : false;
      if (oralCheck) {
        paused = true;
        updateTimerArc();
        return;
      }
      remainingSec--;
      updateTimerArc();
      if (remainingSec > 0) SoundEngine.tick(remainingSec <= 5);
      else { stopTimer(); handleTimeout(); }
    }, 1000);
  }'''

    if ch_timer_old in content:
        content = content.replace(ch_timer_old, ch_timer_new)
        print("Replaced ChallengeEngine startCountdown logic")

    # -------------------------------------------------------------
    # 3. METEOR DEFENSE ORAL MODE ORBITAL HOLD
    # -------------------------------------------------------------
    meteor_loop_old = '''    // 2. Render & Update Descending Asteroids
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
    }'''

    meteor_loop_new = '''    // 2. Render & Update Descending Asteroids
    const isMeteorOral = (typeof App !== "undefined" && App.isOralMode) ? App.isOralMode("meteor") : false;
    for (let i = comets.length - 1; i >= 0; i--) {
      const c = comets[i];
      if (isMeteorOral) {
        // Safe Orbital Hold: Comets hover in high atmospheric orbit so shield is never breached during oral questions!
        c.y = Math.min(c.y, 95);
        c.x += Math.sin(shieldPulse * 1.2 + i) * 0.45;
        c.altitudeKm = 140;
      } else {
        c.y += c.vy;
        c.x += c.vx;
        c.altitudeKm = Math.max(12, c.altitudeKm - c.vy * 5.8);
      }
      c.angle += c.rotSpeed;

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

      // Planetary Shield Boundary Breach Check (Suppressed during oral mode)
      if (!isMeteorOral && c.y >= H - 85) {
        shieldHp = Math.max(0, shieldHp - 25);
        triggerCatastrophicAsteroidDestruction(c);
        comets.splice(i, 1);
        updateHUD();
        setTimeout(spawnNextComet, 900);
      }
    }'''

    if meteor_loop_old in content:
        content = content.replace(meteor_loop_old, meteor_loop_new)
        print("Replaced Meteor Defense loop logic")

    # -------------------------------------------------------------
    # 4. CYBER CODEBREAKER ORAL MODE PAUSE
    # -------------------------------------------------------------
    cb_timer_old = '''    timerInterval = setInterval(() => {
      if (isFrozen) return;
      traceTimer--;
      const tEl = document.getElementById("traceTimerDisplay");
      if (tEl) tEl.textContent = `🚨 TRACE: ${traceTimer}s`;
      if (traceTimer <= 0) {
        clearInterval(timerInterval);
        handleTimeout();
      }
    }, 1000);'''

    cb_timer_new = '''    timerInterval = setInterval(() => {
      const isOralCb = (typeof App !== "undefined" && App.isOralMode) ? App.isOralMode("codebreaker") : false;
      if (isFrozen || isOralCb) {
        const tEl = document.getElementById("traceTimerDisplay");
        if (tEl) tEl.textContent = isOralCb ? "🗣️ ORAL MODE: TRACE PAUSED" : `❄️ FROZEN: ${traceTimer}s`;
        return;
      }
      traceTimer--;
      const tEl = document.getElementById("traceTimerDisplay");
      if (tEl) tEl.textContent = `🚨 TRACE: ${traceTimer}s`;
      if (traceTimer <= 0) {
        clearInterval(timerInterval);
        handleTimeout();
      }
    }, 1000);'''

    if cb_timer_old in content:
        content = content.replace(cb_timer_old, cb_timer_new)
        print("Replaced Cyber Codebreaker timer logic")

    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Stage 1 complete!")

update_index()
