#!/usr/bin/env python3
import re
import sys
import shutil

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Loaded index.html: {len(html)} bytes")

    # =========================================================================
    # 1. TRUE GPU & FRAME-RATE OPTIMIZATION
    # =========================================================================

    # 1a. Drop --blur-strength from 28px to 12px
    html = html.replace("--blur-strength: 28px;", "--blur-strength: 12px;")

    # 1b. Clean up .nebula-blob CSS and remove mix-blend-mode / unnecessary will-change
    html = re.sub(
        r'\.nebula-blob\s*\{\s*transform:\s*translateZ\(0\);\s*will-change:\s*transform;\s*\}',
        '.nebula-blob {\n      transform: translateZ(0);\n    }',
        html
    )
    html = html.replace(
        '.nebula-blob { position: absolute; border-radius: 50%; opacity: 0.38; filter: blur(48px); pointer-events: none; }',
        '.nebula-blob { position: absolute; border-radius: 50%; opacity: 0.28; filter: blur(32px); pointer-events: none; }'
    )

    # 1c. Ensure no will-change on static .glass-panel
    html = re.sub(
        r'\.glass-panel\s*\{[^}]*will-change:[^;]+;[^}]*\}',
        lambda m: m.group(0).replace('will-change: transform;', '').replace('will-change: transform, opacity;', ''),
        html
    )

    # 1d. Auto-pausing FXEngine starfield canvas when leaving viewLobby for active games
    old_fx_starfield_check = """    if (!now || now - lastStarFrame >= 32) {
      lastStarFrame = now || performance.now();
      sCtx.clearRect(0, 0, W, H);"""

    new_fx_starfield_paused = """    if (starfieldPaused) {
      if (hadStarfieldDrawn) {
        sCtx.clearRect(0, 0, W, H);
        hadStarfieldDrawn = false;
      }
    } else if (!now || now - lastStarFrame >= 32) {
      lastStarFrame = now || performance.now();
      hadStarfieldDrawn = true;
      sCtx.clearRect(0, 0, W, H);"""

    if old_fx_starfield_check in html:
        html = html.replace(old_fx_starfield_check, new_fx_starfield_paused)
        # Add starfieldPaused state and pauseStarfield / resumeStarfield methods to FXEngine
        html = html.replace(
            "let hadConfetti = false;\n  let lastStarFrame = 0;",
            "let hadConfetti = false;\n  let lastStarFrame = 0;\n  let starfieldPaused = false;\n  let hadStarfieldDrawn = true;\n  function pauseStarfield() { starfieldPaused = true; }\n  function resumeStarfield() { starfieldPaused = false; }"
        )
        html = html.replace(
            "return { burstConfetti, triggerErrorShake };",
            "return { burstConfetti, triggerErrorShake, pauseStarfield, resumeStarfield };"
        )
        print("Updated FXEngine with starfield pausing capability.")

    # In App.launchView: automatically pause FXEngine when launching active canvas games
    old_launch_view = """  function launchView(viewId) {
    if (viewId === "viewAttendance") {"""

    new_launch_view = """  function launchView(viewId) {
    // True GPU Optimization: Pause background starfield canvas whenever an active foreground game is running!
    const activeCanvasGames = ["viewMeteorDefense", "viewFootballArena", "viewRaidBoss", "viewTitanRaid", "viewWheelDice", "viewTicTacToe", "viewTurfWar", "viewHighRoller"];
    if (typeof FXEngine !== "undefined") {
      if (activeCanvasGames.includes(viewId)) {
        FXEngine.pauseStarfield();
      } else {
        FXEngine.resumeStarfield();
      }
    }

    if (viewId === "viewAttendance") {"""

    if old_launch_view in html and "activeCanvasGames" not in html:
        html = html.replace(old_launch_view, new_launch_view)
        print("Hooked view switching into FXEngine pause/resume.")

    # Also in App.showLobby: resume starfield
    old_show_lobby = "function showLobby() {"
    new_show_lobby = """function showLobby() {
    if (typeof FXEngine !== "undefined") FXEngine.resumeStarfield();"""
    if old_show_lobby in html and "resumeStarfield" not in html[html.find(old_show_lobby):html.find(old_show_lobby)+120]:
        html = html.replace(old_show_lobby, new_show_lobby, 1)
        print("Hooked showLobby into FXEngine resumeStarfield.")

    # =========================================================================
    # 2. SMARTBOARD GRID SCALING FOR ATTENDANCE HUB
    # =========================================================================

    old_att_card_css = ".att-row-card { display: grid; grid-template-columns: 180px 105px 125px 110px 1fr 200px 38px; gap: 10px; align-items: center; padding: 12px 16px; border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); transition: border-color 0.2s ease; }"
    new_att_card_css = """.att-row-card {
      display: grid;
      grid-template-columns: minmax(130px, 1.3fr) minmax(90px, 0.9fr) minmax(105px, 1fr) minmax(90px, 0.9fr) minmax(150px, 1.4fr) minmax(140px, 1.3fr) 36px;
      gap: 8px;
      align-items: center;
      padding: 10px 14px;
      border-radius: 16px;
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid rgba(255, 255, 255, 0.08);
      transition: border-color 0.2s ease;
    }
    body.projector-mode .att-row-card {
      grid-template-columns: minmax(140px, 1.3fr) minmax(95px, 0.9fr) minmax(110px, 1fr) minmax(95px, 0.9fr) minmax(160px, 1.5fr) minmax(150px, 1.3fr) 36px;
      gap: 10px;
      padding: 14px 18px;
      font-size: 0.95rem;
    }"""
    if old_att_card_css in html:
        html = html.replace(old_att_card_css, new_att_card_css)
        print("Updated .att-row-card with flexible minmax() fr columns for projector scaling.")

    # =========================================================================
    # 3. OFFLINE ARMOR FOR PYTHON PLAYGROUND & LOCAL SKULPT
    # =========================================================================

    # Include local script references in <head>
    local_skulpt_tags = """  <!-- Local Vendored Skulpt + Built-In Offline Python Engine -->
  <script src="js/skulpt.min.js"></script>
  <script src="js/skulpt-stdlib.js"></script>"""
    
    offline_marker = "<!-- 100% Offline Built-In Python Engine (Zero Network Dependencies) -->"
    if offline_marker in html:
        html = html.replace(offline_marker, local_skulpt_tags)
        print("Added local Skulpt script tags.")

    # =========================================================================
    # 4. SAVE MANAGER (CHROMIUM FILE SYSTEM ACCESS API + INDEXEDDB)
    # =========================================================================

    save_manager_js = """/* =========================================================================
   SAVEMANAGER: DIRECT AUTO-SAVE TO C:\\NimasArcadeSaveFiles (Chromium File System Access API + IndexedDB)
   Remembers directory handle permanently; silent direct write on Wrap Up Class.
   ========================================================================= */
const SaveManager = (function() {
  const DB_NAME = "NimasArcadeSaveDB";
  const STORE_NAME = "FolderHandles";
  const HANDLE_KEY = "saveDirectoryHandle";

  function getDB() {
    return new Promise((resolve, reject) => {
      const req = indexedDB.open(DB_NAME, 1);
      req.onupgradeneeded = (e) => {
        const db = e.target.result;
        if (!db.objectStoreNames.contains(STORE_NAME)) {
          db.createObjectStore(STORE_NAME);
        }
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
  }

  async function getStoredHandle() {
    try {
      const db = await getDB();
      return new Promise((resolve) => {
        const tx = db.transaction(STORE_NAME, "readonly");
        const store = tx.objectStore(STORE_NAME);
        const req = store.get(HANDLE_KEY);
        req.onsuccess = () => resolve(req.result || null);
        req.onerror = () => resolve(null);
      });
    } catch(e) {
      return null;
    }
  }

  async function saveHandle(handle) {
    try {
      const db = await getDB();
      return new Promise((resolve, reject) => {
        const tx = db.transaction(STORE_NAME, "readwrite");
        const store = tx.objectStore(STORE_NAME);
        const req = store.put(handle, HANDLE_KEY);
        req.onsuccess = () => resolve(true);
        req.onerror = () => reject(req.error);
      });
    } catch(e) {
      return false;
    }
  }

  async function autoSaveFiles(csvContent, csvFileName, jsonContent, jsonFileName) {
    let savedToFolder = false;
    let targetFolderName = "C:\\\\NimasArcadeSaveFiles";

    // 1. Try Chromium File System Access API with stored handle
    if (typeof window.showDirectoryPicker === "function") {
      try {
        let dirHandle = await getStoredHandle();
        let needsPrompt = false;

        if (dirHandle) {
          const perm = await dirHandle.queryPermission({ mode: "readwrite" });
          if (perm !== "granted") {
            const reqPerm = await dirHandle.requestPermission({ mode: "readwrite" });
            if (reqPerm !== "granted") needsPrompt = true;
          }
        } else {
          needsPrompt = true;
        }

        if (needsPrompt) {
          dirHandle = await window.showDirectoryPicker({
            id: "NimasArcadeSaveFiles",
            mode: "readwrite",
            startIn: "documents"
          });
          if (dirHandle) {
            await saveHandle(dirHandle);
          }
        }

        if (dirHandle) {
          targetFolderName = dirHandle.name;

          // Write CSV
          const csvFile = await dirHandle.getFileHandle(csvFileName, { create: true });
          const csvWriter = await csvFile.createWritable();
          await csvWriter.write(csvContent);
          await csvWriter.close();

          // Write JSON
          const jsonFile = await dirHandle.getFileHandle(jsonFileName, { create: true });
          const jsonWriter = await jsonFile.createWritable();
          await jsonWriter.write(jsonContent);
          await jsonWriter.close();

          savedToFolder = true;
        }
      } catch (err) {
        console.warn("Direct folder save aborted or not permitted, falling back to download:", err);
      }
    }

    // 2. Graceful Fallback if folder picker was aborted or not supported
    if (!savedToFolder) {
      downloadBlob(csvContent, csvFileName, "text/csv;charset=utf-8;");
      setTimeout(() => {
        downloadBlob(jsonContent, jsonFileName, "application/json;charset=utf-8;");
      }, 350);
    }

    return {
      success: true,
      savedToFolder,
      folderName: targetFolderName,
      csvFileName,
      jsonFileName
    };
  }

  function downloadBlob(content, filename, type) {
    const blob = new Blob([content], { type });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => {
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    }, 500);
  }

  return { autoSaveFiles, getStoredHandle };
})();
window.SaveManager = SaveManager;
"""

    if "const SaveManager = (function()" not in html:
        idx_app = html.find("const App = (function()")
        if idx_app != -1:
            html = html[:idx_app] + save_manager_js + "\n" + html[idx_app:]
            print("Injected SaveManager before App.")

    # =========================================================================
    # 5. SAFE TWO-TIER RESET (MATCH RESET VS. FACTORY WIPE) & CEREMONY
    # =========================================================================

    # In top header: change Reset button to Reset Match & Add Wrap Up Class button
    old_header_btns = """        <button class="btn-tactile btn-red" id="btnResetApp" onclick="App.resetAll()" title="Reset the whole app: scores, settings, saved data, attendance and duel arena cleanly">↺ Reset</button>"""
    new_header_btns = """        <button class="btn-tactile btn-gold" id="btnWrapUpClass" onclick="App.triggerWrapUpCeremony()" title="🏁 Announce Winning Squad of the Day, Student MVPs, and auto-save records">🏁 Wrap Up Class</button>
        <button class="btn-tactile btn-red" id="btnResetMatch" onclick="App.confirmMatchReset()" title="🔄 Reset Match: Zero scores and clear game boards without losing rosters or questions">↺ Reset Match</button>"""

    if old_header_btns in html:
        html = html.replace(old_header_btns, new_header_btns)
        print("Updated top header bar with Wrap Up Class and Reset Match buttons.")

    # In Attendance view header: add Wrap Up Class button
    old_att_hdr = """            <button class="btn-tactile btn-red" onclick="AttendanceMod.clearRoster()">🗑️ Clear Rosters</button>"""
    new_att_hdr = """            <button class="btn-tactile btn-gold" onclick="App.triggerWrapUpCeremony()">🏁 Wrap Up Class &amp; Auto-Save</button>
            <button class="btn-tactile btn-red" onclick="AttendanceMod.clearRoster()">🗑️ Clear Rosters</button>"""
    if old_att_hdr in html:
        html = html.replace(old_att_hdr, new_att_hdr)
        print("Added Wrap Up Class button in Attendance Hub.")

    # Add Modals HTML: #wrapUpCeremonyModal and #matchResetModal
    ceremony_and_reset_modals = """
  <!-- END-OF-CLASS CEREMONY PODIUM MODAL -->
  <div class="modal-backdrop" id="wrapUpCeremonyModal">
    <div class="modal-window glass-panel edge-gold" style="max-width:820px; text-align:center; padding:32px;">
      <div style="font-size:3rem; margin-bottom:8px;">🏆</div>
      <h2 style="font-size:2rem; font-weight:900; color:var(--gold); margin-bottom:6px;">End-of-Class Ceremony · Victory Podium</h2>
      <p style="color:var(--text-dim); font-size:0.9rem; margin-bottom:24px;">Celebrating today's championship squad, student MVPs, and archiving session data.</p>

      <!-- Winning Squad Champion Card -->
      <div id="podiumWinningSquadCard" style="margin-bottom:24px; padding:18px 24px; border-radius:20px; background:linear-gradient(135deg, rgba(255,217,102,0.15) 0%, rgba(255,42,133,0.15) 100%); border:2px solid var(--gold); box-shadow:0 0 30px rgba(255,217,102,0.3);">
        <!-- Filled dynamically -->
      </div>

      <!-- Top 3 Student MVPs Podium Grid -->
      <h4 style="color:var(--neon-cyan); margin-bottom:12px; font-size:1.1rem; text-transform:uppercase; letter-spacing:1px;">⭐ Student MVPs of the Day (Attendance &amp; Merits)</h4>
      <div id="podiumStudentMVPGrid" style="display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; align-items:end; margin-bottom:24px;">
        <!-- Filled dynamically -->
      </div>

      <!-- Auto-Save Status Container -->
      <div id="wrapUpAutoSaveStatus" style="margin-bottom:20px; padding:14px; border-radius:14px; background:rgba(0,240,255,0.06); border:1.5px solid var(--neon-cyan); text-align:left; font-size:0.86rem;">
        <!-- Auto save progress / confirmation filled dynamically -->
      </div>

      <div style="display:flex; justify-content:center; gap:12px; flex-wrap:wrap;">
        <button class="btn-tactile btn-green" onclick="App.exportAttendanceCSV()">📥 Download Attendance.csv</button>
        <button class="btn-tactile btn-cyan" onclick="App.exportSessionJSON()">📥 Download ProfileBackup.json</button>
        <button class="btn-tactile btn-gold" onclick="App.triggerWrapUpCeremony(true)">🔄 Re-Save Files</button>
        <button class="btn-tactile btn-red" onclick="document.getElementById('wrapUpCeremonyModal').classList.remove('active')">✕ Close Ceremony</button>
      </div>
    </div>
  </div>

  <!-- SAFE TWO-TIER RESET CONFIRMATION MODAL -->
  <div class="modal-backdrop" id="matchResetModal">
    <div class="modal-window glass-panel edge-red" style="max-width:540px; text-align:center; padding:28px;">
      <div style="font-size:2.6rem; margin-bottom:8px;">🔄</div>
      <h3 style="font-size:1.5rem; font-weight:900; color:var(--red); margin-bottom:8px;">Reset Current Match?</h3>
      <p style="color:var(--text-dim); font-size:0.86rem; margin-bottom:16px;">
        This resets Team 1–4 scores, active turns, streak combos, and clears game boards (Bamboozle, Football, Meteor Defense, Tic-Tac-Toe) for your next match.
      </p>
      <div style="padding:12px; border-radius:12px; background:rgba(76,255,76,0.08); border:1px solid var(--green); color:#b0ffb0; font-size:0.82rem; margin-bottom:20px;">
        🛡️ <strong>SAFE RESET:</strong> Your student attendance rosters, custom question banks, vocabulary decks, and profile settings are <strong>100% PRESERVED</strong>.
      </div>
      <div style="display:flex; justify-content:center; gap:10px; flex-wrap:wrap;">
        <button class="btn-tactile btn-green" style="padding:12px 20px; font-weight:800;" onclick="App.resetMatch()">🔄 Reset Match (Keep Rosters &amp; Qs)</button>
        <button class="btn-tactile btn-red" style="padding:12px 18px;" onclick="document.getElementById('matchResetModal').classList.remove('active'); App.openStudio('backup');">⚙️ Factory Wipe Options...</button>
        <button class="btn-tactile" onclick="document.getElementById('matchResetModal').classList.remove('active')">Cancel</button>
      </div>
    </div>
  </div>
"""
    if 'id="wrapUpCeremonyModal"' not in html:
        idx_modals = html.find("<!-- STUDIO MODAL -->")
        if idx_modals != -1:
            html = html[:idx_modals] + ceremony_and_reset_modals + "\n  " + html[idx_modals:]
            print("Injected wrapUpCeremonyModal and matchResetModal.")

    # Update App methods for resetMatch, confirmMatchReset, triggerWrapUpCeremony, exportAttendanceCSV, exportSessionJSON
    app_extensions = """
  // SAFE TWO-TIER RESET: Reset current match without wiping rosters or questions
  function confirmMatchReset() {
    SoundEngine.chirp();
    document.getElementById("matchResetModal")?.classList.add("active");
  }

  function resetMatch() {
    SoundEngine.powerup();
    // 1. Zero all squad scores and combos
    Object.keys(state.teams).forEach(id => {
      state.teams[id].score = 0;
    });
    state.comboStreak = 0;
    state.activeTeam = 1;
    state.activePerks = { 1: [], 2: [], 3: [], 4: [] };

    // 2. Reset active boards in loaded modules
    if (typeof BamboozleMod !== "undefined" && typeof BamboozleMod.init === "function") {
      BamboozleMod.init();
    }
    if (typeof FootballArenaMod !== "undefined" && typeof FootballArenaMod.resetMatch === "function") {
      FootballArenaMod.resetMatch();
    }
    if (typeof MeteorDefenseMod !== "undefined" && typeof MeteorDefenseMod.startWave === "function") {
      MeteorDefenseMod.startWave();
    }
    if (typeof TicTacToeMod !== "undefined" && typeof TicTacToeMod.resetBoard === "function") {
      TicTacToeMod.resetBoard();
    }

    saveState();
    updateScoreUI();
    document.getElementById("matchResetModal")?.classList.remove("active");
    showToast("🔄 Match Reset Complete! Scores cleared · Rosters & questions preserved.");
  }

  // WRAP UP CLASS CEREMONY & DIRECT AUTO-SAVE TO C:\\NimasArcadeSaveFiles
  async function triggerWrapUpCeremony(forceResave = false) {
    SoundEngine.fanfare();
    if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();

    // 1. Determine Winning Squad of the Day
    const teamEntries = Object.entries(state.teams).map(([id, t]) => ({ id, name: t.name, score: t.score, emoji: t.emoji || "🛡️" }));
    teamEntries.sort((a, b) => b.score - a.score);
    const winner = teamEntries[0] || { id: "1", name: "Team 1", score: 0, emoji: "🛡️" };

    const winCard = document.getElementById("podiumWinningSquadCard");
    if (winCard) {
      winCard.innerHTML = `
        <div style="font-size:0.85rem; font-weight:800; color:var(--gold); text-transform:uppercase; letter-spacing:1px; margin-bottom:4px;">👑 CHAMPION SQUAD OF THE DAY</div>
        <div style="font-size:2rem; font-weight:900; color:#fff; text-shadow:0 0 20px var(--gold);">
          ${winner.emoji} ${escapeHtml(winner.name.toUpperCase())}
        </div>
        <div style="font-size:1.3rem; font-weight:800; color:var(--gold); margin-top:4px;">
          ${winner.score} POINTS
        </div>
        <div style="display:flex; justify-content:center; gap:16px; margin-top:12px; font-size:0.85rem; color:var(--text-dim); flex-wrap:wrap;">
          ${teamEntries.map((t, rank) => `
            <span>${rank === 0 ? "🥇" : (rank === 1 ? "🥈" : (rank === 2 ? "🥉" : "4th"))} ${escapeHtml(t.name)}: <strong>${t.score} pts</strong></span>
          `).join(" · ")}
        </div>
      `;
    }

    // 2. Determine Top 3 Student MVPs from Attendance & Behavior Hub
    let roster = [];
    if (typeof AttendanceMod !== "undefined" && typeof AttendanceMod.getRoster === "function") {
      roster = AttendanceMod.getRoster();
    } else {
      try {
        roster = JSON.parse(localStorage.getItem("nexus_attendance_roster_v4")) || [];
      } catch (e) { roster = []; }
    }

    const students = roster.map(s => {
      const positiveMerits = (s.merits || 0) * 5;
      const negativeDocks = (s.docks || 0) * 2;
      const netPoints = (s.score || 0) + positiveMerits - negativeDocks;
      return { ...s, netPoints };
    });

    students.sort((a, b) => b.netPoints - a.netPoints);
    const top3 = students.slice(0, 3);

    const mvpGrid = document.getElementById("podiumStudentMVPGrid");
    if (mvpGrid) {
      if (!top3.length) {
        mvpGrid.innerHTML = `<div style="grid-column:1/-1; color:var(--text-dim); padding:16px;">No student records found in Attendance Hub for today.</div>`;
      } else {
        const medals = ["🥇", "🥈", "🥉"];
        const borders = ["var(--gold)", "var(--neon-cyan)", "var(--neon-pink)"];
        mvpGrid.innerHTML = top3.map((st, i) => `
          <div style="padding:16px; border-radius:16px; background:rgba(255,255,255,0.04); border:2px solid ${borders[i]};">
            <div style="font-size:2rem; margin-bottom:4px;">${medals[i]}</div>
            <div style="font-weight:900; font-size:1.1rem; color:#fff;">${escapeHtml(st.name || "Student")}</div>
            <div style="font-size:0.78rem; color:var(--text-dim);">Squad ${st.squad || 1} · ${st.status || "Present"}</div>
            <div style="margin-top:6px; font-weight:800; color:${borders[i]}; font-size:1rem;">
              ⭐ ${st.netPoints} pts
            </div>
            <div style="font-size:0.75rem; color:#b0ffb0; margin-top:2px;">
              +${(st.merits || 0) * 5} merits / -${(st.docks || 0) * 2} docks
            </div>
          </div>
        `).join("");
      }
    }

    // 3. Open Modal
    document.getElementById("wrapUpCeremonyModal")?.classList.add("active");

    // 4. Direct Auto-Save to C:\\NimasArcadeSaveFiles
    const statusEl = document.getElementById("wrapUpAutoSaveStatus");
    if (statusEl) {
      statusEl.innerHTML = `<span style="color:var(--neon-cyan);">⏳ Preparing session archives for auto-save...</span>`;
    }

    const todayStr = new Date().toISOString().split("T")[0];
    const activeProfileName = (typeof ProfileManager !== "undefined" && ProfileManager.getActiveProfile) ? ProfileManager.getActiveProfile().name.replace(/[^a-zA-Z0-9_-]/g, "_") : "ClassSession";
    const csvFileName = `${todayStr}_${activeProfileName}_Attendance.csv`;
    const jsonFileName = `${todayStr}_${activeProfileName}_ProfileBackup.json`;

    const csvContent = generateAttendanceCSVContent(roster);
    const jsonContent = JSON.stringify(state, null, 2);

    try {
      const res = await SaveManager.autoSaveFiles(csvContent, csvFileName, jsonContent, jsonFileName);
      if (statusEl) {
        if (res.savedToFolder) {
          statusEl.innerHTML = `
            <div style="color:#b0ffb0; font-weight:800; margin-bottom:4px;">
              ✅ DIRECT AUTO-SAVE TO C:\\NimasArcadeSaveFiles COMPLETE!
            </div>
            <div style="color:var(--text-dim); font-size:0.8rem;">
              Saved: <code>${res.csvFileName}</code> &amp; <code>${res.jsonFileName}</code> into folder <strong>${escapeHtml(res.folderName)}</strong>.
            </div>
          `;
        } else {
          statusEl.innerHTML = `
            <div style="color:var(--gold); font-weight:800; margin-bottom:4px;">
              📥 SESSION FILES DOWNLOADED
            </div>
            <div style="color:var(--text-dim); font-size:0.8rem;">
              Saved <code>${csvFileName}</code> &amp; <code>${jsonFileName}</code> to your browser downloads folder.
            </div>
          `;
        }
      }
    } catch (err) {
      if (statusEl) {
        statusEl.innerHTML = `<span style="color:var(--red);">⚠️ Auto-save notice: ${escapeHtml(err.message)}</span>`;
      }
    }
  }

  function generateAttendanceCSVContent(roster) {
    const headers = ["Student Name", "Status", "Squad", "Total Points", "Positive Merits (+5)", "Disciplinary Docks (-2)", "Session Notes", "Archived Timestamp"];
    const rows = roster.map(s => [
      `"${(s.name || "").replace(/"/g, '""')}"`,
      `"${s.status || "present"}"`,
      `"Squad ${s.squad || 1}"`,
      s.score || 0,
      s.merits || 0,
      s.docks || 0,
      `"${(s.note || "").replace(/"/g, '""')}"`,
      `"${new Date().toLocaleString()}"`
    ]);
    return [headers.join(","), ...rows.map(r => r.join(","))].join("\\n");
  }

  function exportAttendanceCSV() {
    let roster = [];
    if (typeof AttendanceMod !== "undefined" && typeof AttendanceMod.getRoster === "function") {
      roster = AttendanceMod.getRoster();
    } else {
      try { roster = JSON.parse(localStorage.getItem("nexus_attendance_roster_v4")) || []; } catch(e){}
    }
    const todayStr = new Date().toISOString().split("T")[0];
    const content = generateAttendanceCSVContent(roster);
    const blob = new Blob([content], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${todayStr}_Attendance.csv`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  }

  function exportSessionJSON() {
    const todayStr = new Date().toISOString().split("T")[0];
    const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${todayStr}_ProfileBackup.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  }
"""

    # Inject app_extensions inside App module before its return statement
    idx_app_return = html.find("  return { init, state, loadState, saveState")
    if idx_app_return != -1:
        html = html[:idx_app_return] + app_extensions + "\n" + html[idx_app_return:]
        # Update App return signature to export new methods
        html = html.replace(
            "return { init, state, loadState, saveState",
            "return { init, state, loadState, saveState, confirmMatchReset, resetMatch, triggerWrapUpCeremony, exportAttendanceCSV, exportSessionJSON"
        )
        print("Extended App with resetMatch, confirmMatchReset, triggerWrapUpCeremony, exportAttendanceCSV, exportSessionJSON.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
    shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
    print("Files updated and synced successfully.")

if __name__ == "__main__":
    main()
