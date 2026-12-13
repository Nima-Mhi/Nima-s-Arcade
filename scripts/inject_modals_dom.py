#!/usr/bin/env python3
import sys
import shutil

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    modals_html = """
  <!-- END-OF-CLASS CEREMONY PODIUM MODAL -->
  <div class="modal-backdrop" id="wrapUpCeremonyModal" style="z-index: 3500 !important;">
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
  <div class="modal-backdrop" id="matchResetModal" style="z-index: 3500 !important;">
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

    anchor = '<div class="modal-backdrop" id="studioModal">'
    idx = html.find(anchor)
    if idx == -1:
        print("Error: Could not find studioModal anchor!")
        sys.exit(1)

    html = html[:idx] + modals_html + "\n  " + html[idx:]
    print("Injected wrapUpCeremonyModal and matchResetModal before studioModal.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
    shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
    print("Files synced.")

if __name__ == "__main__":
    main()
