#!/usr/bin/env python3
import re
import sys

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Loaded index.html, size: {len(html)}")

    # 1. WINDOWS 98 DESKTOP CSS
    win98_desktop_css = """
    /* ====================================================================
       AUTHENTIC WINDOWS 98 DESKTOP, TASKBAR & START MENU ARCHITECTURE
       ==================================================================== */

    body.theme-win98 {
      padding-bottom: 42px !important;
      background: #008080 !important;
      overflow-x: hidden;
    }

    /* Hide Cosmos top navbar in Windows 98 since all controls are in Start Menu & Taskbar */
    body.theme-win98 .top-nav {
      display: none !important;
    }

    /* Hide standard lobby hero and card grid in Windows 98 desktop mode */
    body.theme-win98 .lobby-hero {
      display: none !important;
    }
    body.theme-win98 #lobbyCardsContainer {
      display: none !important;
    }

    /* Windows 98 Desktop Icons Container */
    #win98DesktopIconsContainer {
      display: none;
    }
    body.theme-win98 #win98DesktopIconsContainer {
      display: grid !important;
      grid-template-columns: repeat(auto-fill, minmax(92px, 1fr));
      gap: 16px 12px;
      padding: 18px 24px 30px;
      align-content: start;
      min-height: calc(100vh - 120px);
      user-select: none;
    }

    .win98-icon {
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      padding: 6px 4px;
      cursor: pointer;
      border: 1px dotted transparent;
      border-radius: 2px;
      transition: none;
      width: 90px;
      margin: 0 auto;
    }
    .win98-icon:hover {
      background: rgba(0, 0, 128, 0.45);
      border-color: #dfdfdf;
    }
    .win98-icon.selected,
    .win98-icon:active {
      background: #000080 !important;
      border: 1px dotted #ffff80 !important;
    }
    .win98-icon.selected .win98-icon-label,
    .win98-icon:active .win98-icon-label {
      background: #000080;
      color: #ffffff !important;
    }

    .win98-icon-imgbox {
      position: relative;
      width: 44px;
      height: 44px;
      display: grid;
      place-items: center;
      font-size: 2.1rem;
      margin-bottom: 5px;
      filter: drop-shadow(1px 2px 3px rgba(0,0,0,0.4));
    }
    .win98-icon-shortcut-arrow {
      position: absolute;
      bottom: 0px;
      left: -2px;
      width: 14px;
      height: 14px;
      background: #ffffff;
      border: 1px solid #000000;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 0.65rem;
      font-weight: 900;
      color: #000000;
      line-height: 1;
    }

    .win98-icon-label {
      font-family: 'Tahoma', 'MS Sans Serif', sans-serif;
      font-size: 0.74rem;
      color: #ffffff;
      text-shadow: 1px 1px 1px #000000, -1px -1px 1px #000000, 1px -1px 1px #000000, -1px 1px 1px #000000;
      letter-spacing: 0.2px;
      line-height: 1.25;
      padding: 2px 4px;
      border-radius: 1px;
      max-width: 86px;
      word-break: break-word;
    }

    /* WINDOWS 98 FLOATING SCOREBOARD IN DESKTOP MODE */
    body.theme-win98 #globalScoreboard {
      background: #c0c0c0 !important;
      border-top: 2px solid #ffffff !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #000000 !important;
      border-bottom: 2px solid #000000 !important;
      box-shadow: inset 1px 1px 0 #dfdfdf, inset -1px -1px 0 #808080, 2px 2px 8px rgba(0,0,0,0.5) !important;
      margin: 10px 16px 8px !important;
      padding: 6px 14px !important;
      border-radius: 0 !important;
    }

    /* WINDOWS 98 BOTTOM TASKBAR */
    #win98Taskbar {
      display: none;
    }
    body.theme-win98 #win98Taskbar {
      display: flex !important;
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      height: 36px;
      background: #c0c0c0;
      border-top: 2px solid #ffffff;
      box-shadow: inset 0 1px 0 #dfdfdf;
      z-index: 99999;
      align-items: center;
      justify-content: space-between;
      padding: 2px 4px;
      user-select: none;
    }

    .taskbar-left-zone {
      display: flex;
      align-items: center;
      gap: 4px;
      height: 100%;
      overflow: hidden;
    }

    .win98-start-button {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      background: #c0c0c0;
      border-top: 2px solid #ffffff;
      border-left: 2px solid #ffffff;
      border-right: 2px solid #000000;
      border-bottom: 2px solid #000000;
      box-shadow: inset 1px 1px 0 #dfdfdf, inset -1px -1px 0 #808080;
      padding: 3px 8px 3px 6px;
      height: 28px;
      cursor: pointer;
      font-family: 'Tahoma', sans-serif;
      font-size: 0.84rem;
      font-weight: 900;
      color: #000000;
    }
    .win98-start-button:active,
    .win98-start-button.active {
      border-top: 2px solid #000000;
      border-left: 2px solid #000000;
      border-right: 2px solid #ffffff;
      border-bottom: 2px solid #ffffff;
      box-shadow: inset 1px 1px 0 #808080;
      padding-top: 4px;
      padding-left: 7px;
    }
    .win-flag-square {
      display: grid;
      grid-template-columns: 6px 6px;
      grid-template-rows: 6px 6px;
      gap: 1.5px;
    }
    .wflag-red { background: #ff2a2a; }
    .wflag-green { background: #00c800; }
    .wflag-blue { background: #0066ff; }
    .wflag-yellow { background: #ffcc00; }

    .taskbar-vdivider {
      width: 2px;
      height: 22px;
      border-left: 1px solid #808080;
      border-right: 1px solid #ffffff;
      margin: 0 3px;
    }

    .taskbar-quicklaunch-tray {
      display: flex;
      align-items: center;
      gap: 2px;
    }
    .ql-btn {
      width: 24px;
      height: 24px;
      background: none;
      border: 1px solid transparent;
      display: grid;
      place-items: center;
      cursor: pointer;
      font-size: 0.95rem;
    }
    .ql-btn:hover {
      border-top: 1px solid #ffffff;
      border-left: 1px solid #ffffff;
      border-right: 1px solid #000000;
      border-bottom: 1px solid #000000;
      background: #d6d6d6;
    }
    .ql-btn:active {
      border-top: 1px solid #000000;
      border-left: 1px solid #000000;
      border-right: 1px solid #ffffff;
      border-bottom: 1px solid #ffffff;
    }

    .taskbar-task-item {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: #c0c0c0;
      border-top: 2px solid #ffffff;
      border-left: 2px solid #ffffff;
      border-right: 2px solid #000000;
      border-bottom: 2px solid #000000;
      box-shadow: inset 1px 1px 0 #dfdfdf, inset -1px -1px 0 #808080;
      height: 28px;
      padding: 0 10px;
      font-family: 'Tahoma', sans-serif;
      font-size: 0.78rem;
      font-weight: 700;
      color: #000000;
      cursor: pointer;
      max-width: 200px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .taskbar-task-item.active-task {
      border-top: 2px solid #000000;
      border-left: 2px solid #000000;
      border-right: 2px solid #ffffff;
      border-bottom: 2px solid #ffffff;
      background: #dfdfdf;
      font-weight: 900;
      box-shadow: inset 1px 1px 0 #808080;
    }

    .taskbar-right-tray {
      display: flex;
      align-items: center;
      gap: 8px;
      height: 26px;
      padding: 0 8px;
      border-top: 1px solid #808080;
      border-left: 1px solid #808080;
      border-right: 1px solid #ffffff;
      border-bottom: 1px solid #ffffff;
      background: #c0c0c0;
      font-family: 'Tahoma', monospace;
      font-size: 0.76rem;
      color: #000000;
    }

    /* FULL AUTHENTIC WINDOWS 98 START MENU WITH FLYOUTS */
    #win98StartMenuOverlay {
      display: none;
      position: fixed;
      bottom: 36px;
      left: 2px;
      z-index: 100005;
      background: #c0c0c0;
      border-top: 2px solid #ffffff;
      border-left: 2px solid #ffffff;
      border-right: 2px solid #000000;
      border-bottom: 2px solid #000000;
      box-shadow: 3px 3px 12px rgba(0,0,0,0.6);
      grid-template-columns: 28px 250px;
      user-select: none;
    }
    #win98StartMenuOverlay.open {
      display: grid !important;
    }

    .start-menu-left-banner {
      background: linear-gradient(180deg, #000080 0%, #1084d0 100%);
      display: flex;
      align-items: flex-end;
      padding: 8px 3px;
    }
    .start-banner-title {
      writing-mode: vertical-rl;
      transform: rotate(180deg);
      color: #ffffff;
      font-size: 1.25rem;
      letter-spacing: 2.5px;
      font-family: 'Tahoma', sans-serif;
      font-weight: 900;
    }

    .start-menu-main-col {
      display: flex;
      flex-direction: column;
      padding: 3px 2px;
      position: relative;
    }

    .start-menu-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 6px 10px;
      cursor: pointer;
      font-family: 'Tahoma', sans-serif;
      font-size: 0.82rem;
      color: #000000;
      position: relative;
    }
    .start-menu-row:hover,
    .start-menu-row.active {
      background: #000080;
      color: #ffffff;
    }
    .start-menu-row:hover *,
    .start-menu-row.active * {
      color: #ffffff !important;
    }

    .start-row-left {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .start-row-icon {
      font-size: 1.15rem;
      width: 22px;
      text-align: center;
    }
    .start-arrow {
      font-size: 0.65rem;
      color: #555555;
    }

    .start-menu-separator {
      height: 2px;
      border-top: 1px solid #808080;
      border-bottom: 1px solid #ffffff;
      margin: 3px 6px;
    }

    /* Start Menu Submenu Popups */
    .start-submenu {
      display: none;
      position: absolute;
      left: 100%;
      top: -2px;
      min-width: 240px;
      max-height: 480px;
      overflow-y: auto;
      background: #c0c0c0;
      border-top: 2px solid #ffffff;
      border-left: 2px solid #ffffff;
      border-right: 2px solid #000000;
      border-bottom: 2px solid #000000;
      box-shadow: 4px 4px 14px rgba(0,0,0,0.6);
      padding: 3px 2px;
      z-index: 100010;
    }
    .start-menu-row:hover > .start-submenu,
    .start-menu-row.open-sub > .start-submenu {
      display: block !important;
    }
    .start-sub-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 5px 10px;
      cursor: pointer;
      font-family: 'Tahoma', sans-serif;
      font-size: 0.8rem;
      color: #000000;
      white-space: nowrap;
    }
    .start-sub-item:hover {
      background: #000080;
      color: #ffffff;
    }
    .start-sub-item:hover * {
      color: #ffffff !important;
    }

    /* WINDOWS 98 RETRO APPLICATION WINDOW HEADER IN GAMES */
    .win98-app-titlebar {
      display: none;
    }
    body.theme-win98 .view-section.active:not(#viewLobby) .win98-app-titlebar {
      display: flex !important;
      align-items: center;
      justify-content: space-between;
      background: linear-gradient(90deg, #000080 0%, #1084d0 100%);
      color: #ffffff;
      padding: 3px 6px;
      font-family: 'Tahoma', sans-serif;
      font-size: 0.82rem;
      font-weight: 900;
      margin-bottom: 0px;
    }
    .win98-app-menubar {
      display: none;
    }
    body.theme-win98 .view-section.active:not(#viewLobby) .win98-app-menubar {
      display: flex !important;
      align-items: center;
      gap: 14px;
      background: #c0c0c0;
      border-bottom: 1px solid #808080;
      padding: 2px 8px;
      font-family: 'Tahoma', sans-serif;
      font-size: 0.76rem;
      color: #000000;
      margin-bottom: 8px;
    }
    .win98-menu-entry {
      cursor: pointer;
      padding: 2px 4px;
    }
    .win98-menu-entry:hover {
      background: #000080;
      color: #ffffff;
    }

    .win98-window-btn-cluster {
      display: flex;
      gap: 2px;
    }
    .win98-wbtn {
      width: 17px;
      height: 15px;
      background: #c0c0c0;
      border-top: 1px solid #ffffff;
      border-left: 1px solid #ffffff;
      border-right: 1px solid #000000;
      border-bottom: 1px solid #000000;
      box-shadow: inset 1px 1px 0 #dfdfdf;
      display: grid;
      place-items: center;
      font-family: monospace;
      font-size: 0.65rem;
      font-weight: 900;
      color: #000000;
      cursor: pointer;
      line-height: 1;
      padding: 0;
    }
    .win98-wbtn:active {
      border-top: 1px solid #000000;
      border-left: 1px solid #000000;
      border-right: 1px solid #ffffff;
      border-bottom: 1px solid #ffffff;
    }

    /* Desktop Context Menu (Right Click) */
    #win98ContextMenu {
      display: none;
      position: fixed;
      background: #c0c0c0;
      border-top: 2px solid #ffffff;
      border-left: 2px solid #ffffff;
      border-right: 2px solid #000000;
      border-bottom: 2px solid #000000;
      box-shadow: 3px 3px 10px rgba(0,0,0,0.5);
      z-index: 100020;
      width: 190px;
      padding: 2px;
      user-select: none;
    }
    #win98ContextMenu.show {
      display: block !important;
    }
    .ctx-item {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 5px 12px;
      font-family: 'Tahoma', sans-serif;
      font-size: 0.8rem;
      color: #000000;
      cursor: pointer;
    }
    .ctx-item:hover {
      background: #000080;
      color: #ffffff;
    }
    .ctx-divider {
      height: 2px;
      border-top: 1px solid #808080;
      border-bottom: 1px solid #ffffff;
      margin: 3px 4px;
    }
    """

    # Inject the new CSS before </style>\n</head>
    if "</style>\n</head>" in html:
        html = html.replace("</style>\n</head>", win98_desktop_css + "\n</style>\n</head>", 1)
        print("Injected Windows 98 desktop CSS.")

    # 2. Add #win98DesktopIconsContainer into #viewLobby
    # In index.html: <main id="viewLobby" class="view-section active">
    desktop_icons_html = """
      <!-- WINDOWS 98 DESKTOP ICONS GRID -->
      <div id="win98DesktopIconsContainer" aria-label="Windows 98 Desktop Icons">
        <!-- System Icons -->
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="ProfileManager.openModal()" data-action="profiles" title="My Computer · Classroom Profiles & System Specs">
          <div class="win98-icon-imgbox">💻</div>
          <span class="win98-icon-label">My Computer</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.openStudio('theme')" data-action="studio" title="Universal Studio & Theme Settings">
          <div class="win98-icon-imgbox">🛠️<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Studio.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewAttendance')" data-action="attendance" title="Class Attendance & Behavior Logs">
          <div class="win98-icon-imgbox">📋<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Attendance.xls</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.confirmMatchReset()" data-action="recycle" title="Recycle Bin · Reset Match">
          <div class="win98-icon-imgbox">🗑️</div>
          <span class="win98-icon-label">Recycle Bin</span>
        </div>

        <!-- Games Shortcuts -->
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewBamboozle')" data-action="bamboozle" title="Bamboooooozle (25+4 Tiles)">
          <div class="win98-icon-imgbox">🛸<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Bamboozle.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewRaidBoss')" data-action="ronin" title="Ronin Kombat Arena (1v1 Samurai Duel)">
          <div class="win98-icon-imgbox">⚔️<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Ronin Kombat</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewTitanRaid')" data-action="titan" title="Titan Raid · Overlord Chronos-X">
          <div class="win98-icon-imgbox">🤖<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Titan Raid.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewWheelAndDice')" data-action="wheel" title="Wheel of Fortune & 3D Dice">
          <div class="win98-icon-imgbox">🎡<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Wheel &amp; Dice</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewVocabPro')" data-action="vocab" title="Vocab Pro · Mastery Suite">
          <div class="win98-icon-imgbox">📚<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Vocab Pro.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewMysteryBoxCAE')" data-action="mysterybox" title="Mystery Box [CAE 24 Boxes]">
          <div class="win98-icon-imgbox">📦<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Mystery Box</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewSyntaxAlchemist')" data-action="syntax" title="Syntax Alchemist (Grammar)">
          <div class="win98-icon-imgbox">🧬<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Syntax.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewMeteorDefense')" data-action="meteor" title="Galactic Meteor Defense">
          <div class="win98-icon-imgbox">☄️<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Meteor.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewTicTacToe')" data-action="ttt" title="Tic-Tac-Toe (1-9 Grid)">
          <div class="win98-icon-imgbox">❌<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">TicTacToe.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewFootballArena')" data-action="football" title="Striker Football Arena">
          <div class="win98-icon-imgbox">⚽<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Striker.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewCyberCodebreaker')" data-action="codebreaker" title="Cyber Codebreaker Terminal">
          <div class="win98-icon-imgbox">💻<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Codebreaker</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewPythonAcademy')" data-action="python" title="Python Space Academy (60 Qs + IDE)">
          <div class="win98-icon-imgbox">🐍<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Python IDE.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewHighRoller')" data-action="highroller" title="High Roller Vault">
          <div class="win98-icon-imgbox">🎰<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">High Roller</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewPhantomDojo')" data-action="dojo" title="Phantom Dojo (Memory Drill)">
          <div class="win98-icon-imgbox">🥷<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Phantom Dojo</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewCyberAlibi')" data-action="detective" title="The Detective (Taboo Oral Fluency)">
          <div class="win98-icon-imgbox">🕵️<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">The Detective</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="App.launchView('viewPhoneticRadar')" data-action="phonetics" title="Phonetic Radar (Pronunciation Sonar)">
          <div class="win98-icon-imgbox">🎙️<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">Phonetics.exe</span>
        </div>
        <div class="win98-icon" onclick="Win98Desktop.selectIcon(this)" ondblclick="TeacherConsole.openPopup()" data-action="xray" title="Teacher Secret X-Ray Console">
          <div class="win98-icon-imgbox">🕶️<span class="win98-icon-shortcut-arrow">↗</span></div>
          <span class="win98-icon-label">X-Ray Console</span>
        </div>
      </div>
"""
    old_lobby_start = '<main id="viewLobby" class="view-section active">'
    if old_lobby_start in html:
        html = html.replace(old_lobby_start, old_lobby_start + "\n" + desktop_icons_html, 1)
        print("Injected win98DesktopIconsContainer into viewLobby.")

    # 3. Add Windows 98 Taskbar, Start Menu, and Context Menu before </body>
    taskbar_and_start_menu_html = """
  <!-- WINDOWS 98 BOTTOM TASKBAR -->
  <footer id="win98Taskbar" class="win98-taskbar" aria-label="Windows 98 Taskbar">
    <div class="taskbar-left-zone">
      <button class="win98-start-button" id="taskbarStartBtn" onclick="RetroSystem.toggleStartMenu(event)" title="Click here to begin">
        <div class="win-flag-square">
          <div class="wflag-red"></div><div class="wflag-green"></div>
          <div class="wflag-blue"></div><div class="wflag-yellow"></div>
        </div>
        <span>Start</span>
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
      <span onclick="App.cycleTheme()" id="taskbarThemeBadge" style="cursor:pointer; font-weight:bold; font-size:0.72rem; padding:1px 4px; background:#000080; color:#fff;" title="Current Theme (Click to Cycle: 98 / XP / Cosmos)">Win 98</span>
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

    if "</body>" in html:
        html = html.replace("</body>", taskbar_and_start_menu_html + "\n</body>", 1)
        print("Injected Windows 98 taskbar, start menu, and context menu before </body>.")

    # 4. In game sections, inject authentic Windows 98 Titlebar & Menubar
    # Game views: viewBamboozle, viewRaidBoss, viewTitanRaid, viewWheelAndDice, viewVocabPro, viewMysteryBoxCAE, viewSyntaxAlchemist, viewMeteorDefense, viewTicTacToe, viewFootballArena, viewCyberCodebreaker, viewPythonAcademy, viewHighRoller, viewPhantomDojo, viewCyberAlibi, viewPhoneticRadar, viewAttendance
    view_ids = [
        ("viewBamboozle", "🛸 Bamboooooozle.exe"),
        ("viewRaidBoss", "⚔️ Ronin Kombat Arena.exe"),
        ("viewTitanRaid", "🤖 Titan Raid · Overlord Chronos-X.exe"),
        ("viewWheelAndDice", "🎡 Wheel of Fortune & Dice.exe"),
        ("viewVocabPro", "📚 Vocab Pro · Mastery Suite.exe"),
        ("viewMysteryBoxCAE", "📦 Mystery Box [CAE].exe"),
        ("viewSyntaxAlchemist", "🧬 Syntax Alchemist.exe"),
        ("viewMeteorDefense", "☄️ Galactic Meteor Defense.exe"),
        ("viewTicTacToe", "❌ Galactic Tic-Tac-Toe.exe"),
        ("viewFootballArena", "⚽ Striker Football Arena.exe"),
        ("viewCyberCodebreaker", "💻 Cyber Codebreaker.exe"),
        ("viewPythonAcademy", "🐍 Python Space Academy.exe"),
        ("viewHighRoller", "🎰 High Roller Vault.exe"),
        ("viewPhantomDojo", "🥷 Phantom Dojo.exe"),
        ("viewCyberAlibi", "🕵️ The Detective.exe"),
        ("viewPhoneticRadar", "🎙️ Phonetic Radar.exe"),
        ("viewAttendance", "📋 Attendance & Behavior Hub.exe"),
    ]

    for vid, vtitle in view_ids:
        target = f'<section id="{vid}" class="view-section">'
        if target in html:
            titlebar_block = f"""{target}
      <!-- Windows 98 App Window Header -->
      <div class="win98-app-titlebar">
        <div style="display:flex; align-items:center; gap:6px;">
          <span>{vtitle[:2]}</span>
          <span>{vtitle}</span>
        </div>
        <div class="win98-window-btn-cluster">
          <button class="win98-wbtn" onclick="App.goLobby()" title="Minimize to Desktop">_</button>
          <button class="win98-wbtn" onclick="App.toggleFocusMode()" title="Maximize / Game-Only">□</button>
          <button class="win98-wbtn" onclick="App.goLobby()" title="Close Application">✕</button>
        </div>
      </div>
      <div class="win98-app-menubar">
        <span class="win98-menu-entry" onclick="App.goLobby()"><u>F</u>ile</span>
        <span class="win98-menu-entry" onclick="App.openStudio('branding')"><u>S</u>ettings</span>
        <span class="win98-menu-entry" onclick="TeacherConsole.openPopup()"><u>T</u>eacher</span>
        <span class="win98-menu-entry" onclick="App.openStudio('theme')"><u>T</u>heme</span>
        <span class="win98-menu-entry" onclick="alert('Program: {vtitle}\\nPress 1-4 for Multiple Choice options.\\nSpace to pause.')"><u>H</u>elp</span>
      </div>"""
            html = html.replace(target, titlebar_block, 1)

    print("Injected Win98 titlebars and menubars across game views.")

    # 5. Add Win98Desktop controller object into Javascript
    desktop_js = """
/* ====================================================================
   WINDOWS 98 DESKTOP INTERACTION CONTROLLER
   Handles desktop icon selection, double-click launch, context menu & clock
   ==================================================================== */
const Win98Desktop = (function() {
  let selectedIconEl = null;

  function selectIcon(el) {
    if (selectedIconEl) selectedIconEl.classList.remove("selected");
    selectedIconEl = el;
    if (el) el.classList.add("selected");
    if (typeof RetroAudio !== "undefined" && window.App?.state?.config?.retroOptions?.sounds !== false) {
      RetroAudio.playClick();
    }
  }

  function clearSelection() {
    if (selectedIconEl) {
      selectedIconEl.classList.remove("selected");
      selectedIconEl = null;
    }
  }

  function arrangeIcons() {
    const box = document.getElementById("win98DesktopIconsContainer");
    if (!box) return;
    const icons = Array.from(box.children);
    icons.sort((a, b) => a.innerText.localeCompare(b.innerText));
    icons.forEach(ic => box.appendChild(ic));
    hideContextMenu();
    if (window.App) window.App.showToast("📁 Desktop icons rearranged!");
  }

  function refreshDesktop() {
    hideContextMenu();
    if (window.App) {
      window.App.applyConfigToDOM();
      window.App.showToast("🔄 Desktop refreshed.");
    }
  }

  function hideContextMenu() {
    const m = document.getElementById("win98ContextMenu");
    if (m) m.classList.remove("show");
  }

  // Right-click context menu handler on the desktop
  document.addEventListener("contextmenu", function(e) {
    if (!document.body.classList.contains("theme-win98")) return;
    const desktop = e.target.closest("#win98DesktopIconsContainer") || (e.target.closest("#viewLobby") && !e.target.closest(".lobby-hero"));
    if (desktop) {
      e.preventDefault();
      const m = document.getElementById("win98ContextMenu");
      if (m) {
        m.style.left = Math.min(window.innerWidth - 200, e.clientX) + "px";
        m.style.top = Math.min(window.innerHeight - 200, e.clientY) + "px";
        m.classList.add("show");
      }
    }
  });

  document.addEventListener("click", function(e) {
    if (!e.target.closest("#win98ContextMenu")) {
      hideContextMenu();
    }
    if (!e.target.closest(".win98-icon")) {
      clearSelection();
    }
  });

  // Taskbar live clock
  function updateClock() {
    const el = document.getElementById("taskbarClockDisplay");
    if (el) {
      const now = new Date();
      el.textContent = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }
  }
  setInterval(updateClock, 1000);
  setTimeout(updateClock, 100);

  return { selectIcon, clearSelection, arrangeIcons, refreshDesktop, hideContextMenu };
})();
window.Win98Desktop = Win98Desktop;
"""

    if "window.RetroSystem = RetroSystem;" in html:
        html = html.replace("window.RetroSystem = RetroSystem;", "window.RetroSystem = RetroSystem;\n" + desktop_js, 1)
        print("Injected Win98Desktop controller.")

    # 6. Update launchView to update the taskbar active window button
    old_launch_view_head = """function launchView(viewId, skipTransition = false) {
    SoundEngine.chirp();"""
    new_launch_view_head = """function launchView(viewId, skipTransition = false) {
    SoundEngine.chirp();
    // Update Windows 98 Taskbar button
    const titleMap = {
      viewLobby: { icon: "🏠", title: "Desktop" },
      viewBamboozle: { icon: "🛸", title: "Bamboozle.exe" },
      viewRaidBoss: { icon: "⚔️", title: "Ronin Kombat" },
      viewTitanRaid: { icon: "🤖", title: "Titan Raid.exe" },
      viewWheelAndDice: { icon: "🎡", title: "Wheel & Dice" },
      viewVocabPro: { icon: "📚", title: "Vocab Pro.exe" },
      viewMysteryBoxCAE: { icon: "📦", title: "Mystery Box" },
      viewSyntaxAlchemist: { icon: "🧬", title: "Syntax.exe" },
      viewMeteorDefense: { icon: "☄️", title: "Meteor.exe" },
      viewTicTacToe: { icon: "❌", title: "TicTacToe.exe" },
      viewFootballArena: { icon: "⚽", title: "Striker.exe" },
      viewCyberCodebreaker: { icon: "💻", title: "Codebreaker" },
      viewPythonAcademy: { icon: "🐍", title: "Python IDE.exe" },
      viewHighRoller: { icon: "🎰", title: "High Roller" },
      viewPhantomDojo: { icon: "🥷", title: "Phantom Dojo" },
      viewCyberAlibi: { icon: "🕵️", title: "The Detective" },
      viewPhoneticRadar: { icon: "🎙️", title: "Phonetics.exe" },
      viewAttendance: { icon: "📋", title: "Attendance.xls" }
    };
    const cur = titleMap[viewId] || { icon: "🪟", title: viewId };
    const btnIco = document.getElementById("taskbarWinEmoji");
    const btnTxt = document.getElementById("taskbarWinTitle");
    if (btnIco) btnIco.textContent = cur.icon;
    if (btnTxt) btnTxt.textContent = cur.title;
"""
    if old_launch_view_head in html:
        html = html.replace(old_launch_view_head, new_launch_view_head, 1)
        print("Updated launchView with taskbar integration.")

    # 7. Update RetroSystem with Start Menu open/close methods for new overlay
    old_retro_system = """const RetroSystem = (function() {
  let startOpen = false;

  function toggleStartMenu(e) {
    if (e) e.stopPropagation();
    startOpen = !startOpen;
    const menu = document.getElementById("retroStartMenu");
    if (menu) menu.classList.toggle("active", startOpen);
    if (typeof RetroAudio !== "undefined" && window.App?.state?.config?.retroOptions?.sounds !== false) {
      RetroAudio.playClick();
    }
  }

  function closeStartMenu() {
    startOpen = false;
    const menu = document.getElementById("retroStartMenu");
    if (menu) menu.classList.remove("active");
  }

  document.addEventListener("click", function(e) {
    if (startOpen && !e.target.closest("#retroStartMenu") && !e.target.closest("#retroStartBtn")) {
      closeStartMenu();
    }
  });

  return { toggleStartMenu, closeStartMenu };
})();"""

    new_retro_system = """const RetroSystem = (function() {
  let startOpen = false;

  function toggleStartMenu(e) {
    if (e) e.stopPropagation();
    startOpen = !startOpen;
    const menu98 = document.getElementById("win98StartMenuOverlay");
    const menuLegacy = document.getElementById("retroStartMenu");
    const btn = document.getElementById("taskbarStartBtn");
    if (menu98) menu98.classList.toggle("open", startOpen);
    if (menuLegacy) menuLegacy.classList.toggle("active", startOpen);
    if (btn) btn.classList.toggle("active", startOpen);
    if (typeof RetroAudio !== "undefined" && window.App?.state?.config?.retroOptions?.sounds !== false) {
      RetroAudio.playClick();
    }
  }

  function closeStartMenu() {
    startOpen = false;
    const menu98 = document.getElementById("win98StartMenuOverlay");
    const menuLegacy = document.getElementById("retroStartMenu");
    const btn = document.getElementById("taskbarStartBtn");
    if (menu98) menu98.classList.remove("open");
    if (menuLegacy) menuLegacy.classList.remove("active");
    if (btn) btn.classList.remove("active");
  }

  function onTaskbarCurrentClick() {
    // If on a game view, toggle between desktop and game
    const currentActiveSection = document.querySelector(".view-section.active");
    if (currentActiveSection && currentActiveSection.id !== "viewLobby") {
      window.App.goLobby();
    }
  }

  document.addEventListener("click", function(e) {
    if (startOpen && !e.target.closest("#win98StartMenuOverlay") && !e.target.closest("#retroStartMenu") && !e.target.closest("#taskbarStartBtn") && !e.target.closest("#retroStartBtn")) {
      closeStartMenu();
    }
  });

  return { toggleStartMenu, closeStartMenu, onTaskbarCurrentClick };
})();"""

    if old_retro_system in html:
        html = html.replace(old_retro_system, new_retro_system, 1)
        print("Updated RetroSystem with cascading Start Menu support.")

    # 8. Write back files
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Updated index.html, final size: {len(html)}")

    with open("Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Updated Nima_s_arcade_V3-4.html")

    with open("public/Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Updated public/Nima_s_arcade_V3-4.html")

if __name__ == "__main__":
    main()
