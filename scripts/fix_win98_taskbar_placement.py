#!/usr/bin/env python3
import sys

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        text = f.read()

    # Find the real last </body>
    last_body_idx = text.rfind("</body>")
    if last_body_idx == -1:
        print("Error: </body> not found")
        sys.exit(1)

    print(f"Found real </body> at index {last_body_idx}")

    # Remove any existing misplaced #win98Taskbar block if already inserted
    marker = "<!-- WINDOWS 98 BOTTOM TASKBAR -->"
    while marker in text:
        m_start = text.find(marker)
        # Find where this block ends (end of win98ContextMenu)
        ctx_end = text.find("</div>\n  </div>", m_start)
        if ctx_end != -1:
            # find end of menu
            m_end = text.find("</div>", ctx_end + 15)
            if m_end != -1:
                text = text[:m_start] + text[m_end + 6:]
                print("Removed an existing taskbar/menu chunk.")
            else:
                break
        else:
            break

    # Now find the true last </body> again
    last_body_idx = text.rfind("</body>")

    taskbar_markup = """
  <!-- WINDOWS 98 BOTTOM TASKBAR -->
  <footer id="win98Taskbar" class="win98-taskbar" aria-label="Windows 98 Taskbar">
    <div class="taskbar-left-zone">
      <button class="win98-start-button" id="taskbarStartBtn" onclick="RetroSystem.toggleStartMenu(event)" title="Click here to begin">
        <div class="win-flag-square">
          <div class="wflag-red"></div><div class="wflag-green"></div>
          <div class="wflag-blue"></div><div class="wflag-yellow"></div>
        </div>
        <span><b>Start</b></span>
      </button>
      <div class="taskbar-vdivider"></div>
      <div class="taskbar-quicklaunch-tray">
        <button class="ql-btn" onclick="App.goLobby()" title="Show Desktop">🖥️</button>
        <button class="ql-btn" onclick="App.openStudio('theme')" title="Universal Studio &amp; Theme Settings">🛠️</button>
        <button class="ql-btn" onclick="App.launchView('viewAttendance')" title="Attendance &amp; Behavior Hub">📋</button>
        <button class="ql-btn" onclick="ProfileManager.openModal()" title="Classroom Profiles">👤</button>
      </div>
      <div class="taskbar-vdivider"></div>
      <div class="taskbar-tasks-tray">
        <button class="taskbar-task-item active-task" id="taskbarActiveWindowBtn" onclick="RetroSystem.onTaskbarCurrentClick()">
          <span id="taskbarWinEmoji">🏠</span>
          <span id="taskbarWinTitle">Desktop</span>
        </button>
      </div>
    </div>
    <div class="taskbar-right-tray">
      <span onclick="SoundEngine.toggleMute()" id="taskbarSoundIcon" style="cursor:pointer;" title="Sound Volume (Click to Mute/Unmute)">🔊</span>
      <span onclick="App.cycleTheme()" id="taskbarThemeBadge" style="cursor:pointer; font-weight:bold; font-size:0.72rem; padding:1px 5px; background:#000080; color:#fff;" title="Current Theme (Click to Cycle: 98 / XP / Cosmos)">Win 98</span>
      <span id="taskbarClockDisplay">10:05 AM</span>
    </div>
  </footer>

  <!-- AUTHENTIC FULL WINDOWS 98 START MENU WITH CASCADING MENUS -->
  <div id="win98StartMenuOverlay" aria-label="Windows 98 Start Menu">
    <div class="start-menu-left-banner">
      <div class="start-banner-title">Windows 98</div>
    </div>
    <div class="start-menu-main-col">
      
      <!-- PROGRAMS SUBMENU -->
      <div class="start-menu-row">
        <div class="start-row-left">
          <span class="start-row-icon">📁</span>
          <span><b>Programs &amp; Games</b></span>
        </div>
        <span class="start-arrow">▶</span>
        <div class="start-submenu">
          <div class="start-sub-item" onclick="App.launchView('viewBamboozle'); RetroSystem.closeStartMenu();"><span>🛸</span><span>Bamboooooozle (25 Tiles)</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewRaidBoss'); RetroSystem.closeStartMenu();"><span>⚔️</span><span>Ronin Kombat Arena</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewTitanRaid'); RetroSystem.closeStartMenu();"><span>🤖</span><span>Titan Raid Chronos-X</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewWheelAndDice'); RetroSystem.closeStartMenu();"><span>🎡</span><span>Wheel of Fortune &amp; Dice</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewVocabPro'); RetroSystem.closeStartMenu();"><span>📚</span><span>Vocab Pro · Mastery Suite</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewMysteryBoxCAE'); RetroSystem.closeStartMenu();"><span>📦</span><span>Mystery Box [CAE 24 Boxes]</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewSyntaxAlchemist'); RetroSystem.closeStartMenu();"><span>🧬</span><span>Syntax Alchemist</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewMeteorDefense'); RetroSystem.closeStartMenu();"><span>☄️</span><span>Galactic Meteor Defense</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewTicTacToe'); RetroSystem.closeStartMenu();"><span>❌</span><span>Galactic Tic-Tac-Toe</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewFootballArena'); RetroSystem.closeStartMenu();"><span>⚽</span><span>Striker Football Arena</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewCyberCodebreaker'); RetroSystem.closeStartMenu();"><span>💻</span><span>Cyber Codebreaker</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewPythonAcademy'); RetroSystem.closeStartMenu();"><span>🐍</span><span>Python Space Academy</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewHighRoller'); RetroSystem.closeStartMenu();"><span>🎰</span><span>High Roller Vault</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewPhantomDojo'); RetroSystem.closeStartMenu();"><span>🥷</span><span>Phantom Dojo</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewCyberAlibi'); RetroSystem.closeStartMenu();"><span>🕵️</span><span>The Detective (Alibi)</span></div>
          <div class="start-sub-item" onclick="App.launchView('viewPhoneticRadar'); RetroSystem.closeStartMenu();"><span>🎙️</span><span>Phonetic Radar</span></div>
        </div>
      </div>

      <!-- SETTINGS SUBMENU -->
      <div class="start-menu-row">
        <div class="start-row-left">
          <span class="start-row-icon">⚙️</span>
          <span><b>Settings &amp; Config</b></span>
        </div>
        <span class="start-arrow">▶</span>
        <div class="start-submenu">
          <div class="start-sub-item" onclick="App.openStudio('theme'); RetroSystem.closeStartMenu();"><span>🪟</span><span><b>OS Theme Manager (XP/98/Cosmos)</b></span></div>
          <div class="start-sub-item" onclick="App.openStudio('branding'); RetroSystem.closeStartMenu();"><span>🛠️</span><span>Universal Live Studio</span></div>
          <div class="start-sub-item" onclick="App.openStudio('questions'); RetroSystem.closeStartMenu();"><span>✏️</span><span>Question Bank Editor</span></div>
          <div class="start-sub-item" onclick="ProfileManager.openModal(); RetroSystem.closeStartMenu();"><span>👤</span><span>Classroom Profiles &amp; Rosters</span></div>
          <div class="start-sub-item" onclick="App.toggleProjectorMode(); RetroSystem.closeStartMenu();"><span>📺</span><span>10-Foot Smartboard UI Scaling</span></div>
          <div class="start-sub-item" onclick="App.toggleFocusMode(); RetroSystem.closeStartMenu();"><span>🎯</span><span>Game-Only Focus Mode [F]</span></div>
        </div>
      </div>

      <!-- CLASSROOM TOOLS SUBMENU -->
      <div class="start-menu-row">
        <div class="start-row-left">
          <span class="start-row-icon">📋</span>
          <span><b>Classroom Hub &amp; Tools</b></span>
        </div>
        <span class="start-arrow">▶</span>
        <div class="start-submenu">
          <div class="start-sub-item" onclick="App.launchView('viewAttendance'); RetroSystem.closeStartMenu();"><span>📋</span><span>Attendance &amp; Behavior Hub</span></div>
          <div class="start-sub-item" onclick="App.openTeamModal(); RetroSystem.closeStartMenu();"><span>👥</span><span>Edit Squads (2-4 Teams)</span></div>
          <div class="start-sub-item" onclick="App.toggleGodDeck(); RetroSystem.closeStartMenu();"><span>⚡</span><span>God Deck Powers [G]</span></div>
          <div class="start-sub-item" onclick="TeacherConsole.openPopup(); RetroSystem.closeStartMenu();"><span>🕶️</span><span>Teacher Secret X-Ray Console</span></div>
          <div class="start-sub-item" onclick="App.confirmMatchReset(); RetroSystem.closeStartMenu();"><span>↺</span><span>Reset Current Match Scores</span></div>
        </div>
      </div>

      <!-- FILTER MODULES SUBMENU -->
      <div class="start-menu-row">
        <div class="start-row-left">
          <span class="start-row-icon">🌐</span>
          <span>Curriculum Domain Filter</span>
        </div>
        <span class="start-arrow">▶</span>
        <div class="start-submenu">
          <div class="start-sub-item" onclick="App.setDomainFilter('ALL'); RetroSystem.closeStartMenu();"><span>🌐</span><span>Suite: All Modules</span></div>
          <div class="start-sub-item" onclick="App.setDomainFilter('ESL'); RetroSystem.closeStartMenu();"><span>🇬🇧</span><span>Suite: ESL Modules Only</span></div>
          <div class="start-sub-item" onclick="App.setDomainFilter('PYTHON'); RetroSystem.closeStartMenu();"><span>🐍</span><span>Suite: Python Only</span></div>
        </div>
      </div>

      <div class="start-menu-separator"></div>

      <!-- DIRECT ACTIONS -->
      <div class="start-menu-row" onclick="App.goLobby(); RetroSystem.closeStartMenu();">
        <div class="start-row-left">
          <span class="start-row-icon">🏠</span>
          <span>Show Desktop</span>
        </div>
      </div>
      <div class="start-menu-row" onclick="App.cycleTheme(); RetroSystem.closeStartMenu();">
        <div class="start-row-left">
          <span class="start-row-icon">🎨</span>
          <span>Cycle Theme (98 / XP / Cosmos)</span>
        </div>
      </div>
      <div class="start-menu-row" onclick="SoundEngine.toggleMute(); RetroSystem.closeStartMenu();">
        <div class="start-row-left">
          <span class="start-row-icon">🔊</span>
          <span>Toggle Audio Mute</span>
        </div>
      </div>

      <div class="start-menu-separator"></div>

      <div class="start-menu-row" onclick="App.triggerWrapUpCeremony(); RetroSystem.closeStartMenu();">
        <div class="start-row-left">
          <span class="start-row-icon">🏁</span>
          <span><b>Shut Down / Wrap Up Class...</b></span>
        </div>
      </div>
    </div>
  </div>

  <!-- DESKTOP RIGHT-CLICK CONTEXT MENU -->
  <div id="win98ContextMenu" role="menu">
    <div class="ctx-item" onclick="Win98Desktop.arrangeIcons()"><span>📁</span><span>Arrange Desktop Icons</span></div>
    <div class="ctx-item" onclick="Win98Desktop.refreshDesktop()"><span>🔄</span><span>Refresh (F5)</span></div>
    <div class="ctx-divider"></div>
    <div class="ctx-item" onclick="App.openStudio('theme'); Win98Desktop.hideContextMenu();"><span>🪟</span><span>Change Theme (XP/98/Cosmos)</span></div>
    <div class="ctx-item" onclick="App.openStudio('branding'); Win98Desktop.hideContextMenu();"><span>🛠️</span><span>Properties (Studio Manager)</span></div>
    <div class="ctx-item" onclick="ProfileManager.openModal(); Win98Desktop.hideContextMenu();"><span>👤</span><span>Class Profiles</span></div>
  </div>
"""

    text = text[:last_body_idx] + taskbar_markup + "\n" + text[last_body_idx:]

    # Add transparency CSS for Windows 98 desktop
    extra_desktop_css = """
    /* Windows 98 Pure Teal Desktop Canvas */
    body.theme-win98 #viewLobby {
      background: transparent !important;
      border: none !important;
      box-shadow: none !important;
      padding: 0 !important;
    }
    body.theme-win98 .app-shell {
      max-width: 100% !important;
      padding-top: 4px !important;
    }
    """
    if "</style>\n</head>" in text:
        text = text.replace("</style>\n</head>", extra_desktop_css + "\n</style>\n</head>", 1)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(text)
    with open("Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(text)
    with open("public/Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(text)

    print("Successfully placed win98Taskbar and start menu at true end of HTML.")

if __name__ == "__main__":
    main()
