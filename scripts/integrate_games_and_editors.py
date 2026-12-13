#!/usr/bin/env python3
import json
import re
import sys

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Original index.html size: {len(html)}")

    # 1. Update viewMeteorDefense header with Edit Comets button
    old_meteor_header = """        <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
          <span class="perk-badge" id="meteorStreakBadge">🔥 Streak: 0</span>
          <span class="perk-badge" id="meteorShieldBadge" style="border-color:var(--neon-cyan); color:var(--neon-cyan);">🛡️ Shield: 100%</span>
          <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.triggerEMP()">💣 EMP Bomb</button>
          <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.startWave()">🔄 Restart Wave</button>
        </div>"""

    new_meteor_header = """        <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
          <span class="perk-badge" id="meteorStreakBadge">🔥 Streak: 0</span>
          <span class="perk-badge" id="meteorShieldBadge" style="border-color:var(--neon-cyan); color:var(--neon-cyan);">🛡️ Shield: 100%</span>
          <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.openEditor()">✏️ Edit Comets &amp; Targets</button>
          <button class="btn-tactile btn-cyan" onclick="MeteorDefenseMod.cyclePreset()">📚 Cycle Preset</button>
          <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.triggerEMP()">💣 EMP Bomb</button>
          <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.startWave()">🔄 Restart Wave</button>
        </div>"""

    if old_meteor_header in html:
        html = html.replace(old_meteor_header, new_meteor_header)
        print("Updated viewMeteorDefense header.")
    else:
        print("Warning: old_meteor_header not exact match, doing regex replacement...")
        html = re.sub(
            r'<span class="perk-badge" id="meteorStreakBadge">.*?<button class="btn-tactile btn-red" onclick="MeteorDefenseMod\.startWave\(\)">🔄 Restart Wave</button>',
            """<span class="perk-badge" id="meteorStreakBadge">🔥 Streak: 0</span>
          <span class="perk-badge" id="meteorShieldBadge" style="border-color:var(--neon-cyan); color:var(--neon-cyan);">🛡️ Shield: 100%</span>
          <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.openEditor()">✏️ Edit Comets &amp; Targets</button>
          <button class="btn-tactile btn-cyan" onclick="MeteorDefenseMod.cyclePreset()">📚 Cycle Preset</button>
          <button class="btn-tactile btn-gold" onclick="MeteorDefenseMod.triggerEMP()">💣 EMP Bomb</button>
          <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.startWave()">🔄 Restart Wave</button>""",
            html,
            flags=re.DOTALL
        )

    # 2. Add Tic-Tac-Toe and Football Arena view sections to the HTML DOM right after viewMeteorDefense
    old_meteor_sec_end = """    </section>

    <!-- MOUNT FOR MODULAR GAME PLUGINS -->
    <div id="modularPluginViewsMount"></div>"""

    # We insert viewTicTacToe and viewFootballArena DOM
    with open("public/assets/aistudio/Paste_October_24__2026_-_1_48PM_127da879", "r", encoding="utf-8") as f_asset:
        asset_text = f_asset.read()

    # Extract TicTacToeHTML and FootballArenaHTML content from asset
    ttt_html_match = re.search(r'const TicTacToeHTML = `(.*?)`;', asset_text, re.DOTALL)
    fb_html_match = re.search(r'const FootballArenaHTML = `(.*?)`;', asset_text, re.DOTALL)

    if not ttt_html_match or not fb_html_match:
        print("Error: Could not extract game HTML from attachment!")
        sys.exit(1)

    ttt_html = ttt_html_match.group(1).strip()
    fb_html = fb_html_match.group(1).strip()

    # Add Edit button to TicTacToe header
    ttt_html_enhanced = ttt_html.replace(
        '<button class="btn-tactile" onclick="TicTacToeMod.undoMove()" id="btnTttUndo" disabled>↩️ Undo Tile</button>',
        '<button class="btn-tactile btn-gold" onclick="TicTacToeMod.openEditor()">✏️ Customize Rules &amp; Perks</button>\n          <button class="btn-tactile" onclick="TicTacToeMod.undoMove()" id="btnTttUndo" disabled>↩️ Undo Tile</button>'
    )

    # Add Edit button to Football command deck
    fb_html_enhanced = fb_html.replace(
        '<button class="btn-tactile btn-red" style="padding:9px 12px; font-size:0.8rem;" onclick="FootballArenaMod.resetMatch()">↺ Reset</button>',
        '<button class="btn-tactile btn-gold" style="padding:9px 12px; font-size:0.8rem;" onclick="FootballArenaMod.openEditor()">✏️ Customize Arena &amp; Kits</button>\n              <button class="btn-tactile btn-red" style="padding:9px 12px; font-size:0.8rem;" onclick="FootballArenaMod.resetMatch()">↺ Reset</button>'
    )

    new_sections = f"""    </section>

    <!-- GAME 13: GALACTIC TIC-TAC-TOE -->
    <section id="viewTicTacToe" class="view-section">
      {ttt_html_enhanced}
    </section>

    <!-- GAME 14: GALACTIC STRIKER FOOTBALL -->
    <section id="viewFootballArena" class="view-section">
      {fb_html_enhanced}
    </section>

    <!-- MOUNT FOR MODULAR GAME PLUGINS -->
    <div id="modularPluginViewsMount"></div>"""

    if old_meteor_sec_end in html:
        html = html.replace(old_meteor_sec_end, new_sections)
        print("Injected viewTicTacToe and viewFootballArena sections into DOM.")
    else:
        print("Notice: searching for viewMeteorDefense closing tag...")
        html = re.sub(
            r'(<section id="viewMeteorDefense".*?</section>)\s*(<!-- MOUNT FOR MODULAR GAME PLUGINS -->)',
            r'\1\n\n    <!-- GAME 13: GALACTIC TIC-TAC-TOE -->\n    <section id="viewTicTacToe" class="view-section">\n' + ttt_html_enhanced + '\n    </section>\n\n    <!-- GAME 14: GALACTIC STRIKER FOOTBALL -->\n    <section id="viewFootballArena" class="view-section">\n' + fb_html_enhanced + '\n    </section>\n\n    \\2',
            html,
            flags=re.DOTALL
        )

    # 3. Add Customizer Modals into the DOM before </body>
    modals_html = """
  <!-- ============================================================== -->
  <!-- MODAL: GALACTIC METEOR DEFENSE CUSTOMIZER & WAVE EDITOR         -->
  <!-- ============================================================== -->
  <div class="modal-backdrop" id="meteorEditorModal">
    <div class="modal-window glass-panel edge-gold" style="max-width:960px; max-height:90vh; display:flex; flex-direction:column;">
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.12); padding-bottom:12px; margin-bottom:14px;">
        <div>
          <h2 style="font-size:1.4rem; font-weight:900; color:var(--gold);">☄️ Meteor Defense · Customizer &amp; Wave Editor</h2>
          <p style="font-size:0.8rem; color:var(--text-dim);">Customize vocabulary comets, Python coding challenges, multiple-choice options, speed, and planetary shield HP.</p>
        </div>
        <button class="btn-tactile btn-red" onclick="MeteorDefenseMod.closeEditor()">✕ Close</button>
      </div>

      <div style="display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-bottom:14px; background:rgba(255,255,255,0.03); padding:10px 14px; border-radius:16px;">
        <label style="font-size:0.82rem; font-weight:800; color:var(--neon-cyan);">⚡ Comet Speed:
          <select id="meteorSpeedSelect" class="status-select" style="margin-left:6px;">
            <option value="0.45">Gentle (0.45x)</option>
            <option value="0.75" selected>Standard Orbit (0.75x)</option>
            <option value="1.20">Fast (1.20x)</option>
            <option value="1.80">Warp Speed (1.80x)</option>
          </select>
        </label>
        <label style="font-size:0.82rem; font-weight:800; color:var(--green); margin-left:12px;">🛡️ Starting Shield:
          <select id="meteorShieldSelect" class="status-select" style="margin-left:6px;">
            <option value="50">50% Shield</option>
            <option value="100" selected>100% Shield</option>
            <option value="150">150% Overcharged Shield</option>
          </select>
        </label>
        <div style="margin-left:auto; display:flex; gap:8px;">
          <button class="btn-tactile btn-cyan" style="padding:6px 12px; font-size:0.78rem;" onclick="MeteorDefenseMod.loadPreset('c1_vocab')">📚 Preset: C1 Vocab</button>
          <button class="btn-tactile btn-cyan" style="padding:6px 12px; font-size:0.78rem;" onclick="MeteorDefenseMod.loadPreset('python')">🐍 Preset: Python</button>
          <button class="btn-tactile btn-cyan" style="padding:6px 12px; font-size:0.78rem;" onclick="MeteorDefenseMod.loadPreset('idioms')">🗣️ Preset: Idioms</button>
          <button class="btn-tactile btn-green" style="padding:6px 12px; font-size:0.78rem;" onclick="MeteorDefenseMod.addBlankTarget()">+ Add Comet</button>
        </div>
      </div>

      <div id="meteorEditorTargetList" style="flex:1; overflow-y:auto; padding-right:8px; display:flex; flex-direction:column; gap:12px; max-height:50vh;"></div>

      <div style="margin-top:14px; padding-top:12px; border-top:1px solid rgba(255,255,255,0.12); display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
        <div style="display:flex; gap:8px;">
          <button class="btn-tactile" style="font-size:0.8rem;" onclick="MeteorDefenseMod.toggleBulkImportBox()">📋 Bulk Paste / JSON</button>
          <button class="btn-tactile" style="font-size:0.8rem;" onclick="MeteorDefenseMod.exportTargetsJSON()">💾 Export JSON</button>
          <button class="btn-tactile btn-red" style="font-size:0.8rem;" onclick="MeteorDefenseMod.restoreDefaultTargets()">↺ Reset Defaults</button>
        </div>
        <div style="display:flex; gap:10px;">
          <button class="btn-tactile" onclick="MeteorDefenseMod.closeEditor()">Cancel</button>
          <button class="btn-tactile btn-gold" style="font-size:0.95rem; padding:10px 24px;" onclick="MeteorDefenseMod.saveEditorTargets()">💾 Save &amp; Deploy Wave</button>
        </div>
      </div>

      <div id="meteorBulkBox" style="display:none; margin-top:12px; padding:12px; border-radius:14px; background:rgba(0,0,0,0.5); border:1px solid var(--neon-cyan);">
        <p style="font-size:0.78rem; color:var(--text-dim); margin-bottom:6px;">Paste JSON array of objects: <code>[{"target":"WORD","prompt":"Question?","options":["A","B","C","D"],"correct":0}]</code></p>
        <textarea id="meteorBulkTextarea" style="width:100%; height:90px; background:#040818; color:#00f0ff; border:1px solid #1a2850; border-radius:8px; font-family:'Fira Code',monospace; font-size:0.8rem; padding:8px;"></textarea>
        <div style="margin-top:6px; display:flex; justify-content:flex-end; gap:8px;">
          <button class="btn-tactile btn-cyan" style="padding:6px 14px; font-size:0.8rem;" onclick="MeteorDefenseMod.applyBulkJSON()">Apply JSON</button>
        </div>
      </div>
    </div>
  </div>

  <!-- ============================================================== -->
  <!-- MODAL: CYBER CODEBREAKER PUZZLE & CIPHER EDITOR                 -->
  <!-- ============================================================== -->
  <div class="modal-backdrop" id="codebreakerEditorModal">
    <div class="modal-window glass-panel edge-cyan" style="max-width:920px; max-height:88vh; display:flex; flex-direction:column;">
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.12); padding-bottom:12px; margin-bottom:14px;">
        <div>
          <h2 style="font-size:1.35rem; font-weight:900; color:var(--neon-cyan);">💻 Cyber Codebreaker · Cipher &amp; Glitch Editor</h2>
          <p style="font-size:0.78rem; color:var(--text-dim);">Customize terminal anagrams, glitch code snippets, hints, and multiple-choice options.</p>
        </div>
        <button class="btn-tactile btn-red" onclick="document.getElementById('codebreakerEditorModal').classList.remove('active')">✕ Close</button>
      </div>

      <div id="codebreakerEditorList" style="flex:1; overflow-y:auto; padding-right:8px; display:flex; flex-direction:column; gap:12px; max-height:54vh;"></div>

      <div style="margin-top:14px; padding-top:12px; border-top:1px solid rgba(255,255,255,0.12); display:flex; justify-content:space-between; align-items:center;">
        <button class="btn-tactile btn-cyan" onclick="CyberCodebreakerMod.addBlankPuzzle()">+ Add Puzzle</button>
        <div style="display:flex; gap:10px;">
          <button class="btn-tactile" onclick="document.getElementById('codebreakerEditorModal').classList.remove('active')">Cancel</button>
          <button class="btn-tactile btn-green" onclick="CyberCodebreakerMod.saveEditorPuzzles()">💾 Save Puzzles</button>
        </div>
      </div>
    </div>
  </div>

  <!-- ============================================================== -->
  <!-- MODAL: TIC-TAC-TOE CUSTOMIZER & RULES EDITOR                    -->
  <!-- ============================================================== -->
  <div class="modal-backdrop" id="tttEditorModal">
    <div class="modal-window glass-panel edge-pink" style="max-width:840px; max-height:88vh; display:flex; flex-direction:column;">
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.12); padding-bottom:12px; margin-bottom:14px;">
        <div>
          <h2 style="font-size:1.35rem; font-weight:900; color:var(--neon-pink);">❌ Galactic Tic-Tac-Toe · Rules &amp; Customizer</h2>
          <p style="font-size:0.78rem; color:var(--text-dim);">Customize game modes, power-block perks, point rewards, and classroom prompt phrases.</p>
        </div>
        <button class="btn-tactile btn-red" onclick="document.getElementById('tttEditorModal').classList.remove('active')">✕ Close</button>
      </div>

      <div style="display:flex; flex-direction:column; gap:14px; overflow-y:auto; max-height:55vh; padding-right:6px;">
        <div class="glass-panel" style="padding:14px; border-color:var(--neon-cyan);">
          <h4 style="font-size:0.95rem; font-weight:800; color:var(--neon-cyan); margin-bottom:8px;">🏆 Default Game Rule Mode</h4>
          <select id="tttConfigModeSelect" class="status-select" style="width:100%; font-size:0.9rem;">
            <option value="classic">Classic 3-in-a-Row</option>
            <option value="infinity">Infinity 3-Marks (No Draws! Oldest tile fades and clears)</option>
            <option value="power">Mystery Power-Blocks (Secret bonus tiles)</option>
          </select>
        </div>

        <div class="glass-panel" style="padding:14px; border-color:var(--gold);">
          <h4 style="font-size:0.95rem; font-weight:800; color:var(--gold); margin-bottom:8px;">🎁 Mystery Power-Block Perk Values</h4>
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div>
              <label style="font-size:0.78rem; color:var(--text-dim);">Gift Bonus (Pts):</label>
              <input type="number" id="tttPerkGiftPts" class="studio-input" value="15" style="margin-top:4px;">
            </div>
            <div>
              <label style="font-size:0.78rem; color:var(--text-dim);">Double Turn Bonus (Pts):</label>
              <input type="number" id="tttPerkDoubleTurnPts" class="studio-input" value="5" style="margin-top:4px;">
            </div>
            <div>
              <label style="font-size:0.78rem; color:var(--text-dim);">Pirate Steal (Pts):</label>
              <input type="number" id="tttPerkStealPts" class="studio-input" value="10" style="margin-top:4px;">
            </div>
          </div>
        </div>

        <div class="glass-panel" style="padding:14px; border-color:var(--green);">
          <h4 style="font-size:0.95rem; font-weight:800; color:var(--green); margin-bottom:8px;">🗣️ Custom Oral Classroom Phrases</h4>
          <textarea id="tttCustomPhrases" class="studio-input" style="height:90px; width:100%; line-height:1.5;" placeholder="One phrase per line"></textarea>
        </div>
      </div>

      <div style="margin-top:14px; padding-top:12px; border-top:1px solid rgba(255,255,255,0.12); display:flex; justify-content:flex-end; gap:10px;">
        <button class="btn-tactile" onclick="document.getElementById('tttEditorModal').classList.remove('active')">Cancel</button>
        <button class="btn-tactile btn-gold" onclick="TicTacToeMod.saveConfig()">💾 Save Tic-Tac-Toe Settings</button>
      </div>
    </div>
  </div>

  <!-- ============================================================== -->
  <!-- MODAL: FOOTBALL ARENA CUSTOMIZER & MATCH CONFIG                 -->
  <!-- ============================================================== -->
  <div class="modal-backdrop" id="fbEditorModal">
    <div class="modal-window glass-panel edge-gold" style="max-width:920px; max-height:88vh; display:flex; flex-direction:column;">
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(255,255,255,0.12); padding-bottom:12px; margin-bottom:14px;">
        <div>
          <h2 style="font-size:1.35rem; font-weight:900; color:var(--gold);">⚽ Galactic Football Arena · Match &amp; Kit Customizer</h2>
          <p style="font-size:0.78rem; color:var(--text-dim);">Customize passes needed before shootout, goal zone points, keeper risk, and team kit colors.</p>
        </div>
        <button class="btn-tactile btn-red" onclick="document.getElementById('fbEditorModal').classList.remove('active')">✕ Close</button>
      </div>

      <div style="display:flex; flex-direction:column; gap:14px; overflow-y:auto; max-height:55vh; padding-right:6px;">
        <div class="glass-panel" style="padding:14px; border-color:var(--neon-cyan);">
          <h4 style="font-size:0.95rem; font-weight:800; color:var(--neon-cyan); margin-bottom:8px;">⚽ Build-up Pass Requirements</h4>
          <div style="display:flex; gap:16px; align-items:center;">
            <label style="font-size:0.85rem; font-weight:700;">Passes to Unlock Shootout:
              <select id="fbConfigPassesReq" class="status-select" style="margin-left:8px;">
                <option value="3">3 Passes</option>
                <option value="4" selected>4 Passes (Standard 4 Questions)</option>
                <option value="5">5 Passes (Extended)</option>
              </select>
            </label>
            <label style="font-size:0.85rem; font-weight:700;">Fireball Multiplier:
              <select id="fbConfigFireballMult" class="status-select" style="margin-left:8px;">
                <option value="2" selected>2x Points</option>
                <option value="3">3x Points</option>
              </select>
            </label>
          </div>
        </div>

        <div class="glass-panel" style="padding:14px; border-color:var(--gold);">
          <h4 style="font-size:0.95rem; font-weight:800; color:var(--gold); margin-bottom:8px;">🥅 6 Goal Zone Points</h4>
          <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:10px;">
            <div><label style="font-size:0.76rem;">Zone 1 (Top Left):</label><input type="number" id="fbZonePts1" class="studio-input" value="25"></div>
            <div><label style="font-size:0.76rem;">Zone 2 (Top Center):</label><input type="number" id="fbZonePts2" class="studio-input" value="20"></div>
            <div><label style="font-size:0.76rem;">Zone 3 (Top Right):</label><input type="number" id="fbZonePts3" class="studio-input" value="25"></div>
            <div><label style="font-size:0.76rem;">Zone 4 (Bottom Left):</label><input type="number" id="fbZonePts4" class="studio-input" value="15"></div>
            <div><label style="font-size:0.76rem;">Zone 5 (Bottom Center):</label><input type="number" id="fbZonePts5" class="studio-input" value="15"></div>
            <div><label style="font-size:0.76rem;">Zone 6 (Bottom Right):</label><input type="number" id="fbZonePts6" class="studio-input" value="15"></div>
          </div>
        </div>

        <div class="glass-panel" style="padding:14px; border-color:var(--green);">
          <h4 style="font-size:0.95rem; font-weight:800; color:var(--green); margin-bottom:8px;">👕 Team Kit Colors</h4>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px;">
            <div>
              <label style="font-size:0.78rem; font-weight:700; color:var(--neon-pink);">Squad 1 (Pink Dragons) Color:</label>
              <input type="color" id="fbKitCol1" value="#ff2a85" style="width:100%; height:36px; border:none; border-radius:8px; cursor:pointer; background:none;">
            </div>
            <div>
              <label style="font-size:0.78rem; font-weight:700; color:var(--neon-cyan);">Squad 2 (Cyan Strikers) Color:</label>
              <input type="color" id="fbKitCol2" value="#00f0ff" style="width:100%; height:36px; border:none; border-radius:8px; cursor:pointer; background:none;">
            </div>
          </div>
        </div>
      </div>

      <div style="margin-top:14px; padding-top:12px; border-top:1px solid rgba(255,255,255,0.12); display:flex; justify-content:flex-end; gap:10px;">
        <button class="btn-tactile" onclick="document.getElementById('fbEditorModal').classList.remove('active')">Cancel</button>
        <button class="btn-tactile btn-gold" onclick="FootballArenaMod.saveConfig()">💾 Save Football Settings</button>
      </div>
    </div>
  </div>
"""

    if 'id="meteorEditorModal"' not in html:
        html = html.replace("</body>", modals_html + "\n</body>", 1)
        print("Inserted all customizer modals before </body>.")

    # 4. Update Studio tabs to include tabs for Meteor, TicTacToe, Football, and Codebreaker
    old_studio_tabs = """        <button class="btn-tactile" id="tabBtnPyexam" onclick="StudioUI.switchTab('pyexam')">🐍 PyTest V4 (60)</button>
        <button class="btn-tactile btn-gold" id="tabBtnBackup" onclick="StudioUI.switchTab('backup')">💾 Profiles &amp; Backup</button>"""

    new_studio_tabs = """        <button class="btn-tactile" id="tabBtnPyexam" onclick="StudioUI.switchTab('pyexam')">🐍 PyTest V4 (60)</button>
        <button class="btn-tactile" id="tabBtnMeteor" onclick="StudioUI.switchTab('meteor')">☄️ Meteor Defense</button>
        <button class="btn-tactile" id="tabBtnTtt" onclick="StudioUI.switchTab('ttt')">❌ Tic-Tac-Toe</button>
        <button class="btn-tactile" id="tabBtnFootball" onclick="StudioUI.switchTab('football')">⚽ Football Arena</button>
        <button class="btn-tactile" id="tabBtnCodebreaker" onclick="StudioUI.switchTab('codebreaker')">💻 Codebreaker</button>
        <button class="btn-tactile btn-gold" id="tabBtnBackup" onclick="StudioUI.switchTab('backup')">💾 Profiles &amp; Backup</button>"""

    if old_studio_tabs in html:
        html = html.replace(old_studio_tabs, new_studio_tabs)
        print("Added new tabs to StudioUI header.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Step 2 complete.")

if __name__ == "__main__":
    main()
