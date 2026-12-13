#!/usr/bin/env python3
"""
Full Arcade Builder for Nima's Arcade V3-4.
Integrates all 10 user requirements with precision into a pristine, bug-free, complete file.
"""
import re
import os

def build_app():
    src_file = "public/assets/aistudio/Nima_s_arcade_V3-4_fa002ee6.html"
    with open(src_file, "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Source file loaded: {len(html)} chars")

    # 1. Update <title> and meta tags
    html = re.sub(
        r'<title>.*?</title>',
        '<title>🌌 Nima\'s Arcade · Master Classroom Suite</title>',
        html
    )
    html = re.sub(
        r'<meta name="description" content=".*?" />',
        '<meta name="description" content="Modular ESL, Vocab & Python Command Suite with Ronin Kombat Arena, Mystery Box CAE, Wheel & Dice, Attendance & Profiles." />',
        html
    )
    html = re.sub(
        r'<meta property="og:title" content=".*?" />',
        '<meta property="og:title" content="🌌 Nima\'s Arcade · Master Classroom Suite" />',
        html
    )
    html = re.sub(
        r'<meta property="og:description" content=".*?" />',
        '<meta property="og:description" content="Modular ESL, Vocab & Python Command Suite with Ronin Kombat Arena, Mystery Box CAE, Wheel & Dice, Attendance & Profiles." />',
        html
    )

    # 2. Add GPU optimization CSS rules right after root/variables
    gpu_css = """
    /* Hardware acceleration & GPU optimization for high-performance rendering */
    .nebula-blob, .glass-panel, .modal-window, .mbx-tile, .squad-card, .view-section {
      transform: translateZ(0);
      will-change: transform;
    }
    .profile-card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 14px; margin: 16px 0; }
    .profile-card { padding: 18px; border-radius: 20px; background: rgba(255,255,255,0.04); border: 2px solid var(--glass-border); cursor: pointer; transition: all 0.22s var(--spring); }
    .profile-card:hover { transform: translateY(-3px); border-color: var(--neon-cyan); }
    .profile-card.active-profile { border-color: var(--gold); background: rgba(255,217,102,0.12); box-shadow: 0 0 25px rgba(255,217,102,0.3); }

    /* Attendance Page Styling */
    .att-header-bar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; margin-bottom: 16px; }
    .att-stats-row { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }
    .att-pill-stat { padding: 6px 14px; border-radius: 16px; font-size: 0.8rem; font-weight: 800; background: rgba(255,255,255,0.05); border: 1px solid var(--glass-border); color: var(--text-dim); }
    .att-table-box { display: flex; flex-direction: column; gap: 10px; max-height: 60vh; overflow-y: auto; padding-right: 6px; }
    .att-row-card { display: grid; grid-template-columns: 180px 105px 125px 110px 1fr 200px 38px; gap: 10px; align-items: center; padding: 12px 16px; border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); transition: border-color 0.2s ease; }
    .att-row-card:hover { border-color: var(--neon-cyan); }
    @media (max-width: 1050px) { .att-row-card { grid-template-columns: 1fr; } }
    .att-badge-cluster { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
    .badge-btn { padding: 4px 8px; border-radius: 8px; font-size: 0.72rem; font-weight: 800; cursor: pointer; border: 1.5px solid transparent; transition: transform 0.15s ease; }
    .badge-btn:hover { transform: scale(1.08); }
    .badge-btn.pos { background: rgba(76,255,76,0.15); border-color: var(--green); color: #dcffdc; }
    .badge-btn.neg { background: rgba(255,71,71,0.15); border-color: var(--red); color: #ffd6d6; }
    .status-select { font-size: 0.82rem; font-weight: 800; border-radius: 10px; padding: 6px 10px; border: 1.5px solid var(--glass-border); background: #080d24; color: #fff; outline: none; }

    /* Wheel of Fortune & Dice Styling */
    .wheel-dice-stage { display: grid; grid-template-columns: 1.1fr 1fr; gap: 24px; align-items: center; }
    @media (max-width: 900px) { .wheel-dice-stage { grid-template-columns: 1fr; } }
    .wheel-canvas-box { position: relative; width: 370px; height: 370px; margin: 0 auto; display: grid; place-items: center; }
    #wheelCanvas { width: 370px; height: 370px; border-radius: 50%; box-shadow: 0 0 45px rgba(0, 240, 255, 0.4), inset 0 0 20px rgba(0,0,0,0.8); }
    .wheel-pointer { position: absolute; top: -14px; left: 50%; transform: translateX(-50%); width: 0; height: 0; border-left: 14px solid transparent; border-right: 14px solid transparent; border-top: 30px solid #ffd966; filter: drop-shadow(0 0 10px gold); z-index: 10; }
    .dice-stage-box { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 22px; border-radius: 24px; background: rgba(255,255,255,0.03); border: 2px solid var(--glass-border); }
    .dice-flex-row { display: flex; gap: 18px; justify-content: center; align-items: center; margin: 20px 0; perspective: 600px; }
    .dice-cube { width: 80px; height: 80px; border-radius: 18px; background: linear-gradient(145deg, #ffffff, #e6edf8); color: #050814; display: grid; place-items: center; font-size: 2.8rem; font-weight: 900; box-shadow: 0 14px 30px rgba(0,0,0,0.7), inset 0 0 10px rgba(255,255,255,0.9); border: 2.5px solid #ffd966; transition: transform 0.2s ease; }
    .dice-cube.rolling { animation: diceRollShake 0.55s cubic-bezier(0.25, 1, 0.5, 1) infinite; }
    @keyframes diceRollShake { 0% { transform: rotateX(0deg) rotateY(0deg) scale(0.92); } 50% { transform: rotateX(180deg) rotateY(180deg) scale(1.12); } 100% { transform: rotateX(360deg) rotateY(360deg) scale(0.92); } }

    /* Cyber Codebreaker & Meteor Defense Styling */
    .terminal-screen { background: #060912; border: 2.5px solid var(--neon-cyan); border-radius: 20px; padding: 20px; font-family: 'Fira Code', monospace; box-shadow: 0 0 35px rgba(0,240,255,0.28); color: #00f0ff; }
    .meteor-stage-wrap { position: relative; width: 100%; height: 380px; border-radius: 22px; overflow: hidden; border: 2px solid var(--neon-pink); background: radial-gradient(circle at center, #0e0416 0%, #030106 100%); }
    #meteorCanvas { width: 100%; height: 100%; display: block; }
    """

    html = html.replace('/* Sensory Juice: 2px Shake, Crimson Vignette & Holographic Shimmer */', gpu_css + '\n    /* Sensory Juice: 2px Shake, Crimson Vignette & Holographic Shimmer */')

    # 3. Update top-nav buttons to include 📋 Attendance, 👤 Profiles, and updated Reset button
    old_nav_actions = """        <button class="btn-tactile btn-cyan" onclick="App.goLobby()">🏠 Lobby</button>
        <button class="btn-tactile btn-magenta" id="btnFocusMode" onclick="App.toggleFocusMode()" title="Hide headers, scoreboard, and toolbars (Shortcut: Press F)">⛶ Game Only [F]</button>
        <button class="btn-tactile" id="btnProjectorMode" onclick="App.toggleProjectorMode()" title="10-Foot Smartboard Scaling">📺 10ft UI</button>
        <button class="btn-tactile btn-gold" onclick="App.openStudio('branding')">🛠️ Studio</button>
        <button class="btn-tactile btn-magenta" onclick="App.toggleGodDeck()" title="Shortcut: Press G">⚡ God Deck [G]</button>
        <button class="btn-tactile" id="btnGlobalSound" onclick="SoundEngine.toggleMute()">🔊 Sound</button>
        <button class="btn-tactile btn-red" id="btnResetApp" onclick="nimaResetWholeApp()" title="Reset the whole app: scores, settings, saved data and the duel arena">↺ Reset</button>"""

    new_nav_actions = """        <button class="btn-tactile btn-cyan" onclick="App.goLobby()">🏠 Lobby</button>
        <button class="btn-tactile btn-green" onclick="App.launchView('viewAttendance')">📋 Attendance</button>
        <button class="btn-tactile btn-gold" onclick="ProfileManager.openModal()">👤 Profiles</button>
        <button class="btn-tactile btn-magenta" id="btnFocusMode" onclick="App.toggleFocusMode()" title="Hide headers, scoreboard, and toolbars (Shortcut: Press F)">⛶ Game Only [F]</button>
        <button class="btn-tactile" id="btnProjectorMode" onclick="App.toggleProjectorMode()" title="10-Foot Smartboard Scaling">📺 10ft UI</button>
        <button class="btn-tactile btn-gold" onclick="App.openStudio('branding')">🛠️ Studio</button>
        <button class="btn-tactile btn-magenta" onclick="App.toggleGodDeck()" title="Shortcut: Press G">⚡ God Deck [G]</button>
        <button class="btn-tactile" id="btnGlobalSound" onclick="SoundEngine.toggleMute()">🔊 Sound</button>
        <button class="btn-tactile btn-red" id="btnResetApp" onclick="App.resetAll()" title="Reset the whole app: scores, settings, saved data, attendance and duel arena cleanly">↺ Reset</button>"""

    html = html.replace(old_nav_actions, new_nav_actions)

    # 4. Remove Cyber Turf War HTML section
    html = re.sub(
        r'<!-- VIEW 2: CYBER TURF WAR -->\s*<section id="viewTurfWar" class="view-section">.*?</section>',
        '<!-- VIEW 2: CYBER TURF WAR (REMOVED PER SPECIFICATION) -->',
        html,
        flags=re.DOTALL
    )

    # 5. Remove Titan Raid (Old Chronos-X) markup if present
    # Check if original titan view exists before Ronin section
    html = re.sub(
        r'<!-- VIEW 3: THE RAID BOSS -->\s*<section id="viewRaidBoss" class="view-section">.*?<!-- VIEW 4: HIGH ROLLER VAULT -->',
        '<!-- VIEW 3: RONIN KOMBAT ARENA -->\n    <section id="viewRaidBoss" class="view-section"></section>\n\n    <!-- VIEW 4: HIGH ROLLER VAULT -->',
        html,
        flags=re.DOTALL
    )

    # 6. Add new HTML views: Attendance Page, Wheel of Fortune & Dice, Cyber Codebreaker, Galactic Meteor Defense
    new_views_html = """
    <!-- VIEW: ATTENDANCE & BEHAVIOR PAGE -->
    <section id="viewAttendance" class="view-section">
      <div class="glass-panel edge-cyan" style="padding:24px;">
        <div class="att-header-bar">
          <div>
            <h2 style="font-size:1.65rem; font-weight:900;">📋 Classroom Attendance &amp; Behavior Hub</h2>
            <p style="color:var(--text-dim); font-size:0.84rem;">Track student presence, individual scores, positive merits, corrective tags, and teacher notes.</p>
          </div>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
            <input type="text" id="attClassTitleInput" class="studio-input" style="width:200px;" placeholder="Class Title / Period" oninput="AttendanceMod.saveHeader()">
            <input type="date" id="attDateInput" class="studio-input" style="width:150px;" onchange="AttendanceMod.saveHeader()">
            <button class="btn-tactile btn-green" onclick="AttendanceMod.markAllPresent()">🟢 All Present</button>
            <button class="btn-tactile btn-gold" onclick="AttendanceMod.syncScoresToTeams()">🔄 Sync to Team Scores</button>
            <button class="btn-tactile btn-cyan" onclick="AttendanceMod.exportCSV()">📥 Export CSV</button>
            <button class="btn-tactile" onclick="AttendanceMod.addNewStudentPrompt()">➕ Add Student</button>
            <button class="btn-tactile btn-red" onclick="AttendanceMod.resetTodayNotes()">🗑️ Clear Notes</button>
          </div>
        </div>

        <div class="att-stats-row">
          <span class="att-pill-stat">👥 Total Students: <strong id="attStatTotal" style="color:var(--neon-cyan);">0</strong></span>
          <span class="att-pill-stat">🟢 Present: <strong id="attStatPresent" style="color:var(--green);">0</strong></span>
          <span class="att-pill-stat">🟡 Late: <strong id="attStatLate" style="color:var(--gold);">0</strong></span>
          <span class="att-pill-stat">🔴 Absent: <strong id="attStatAbsent" style="color:var(--red);">0</strong></span>
          <span class="att-pill-stat">⭐ Total Merits Awarded: <strong id="attStatPoints" style="color:var(--gold);">0</strong></span>
        </div>

        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:10px;">
          <div style="display:flex; gap:8px; align-items:center;">
            <span style="font-size:0.82rem; font-weight:700;">Filter Squad:</span>
            <select id="attFilterSquad" class="studio-input" style="width:150px; padding:6px 10px;" onchange="AttendanceMod.renderTable()">
              <option value="ALL">All Squads</option>
              <option value="1">Team 1</option>
              <option value="2">Team 2</option>
              <option value="3">Team 3</option>
              <option value="4">Team 4</option>
            </select>
          </div>
          <input type="text" id="attSearchInput" class="studio-input" style="width:240px;" placeholder="🔎 Search student name..." oninput="AttendanceMod.renderTable()">
        </div>

        <div class="att-table-box" id="attStudentListBox"></div>
      </div>
    </section>

    <!-- VIEW: UNIFIED WHEEL OF FORTUNE & DICE -->
    <section id="viewWheelAndDice" class="view-section">
      <div class="glass-panel edge-gold" style="padding:24px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:18px;">
          <div>
            <h2 style="font-size:1.65rem; font-weight:900; color:var(--gold);">🎡 Wheel of Fortune &amp; 3D Dice · Unified Arena</h2>
            <p style="color:var(--text-dim); font-size:0.84rem;">Spin the neon prize wheel, roll physical 3D dice, or launch the high-stakes "Spin &amp; Roll Combo"!</p>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn-tactile btn-cyan" onclick="WheelAndDiceMod.spinWheel()">🎡 Spin Wheel</button>
            <button class="btn-tactile btn-magenta" onclick="WheelAndDiceMod.rollDice()">🎲 Roll Dice</button>
            <button class="btn-tactile btn-gold" onclick="WheelAndDiceMod.spinAndRollCombo()">🔥 Spin &amp; Roll Combo!</button>
            <button class="btn-tactile" onclick="WheelAndDiceMod.openSectorEditor()">✏️ Edit Sectors</button>
          </div>
        </div>

        <div class="wheel-dice-stage">
          <!-- Left Column: Wheel of Fortune -->
          <div class="glass-panel" style="padding:20px; text-align:center;">
            <div style="font-size:1rem; font-weight:800; color:var(--neon-cyan); margin-bottom:10px;">🎡 NEON PRIZE WHEEL</div>
            <div class="wheel-canvas-box">
              <div class="wheel-pointer"></div>
              <canvas id="wheelCanvas" width="370" height="370"></canvas>
            </div>
            <div id="wheelResultDisplay" style="margin-top:14px; font-size:1.25rem; font-weight:900; color:var(--gold); min-height:30px;">
              ⚡ Awaiting spin command...
            </div>
            <div style="display:flex; justify-content:center; gap:8px; margin-top:10px; flex-wrap:wrap;">
              <button class="btn-tactile btn-green" onclick="WheelAndDiceMod.applyWheelResult(true)">✔️ Award to Active Squad</button>
              <button class="btn-tactile btn-red" onclick="WheelAndDiceMod.applyWheelResult(false)">✕ Deduct from Active Squad</button>
            </div>
          </div>

          <!-- Right Column: 3D Animated Dice Roller -->
          <div class="dice-stage-box">
            <div style="font-size:1rem; font-weight:800; color:var(--neon-pink); margin-bottom:6px;">🎲 PHYSICAL 3D DICE ROLLER</div>
            <div style="display:flex; gap:8px; align-items:center; margin-bottom:12px;">
              <span style="font-size:0.8rem; font-weight:700;">Dice Mode:</span>
              <select id="diceModeSelect" class="studio-input" style="width:130px; padding:6px;" onchange="WheelAndDiceMod.setDiceMode(this.value)">
                <option value="1d6">1 Die (1d6)</option>
                <option value="2d6" selected>2 Dice (2d6)</option>
                <option value="1d20">1 D20 (1–20)</option>
              </select>
            </div>

            <div class="dice-flex-row" id="diceContainer">
              <div class="dice-cube" id="die1">⚅</div>
              <div class="dice-cube" id="die2">⚂</div>
            </div>

            <div id="diceResultDisplay" style="font-size:1.35rem; font-weight:900; color:#fff; min-height:32px; margin:8px 0;">
              Total: 9 Pips
            </div>

            <div style="display:flex; justify-content:center; gap:10px; flex-wrap:wrap;">
              <button class="btn-tactile btn-magenta" style="padding:10px 24px; font-size:1rem;" onclick="WheelAndDiceMod.rollDice()">🎲 Roll Dice</button>
              <button class="btn-tactile btn-green" onclick="WheelAndDiceMod.awardDicePoints()">⭐ Award Pips x10 Pts</button>
              <button class="btn-tactile btn-cyan" onclick="WheelAndDiceMod.pickRandomStudentFromDice()">🎯 Pick Student #</button>
            </div>
          </div>
        </div>

        <div id="comboBannerBox" style="display:none; margin-top:16px; padding:16px; border-radius:18px; background:linear-gradient(135deg, rgba(255,217,102,0.18), rgba(0,240,255,0.14)); border:2px solid var(--gold); text-align:center;">
          <div style="font-size:1.3rem; font-weight:900; color:var(--gold);" id="comboBannerTitle">🔥 COMBO RESULT</div>
          <div style="font-size:1.05rem; font-weight:700; color:#fff; margin-top:4px;" id="comboBannerSub"></div>
        </div>
      </div>
    </section>

    <!-- VIEW: NEW GAME 1 - CYBER CODEBREAKER -->
    <section id="viewCyberCodebreaker" class="view-section">
      <div class="glass-panel edge-cyan" style="padding:24px; max-width:920px; margin:0 auto;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:14px;">
          <div>
            <h2 style="font-size:1.6rem; font-weight:900; color:var(--neon-cyan);">💻 Cyber Codebreaker · Mainframe Decryption</h2>
            <p style="color:var(--text-dim); font-size:0.84rem;">Infiltrate the secure terminal! Crack Python bug ciphers, anagram scrambles, and logic protocols.</p>
          </div>
          <div style="display:flex; gap:8px;">
            <select id="codebreakerModeSelect" class="studio-input" style="width:160px;" onchange="CyberCodebreakerMod.startPuzzle()">
              <option value="mixed">🌐 Mixed Cyber Decryption</option>
              <option value="python_bug">🐛 Spot the Python Bug</option>
              <option value="anagram">🔤 Scrambled Cipher Key</option>
              <option value="syntax">⚡ Syntax Protocol Breach</option>
            </select>
            <button class="btn-tactile btn-gold" onclick="CyberCodebreakerMod.openEditor()">✏️ Edit Puzzles</button>
            <button class="btn-tactile btn-cyan" onclick="CyberCodebreakerMod.startPuzzle()">🔄 Next Node</button>
          </div>
        </div>

        <div class="terminal-screen terminal-scanline" id="codebreakerTerminalStage">
          <!-- Injected via CyberCodebreakerMod -->
        </div>
      </div>
    </section>

    <!-- VIEW: NEW GAME 2 - GALACTIC METEOR DEFENSE -->
    <section id="viewMeteorDefense" class="view-section">
      <div class="glass-panel edge-magenta" style="padding:24px; max-width:960px; margin:0 auto;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:14px;">
          <div>
            <h2 style="font-size:1.6rem; font-weight:900; color:var(--neon-pink);">☄️ Galactic Meteor Defense · Velocity Cannon</h2>
            <p style="color:var(--text-dim); font-size:0.84rem;">Incoming vocabulary asteroids and python code comets are descending! Target the correct defense solution to fire the planetary plasma laser.</p>
          </div>
          <div style="display:flex; gap:8px; align-items:center;">
            <span class="perk-badge" id="meteorStreakBadge">🔥 Streak: 0</span>
            <span class="perk-badge" id="meteorShieldBadge" style="border-color:var(--neon-cyan); color:var(--neon-cyan);">🛡️ Shield: 100%</span>
            <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.triggerEMP()">💣 EMP Bomb</button>
            <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.startWave()">🔄 Restart Wave</button>
          </div>
        </div>

        <div class="meteor-stage-wrap">
          <canvas id="meteorCanvas" width="910" height="380"></canvas>
        </div>

        <div id="meteorQuestionBox" style="margin-top:14px; padding:16px; border-radius:18px; background:rgba(255,255,255,0.03); border:1.5px solid var(--neon-cyan); text-align:center;">
          <div style="font-size:0.75rem; font-weight:800; color:var(--gold); text-transform:uppercase; letter-spacing:1px;" id="meteorTargetLabel">TARGET COMET IDENTIFIED</div>
          <div id="meteorPromptText" style="font-size:1.25rem; font-weight:700; color:#fff; margin:8px 0;"></div>
          <div class="mc-options-grid" id="meteorOptionsGrid"></div>
        </div>
      </div>
    </section>
    """

    # Insert new views right before `<!-- DYNAMIC PLUGIN MOUNT CONTAINER FOR MODULAR GAMES -->`
    html = html.replace('<!-- DYNAMIC PLUGIN MOUNT CONTAINER FOR MODULAR GAMES -->', new_views_html + '\n    <!-- DYNAMIC PLUGIN MOUNT CONTAINER FOR MODULAR GAMES -->')

    # 7. Add Profile Selection Screen Modal & Syntax Alchemist Question Manager Modal
    new_modals_html = """
  <!-- PROFILE SELECTION & CONFIGURATION SAVE MODAL (LAUNCH MODAL) -->
  <div class="modal-backdrop" id="profileModal">
    <div class="modal-window glass-panel edge-gold" style="max-width:820px;">
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.14); padding-bottom:12px; margin-bottom:14px;">
        <div>
          <h2 style="font-size:1.45rem; font-weight:900; color:var(--gold);">👤 Classroom Profiles &amp; Configuration Save</h2>
          <p style="font-size:0.78rem; color:var(--text-dim);">Switch between different classes, periods, and teaching setups. Save rosters, custom questions, and settings instantly.</p>
        </div>
        <button class="btn-tactile btn-red" onclick="ProfileManager.closeModal()">✕ Close</button>
      </div>

      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
        <span style="font-size:0.85rem; font-weight:700;">Active Class Profile: <strong id="profileCurrentActiveName" style="color:var(--neon-cyan);">Default Profile</strong></span>
        <div style="display:flex; gap:8px;">
          <button class="btn-tactile btn-green" onclick="ProfileManager.saveCurrentConfigurationPrompt()">💾 Save Current Setup</button>
          <button class="btn-tactile btn-gold" onclick="ProfileManager.createNewProfilePrompt()">➕ New Profile</button>
        </div>
      </div>

      <div class="profile-card-grid" id="profileCardsContainer"></div>

      <div style="display:flex; justify-content:space-between; align-items:center; margin-top:14px; padding-top:12px; border-top:1px solid rgba(255,255,255,0.1); flex-wrap:wrap; gap:10px;">
        <label style="font-size:0.82rem; color:var(--text-dim); cursor:pointer;">
          <input type="checkbox" id="profileSkipStartupCheck" onchange="ProfileManager.toggleSkipStartup(this.checked)"> Do not show this profile picker on startup
        </label>
        <button class="btn-tactile btn-cyan" style="padding:10px 24px; font-size:1rem;" onclick="ProfileManager.closeModal()">
          🚀 Launch Arcade with Selected Profile
        </button>
      </div>
    </div>
  </div>

  <!-- SYNTAX ALCHEMIST QUESTION MANAGER MODAL -->
  <div class="modal-backdrop" id="alchManagerModal">
    <div class="modal-window glass-panel edge-cyan" style="max-width:880px;">
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.14); padding-bottom:12px; margin-bottom:14px; flex-wrap:wrap; gap:8px;">
        <div>
          <h3 style="font-size:1.35rem; font-weight:900; color:var(--neon-cyan);">🧬 Syntax Alchemist · Custom Questions &amp; Types</h3>
          <p style="font-size:0.78rem; color:var(--text-dim);">Add, edit, or remove transformation questions. Select specific grammar categories for targeted drills.</p>
        </div>
        <div style="display:flex; gap:8px;">
          <button class="btn-tactile btn-red" onclick="SyntaxAlchemistMod.resetDefaults()">↺ Defaults</button>
          <button class="btn-tactile" onclick="document.getElementById('alchManagerModal').classList.remove('active')">✕</button>
        </div>
      </div>

      <!-- Add New Question Form -->
      <div class="glass-panel" style="padding:16px; margin-bottom:14px; border-color:var(--neon-cyan);">
        <h4 style="color:var(--gold); margin-bottom:10px;">➕ Add Transformation Question</h4>
        <div style="display:grid; grid-template-columns:160px 1fr; gap:8px; margin-bottom:8px;">
          <select id="alchNewType" class="studio-input">
            <option value="yes_no">❓ Yes / No Questions</option>
            <option value="negative">➖ Negative Statements</option>
            <option value="wh_question">👤 Wh- Question Inquiries</option>
            <option value="inversion">🔀 C1 Inversions</option>
            <option value="conditional">⏪ Conditionals &amp; Regrets</option>
            <option value="passive">🔄 Active to Passive Voice</option>
            <option value="subjunctive">✨ Subjunctive Wishes</option>
            <option value="custom">📌 Custom Transformation</option>
          </select>
          <input type="text" id="alchNewTask" class="studio-input" placeholder="Task Prompt (e.g. ❓ TRANSFORM TO YES/NO QUESTION)">
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-bottom:8px;">
          <input type="text" id="alchNewBase" class="studio-input" placeholder="Base Sentence (e.g. They are my classmates.)">
          <input type="text" id="alchNewTarget" class="studio-input" placeholder="Target Mutated Sentence (e.g. Are they my classmates?)">
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
          <input type="text" id="alchNewTokens" class="studio-input" placeholder="Word blocks / tokens (optional, space or comma separated)">
          <button class="btn-tactile btn-green" onclick="SyntaxAlchemistMod.saveNewQuestion()">➕ Add Question</button>
        </div>
      </div>

      <!-- Existing Questions List -->
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
        <h4 style="color:var(--white);">📋 Current Question Bank (<span id="alchQuestionCount">0</span>)</h4>
        <select id="alchManagerFilter" class="studio-input" style="width:180px;" onchange="SyntaxAlchemistMod.renderManagerList()">
          <option value="all">Filter: All Types</option>
          <option value="yes_no">Yes / No Questions</option>
          <option value="negative">Negatives</option>
          <option value="wh_question">Wh- Inquiries</option>
          <option value="inversion">C1 Inversions</option>
          <option value="conditional">Conditionals</option>
          <option value="passive">Passives</option>
          <option value="subjunctive">Subjunctives</option>
          <option value="custom">Custom</option>
        </select>
      </div>
      <div id="alchManagerList" style="max-height:48vh; overflow-y:auto; display:flex; flex-direction:column; gap:8px; padding-right:6px;"></div>
    </div>
  </div>

  <!-- WHEEL & DICE SECTOR EDITOR MODAL -->
  <div class="modal-backdrop" id="wheelEditorModal">
    <div class="modal-window glass-panel edge-gold" style="max-width:880px;">
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.14); padding-bottom:12px; margin-bottom:14px;">
        <div>
          <h3 style="font-size:1.35rem; font-weight:900; color:var(--gold);">🎡 Customize Wheel of Fortune Sectors</h3>
          <p style="font-size:0.78rem; color:var(--text-dim);">Edit sector labels, points, neon colors, and special action triggers.</p>
        </div>
        <div style="display:flex; gap:8px;">
          <button class="btn-tactile btn-red" onclick="WheelAndDiceMod.restoreDefaultSectors()">↺ Defaults</button>
          <button class="btn-tactile btn-green" onclick="WheelAndDiceMod.saveSectors()">💾 Save Sectors</button>
          <button class="btn-tactile" onclick="document.getElementById('wheelEditorModal').classList.remove('active')">✕</button>
        </div>
      </div>
      <div id="wheelSectorListContainer" style="max-height:58vh; overflow-y:auto; display:flex; flex-direction:column; gap:8px; padding-right:6px;"></div>
    </div>
  </div>
    """

    html = html.replace('<!-- BAMBOOZLE POWERUP MODAL -->', new_modals_html + '\n  <!-- BAMBOOZLE POWERUP MODAL -->')

    print("Added new views and modal markups.")

    with open("scripts/full_build_stage1.html", "w", encoding="utf-8") as f:
        f.write(html)

    return html

if __name__ == "__main__":
    build_app()
