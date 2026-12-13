#!/usr/bin/env python3
"""
Complete Builder for Nima's Arcade V3-4.
Produces the definitive, clean, bug-free HTML file.
"""
import re
import os

def main():
    src_path = "scripts/full_build_stage1.html"
    with open(src_path, "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Read arcade_modules.js
    with open("scripts/arcade_modules.js", "r", encoding="utf-8") as f:
        modules_js = f.read()

    # 2. Add dragon_thrust, cyclone_sweep, and earth_quake to computePoseAngles in SamuraiKombatEngine
    pose_insert = """      } else if (f.pose === "dragon_thrust") {
        // 7. CELESTIAL DRAGON PIERCING LUNGE (Long spear thrust forward with lunging body)
        const reach = Math.sin(p * Math.PI);
        rig.offsetX = (f.id === 1 ? 1 : -1) * reach * 410;
        rig.torsoLean = 0.52 * reach;
        rig.frontShoulder = 0.05;
        rig.frontElbow = -0.05;
        rig.wristAngle = 0.05;
        rig.frontThigh = -0.85; rig.frontShin = 1.15;
        rig.backThigh = 0.72; rig.backShin = -0.25;
      } else if (f.pose === "cyclone_sweep") {
        // 8. TWIN KATANA CYCLONE 720 SPIN (Low ground-level spinning whirlwind)
        rig.offsetX = (f.id === 1 ? 1 : -1) * 340 * Math.sin(p * Math.PI);
        rig.offsetY = 14;
        rig.torsoLean = p * Math.PI * 4; // Full 720 rotation
        rig.frontThigh = -0.95; rig.frontShin = 1.2;
        rig.backThigh = 0.85; rig.backShin = 0.5;
        rig.frontShoulder = 0.9; rig.frontElbow = 0.15;
        rig.wristAngle = 0.65;
      } else if (f.pose === "earth_quake") {
        // 9. MOUNTAIN SPLITTER HELM BREAKER (High aerial jump into downward ground-slam)
        const leap = Math.sin(p * Math.PI);
        rig.offsetX = (f.id === 1 ? 1 : -1) * p * 360;
        rig.offsetY = p < 0.6 ? -Math.sin(p / 0.6 * Math.PI) * 135 : 0;
        rig.torsoLean = p < 0.6 ? -0.45 : 0.7;
        rig.frontShoulder = p < 0.6 ? -2.25 : 1.15;
        rig.frontElbow = -0.25;
        rig.wristAngle = 0.35;
        if (p < 0.6) { rig.frontThigh = -0.65; rig.frontShin = 1.0; }
        else { rig.frontThigh = -0.95; rig.frontShin = 1.25; }"""

    target_pose_hook = '} else if (f.pose === "lotus_heal") {'
    html = html.replace(target_pose_hook, pose_insert + '\n      ' + target_pose_hook)

    # 3. Add choreography triggers for dragon_thrust, cyclone_sweep, and earth_quake
    choreo_insert = """      } else if (animType === "dragon_thrust") {
        // 7. CELESTIAL DRAGON PIERCING THRUST
        KombatAudio.playSlash(1.1);
        KombatAudio.playThunder();
        setPose(att, "dragon_thrust", 48);
        spawnDust(att.baseX, GROUND_Y, 14);
        att.afterimages = [
          { x: att.baseX + dir * 120, y: GROUND_Y, facing: dir, alpha: 0.6 },
          { x: att.baseX + dir * 280, y: GROUND_Y, facing: dir, alpha: 0.85 }
        ];

        setTimeout(() => {
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_stagger", 38);
          def.hitFlash = 24;
          def.vx = dir * 9.5;
          cameraShake = 13;
          hitStopFrames = 6;
          slashArcs.push({
            x: def.baseX, y: GROUND_Y - 78,
            angle: dir * 0.05, radius: 140,
            color: "#e0ffe8", glow: "#00ff88",
            life: 1.0, width: 11
          });
          spawnLightningBolt(def.baseX, "#00ff88");
          spawnSparks(def.baseX, GROUND_Y - 78, "#00ff88", "#ffd966", 40);
          spawnArmorShards(def.baseX, GROUND_Y - 78, def.primary, 12);
          spawnFloatingNumber(dmgLabel, "#00ff88", defenderId);
        }, 180);

      } else if (animType === "cyclone_sweep") {
        // 8. TWIN KATANA CYCLONE 720 SPIN
        KombatAudio.playSlash(1.0);
        setPose(att, "cyclone_sweep", 46);
        spawnDust(att.baseX, GROUND_Y, 16);

        setTimeout(() => {
          KombatAudio.playSlash(1.15);
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_airborne", 36);
          def.vy = -7.5;
          def.vx = dir * 6.5;
          def.hitFlash = 18;
          cameraShake = 11;
          hitStopFrames = 5;

          slashArcs.push(
            { x: def.baseX, y: GROUND_Y - 35, angle: 0.1, radius: 115, color: blade.bladeEdge, glow: trailCol, life: 1.0, width: 8 },
            { x: def.baseX, y: GROUND_Y - 55, angle: -0.2, radius: 115, color: "#ffffff", glow: att.primary, life: 1.0, width: 7 }
          );
          spawnSparks(def.baseX, GROUND_Y - 45, blade.bladeEdge, trailCol, 36);
          spawnDust(def.baseX, GROUND_Y, 18);
          spawnFloatingNumber(dmgLabel, att.secondary, defenderId);
        }, 200);

      } else if (animType === "earth_quake") {
        // 9. MOUNTAIN SPLITTER HELM BREAKER
        KombatAudio.playSlash(0.9);
        setPose(att, "earth_quake", 52);
        spawnDust(att.baseX, GROUND_Y, 12);

        setTimeout(() => {
          KombatAudio.playThunder();
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_stagger", 45);
          def.hitFlash = 28;
          def.vx = dir * 8.0;
          cameraShake = 18;
          hitStopFrames = 8;

          slashArcs.push({
            x: def.baseX, y: GROUND_Y - 80,
            angle: Math.PI / 2, radius: 135,
            color: "#ffd966", glow: "#ff4500",
            life: 1.2, width: 12
          });
          spawnLightningBolt(def.baseX, "#ffd966");
          spawnSparks(def.baseX, GROUND_Y - 40, "#ffd966", "#ff4500", 50);
          spawnArmorShards(def.baseX, GROUND_Y - 70, def.primary, 16);
          spawnDust(def.baseX, GROUND_Y, 24);
          spawnFloatingNumber(dmgLabel, "#ffd966", defenderId);
        }, 270);"""

    target_choreo_hook = '} else if (animType === "lotus_heal") {'
    html = html.replace(target_choreo_hook, choreo_insert + '\n      ' + target_choreo_hook)

    # 4. Update cycleDemoAnimation to cycle through ALL 10 distinct animations
    old_demo_block = """    function cycleDemoAnimation() {
      const demos = [
        { type: "iai_dash", title: "⚡ DEMO 1/7: IAIJUTSU THUNDER DRAW (≥70% Speed)", dmg: "-245 CRIT!" },
        { type: "whirlwind_jump", title: "🔥 DEMO 2/7: SOARING DRAGON WHIRLWIND (40–69% Speed)", dmg: "-185 DMG!" },
        { type: "eclipse_ult", title: "🌑 DEMO 3/7: AMATERASU 7-FOLD ECLIPSE ULTIMATE", dmg: "-390 ULTIMATE!" },
        { type: "kunai_toss", title: "🗡️ DEMO 4/7: SHADOW KUNAI BARRAGE (<40% Speed)", dmg: "-95 GRAZE!" },
        { type: "parry_counter", title: "🛡️ DEMO 5/7: BLADE-LOCK PARRY & AIRBORNE RIPOSTE", dmg: "COUNTER -115!" },
        { type: "crescent_rising", title: "🌙 DEMO 6/7: RISING CRESCENT MOON UPPERCUT (NEW)", dmg: "-210 LAUNCH!" },
        { type: "tempest_flurry", title: "🌪️ DEMO 7/7: SHADOW-STEP TEMPEST FLURRY (NEW)", dmg: "-230 FLURRY!" }
      ];
      const pick = demos[demoCursor++ % demos.length];
      const attId = (typeof App !== "undefined" && App.state && App.state.activeTeam === 2) ? 2 : 1;
      const defId = attId === 1 ? 2 : 1;
      triggerChoreography(attId, defId, pick.type, pick.dmg);
      showBanner(pick.title, "Hyper-Realistic Skeletal Rig & Physics Preview", "#ffd966");
    }"""

    new_demo_block = """    function cycleDemoAnimation() {
      const demos = [
        { type: "iai_dash", title: "⚡ 1/10: IAIJUTSU THUNDER DRAW (Dash & Delayed Sheath)", dmg: "-245 CRIT!" },
        { type: "whirlwind_jump", title: "🔥 2/10: SOARING DRAGON WHIRLWIND (Aerial Flip & X-Cleave)", dmg: "-185 DMG!" },
        { type: "eclipse_ult", title: "🌑 3/10: AMATERASU 7-FOLD ECLIPSE (Shadow Clones & Sky Pillar)", dmg: "-390 ULTIMATE!" },
        { type: "kunai_toss", title: "🗡️ 4/10: SHADOW KUNAI BARRAGE (Spinning Thrown Blades)", dmg: "-95 GRAZE!" },
        { type: "crescent_rising", title: "🌙 5/10: RISING CRESCENT MOON (Low Sweep & Launch Uppercut)", dmg: "-210 LAUNCH!" },
        { type: "tempest_flurry", title: "🌪️ 6/10: SHADOW-STEP TEMPEST FLURRY (5-Hit Combo & Finisher)", dmg: "-230 FLURRY!" },
        { type: "dragon_thrust", title: "🐉 7/10: CELESTIAL DRAGON THRUST (Spear Lunge & Aura Surge)", dmg: "-270 DRAGON!" },
        { type: "cyclone_sweep", title: "🌀 8/10: TWIN KATANA CYCLONE (720 Ground Whirlwind)", dmg: "-220 CYCLONE!" },
        { type: "earth_quake", title: "💥 9/10: MOUNTAIN SPLITTER SLAM (Earth-Shattering Impact)", dmg: "-310 SLAM!" },
        { type: "lotus_heal", title: "🍵 10/10: BUSHIDO LOTUS STANCE (Meditation & Chi Shockwave)", dmg: "+175 HP / -75 CHI" }
      ];
      const pick = demos[demoCursor++ % demos.length];
      const attId = (typeof App !== "undefined" && App.state && App.state.activeTeam === 2) ? 2 : 1;
      const defId = attId === 1 ? 2 : 1;
      triggerChoreography(attId, defId, pick.type, pick.dmg);
      showBanner(pick.title, "Full 10-Animation Martial Arts Arsenal", "#ffd966");
      if (typeof App !== "undefined") App.showToast(pick.title);
    }"""

    html = html.replace(old_demo_block, new_demo_block)

    # 5. Fix launchAttack animation selection to rotate and cycle through all 10 animations without lockups
    old_attack_selection = """              let animChoice = "kunai_toss";
              let bannerTitle = "🗡️ SHADOW KUNAI BARRAGE!";
              if (moveType === "heavy" && ratio >= 0.65) {
                animChoice = "eclipse_ult";
                bannerTitle = "🌑 AMATERASU 7-FOLD ECLIPSE CLEAVE!";
              } else if (ratio >= 0.70) {
                animChoice = "iai_dash";
                bannerTitle = "⚡ IAIJUTSU THUNDER DRAW!";
              } else if (ratio >= 0.40) {
                animChoice = "whirlwind_jump";
                bannerTitle = "🔥 SOARING DRAGON WHIRLWIND!";
              }

              // NEW: each speed tier alternates between its classic move and a new one
              variantFlip = !variantFlip;
              if (variantFlip && animChoice === "iai_dash") {
                animChoice = "tempest_flurry";
                bannerTitle = "🌪️ SHADOW-STEP TEMPEST FLURRY!";
              } else if (variantFlip && animChoice === "whirlwind_jump") {
                animChoice = "crescent_rising";
                bannerTitle = "🌙 RISING CRESCENT MOON UPPERCUT!";
              }"""

    new_attack_selection = """              // Dynamically select across all 10 distinct martial arts animations based on move type, speed ratio, and rotation
              let animChoice = "kunai_toss";
              let bannerTitle = "🗡️ SHADOW KUNAI BARRAGE!";
              variantFlip = (variantFlip + 1) % 4;

              if (moveType === "heavy") {
                // Heavy Cleave rotation: Eclipse Ult -> Mountain Splitter -> Dragon Thrust -> Soaring Dragon
                if (ratio >= 0.60) {
                  const heavyPool = [
                    { anim: "eclipse_ult", title: "🌑 AMATERASU 7-FOLD ECLIPSE CLEAVE!" },
                    { anim: "earth_quake", title: "💥 MOUNTAIN SPLITTER HELM BREAKER!" },
                    { anim: "dragon_thrust", title: "🐉 CELESTIAL DRAGON PIERCING THRUST!" },
                    { anim: "whirlwind_jump", title: "🔥 SOARING DRAGON X-CLEAVE!" }
                  ];
                  const pick = heavyPool[variantFlip];
                  animChoice = pick.anim;
                  bannerTitle = pick.title;
                } else {
                  const subHeavy = variantFlip % 2 === 0
                    ? { anim: "earth_quake", title: "💥 MOUNTAIN SPLITTER HELM BREAKER!" }
                    : { anim: "whirlwind_jump", title: "🔥 SOARING DRAGON X-CLEAVE!" };
                  animChoice = subHeavy.anim;
                  bannerTitle = subHeavy.title;
                }
              } else {
                // Swift Strike rotation: Iaijutsu Dash -> Tempest Flurry -> Crescent Rising -> Cyclone Sweep -> Kunai Barrage
                if (ratio >= 0.65) {
                  const fastPool = [
                    { anim: "iai_dash", title: "⚡ IAIJUTSU THUNDER DRAW!" },
                    { anim: "tempest_flurry", title: "🌪️ SHADOW-STEP TEMPEST FLURRY!" },
                    { anim: "dragon_thrust", title: "🐉 CELESTIAL DRAGON PIERCING THRUST!" },
                    { anim: "crescent_rising", title: "🌙 RISING CRESCENT MOON UPPERCUT!" }
                  ];
                  const pick = fastPool[variantFlip];
                  animChoice = pick.anim;
                  bannerTitle = pick.title;
                } else if (ratio >= 0.35) {
                  const medPool = [
                    { anim: "cyclone_sweep", title: "🌀 TWIN KATANA CYCLONE 720 SPIN!" },
                    { anim: "crescent_rising", title: "🌙 RISING CRESCENT MOON UPPERCUT!" },
                    { anim: "whirlwind_jump", title: "🔥 SOARING DRAGON WHIRLWIND!" },
                    { anim: "tempest_flurry", title: "🌪️ SHADOW-STEP TEMPEST FLURRY!" }
                  ];
                  const pick = medPool[variantFlip];
                  animChoice = pick.anim;
                  bannerTitle = pick.title;
                } else {
                  const grazePool = [
                    { anim: "kunai_toss", title: "🗡️ SHADOW KUNAI BARRAGE!" },
                    { anim: "cyclone_sweep", title: "🌀 TWIN KATANA CYCLONE 720 SPIN!" }
                  ];
                  const pick = grazePool[variantFlip % 2];
                  animChoice = pick.anim;
                  bannerTitle = pick.title;
                }
              }"""

    html = html.replace(old_attack_selection, new_attack_selection)

    # 6. Replace fragile whenChallengeClosed with direct clean execution
    old_when_closed = """    let resultPending = false, variantFlip = false;
    function whenChallengeClosed(fn) {
      resultPending = true;
      const modal = document.getElementById("challengeModal");
      const t0 = performance.now();
      (function poll() {
        const hidden = !modal || (!modal.classList.contains("active") && parseFloat(getComputedStyle(modal).opacity) < 0.02);
        if (!hidden && performance.now() - t0 < 1500) { setTimeout(poll, 40); return; }
        setTimeout(() => { try { fn(); } finally { resultPending = false; } }, 220);
      })();
    }"""

    new_when_closed = """    let variantFlip = 0;
    function whenChallengeClosed(fn) {
      // Clean, immediate execution with smooth transition beat
      setTimeout(() => {
        try { fn(); } catch(e) { console.error("Combat exec error:", e); }
      }, 120);
    }"""

    html = html.replace(old_when_closed, new_when_closed)

    # 7. Fix GPU usage in renderFrame by pausing animation loop when view is hidden or tab backgrounded
    old_render_frame_head = """      function renderFrame() {
        requestAnimationFrame(renderFrame);
        if (hitStopFrames > 0) {
          hitStopFrames--;
          return;
        }"""

    new_render_frame_head = """      function renderFrame() {
        const raidSec = document.getElementById("viewRaidBoss");
        if (!raidSec || !raidSec.classList.contains("active") || document.hidden) {
          loopRunning = false;
          return; // Pause canvas rendering when inactive or hidden to save GPU/CPU!
        }
        requestAnimationFrame(renderFrame);
        if (hitStopFrames > 0) {
          hitStopFrames--;
          return;
        }"""

    html = html.replace(old_render_frame_head, new_render_frame_head)

    # 8. Replace old SyntaxAlchemistMod completely with EnhancedSyntaxAlchemist
    enhanced_alch_code = """const SyntaxAlchemistMod = (function() {
  const DEFAULT_ALCHEMIST_QUESTIONS = [
    { id: "sa1", type: "yes_no", base: "She is your mother.", task: "❓ TRANSFORM TO YES / NO QUESTION", target: "Is she your mother?", tokens: ["Is", "she", "your", "mother?"] },
    { id: "sa2", type: "negative", base: "They aren't my classmates.", task: "➕ TRANSFORM TO POSITIVE STATEMENT", target: "They are my classmates.", tokens: ["They", "are", "my", "classmates."] },
    { id: "sa3", type: "wh_question", base: "He is a doctor.", task: "👤 ASK A 'WHAT' OCCUPATION QUESTION", target: "What does he do?", tokens: ["What", "does", "he", "do?"] },
    { id: "sa4", type: "negative", base: "She lives in Tehran.", task: "➖ TRANSFORM TO NEGATIVE SENTENCE", target: "She does not live in Tehran.", tokens: ["She", "does", "not", "live", "in", "Tehran."] },
    { id: "sa5", type: "inversion", base: "I have witnessed such a breathtaking performance.", task: "🔀 C1 NEGATIVE INVERSION (START WITH 'NEVER')", target: "Never have I witnessed such a breathtaking performance.", tokens: ["Never", "have", "I", "witnessed", "such", "a", "breathtaking", "performance."] },
    { id: "sa6", type: "conditional", base: "If she studied harder, she would pass.", task: "⏪ SHIFT TO THIRD CONDITIONAL (PAST REGRET)", target: "If she had studied harder, she would have passed.", tokens: ["If", "she", "had", "studied", "harder,", "she", "would", "have", "passed."] },
    { id: "sa7", type: "passive", base: "The city council constructed a new bridge.", task: "🔄 CONVERT TO PASSIVE VOICE", target: "A new bridge was constructed by the city council.", tokens: ["A", "new", "bridge", "was", "constructed", "by", "the", "city", "council."] },
    { id: "sa8", type: "subjunctive", base: "My older sister is bossy.", task: "✨ SUBJUNCTIVE WISH (USE 'WERE')", target: "I wish my older sister were less bossy.", tokens: ["I", "wish", "my", "older", "sister", "were", "less", "bossy."] }
  ];

  const STORAGE_KEY_ALCH = "nexus_syntax_alchemist_data";
  let questions = [];
  let currentIdx = 0;
  let activeFilter = "all";

  function init() {
    loadQuestions();
  }

  function loadQuestions() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY_ALCH);
      if (raw) questions = JSON.parse(raw);
      if (!questions || !questions.length) questions = JSON.parse(JSON.stringify(DEFAULT_ALCHEMIST_QUESTIONS));
    } catch (e) {
      questions = JSON.parse(JSON.stringify(DEFAULT_ALCHEMIST_QUESTIONS));
    }
  }

  function saveQuestions() {
    try {
      localStorage.setItem(STORAGE_KEY_ALCH, JSON.stringify(questions));
    } catch (e) {}
  }

  function getFilteredDeck() {
    if (activeFilter === "all") return questions;
    return questions.filter(q => q.type === activeFilter);
  }

  function renderAlchemist() {
    const deck = getFilteredDeck();
    const stage = document.getElementById("alchemistStageBox");
    if (!stage) return;

    if (!deck.length) {
      stage.innerHTML = `
        <div style="text-align:center; padding:30px; color:var(--text-dim);">
          No questions found under this filter. Select another question type or click <strong>✏️ Manage Questions</strong> to add one!
        </div>
      `;
      return;
    }

    const item = deck[currentIdx % deck.length];
    const tokens = item.tokens && item.tokens.length ? item.tokens : item.target.split(" ");
    const shuffled = shuffleArray([...tokens]);

    stage.innerHTML = `
      <div style="text-align:center; margin-bottom:14px;">
        <div style="display:flex; justify-content:center; align-items:center; gap:10px; margin-bottom:10px; flex-wrap:wrap;">
          <span class="task-badge-pill">${escapeHtml(item.task)}</span>
          <span class="perk-badge">${escapeHtml(item.type.toUpperCase())}</span>
        </div>
        <div style="font-size:1.35rem; font-weight:800; color:var(--white); margin:10px 0;">
          Base Sentence: <span style="color:var(--neon-cyan);">"${escapeHtml(item.base)}"</span>
        </div>
      </div>

      <div class="scramble-target" id="alchTarget" style="min-height:64px;"></div>
      <div class="scramble-bank" id="alchBank"></div>

      <div style="display:flex; justify-content:center; gap:12px; margin-top:14px; flex-wrap:wrap;">
        <input type="text" id="alchTypedInput" class="studio-input" style="max-width:420px; text-align:center;" placeholder="Or type transformed sentence directly...">
        <button class="btn-tactile btn-green" onclick="SyntaxAlchemistMod.checkAnswer()">⚗️ Transmute Syntax (+20 Pts)</button>
        <button class="btn-tactile btn-cyan" onclick="SyntaxAlchemistMod.nextPrompt()">🎲 Spin Next Mutation</button>
      </div>
      <div id="alchFeedback" style="text-align:center; font-weight:800; margin-top:12px; min-height:24px;"></div>
    `;

    const bank = document.getElementById("alchBank");
    shuffled.forEach(tok => {
      const chip = document.createElement("button");
      chip.className = "scramble-chip";
      chip.textContent = tok;
      chip.onclick = () => {
        if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
        chip.style.display = "none";
        const placed = document.createElement("button");
        placed.className = "scramble-chip";
        placed.style.borderColor = "var(--gold)";
        placed.textContent = tok;
        placed.onclick = () => {
          if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
          placed.remove();
          chip.style.display = "inline-flex";
        };
        document.getElementById("alchTarget")?.appendChild(placed);
      };
      bank.appendChild(chip);
    });
  }

  function checkAnswer() {
    const deck = getFilteredDeck();
    if (!deck.length) return;
    const item = deck[currentIdx % deck.length];
    const chipStr = Array.from(document.getElementById("alchTarget")?.children || []).map(c => c.textContent).join(" ").trim();
    const typedStr = document.getElementById("alchTypedInput")?.value.trim() || "";
    const submission = typedStr || chipStr;
    if (!submission) return;

    const res = LinguisticEvaluator.evaluate(submission, item.target);
    const fb = document.getElementById("alchFeedback");
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;

    if (res.status === "EXACT" || res.status === "NEAR_TYPO") {
      if (fb) {
        fb.style.color = "var(--green)";
        fb.textContent = `✅ Perfect Transmutation! "${item.target}" (+20 Pts)`;
      }
      if (typeof SoundEngine !== "undefined") SoundEngine.correct();
      if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
      if (window.App) {
        window.App.adjustScore(activeTeam, 20, true);
        window.App.switchTurn(false);
      }
      setTimeout(nextPrompt, 1400);
    } else {
      if (fb) {
        fb.style.color = "var(--red)";
        fb.textContent = `❌ Target Formula: "${item.target}"`;
      }
      if (typeof SoundEngine !== "undefined") SoundEngine.wrong();
      if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
      if (window.App) window.App.switchTurn(false);
    }
  }

  function nextPrompt() {
    if (typeof SoundEngine !== "undefined") SoundEngine.laser();
    currentIdx++;
    renderAlchemist();
  }

  function filterType(typeVal) {
    activeFilter = typeVal;
    currentIdx = 0;
    renderAlchemist();
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
  }

  function openManagerModal() {
    renderManagerList();
    document.getElementById("alchManagerModal")?.classList.add("active");
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
  }

  function renderManagerList() {
    const filter = document.getElementById("alchManagerFilter")?.value || "all";
    let list = questions;
    if (filter !== "all") list = list.filter(q => q.type === filter);
    const countEl = document.getElementById("alchQuestionCount");
    if (countEl) countEl.textContent = String(questions.length);

    const box = document.getElementById("alchManagerList");
    if (!box) return;

    box.innerHTML = list.map((q) => {
      const realIdx = questions.indexOf(q);
      return `
        <div style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08); padding:10px 14px; border-radius:14px; display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
          <div style="flex:1;">
            <div style="display:flex; gap:8px; align-items:center; margin-bottom:4px;">
              <span class="perk-badge">${escapeHtml(q.type.toUpperCase())}</span>
              <strong style="color:var(--gold); font-size:0.88rem;">${escapeHtml(q.task)}</strong>
            </div>
            <div style="font-size:0.84rem; color:var(--text-dim);">Base: "${escapeHtml(q.base)}"</div>
            <div style="font-size:0.86rem; color:var(--green); font-weight:700;">Target: "${escapeHtml(q.target)}"</div>
          </div>
          <button class="btn-tactile btn-red" style="padding:6px 12px; font-size:0.75rem;" onclick="SyntaxAlchemistMod.deleteQuestion(${realIdx})">🗑️ Delete</button>
        </div>
      `;
    }).join("");
  }

  function saveNewQuestion() {
    const type = document.getElementById("alchNewType")?.value || "custom";
    const task = document.getElementById("alchNewTask")?.value.trim() || "TRANSFORM SENTENCE";
    const base = document.getElementById("alchNewBase")?.value.trim() || "";
    const target = document.getElementById("alchNewTarget")?.value.trim() || "";
    const tokensRaw = document.getElementById("alchNewTokens")?.value.trim() || "";

    if (!base || !target) {
      alert("Please provide both a Base sentence and a Target sentence!");
      return;
    }

    const tokens = tokensRaw ? tokensRaw.split(/[, ]+/).filter(Boolean) : target.split(" ");
    questions.unshift({
      id: "sa_" + Date.now(),
      type,
      task,
      base,
      target,
      tokens
    });
    saveQuestions();
    renderManagerList();
    renderAlchemist();
    if (typeof SoundEngine !== "undefined") SoundEngine.correct();
    if (window.App) window.App.showToast("➕ Added new Syntax Alchemist question!");

    // Clear form
    if (document.getElementById("alchNewBase")) document.getElementById("alchNewBase").value = "";
    if (document.getElementById("alchNewTarget")) document.getElementById("alchNewTarget").value = "";
    if (document.getElementById("alchNewTokens")) document.getElementById("alchNewTokens").value = "";
  }

  function deleteQuestion(idx) {
    if (questions.length <= 1) return;
    questions.splice(idx, 1);
    saveQuestions();
    renderManagerList();
    renderAlchemist();
  }

  function resetDefaults() {
    if (!confirm("Reset all Syntax Alchemist questions to original presets?")) return;
    questions = JSON.parse(JSON.stringify(DEFAULT_ALCHEMIST_QUESTIONS));
    saveQuestions();
    renderManagerList();
    renderAlchemist();
    if (window.App) window.App.showToast("↺ Restored default questions!");
  }

  NexusRegistry.registerGame({
    id: "viewSyntaxAlchemist",
    domain: "ESL",
    emoji: "🧬",
    tag: "Custom Types & Editor",
    title: "Syntax Alchemist",
    desc: "Filter by question type (Yes/No, Negatives, Inversions, Conditionals) and add/edit your own transformation challenges with kinetic blocks.",
    htmlTemplate: `
      <div class="glass-panel edge-cyan" style="padding:26px; max-width:880px; margin:0 auto;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px; flex-wrap:wrap; gap:10px;">
          <div>
            <h2 style="font-size:1.6rem; font-weight:900;">🧬 Syntax Alchemist · Clause &amp; Tense Transformer</h2>
            <p style="color:var(--text-dim); font-size:0.84rem;">Tap kinetic word blocks or type the mutated sentence to earn +20 Squad Points.</p>
          </div>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
            <select id="alchTypeFilter" class="studio-input" style="width:180px; padding:6px 10px;" onchange="SyntaxAlchemistMod.filterType(this.value)">
              <option value="all">🌐 All Question Types</option>
              <option value="yes_no">❓ Yes / No Questions</option>
              <option value="negative">➖ Negative Statements</option>
              <option value="wh_question">👤 Wh- Question Inquiries</option>
              <option value="inversion">🔀 C1 Inversions</option>
              <option value="conditional">⏪ Conditionals</option>
              <option value="passive">🔄 Passive Voice</option>
              <option value="subjunctive">✨ Subjunctive</option>
              <option value="custom">📌 Custom Teacher</option>
            </select>
            <button class="btn-tactile btn-gold" onclick="SyntaxAlchemistMod.openManagerModal()">✏️ Manage Questions</button>
            <button class="btn-tactile btn-cyan" onclick="SyntaxAlchemistMod.nextPrompt()">🔄 Next</button>
          </div>
        </div>
        <div id="alchemistStageBox" class="glass-panel" style="padding:24px;"></div>
      </div>
    `,
    onLaunch: renderAlchemist
  });

  return {
    init,
    renderAlchemist,
    checkAnswer,
    nextPrompt,
    filterType,
    openManagerModal,
    renderManagerList,
    saveNewQuestion,
    deleteQuestion,
    resetDefaults
  };
})();"""

    html = re.sub(r'const SyntaxAlchemistMod = \(function\(\) \{.*?\}\)\(\);', enhanced_alch_code, html, flags=re.DOTALL)

    # 9. Add App.resetAll() function
    reset_func = """
  // AUDITED & REPAIRED WHOLE-APP COMPLETE RESET FUNCTION
  function resetAll() {
    if (!confirm("⚠️ Reset the WHOLE app?\\n\\nThis clears all scores, rosters, attendance, game saves, profiles, and duel arena data, restoring the arcade to fresh defaults.")) return;
    try {
      const keys = [
        STORAGE_KEY,
        "NexusClassroomMaster_v2",
        "NexusMysteryBoxCAE_v1",
        "nexus_attendance_data",
        "nexus_profiles_list",
        "nexus_current_profile",
        "nexus_wheel_data",
        "nexus_codebreaker_data",
        "nexus_syntax_alchemist_data"
      ];
      keys.forEach(k => { try { localStorage.removeItem(k); } catch(e){} });
      Object.keys(localStorage).filter(k => /nexus|nima|arcade|kombat|cae/i.test(k)).forEach(k => {
        try { localStorage.removeItem(k); } catch(e){}
      });
      sessionStorage.clear();
    } catch(e) { console.warn("Storage reset:", e); }

    // Re-initialize state in memory
    state.config = JSON.parse(JSON.stringify(DEFAULT_APP_CONFIG));
    state.teams = {
      1: { name: "Team 1", roster: "", score: 0, perks: [], hotSeatIdx: 0 },
      2: { name: "Team 2", roster: "", score: 0, perks: [], hotSeatIdx: 0 },
      3: { name: "Team 3", roster: "", score: 0, perks: [], hotSeatIdx: 0 },
      4: { name: "Team 4", roster: "", score: 0, perks: [], hotSeatIdx: 0 }
    };
    state.activeTeam = 1;
    state.historyStack = [];
    state.bamboozlePlayed = [];
    state.bamboozleGoldenPhase = false;
    state.vocabProgress = { mastered: [], favorites: [], missed: [], streak: 1, srs: {} };

    // Reset all sub-modules
    if (typeof BamboozleMod !== "undefined") BamboozleMod.resetBoard();
    if (typeof window.SamuraiKombatMod !== "undefined") window.SamuraiKombatMod.resetBoss();
    if (typeof MysteryBoxMod !== "undefined") MysteryBoxMod.resetBoard(true);
    if (typeof AttendanceMod !== "undefined") AttendanceMod.resetData();
    if (typeof WheelAndDiceMod !== "undefined") WheelAndDiceMod.resetData();
    if (typeof SyntaxAlchemistMod !== "undefined") SyntaxAlchemistMod.resetDefaults();
    if (typeof ProfileManager !== "undefined") ProfileManager.init();

    saveState();
    applyConfigToDOM();
    updateScoreboardDOM();
    goLobby();
    showToast("↺ Whole app completely reset to fresh defaults!");
  }
"""

    if 'function resetAll()' not in html:
        html = html.replace('function closeStudio() {', reset_func + '\n  function closeStudio() {')
        html = html.replace('openStudio, closeStudio, runSceneTransition, triggerCorrectConfetti', 'openStudio, closeStudio, resetAll, runSceneTransition, triggerCorrectConfetti')

    # 10. Inject arcade_modules.js before closing script
    if 'const ProfileManager =' not in html:
        html = html.replace('// Attach globals for inline DOM event bindings', modules_js + '\n\n// Attach globals for inline DOM event bindings')

    # 11. Register all new games in launchView
    old_launch_hooks = """      if (viewId === "viewBamboozle") BamboozleMod.renderBoard();
      if (viewId === "viewTurfWar") TurfWarMod.initBoard(false);
      if (viewId === "viewRaidBoss") RaidBossMod.startLoop();
      if (viewId === "viewHighRoller") HighRollerMod.initVaults(false);
      if (viewId === "viewVocabPro") VocabMod.init();
      if (viewId === "viewPiqTime") PiqMod.init();
      if (viewId === "viewPythonAcademy") PythonMod.init();"""

    new_launch_hooks = """      if (viewId === "viewBamboozle") BamboozleMod.renderBoard();
      if (viewId === "viewRaidBoss" && window.SamuraiKombatMod) window.SamuraiKombatMod.startLoop();
      if (viewId === "viewHighRoller") HighRollerMod.initVaults(false);
      if (viewId === "viewVocabPro") VocabMod.init();
      if (viewId === "viewPiqTime") PiqMod.init();
      if (viewId === "viewPythonAcademy") PythonMod.init();
      if (viewId === "viewAttendance") AttendanceMod.renderTable();
      if (viewId === "viewWheelAndDice") WheelAndDiceMod.init();
      if (viewId === "viewCyberCodebreaker") CyberCodebreakerMod.startPuzzle();
      if (viewId === "viewMeteorDefense") MeteorDefenseMod.startWave();"""

    html = html.replace(old_launch_hooks, new_launch_hooks)

    # 12. Add new Studio tabs to StudioUI
    old_tabs_html = """      <div class="studio-tabs">
        <button class="btn-tactile btn-cyan" id="tabBtnBranding" onclick="StudioUI.switchTab('branding')">🎨 Titles, Emojis &amp; FX</button>
        <button class="btn-tactile" id="tabBtnQuestions" onclick="StudioUI.switchTab('questions')">🧠 Arena Bank</button>
        <button class="btn-tactile" id="tabBtnBamboozle" onclick="StudioUI.switchTab('bamboozle')">🛸 Bamboozle (<span id="studioBamCount">25</span>)</button>
        <button class="btn-tactile" id="tabBtnVocab" onclick="StudioUI.switchTab('vocab')">📚 Vocab &amp; Bulk Paste</button>
        <button class="btn-tactile" id="tabBtnPiq" onclick="StudioUI.switchTab('piq')">📋 PIQ Time (40)</button>
        <button class="btn-tactile" id="tabBtnPyexam" onclick="StudioUI.switchTab('pyexam')">🐍 PyTest V4 (60)</button>
        <button class="btn-tactile btn-gold" id="tabBtnBackup" onclick="StudioUI.switchTab('backup')">💾 Save / Export</button>
      </div>"""

    new_tabs_html = """      <div class="studio-tabs">
        <button class="btn-tactile btn-cyan" id="tabBtnBranding" onclick="StudioUI.switchTab('branding')">🎨 Titles, Emojis &amp; FX</button>
        <button class="btn-tactile" id="tabBtnQuestions" onclick="StudioUI.switchTab('questions')">🧠 Arena Bank</button>
        <button class="btn-tactile" id="tabBtnBamboozle" onclick="StudioUI.switchTab('bamboozle')">🛸 Bamboozle (<span id="studioBamCount">25</span>)</button>
        <button class="btn-tactile" id="tabBtnVocab" onclick="StudioUI.switchTab('vocab')">📚 Vocab &amp; Bulk Paste</button>
        <button class="btn-tactile" id="tabBtnSyntax" onclick="StudioUI.switchTab('syntax')">🧬 Syntax Alchemist</button>
        <button class="btn-tactile" id="tabBtnWheel" onclick="StudioUI.switchTab('wheel')">🎡 Wheel &amp; Dice</button>
        <button class="btn-tactile" id="tabBtnAttendance" onclick="StudioUI.switchTab('attendance')">📋 Attendance</button>
        <button class="btn-tactile" id="tabBtnPiq" onclick="StudioUI.switchTab('piq')">📋 PIQ Time (40)</button>
        <button class="btn-tactile" id="tabBtnPyexam" onclick="StudioUI.switchTab('pyexam')">🐍 PyTest V4 (60)</button>
        <button class="btn-tactile btn-gold" id="tabBtnBackup" onclick="StudioUI.switchTab('backup')">💾 Profiles &amp; Backup</button>
      </div>"""

    html = html.replace(old_tabs_html, new_tabs_html)

    # 13. Add tab content handlers for new Studio tabs in StudioUI.renderTab
    syntax_studio_tab = """    } else if (currentTab === "syntax") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>🧬 Syntax Alchemist Transformation Questions</h4>
          <div style="display:flex; gap:8px;">
            <button class="btn-tactile btn-green" onclick="SyntaxAlchemistMod.openManagerModal()">➕ Add / Manage in Modal</button>
            <button class="btn-tactile btn-red" onclick="SyntaxAlchemistMod.resetDefaults()">↺ Reset Presets</button>
          </div>
        </div>
        <p style="font-size:0.8rem; color:var(--text-dim); margin-bottom:12px;">Customize base sentences, prompt instructions, mutated target sentences, and question categories.</p>
        <div id="studioSyntaxQuestionsList">
          <button class="btn-tactile btn-cyan" onclick="SyntaxAlchemistMod.openManagerModal()">Open Full Question Editor Modal ➔</button>
        </div>
      `;
    } else if (currentTab === "wheel") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
          <h4>🎡 Wheel of Fortune Sectors &amp; Dice Options</h4>
          <button class="btn-tactile btn-gold" onclick="WheelAndDiceMod.openSectorEditor()">✏️ Edit Sectors Modal</button>
        </div>
        <p style="font-size:0.8rem; color:var(--text-dim); margin-bottom:12px;">Customize sector prizes, points, colors, 2x boosts, turn swaps, and dice rolling modes.</p>
        <button class="btn-tactile btn-cyan" onclick="WheelAndDiceMod.openSectorEditor()">Open Wheel Editor Modal ➔</button>
      `;
    } else if (currentTab === "attendance") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
          <h4>📋 Attendance &amp; Behavior Settings</h4>
          <button class="btn-tactile btn-green" onclick="App.launchView('viewAttendance'); App.closeStudio();">🚀 Open Attendance Hub</button>
        </div>
        <p style="font-size:0.8rem; color:var(--text-dim); margin-bottom:12px;">Manage student rosters, positive merits (+5), disciplinary docks (-2), and teacher session notes.</p>
        <button class="btn-tactile btn-cyan" onclick="App.launchView('viewAttendance'); App.closeStudio();">Go to Full Attendance Page ➔</button>
      `;"""

    target_tab_pos = '    } else if (currentTab === "piq") {'
    if 'currentTab === "syntax"' not in html:
        html = html.replace(target_tab_pos, syntax_studio_tab + '\n' + target_tab_pos)

    # 14. Update God Deck buttons to include quick actions for new features
    old_god_buttons = """      <button class="btn-tactile btn-god btn-gold" onclick="TeacherConsole.openPopup()">🕶️ X-Ray Console</button>
      <button class="btn-tactile btn-god btn-gold" onclick="App.undoLastAction()">↩️ Undo</button>
      <button class="btn-tactile btn-god" onclick="ChallengeEngine.togglePause()">⏯️ Pause</button>
      <button class="btn-tactile btn-god" onclick="App.openTeamModal()">👥 Teams</button>
      <button class="btn-tactile btn-god btn-red" onclick="App.toggleGodDeck()">✕</button>"""

    new_god_buttons = """      <button class="btn-tactile btn-god btn-gold" onclick="WheelAndDiceMod.spinWheel()">🎡 Spin Wheel</button>
      <button class="btn-tactile btn-god btn-gold" onclick="WheelAndDiceMod.rollDice()">🎲 Roll Dice</button>
      <button class="btn-tactile btn-god btn-cyan" onclick="App.launchView('viewAttendance')">📋 Attendance</button>
      <button class="btn-tactile btn-god btn-gold" onclick="ProfileManager.openModal()">👤 Profiles</button>
      <button class="btn-tactile btn-god btn-gold" onclick="App.undoLastAction()">↩️ Undo</button>
      <button class="btn-tactile btn-god" onclick="ChallengeEngine.togglePause()">⏯️ Pause</button>
      <button class="btn-tactile btn-god btn-red" onclick="App.resetAll()">↺ Reset App</button>
      <button class="btn-tactile btn-god btn-red" onclick="App.toggleGodDeck()">✕</button>"""

    html = html.replace(old_god_buttons, new_god_buttons)

    # 15. Check Profile Selection on DOMContentLoaded
    old_init = """window.addEventListener("DOMContentLoaded", () => {
  App.loadState();
  // App launch transition: displays 1-second upward tilt & fade screen
  App.runSceneTransition(() => {
    App.launchView("viewLobby", true);
  });
});"""

    new_init = """window.addEventListener("DOMContentLoaded", () => {
  App.loadState();
  AttendanceMod.init();
  WheelAndDiceMod.init();
  CyberCodebreakerMod.init();
  MeteorDefenseMod.init();
  SyntaxAlchemistMod.init();
  // App launch transition: displays 1-second upward tilt & fade screen
  App.runSceneTransition(() => {
    App.launchView("viewLobby", true);
    // Display Profile Selection modal on launch unless user checked skip
    ProfileManager.checkStartupModal();
  });
});"""

    html = html.replace(old_init, new_init)

    print(f"Final compiled HTML size: {len(html)} characters")

    # Output to public/Nima_s_arcade_V3-4.html, public/assets/aistudio/Nima_s_arcade_V3-4_fa002ee6.html, and index.html
    dest_paths = [
        "public/Nima_s_arcade_V3-4.html",
        "public/assets/aistudio/Nima_s_arcade_V3-4_fa002ee6.html",
        "index.html"
    ]

    for p in dest_paths:
        os.makedirs(os.path.dirname(p) if os.path.dirname(p) else ".", exist_ok=True)
        with open(p, "w", encoding="utf-8") as out:
            out.write(html)
        print(f"Wrote {p} successfully.")

if __name__ == "__main__":
    main()
