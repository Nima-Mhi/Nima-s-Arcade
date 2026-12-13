#!/usr/bin/env python3
import sys
import shutil

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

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
    updateScoreboardDOM();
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

    old_return_block = "return { exportSingleHTML, state, loadState, saveState, getFilteredArenaPool, setDomainFilter, toggleFocusMode, toggleProjectorMode, showToast, pushHistory, undoLastAction, applyConfigToDOM, renderLobbyCards, syncLobbyCards, spinHotSeat, updateScoreboardDOM, adjustScore, customScorePrompt, transferPoints, switchTurn, launchView, goLobby, toggleGodDeck, renderTeamModalInputs, openTeamModal, saveTeamModal, openStudio, closeStudio, resetAll, runSceneTransition, triggerCorrectConfetti };"
    
    new_return_block = "return { exportSingleHTML, state, loadState, saveState, getFilteredArenaPool, setDomainFilter, toggleFocusMode, toggleProjectorMode, showToast, pushHistory, undoLastAction, applyConfigToDOM, renderLobbyCards, syncLobbyCards, spinHotSeat, updateScoreboardDOM, adjustScore, customScorePrompt, transferPoints, switchTurn, launchView, goLobby, toggleGodDeck, renderTeamModalInputs, openTeamModal, saveTeamModal, openStudio, closeStudio, resetAll, runSceneTransition, triggerCorrectConfetti, confirmMatchReset, resetMatch, triggerWrapUpCeremony, exportAttendanceCSV, exportSessionJSON };"

    if old_return_block in html:
        html = html.replace(old_return_block, app_extensions + "\n  " + new_return_block)
        print("Successfully injected app_extensions into App module.")
    else:
        print("Error: Could not find old_return_block in html!")
        sys.exit(1)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
    shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
    print("Files synced.")

if __name__ == "__main__":
    main()
