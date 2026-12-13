with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add celebratingTeam variable to FootballArenaMod
old_var_block = '''    let phase = "BUILD_UP";  // 'BUILD_UP' | 'SHOOTOUT'
    let teamCelebratingTimer = 0;'''

new_var_block = '''    let phase = "BUILD_UP";  // 'BUILD_UP' | 'SHOOTOUT'
    let teamCelebratingTimer = 0;
    let celebratingTeam = null;'''

if old_var_block in content:
    content = content.replace(old_var_block, new_var_block)
    print("Added celebratingTeam variable")

# 2. Update goal & save logic in selectZone
old_goal_block = '''        if (outcome === "GOAL") {
          goals[activeTeam] = (goals[activeTeam] || 0) + 1;
          if (shotHistory[activeTeam]) shotHistory[activeTeam].push(true);
          crowdExcitement = 100;
          teamCelebratingTimer = 85;
          SoundEngine.correct();
          ArcadeSFX.stadiumGoalHorn();
          if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
          if (typeof App !== "undefined") App.adjustScore(activeTeam, pts, false);
          stadiumBannerColor = "#4cff4c";
          stadiumBannerText = `⚽ GOOOOOOAL! ZONE #${z.id} (${z.name})! ${atkName.toUpperCase()} +${pts} PTS!`;
        } else if (outcome === "SAVE") {
          if (shotHistory[activeTeam]) shotHistory[activeTeam].push(false);
          SoundEngine.wrong();
          if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
          animateBallTo(z.rx < 0.5 ? 0.12 : 0.88, 0.46, 0);
          stadiumBannerColor = "#ff2a85";
          stadiumBannerText = `🧤 INCREDIBLE SAVE BY ${defName.toUpperCase()} KEEPER ON #${z.id}!`;
        } else {
          if (shotHistory[activeTeam]) shotHistory[activeTeam].push(false);
          ArcadeSFX.crossbarClang();
          if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
          stadiumBannerColor = "#ffd966";
          stadiumBannerText = `💥 CLANG! OFF THE TOP CROSSBAR ON ZONE #${z.id}!`;
        }

        // The team that just took their shot resets their 4-pass chain to 0 for next time
        setTeamPasses(activeTeam, 0);
        fireballActive = false;
        renderHUD();

        setTimeout(() => {
          if (typeof App !== "undefined") App.switchTurn(false);
          syncPitchToActiveTeam();
          stadiumBannerText = "";
          busyAnimating = false;
          renderHUD();
          if (typeof App !== "undefined") App.saveState();
        }, 1600);
      }, 620);'''

new_goal_block = '''        if (outcome === "GOAL") {
          goals[activeTeam] = (goals[activeTeam] || 0) + 1;
          if (shotHistory[activeTeam]) shotHistory[activeTeam].push(true);
          crowdExcitement = 100;
          // CRITICAL: Explicitly set celebratingTeam to activeTeam (the scoring team!)
          celebratingTeam = activeTeam;
          teamCelebratingTimer = 240; // 1/3 speed: extended celebration duration
          SoundEngine.correct();
          ArcadeSFX.stadiumGoalHorn();
          if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
          if (typeof App !== "undefined") App.adjustScore(activeTeam, pts, false);
          stadiumBannerColor = "#4cff4c";
          stadiumBannerText = `⚽ GOOOOOOAL! ZONE #${z.id} (${z.name})! ${atkName.toUpperCase()} +${pts} PTS!`;
        } else if (outcome === "SAVE") {
          if (shotHistory[activeTeam]) shotHistory[activeTeam].push(false);
          // Goalkeeper & defending team celebrate save!
          celebratingTeam = defendingTeam;
          teamCelebratingTimer = 180;
          SoundEngine.wrong();
          if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
          animateBallTo(z.rx < 0.5 ? 0.12 : 0.88, 0.46, 0);
          stadiumBannerColor = "#ff2a85";
          stadiumBannerText = `🧤 INCREDIBLE SAVE BY ${defName.toUpperCase()} KEEPER ON #${z.id}!`;
        } else {
          if (shotHistory[activeTeam]) shotHistory[activeTeam].push(false);
          celebratingTeam = null;
          teamCelebratingTimer = 0;
          ArcadeSFX.crossbarClang();
          if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
          stadiumBannerColor = "#ffd966";
          stadiumBannerText = `💥 CLANG! OFF THE TOP CROSSBAR ON ZONE #${z.id}!`;
        }

        // The team that just took their shot resets their 4-pass chain to 0 for next time
        setTeamPasses(activeTeam, 0);
        fireballActive = false;
        renderHUD();

        setTimeout(() => {
          if (typeof App !== "undefined") App.switchTurn(false);
          syncPitchToActiveTeam();
          stadiumBannerText = "";
          busyAnimating = false;
          renderHUD();
          if (typeof App !== "undefined") App.saveState();
        }, 3400); // Scaled for 1/3 speed
      }, 1800); // Scaled ball flight time for 1/3 speed'''

if old_goal_block in content:
    content = content.replace(old_goal_block, new_goal_block)
    print("Replaced selectZone goal celebration and flight timing")
else:
    print("WARN: selectZone goal block not found directly")

# 3. Update build-up pass delays for 1/3 speed
old_pass_to = '}, 550);'
new_pass_to = '}, 1650);'
# In recordAnswer
old_record_answer_slice = '''        stadiumBannerColor = "#4cff4c";
        stadiumBannerText = nextPasses < 4
          ? `✅ GREAT PASS TO ${nextAlly.role}! (${atkName.toUpperCase()}: ${nextPasses}/4 PASSES)`
          : `🔥 4/4 PASSES COMPLETE! ${atkName.toUpperCase()} STRIKER IN THE BOX — PICK GOAL ZONE 1–6!`;

        animateBallTo(nextAlly.rx, nextAlly.ry, 0.025);
        renderHUD();

        setTimeout(() => {
          busyAnimating = false;
          if (nextPasses >= 4) {
            phase = "SHOOTOUT";
            ball.x = 0.50;
            ball.y = 0.83;
            ball.r = 19;
            ball.inFlight = false;
            ball.trail = [];
          }
          renderHUD();
        }, 550);'''

new_record_answer_slice = '''        stadiumBannerColor = "#4cff4c";
        stadiumBannerText = nextPasses < 4
          ? `✅ GREAT PASS TO ${nextAlly.role}! (${atkName.toUpperCase()}: ${nextPasses}/4 PASSES)`
          : `🔥 4/4 PASSES COMPLETE! ${atkName.toUpperCase()} STRIKER IN THE BOX — PICK GOAL ZONE 1–6!`;

        animateBallTo(nextAlly.rx, nextAlly.ry, 0.025);
        renderHUD();

        setTimeout(() => {
          busyAnimating = false;
          if (nextPasses >= 4) {
            phase = "SHOOTOUT";
            ball.x = 0.50;
            ball.y = 0.83;
            ball.r = 19;
            ball.inFlight = false;
            ball.trail = [];
          }
          renderHUD();
        }, 1650);'''

if old_record_answer_slice in content:
    content = content.replace(old_record_answer_slice, new_record_answer_slice)
    print("Updated pass timing to 1/3 speed (1650ms)")

# Turnover delay update
old_turnover_to = '''        setTimeout(() => {
          ArcadeSFX.whistle();
          if (typeof App !== "undefined") App.switchTurn(false);
          const defSavedPasses = getTeamPasses(defendingTeam);
          stadiumBannerColor = "#ffd966";
          stadiumBannerText = `🔄 ${defName.toUpperCase()} BALL (RESUMING AT ${defSavedPasses}/4 PASSES)!`;
          syncPitchToActiveTeam();
          busyAnimating = false;
          renderHUD();
          if (typeof App !== "undefined") App.saveState();
        }, 900);'''

new_turnover_to = '''        setTimeout(() => {
          ArcadeSFX.whistle();
          if (typeof App !== "undefined") App.switchTurn(false);
          const defSavedPasses = getTeamPasses(defendingTeam);
          stadiumBannerColor = "#ffd966";
          stadiumBannerText = `🔄 ${defName.toUpperCase()} BALL (RESUMING AT ${defSavedPasses}/4 PASSES)!`;
          syncPitchToActiveTeam();
          busyAnimating = false;
          renderHUD();
          if (typeof App !== "undefined") App.saveState();
        }, 2500);'''

if old_turnover_to in content:
    content = content.replace(old_turnover_to, new_turnover_to)
    print("Updated turnover timing to 1/3 speed (2500ms)")

# 4. Update drawHumanGoalkeeper header to accept isCelebrating
old_gk_func = '''    function drawHumanGoalkeeper(ctx, x, y, scale, kit, isDiving, diveDir, tick, ballX) {'''
new_gk_func = '''    function drawHumanGoalkeeper(ctx, x, y, scale, kit, isDiving, diveDir, tick, ballX, isCelebrating = false) {'''
if old_gk_func in content:
    content = content.replace(old_gk_func, new_gk_func)
    print("Updated drawHumanGoalkeeper parameter signature")

# Goalkeeper arm raising on celebration
old_gk_arms = '''      // 4. GOALKEEPER ARMS & PADDED SHOT-STOPPER GLOVES
      [-1, 1].forEach((side) => {
        ctx.save();
        ctx.translate(side * 22, -28 + kneeBend);
        let armRot = isDiving
          ? (diveDir > 0 ? (side === 1 ? -1.3 : -0.7) : (side === -1 ? 1.3 : 0.7))
          : side * (0.35 + Math.sin(tick * 3.8 + (side === 1 ? 0 : Math.PI)) * 0.18);
        ctx.rotate(armRot);'''

new_gk_arms = '''      // 4. GOALKEEPER ARMS & PADDED SHOT-STOPPER GLOVES
      [-1, 1].forEach((side) => {
        ctx.save();
        ctx.translate(side * 22, -28 + kneeBend);
        let armRot = isCelebrating
          ? side * (2.45 + Math.sin(tick * 5) * 0.25) // Double fist pump celebration
          : (isDiving
              ? (diveDir > 0 ? (side === 1 ? -1.3 : -0.7) : (side === -1 ? 1.3 : 0.7))
              : side * (0.35 + Math.sin(tick * 3.8 + (side === 1 ? 0 : Math.PI)) * 0.18));
        ctx.rotate(armRot);'''

if old_gk_arms in content:
    content = content.replace(old_gk_arms, new_gk_arms)
    print("Updated goalkeeper arm animation for celebration")

# 5. Update drawStadium loop speed and celebration checks
old_draw_stadium = '''      function drawStadium() {
        tick += 0.048;
        if (kickAnimTimer > 0) kickAnimTimer--;
        if (teamCelebratingTimer > 0) teamCelebratingTimer--;'''

new_draw_stadium = '''      function drawStadium() {
        // EXACT ONE-THIRD ANIMATION PLAYING SPEED (0.048 / 3 = 0.016)
        tick += 0.016;
        if (kickAnimTimer > 0) kickAnimTimer--;
        if (teamCelebratingTimer > 0) {
          teamCelebratingTimer--;
          if (teamCelebratingTimer <= 0) celebratingTeam = null;
        }'''

if old_draw_stadium in content:
    content = content.replace(old_draw_stadium, new_draw_stadium)
    print("Updated tick advance to 0.016 (one-third speed)")

# 6. Update goalkeeper dive smoothing to 1/3 speed
old_gk_dive = '''          if (keeper.state === "IDLE") {
            keeper.x = 0.5 + Math.sin(tick * 1.8) * 0.065;
            keeper.y = 0.33;
          } else {
            keeper.x += (keeper.targetX - keeper.x) * 0.22;
            keeper.y += (keeper.targetY - keeper.y) * 0.22;
          }'''

new_gk_dive = '''          if (keeper.state === "IDLE") {
            keeper.x = 0.5 + Math.sin(tick * 1.8) * 0.065;
            keeper.y = 0.33;
          } else {
            // One-third speed dive interpolation (0.075 instead of 0.22)
            keeper.x += (keeper.targetX - keeper.x) * 0.075;
            keeper.y += (keeper.targetY - keeper.y) * 0.075;
          }'''

if old_gk_dive in content:
    content = content.replace(old_gk_dive, new_gk_dive)
    print("Updated goalkeeper dive smoothing to 1/3 speed")

# 7. Update keeper call in renderPitchCanvas to pass celebration flag
old_gk_call = '''          drawHumanGoalkeeper(
            ctx,
            W * keeper.x,
            H * keeper.y,
            phase === "SHOOTOUT" ? 0.74 : 0.66,
            gkKit,
            keeper.state === "DIVING",
            diveDir,
            tick,
            ball.x
          );'''

new_gk_call = '''          drawHumanGoalkeeper(
            ctx,
            W * keeper.x,
            H * keeper.y,
            phase === "SHOOTOUT" ? 0.74 : 0.66,
            gkKit,
            keeper.state === "DIVING",
            diveDir,
            tick,
            ball.x,
            teamCelebratingTimer > 0 && celebratingTeam === keeperTeam
          );'''

if old_gk_call in content:
    content = content.replace(old_gk_call, new_gk_call)
    print("Updated keeper call to pass celebration flag")

# 8. Update player drawing celebration flags
old_players_draw = '''            OPPONENT_NODES.forEach((opp) => {
              drawAnimatedFieldPlayer(ctx, W * opp.rx, H * opp.ry, 0.80, defKit, opp.num, "DEFENDER", {
                hasBall: false,
                isNextTarget: false,
                isDone: false,
                isKicking: false,
                isCelebrating: false,
                isDefender: true,
                phaseOffset: opp.phase,
                ballX: ball.x
              }, tick);
            });

            ALLY_NODES.forEach((node, idx) => {
              const hasBall = (activePasses === idx) && !ball.inFlight;
              const isNextTarget = (activePasses + 1 === idx) && !ball.inFlight;
              const isDone = idx < activePasses;
              const isKicking = (activeKickerIdx === idx) && (kickAnimTimer > 0);
              drawAnimatedFieldPlayer(ctx, W * node.rx, H * node.ry, 0.86, atkKit, node.num, node.role, {
                hasBall,
                isNextTarget,
                isDone,
                isKicking,
                isCelebrating: teamCelebratingTimer > 0,
                isDefender: false,
                phaseOffset: node.phase,
                ballX: ball.x
              }, tick);
            });
          } else {
            drawAnimatedFieldPlayer(ctx, W * 0.44, H * 0.84, 0.96, atkKit, 9, "STRIKER #9", {
              hasBall: !ball.inFlight,
              isNextTarget: false,
              isDone: true,
              isKicking: (activeKickerIdx === 4) && (kickAnimTimer > 0),
              isCelebrating: teamCelebratingTimer > 0,
              isDefender: false,
              phaseOffset: 0,
              ballX: ball.x
            }, tick);
          }'''

new_players_draw = '''            OPPONENT_NODES.forEach((opp) => {
              drawAnimatedFieldPlayer(ctx, W * opp.rx, H * opp.ry, 0.80, defKit, opp.num, "DEFENDER", {
                hasBall: false,
                isNextTarget: false,
                isDone: false,
                isKicking: false,
                // Only celebrate if defending team is the celebratingTeam!
                isCelebrating: teamCelebratingTimer > 0 && celebratingTeam === defendingTeam,
                isDefender: true,
                phaseOffset: opp.phase,
                ballX: ball.x
              }, tick);
            });

            ALLY_NODES.forEach((node, idx) => {
              const hasBall = (activePasses === idx) && !ball.inFlight;
              const isNextTarget = (activePasses + 1 === idx) && !ball.inFlight;
              const isDone = idx < activePasses;
              const isKicking = (activeKickerIdx === idx) && (kickAnimTimer > 0);
              drawAnimatedFieldPlayer(ctx, W * node.rx, H * node.ry, 0.86, atkKit, node.num, node.role, {
                hasBall,
                isNextTarget,
                isDone,
                isKicking,
                // ONLY celebrate if activeTeam is the celebratingTeam!
                isCelebrating: teamCelebratingTimer > 0 && celebratingTeam === activeTeam,
                isDefender: false,
                phaseOffset: node.phase,
                ballX: ball.x
              }, tick);
            });
          } else {
            drawAnimatedFieldPlayer(ctx, W * 0.44, H * 0.84, 0.96, atkKit, 9, "STRIKER #9", {
              hasBall: !ball.inFlight,
              isNextTarget: false,
              isDone: true,
              isKicking: (activeKickerIdx === 4) && (kickAnimTimer > 0),
              // ONLY celebrate if activeTeam is the celebratingTeam!
              isCelebrating: teamCelebratingTimer > 0 && celebratingTeam === activeTeam,
              isDefender: false,
              phaseOffset: 0,
              ballX: ball.x
            }, tick);
          }'''

if old_players_draw in content:
    content = content.replace(old_players_draw, new_players_draw)
    print("Updated player drawing to strictly celebrate only the team that scored")

# 9. Update ball flight speed to 1/3 speed
old_ball_step = '''          if (ball.inFlight) {
            ball.progress = Math.min(1, ball.progress + 0.062);
            const p = ball.progress;
            const arcOffset = Math.sin(p * Math.PI) * -0.09;
            ball.x = ball.startX + (ball.targetX - ball.startX) * p + Math.sin(p * Math.PI) * ball.curve;
            ball.y = ball.startY + (ball.targetY - ball.startY) * p + arcOffset;
            ball.r = 16 - p * 3;
            ball.spin += 0.34;'''

new_ball_step = '''          if (ball.inFlight) {
            // One-third speed ball flight progress (0.021 instead of 0.062)
            ball.progress = Math.min(1, ball.progress + 0.021);
            const p = ball.progress;
            const arcOffset = Math.sin(p * Math.PI) * -0.09;
            ball.x = ball.startX + (ball.targetX - ball.startX) * p + Math.sin(p * Math.PI) * ball.curve;
            ball.y = ball.startY + (ball.targetY - ball.startY) * p + arcOffset;
            ball.r = 16 - p * 3;
            ball.spin += 0.11;'''

if old_ball_step in content:
    content = content.replace(old_ball_step, new_ball_step)
    print("Updated ball flight progress to one-third speed")

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Stage 2 (Football) applied!")
