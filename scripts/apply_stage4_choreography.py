with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# -------------------------------------------------------------------------
# 1. REPLACE triggerChoreography WITH SYNCHRONIZED HIT TIMING & 15 ANIMATIONS
# -------------------------------------------------------------------------

tc_start = content.find('    function triggerChoreography(attackerId, defenderId, animType, dmgLabel) {')
tc_end = content.find('    /* ====================================================================\n       GAMEPLAY QUESTION LAUNCHER', tc_start)

if tc_start == -1 or tc_end == -1:
    raise ValueError(f"Could not find triggerChoreography bounds: start={tc_start}, end={tc_end}")

new_choreography_code = '''    function triggerChoreography(attackerId, defenderId, animType, dmgLabel) {
      const att = fighters[attackerId];
      const def = fighters[defenderId];
      const dir = attackerId === 1 ? 1 : -1;
      const blade = att.equippedKatana || KATANA_CATALOG[0];
      const trailCol = blade.trailColor || att.secondary;

      // Reset positions cleanly before starting new choreography
      att.x = att.baseX; att.y = GROUND_Y; att.vx = 0; att.vy = 0;
      if (def.hp > 0) { def.x = def.baseX; def.y = GROUND_Y; def.vx = 0; def.vy = 0; }
      // Crucial: Defender begins in combat ready stance; hit reaction plays ONLY upon blade contact!
      if (def.hp > 0 && animType !== "parry_counter") {
        setPose(def, "idle", 999);
      }

      // --- 1. AMATERASU 7-FOLD ECLIPSE CLEAVE ---
      if (animType === "eclipse_ult") {
        eclipseFrames = 85;
        KombatAudio.playThunder();
        setPose(att, "eclipse_ult", 80);
        spawnDust(att.baseX, GROUND_Y, 18);

        att.afterimages = [
          { x: def.baseX - dir * 110, y: GROUND_Y - 30, facing: dir, alpha: 0.9 },
          { x: def.baseX + dir * 100, y: GROUND_Y - 95, facing: -dir, alpha: 0.9 },
          { x: def.baseX - dir * 80, y: GROUND_Y - 155, facing: dir, alpha: 0.9 },
          { x: def.baseX + dir * 90, y: GROUND_Y - 50, facing: -dir, alpha: 0.9 }
        ];

        // Defender launched into air only when first clone slash connects at 180ms!
        setTimeout(() => {
          setPose(def, "hit_airborne", 70);
          def.vy = -12.5;
          def.vx = dir * 2.2;
          def.hitFlash = 36;
          cameraShake = 18;
        }, 180);

        for (let i = 0; i < 6; i++) {
          setTimeout(() => {
            KombatAudio.playSlash(1.1);
            if (i === 2 || i === 5) KombatAudio.playFleshImpact(true);
            const sx = def.x + (Math.random() - 0.5) * 85;
            const sy = def.y - 75 + (Math.random() - 0.5) * 75;
            slashArcs.push({
              x: sx, y: sy,
              angle: (i * 0.75) - 1.1,
              radius: 110 + i * 10,
              color: blade.bladeEdge,
              glow: trailCol,
              life: 1.0,
              width: 10
            });
            spawnSparks(sx, sy, blade.bladeEdge, trailCol, 26);
            if (i === 5) {
              spawnLightningBolt(def.x, blade.bladeEdge);
              spawnArmorShards(def.x, def.y - 70, def.primary, 16);
              spawnFloatingNumber(dmgLabel, "#ffd966", defenderId);
              hitStopFrames = 10;
            }
          }, 180 + i * 110);
        }

      // --- 2. IAIJUTSU THUNDER DRAW ---
      } else if (animType === "iai_dash") {
        KombatAudio.playSlash(0.9);
        setPose(att, "iai_dash", 60);
        spawnDust(att.baseX, GROUND_Y, 16);
        spawnLightningBolt(def.baseX, trailCol);

        att.afterimages = [
          { x: att.baseX + dir * 160, y: GROUND_Y, facing: dir, alpha: 0.7 },
          { x: att.baseX + dir * 360, y: GROUND_Y, facing: dir, alpha: 0.85 },
          { x: att.baseX + dir * 520, y: GROUND_Y, facing: dir, alpha: 0.95 }
        ];

        // Katana cuts defender at exactly 220ms when dash crosses defender!
        setTimeout(() => {
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_stagger", 48);
          def.hitFlash = 24;
          def.vx = dir * 8.5;
          cameraShake = 14;
          hitStopFrames = 8;
          slashArcs.push({
            x: def.baseX, y: GROUND_Y - 78,
            angle: 0.08 * dir,
            radius: 140,
            color: "#ffffff",
            glow: blade.bladeEdge,
            life: 1.0,
            width: 10
          });
          spawnSparks(def.baseX, GROUND_Y - 75, blade.bladeEdge, trailCol, 38);
          spawnArmorShards(def.baseX, GROUND_Y - 75, def.primary, 12);
          spawnFloatingNumber(dmgLabel, blade.bladeEdge, defenderId);
        }, 220);

      // --- 3. SOARING DRAGON WHIRLWIND ---
      } else if (animType === "whirlwind_jump") {
        KombatAudio.playSlash(0.9);
        setPose(att, "whirlwind_jump", 62);
        spawnDust(att.baseX, GROUND_Y, 14);

        // Blade connects when aerial flip lands overhead at defender at 280ms!
        setTimeout(() => {
          KombatAudio.playSlash(1.2);
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_stagger", 44);
          def.hitFlash = 22;
          def.vx = dir * 7.5;
          cameraShake = 12;
          hitStopFrames = 7;
          slashArcs.push(
            { x: def.baseX, y: GROUND_Y - 75, angle: 0.68, radius: 110, color: blade.bladeEdge, glow: trailCol, life: 1.0, width: 9 },
            { x: def.baseX, y: GROUND_Y - 75, angle: -0.68, radius: 110, color: "#ffffff", glow: att.primary, life: 1.0, width: 7 }
          );
          spawnSparks(def.baseX, GROUND_Y - 75, blade.bladeEdge, trailCol, 36);
          spawnArmorShards(def.baseX, GROUND_Y - 75, def.primary, 10);
          spawnDust(def.baseX, GROUND_Y, 16);
          spawnFloatingNumber(dmgLabel, att.secondary, defenderId);
        }, 280);

      // --- 4. SHADOW KUNAI BARRAGE ---
      } else if (animType === "kunai_toss") {
        KombatAudio.playSlash(0.7);
        setPose(att, "kunai_toss", 50);

        for (let k = 0; k < 3; k++) {
          projectiles.push({
            type: "kunai",
            x: att.baseX + dir * 45,
            y: GROUND_Y - 95 + (k - 1) * 18,
            vx: dir * (16 + k * 2),
            vy: (k - 1) * 0.8,
            targetX: def.baseX,
            defenderId,
            color: blade.bladeEdge,
            dmgLabel: k === 1 ? dmgLabel : null
          });
        }

      // --- 5. RISING CRESCENT MOON UPPERCUT ---
      } else if (animType === "crescent_rising") {
        KombatAudio.playSlash(0.8);
        setPose(att, "crescent_rising", 64);
        spawnDust(att.baseX, GROUND_Y, 12);
        att.afterimages = [{ x: att.baseX + dir * 140, y: GROUND_Y, facing: dir, alpha: 0.6 }];

        // Uppercut connects at 280ms when attacker reaches defender!
        setTimeout(() => {
          KombatAudio.playSlash(1.15);
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_airborne", 52);
          def.vy = -11.5; def.vx = dir * 2.5; def.hitFlash = 24;
          cameraShake = 13; hitStopFrames = 7;
          slashArcs.push({ x: def.baseX - dir * 15, y: GROUND_Y - 65, angle: -dir * 1.05, radius: 125, color: blade.bladeEdge, glow: trailCol, life: 1.0, width: 10 });
          spawnSparks(def.baseX, GROUND_Y - 70, blade.bladeEdge, trailCol, 34);
          spawnDust(def.baseX, GROUND_Y, 14);
        }, 280);

        setTimeout(() => {
          KombatAudio.playSlash(1.25);
          KombatAudio.playFleshImpact(true);
          def.hitFlash = 20; def.vy = -4.5; def.vx = dir * 5.5;
          cameraShake = 15; hitStopFrames = 8;
          slashArcs.push({ x: def.x, y: def.y - 70, angle: dir * 0.9, radius: 118, color: "#ffffff", glow: att.primary, life: 1.0, width: 9 });
          spawnSparks(def.x, def.y - 70, blade.bladeEdge, trailCol, 38);
          spawnArmorShards(def.x, def.y - 70, def.primary, 12);
          spawnFloatingNumber(dmgLabel, blade.bladeEdge, defenderId);
        }, 580);

      // --- 6. SHADOW-STEP TEMPEST FLURRY ---
      } else if (animType === "tempest_flurry") {
        KombatAudio.playSlash(0.9);
        setPose(att, "tempest_flurry", 68);
        att.afterimages = [
          { x: att.baseX + dir * 140, y: GROUND_Y, facing: dir, alpha: 0.7 },
          { x: att.baseX + dir * 320, y: GROUND_Y, facing: dir, alpha: 0.85 },
          { x: att.baseX + dir * 480, y: GROUND_Y, facing: dir, alpha: 0.95 }
        ];
        spawnDust(att.baseX, GROUND_Y, 14);
        spawnLightningBolt(def.baseX, trailCol);

        // Flurry hits connect sequentially starting when attacker arrives at 160ms
        for (let i = 0; i < 5; i++) {
          setTimeout(() => {
            KombatAudio.playSlash(0.75 + i * 0.1);
            if (i === 0) setPose(def, "hit_stagger", 52);
            if (i % 2 === 1) KombatAudio.playFleshImpact(false);
            def.hitFlash = 12;
            const sx = def.x + (Math.random() - 0.5) * 50;
            const sy = def.y - 80 + (Math.random() - 0.5) * 50;
            slashArcs.push({ x: sx, y: sy, angle: (i % 2 ? 1 : -1) * (0.5 + i * 0.18), radius: 95 + i * 8, color: i % 2 ? "#ffffff" : blade.bladeEdge, glow: trailCol, life: 1.0, width: 7 });
            spawnSparks(sx, sy, blade.bladeEdge, trailCol, 18);
            cameraShake = Math.max(cameraShake, 7);
          }, 180 + i * 85);
        }

        setTimeout(() => {
          KombatAudio.playSlash(1.35);
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_stagger", 48);
          def.hitFlash = 24; def.vx = dir * 7.5;
          cameraShake = 16; hitStopFrames = 8;
          slashArcs.push({ x: def.baseX, y: GROUND_Y - 85, angle: dir * 1.25, radius: 135, color: "#ffffff", glow: blade.bladeEdge, life: 1.0, width: 11 });
          spawnLightningBolt(def.baseX, blade.bladeEdge);
          spawnSparks(def.x, GROUND_Y - 80, blade.bladeEdge, trailCol, 44);
          spawnArmorShards(def.x, GROUND_Y - 80, def.primary, 14);
          spawnFloatingNumber(dmgLabel, "#ffd966", defenderId);
        }, 690);

      // --- 7. CELESTIAL DRAGON PIERCING THRUST ---
      } else if (animType === "dragon_thrust") {
        KombatAudio.playSlash(1.1);
        KombatAudio.playThunder();
        setPose(att, "dragon_thrust", 62);
        spawnDust(att.baseX, GROUND_Y, 16);
        att.afterimages = [
          { x: att.baseX + dir * 180, y: GROUND_Y, facing: dir, alpha: 0.65 },
          { x: att.baseX + dir * 360, y: GROUND_Y, facing: dir, alpha: 0.85 }
        ];

        // Spear lunge connects directly into defender's chest at 240ms!
        setTimeout(() => {
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_stagger", 46);
          def.hitFlash = 26;
          def.vx = dir * 10.0;
          cameraShake = 15;
          hitStopFrames = 8;
          slashArcs.push({
            x: def.baseX, y: GROUND_Y - 78,
            angle: dir * 0.05, radius: 145,
            color: "#e0ffe8", glow: "#00ff88",
            life: 1.0, width: 12
          });
          spawnLightningBolt(def.baseX, "#00ff88");
          spawnSparks(def.baseX, GROUND_Y - 78, "#00ff88", "#ffd966", 45);
          spawnArmorShards(def.baseX, GROUND_Y - 78, def.primary, 14);
          spawnFloatingNumber(dmgLabel, "#00ff88", defenderId);
        }, 240);

      // --- 8. TWIN KATANA CYCLONE 720 SPIN ---
      } else if (animType === "cyclone_sweep") {
        KombatAudio.playSlash(1.0);
        setPose(att, "cyclone_sweep", 60);
        spawnDust(att.baseX, GROUND_Y, 18);

        // Whirlwind blade connects at 260ms in melee range!
        setTimeout(() => {
          KombatAudio.playSlash(1.2);
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_airborne", 44);
          def.vy = -8.0;
          def.vx = dir * 7.0;
          def.hitFlash = 22;
          cameraShake = 13;
          hitStopFrames = 7;
          slashArcs.push(
            { x: def.baseX, y: GROUND_Y - 35, angle: 0.1, radius: 120, color: blade.bladeEdge, glow: trailCol, life: 1.0, width: 9 },
            { x: def.baseX, y: GROUND_Y - 55, angle: -0.2, radius: 120, color: "#ffffff", glow: att.primary, life: 1.0, width: 8 }
          );
          spawnSparks(def.baseX, GROUND_Y - 45, blade.bladeEdge, trailCol, 40);
          spawnDust(def.baseX, GROUND_Y, 20);
          spawnFloatingNumber(dmgLabel, att.secondary, defenderId);
        }, 260);

      // --- 9. MOUNTAIN SPLITTER HELM BREAKER ---
      } else if (animType === "earth_quake") {
        KombatAudio.playSlash(0.9);
        setPose(att, "earth_quake", 66);
        spawnDust(att.baseX, GROUND_Y, 16);

        // Ground-slam helm breaker strikes defender at 350ms!
        setTimeout(() => {
          KombatAudio.playThunder();
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_stagger", 52);
          def.hitFlash = 30;
          def.vx = dir * 8.5;
          cameraShake = 20;
          hitStopFrames = 10;
          slashArcs.push({
            x: def.baseX, y: GROUND_Y - 80,
            angle: Math.PI / 2, radius: 145,
            color: "#ffd966", glow: "#ff4500",
            life: 1.2, width: 14
          });
          spawnLightningBolt(def.baseX, "#ffd966");
          spawnSparks(def.baseX, GROUND_Y - 40, "#ffd966", "#ff4500", 55);
          spawnArmorShards(def.baseX, GROUND_Y - 70, def.primary, 18);
          spawnDust(def.baseX, GROUND_Y, 28);
          spawnFloatingNumber(dmgLabel, "#ffd966", defenderId);
        }, 350);

      // --- 10. BUSHIDO LOTUS HEAL ---
      } else if (animType === "lotus_heal") {
        KombatAudio.playGong();
        setPose(att, "lotus_heal", 55);
        spawnSparks(att.baseX, GROUND_Y - 70, "#4cff4c", "#ffd966", 40);

        projectiles.push({
          type: "chi_wave",
          x: att.baseX + dir * 50,
          y: GROUND_Y - 65,
          vx: dir * 14,
          vy: 0,
          targetX: def.baseX,
          defenderId,
          color: "#4cff4c",
          dmgLabel
        });

      // ====================================================================
      // 5 BRAND NEW ANIMATIONS
      // ====================================================================

      // --- 11. NEW: VOID STEP EXECUTION ---
      } else if (animType === "void_step") {
        KombatAudio.playSlash(0.8);
        setPose(att, "void_step", 64);
        spawnSparks(att.baseX, GROUND_Y - 60, "#a06bff", "#ff2a85", 25);
        spawnDust(att.baseX, GROUND_Y, 15);

        // Attacker teleports right behind defender at 240ms!
        setTimeout(() => {
          KombatAudio.playThunder();
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_stagger", 48);
          def.hitFlash = 28;
          def.vx = dir * 9.0;
          cameraShake = 16;
          hitStopFrames = 9;
          slashArcs.push({
            x: def.baseX + dir * 25, y: GROUND_Y - 82,
            angle: -dir * 0.45, radius: 140,
            color: "#a06bff", glow: "#ff2a85",
            life: 1.2, width: 12
          });
          spawnLightningBolt(def.baseX, "#a06bff");
          spawnSparks(def.baseX, GROUND_Y - 80, "#a06bff", "#ffffff", 48);
          spawnArmorShards(def.baseX, GROUND_Y - 80, def.primary, 15);
          spawnFloatingNumber(dmgLabel, "#a06bff", defenderId);
        }, 240);

      // --- 12. NEW: SUZAKU PHOENIX DIVE ---
      } else if (animType === "phoenix_strike") {
        KombatAudio.playSlash(1.1);
        setPose(att, "phoenix_strike", 66);
        spawnDust(att.baseX, GROUND_Y, 18);
        spawnSparks(att.baseX, GROUND_Y - 100, "#ff4500", "#ffd966", 30);

        // Aerial flame dive kicks and slashes defender at 320ms!
        setTimeout(() => {
          KombatAudio.playThunder();
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_airborne", 48);
          def.vy = -10.5;
          def.vx = dir * 8.0;
          def.hitFlash = 28;
          cameraShake = 18;
          hitStopFrames = 9;
          slashArcs.push(
            { x: def.baseX, y: GROUND_Y - 75, angle: 0.85, radius: 135, color: "#ff4500", glow: "#ffd966", life: 1.1, width: 11 },
            { x: def.baseX, y: GROUND_Y - 75, angle: -0.85, radius: 135, color: "#ffd966", glow: "#ff0044", life: 1.1, width: 10 }
          );
          spawnSparks(def.baseX, GROUND_Y - 60, "#ff4500", "#ffd966", 55);
          spawnArmorShards(def.baseX, GROUND_Y - 70, def.primary, 16);
          spawnDust(def.baseX, GROUND_Y, 24);
          spawnFloatingNumber(dmgLabel, "#ff4500", defenderId);
        }, 320);

      // --- 13. NEW: RAIJIN THUNDER PALM ---
      } else if (animType === "raijin_palm") {
        KombatAudio.playSlash(0.7);
        setPose(att, "raijin_palm", 60);
        spawnLightningBolt(att.baseX, "#00f0ff");
        spawnSparks(att.baseX + dir * 30, GROUND_Y - 70, "#00f0ff", "#ffffff", 25);

        // Concussion palm blasts directly into defender's chest at 220ms!
        setTimeout(() => {
          KombatAudio.playThunder();
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_stagger", 50);
          def.hitFlash = 32;
          def.vx = dir * 12.0; // Enormous knockback!
          cameraShake = 18;
          hitStopFrames = 10;
          slashArcs.push({
            x: def.baseX, y: GROUND_Y - 72,
            angle: 0, radius: 150,
            color: "#ffffff", glow: "#00f0ff",
            life: 1.0, width: 14
          });
          spawnLightningBolt(def.baseX, "#00f0ff");
          spawnSparks(def.baseX, GROUND_Y - 72, "#00f0ff", "#ffffff", 50);
          spawnArmorShards(def.baseX, GROUND_Y - 72, def.primary, 16);
          spawnFloatingNumber(dmgLabel, "#00f0ff", defenderId);
        }, 220);

      // --- 14. NEW: SENBONZAKURA BLOSSOM DANCE ---
      } else if (animType === "blossom_dance") {
        KombatAudio.playSlash(0.9);
        setPose(att, "blossom_dance", 68);
        spawnDust(att.baseX, GROUND_Y, 16);

        // 4 rapid spinning petal slashes in contact range starting at 180ms
        for (let i = 0; i < 4; i++) {
          setTimeout(() => {
            KombatAudio.playSlash(0.85 + i * 0.1);
            if (i === 0) setPose(def, "hit_stagger", 48);
            if (i === 3) KombatAudio.playFleshImpact(true);
            def.hitFlash = 16;
            const sx = def.x + (Math.random() - 0.5) * 45;
            const sy = def.y - 75 + (Math.random() - 0.5) * 45;
            slashArcs.push({
              x: sx, y: sy,
              angle: (i % 2 === 0 ? 0.6 : -0.6) + i * 0.15,
              radius: 110 + i * 6,
              color: i % 2 === 0 ? "#ff7bb0" : "#ffffff",
              glow: "#ff2a85",
              life: 1.0, width: 8
            });
            spawnSparks(sx, sy, "#ff7bb0", "#ffd966", 24);
            cameraShake = Math.max(cameraShake, 8);
          }, 180 + i * 95);
        }

        setTimeout(() => {
          KombatAudio.playSlash(1.3);
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_airborne", 46);
          def.vy = -7.5; def.vx = dir * 6.5;
          def.hitFlash = 24; cameraShake = 15; hitStopFrames = 8;
          slashArcs.push({
            x: def.baseX, y: GROUND_Y - 70,
            angle: dir * 1.1, radius: 135,
            color: "#ff7bb0", glow: "#ffffff",
            life: 1.1, width: 11
          });
          spawnSparks(def.x, GROUND_Y - 70, "#ff7bb0", "#ffd966", 45);
          spawnArmorShards(def.x, GROUND_Y - 70, def.primary, 14);
          spawnFloatingNumber(dmgLabel, "#ff7bb0", defenderId);
        }, 620);

      // --- 15. NEW: DIMENSIONAL JUDGMENT CUT ---
      } else if (animType === "judgment_cut") {
        KombatAudio.playSlash(0.6); // Thumb click!
        setPose(att, "judgment_cut", 72);
        spawnSparks(att.baseX, GROUND_Y - 75, "#00f0ff", "#ffffff", 18);

        // Spatial distortion cuts envelop defender
        for (let i = 0; i < 7; i++) {
          setTimeout(() => {
            KombatAudio.playSlash(1.0 + i * 0.05);
            if (i === 1) setPose(def, "hit_stagger", 52);
            def.hitFlash = 14;
            const sx = def.x + (Math.random() - 0.5) * 60;
            const sy = def.y - 75 + (Math.random() - 0.5) * 60;
            slashArcs.push({
              x: sx, y: sy,
              angle: (i * 0.9) - 1.4,
              radius: 125,
              color: i % 2 === 0 ? "#00f0ff" : "#ffffff",
              glow: "#a06bff",
              life: 1.2, width: 8
            });
            spawnSparks(sx, sy, "#00f0ff", "#ffffff", 20);
            cameraShake = Math.max(cameraShake, 8);
          }, 140 + i * 65);
        }

        // Sheath click detonation at 620ms!
        setTimeout(() => {
          KombatAudio.playParryClang();
          KombatAudio.playThunder();
          KombatAudio.playFleshImpact(true);
          setPose(def, "hit_airborne", 52);
          def.vy = -11.0; def.vx = dir * 8.5;
          def.hitFlash = 32; cameraShake = 20; hitStopFrames = 10;
          slashArcs.push(
            { x: def.baseX, y: GROUND_Y - 75, angle: 0, radius: 160, color: "#ffffff", glow: "#00f0ff", life: 1.2, width: 14 },
            { x: def.baseX, y: GROUND_Y - 75, angle: Math.PI / 2, radius: 160, color: "#00f0ff", glow: "#a06bff", life: 1.2, width: 14 }
          );
          spawnLightningBolt(def.baseX, "#00f0ff");
          spawnSparks(def.x, GROUND_Y - 75, "#00f0ff", "#ffffff", 60);
          spawnArmorShards(def.x, GROUND_Y - 75, def.primary, 18);
          spawnFloatingNumber(dmgLabel, "#00f0ff", defenderId);
        }, 620);

      // --- DEFENDER PARRY & RIPOSTE COUNTER-SLASH ---
      } else if (animType === "parry_counter") {
        KombatAudio.playSlash(0.7);
        setPose(att, "whirlwind_jump", 42);
        setPose(def, "parry_counter", 62);

        setTimeout(() => {
          KombatAudio.playParryClang();
          hitStopFrames = 7;
          cameraShake = 10;
          spawnSparks(def.baseX - dir * 55, GROUND_Y - 82, "#ffd966", "#ffffff", 40);
          slashArcs.push({
            x: def.baseX - dir * 45, y: GROUND_Y - 82,
            angle: dir * 0.2, radius: 82, color: "#ffd966", glow: "#ffffff", life: 1.0, width: 9
          });
        }, 180);

        setTimeout(() => {
          KombatAudio.playSlash(1.2);
          KombatAudio.playFleshImpact(true);
          setPose(att, "hit_airborne", 44);
          att.vy = -8.5;
          att.vx = -dir * 6.5;
          att.hitFlash = 22;
          const defBlade = def.equippedKatana || KATANA_CATALOG[0];
          slashArcs.push({
            x: att.x, y: GROUND_Y - 78,
            angle: -dir * 0.55, radius: 110, color: defBlade.bladeEdge, glow: def.primary, life: 1.0, width: 9
          });
          spawnSparks(att.x, GROUND_Y - 78, def.primary, "#ffd966", 36);
          spawnArmorShards(att.x, GROUND_Y - 78, att.primary, 12);
          spawnFloatingNumber(dmgLabel, "#ff4747", attackerId);
        }, 380);
      }

      // Check for K.O. Finisher Transition
      setTimeout(() => {
        if (def.hp <= 0) {
          setPose(def, "defeated", 9999);
          setPose(att, "victory", 9999);
          droppedSword = {
            x: def.baseX - dir * 35,
            y: GROUND_Y - 140,
            vy: -9,
            rot: 0,
            vRot: 0.42,
            landed: false,
            color: def.primary
          };
        } else if (att.hp <= 0) {
          setPose(att, "defeated", 9999);
          setPose(def, "victory", 9999);
          droppedSword = {
            x: att.baseX + dir * 35,
            y: GROUND_Y - 140,
            vy: -9,
            rot: 0,
            vRot: -0.42,
            landed: false,
            color: att.primary
          };
        }
      }, 760);
    }
'''

content = content[:tc_start] + new_choreography_code + content[tc_end:]
print("Updated triggerChoreography with 15 synchronized animations!")

# -------------------------------------------------------------------------
# 2. UPDATE cycleDemoAnimation TO ROTATE THROUGH ALL 15 ANIMATIONS
# -------------------------------------------------------------------------

old_demo_block = '''    function cycleDemoAnimation() {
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
    }'''

new_demo_block = '''    function cycleDemoAnimation() {
      const demos = [
        { type: "iai_dash", title: "⚡ 1/15: IAIJUTSU THUNDER DRAW (Dash & Delayed Sheath)", dmg: "-245 CRIT!" },
        { type: "whirlwind_jump", title: "🔥 2/15: SOARING DRAGON WHIRLWIND (Aerial Flip & X-Cleave)", dmg: "-185 DMG!" },
        { type: "eclipse_ult", title: "🌑 3/15: AMATERASU 7-FOLD ECLIPSE (Shadow Clones & Sky Pillar)", dmg: "-390 ULTIMATE!" },
        { type: "kunai_toss", title: "🗡️ 4/15: SHADOW KUNAI BARRAGE (Spinning Thrown Blades)", dmg: "-95 GRAZE!" },
        { type: "crescent_rising", title: "🌙 5/15: RISING CRESCENT MOON (Low Sweep & Launch Uppercut)", dmg: "-210 LAUNCH!" },
        { type: "tempest_flurry", title: "🌪️ 6/15: SHADOW-STEP TEMPEST FLURRY (5-Hit Combo & Finisher)", dmg: "-230 FLURRY!" },
        { type: "dragon_thrust", title: "🐉 7/15: CELESTIAL DRAGON THRUST (Spear Lunge & Aura Surge)", dmg: "-270 DRAGON!" },
        { type: "cyclone_sweep", title: "🌀 8/15: TWIN KATANA CYCLONE (720 Ground Whirlwind)", dmg: "-220 CYCLONE!" },
        { type: "earth_quake", title: "💥 9/15: MOUNTAIN SPLITTER SLAM (Earth-Shattering Impact)", dmg: "-310 SLAM!" },
        { type: "lotus_heal", title: "🍵 10/15: BUSHIDO LOTUS STANCE (Meditation & Chi Shockwave)", dmg: "+175 HP / -75 CHI" },
        { type: "void_step", title: "🌑 11/15: VOID STEP EXECUTION (Teleport Strike from Shadow)", dmg: "-290 VOID!" },
        { type: "phoenix_strike", title: "🦅 12/15: SUZAKU PHOENIX DIVE (Aerial Dive Kick & Flame Wings)", dmg: "-320 PHOENIX!" },
        { type: "raijin_palm", title: "⚡ 13/15: RAIJIN THUNDER PALM (Electric Concussion Palm Strike)", dmg: "-260 SHOCK!" },
        { type: "blossom_dance", title: "🌸 14/15: SENBONZAKURA BLOSSOM DANCE (Swirling Petal Cyclone)", dmg: "-275 BLOSSOM!" },
        { type: "judgment_cut", title: "⚔️ 15/15: DIMENSIONAL JUDGMENT CUT (Spatial Cleave & Sheath Shatter)", dmg: "-380 CUT!" }
      ];
      const pick = demos[demoCursor++ % demos.length];
      const attId = (typeof App !== "undefined" && App.state && App.state.activeTeam === 2) ? 2 : 1;
      const defId = attId === 1 ? 2 : 1;
      triggerChoreography(attId, defId, pick.type, pick.dmg);
      showBanner(pick.title, "Full 15-Animation Martial Arts Arsenal", "#ffd966");
      if (typeof App !== "undefined") App.showToast(pick.title);
    }'''

if old_demo_block in content:
    content = content.replace(old_demo_block, new_demo_block)
    print("Updated cycleDemoAnimation with 15 animations!")
else:
    print("WARN: cycleDemoAnimation snippet not found directly")

# -------------------------------------------------------------------------
# 3. UPDATE ATTACK POOL IN COMBAT RESULT SO ALL 15 ANIMATIONS ARE USED
# -------------------------------------------------------------------------

old_pools = '''                if (ratio >= 0.70) {
                  const heavyPool = [
                    { anim: "eclipse_ult", title: "🌑 AMATERASU 7-FOLD ECLIPSE CLEAVE!" },
                    { anim: "iai_dash", title: "⚡ IAIJUTSU THUNDER DRAW!" },
                    { anim: "earth_quake", title: "💥 MOUNTAIN SPLITTER HELM BREAKER!" },
                    { anim: "dragon_thrust", title: "🐉 CELESTIAL DRAGON PIERCING THRUST!" }
                  ];
                  const pick = heavyPool[variantFlip];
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
                }'''

new_pools = '''                if (ratio >= 0.70) {
                  const heavyPool = [
                    { anim: "eclipse_ult", title: "🌑 AMATERASU 7-FOLD ECLIPSE CLEAVE!" },
                    { anim: "iai_dash", title: "⚡ IAIJUTSU THUNDER DRAW!" },
                    { anim: "judgment_cut", title: "⚔️ DIMENSIONAL JUDGMENT CUT!" },
                    { anim: "phoenix_strike", title: "🦅 SUZAKU PHOENIX DIVE!" },
                    { anim: "earth_quake", title: "💥 MOUNTAIN SPLITTER HELM BREAKER!" },
                    { anim: "dragon_thrust", title: "🐉 CELESTIAL DRAGON PIERCING THRUST!" }
                  ];
                  const pick = heavyPool[variantFlip % heavyPool.length];
                  animChoice = pick.anim;
                  bannerTitle = pick.title;
                } else if (ratio >= 0.35) {
                  const medPool = [
                    { anim: "void_step", title: "🌑 VOID STEP EXECUTION!" },
                    { anim: "raijin_palm", title: "⚡ RAIJIN THUNDER PALM STRIKE!" },
                    { anim: "blossom_dance", title: "🌸 SENBONZAKURA BLOSSOM DANCE!" },
                    { anim: "cyclone_sweep", title: "🌀 TWIN KATANA CYCLONE 720 SPIN!" },
                    { anim: "crescent_rising", title: "🌙 RISING CRESCENT MOON UPPERCUT!" },
                    { anim: "whirlwind_jump", title: "🔥 SOARING DRAGON WHIRLWIND!" },
                    { anim: "tempest_flurry", title: "🌪️ SHADOW-STEP TEMPEST FLURRY!" }
                  ];
                  const pick = medPool[variantFlip % medPool.length];
                  animChoice = pick.anim;
                  bannerTitle = pick.title;
                } else {
                  const grazePool = [
                    { anim: "kunai_toss", title: "🗡️ SHADOW KUNAI BARRAGE!" },
                    { anim: "raijin_palm", title: "⚡ RAIJIN PALM GRAZE!" },
                    { anim: "cyclone_sweep", title: "🌀 TWIN KATANA CYCLONE 720 SPIN!" }
                  ];
                  const pick = grazePool[variantFlip % grazePool.length];
                  animChoice = pick.anim;
                  bannerTitle = pick.title;
                }'''

if old_pools in content:
    content = content.replace(old_pools, new_pools)
    print("Updated attack pools to include all 15 animations!")
else:
    print("WARN: old_pools snippet not found directly")

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Choreography update applied!")
