#!/usr/bin/env python3
import re
import sys

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    orig_len = len(html)
    print(f"Original index.html size: {orig_len}")

    # 1. RETRO CSS STYLESHEET
    retro_css = """
    /* ====================================================================
       RETRO OPERATING SYSTEM SUITE · WINDOWS 98 CLASSIC & WINDOWS XP LUNA
       ==================================================================== */

    /* Universal Retro Rules when either Win98 or WinXP is active */
    body.theme-retro {
      font-family: 'Tahoma', 'Segoe UI', system-ui, -apple-system, sans-serif !important;
      color: #000000 !important;
      user-select: auto;
    }

    /* 1. DISABLING STARFIELD, NEBULA & COSMIC FX */
    body.theme-retro #starsCanvas,
    body.theme-retro #nebulaLayer,
    body.theme-retro .nebula-blob,
    body.theme-retro #crimsonVignette {
      display: none !important;
      opacity: 0 !important;
      pointer-events: none !important;
      visibility: hidden !important;
    }

    /* 2. WINDOWS 98 THEME SPECIFIC */
    body.theme-win98 {
      background: #008080 !important; /* Iconic Teal Desktop */
      color: #000000 !important;
    }

    /* Win98 Panels and Frames */
    body.theme-win98 .glass-panel,
    body.theme-win98 .modal-window,
    body.theme-win98 .view-section,
    body.theme-win98 .profile-card,
    body.theme-win98 .att-row-card {
      background: #c0c0c0 !important;
      color: #000000 !important;
      border-top: 2px solid #ffffff !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #000000 !important;
      border-bottom: 2px solid #000000 !important;
      box-shadow: inset 1px 1px 0px #dfdfdf, inset -1px -1px 0px #808080 !important;
      border-radius: 0 !important;
      backdrop-filter: none !important;
    }

    /* Win98 Window Header Bars (Titlebars) */
    body.theme-win98 .modal-window > div:first-child,
    body.theme-win98 .lobby-hero-card > div:first-child,
    body.theme-win98 .retro-win-header {
      background: linear-gradient(90deg, #000080 0%, #1084d0 100%) !important;
      color: #ffffff !important;
      font-weight: bold !important;
      font-size: 0.86rem !important;
      padding: 4px 8px !important;
      border-radius: 0 !important;
      display: flex !important;
      align-items: center !important;
      justify-content: space-between !important;
      letter-spacing: 0.4px !important;
      margin-bottom: 12px !important;
      border-bottom: 1px solid #000000 !important;
    }
    body.theme-win98 .modal-window > div:first-child *,
    body.theme-win98 .lobby-hero-card > div:first-child * {
      color: #ffffff !important;
    }

    /* Win98 Top Navigation as Taskbar */
    body.theme-win98 .top-nav {
      background: #c0c0c0 !important;
      border-top: 2px solid #ffffff !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #808080 !important;
      border-bottom: 2px solid #808080 !important;
      border-radius: 0 !important;
      box-shadow: none !important;
      padding: 4px 8px !important;
    }
    body.theme-win98 .brand-cluster {
      background: #c0c0c0 !important;
      border-top: 2px solid #ffffff !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #000000 !important;
      border-bottom: 2px solid #000000 !important;
      box-shadow: inset 1px 1px 0px #dfdfdf, inset -1px -1px 0px #808080 !important;
      border-radius: 0 !important;
      padding: 4px 10px !important;
      cursor: pointer;
    }
    body.theme-win98 .brand-cluster:active {
      border-top: 2px solid #000000 !important;
      border-left: 2px solid #000000 !important;
      border-right: 2px solid #ffffff !important;
      border-bottom: 2px solid #ffffff !important;
    }
    body.theme-win98 .brand-titles h1 {
      color: #000000 !important;
      font-size: 1.15rem !important;
      font-weight: 900 !important;
    }
    body.theme-win98 .brand-titles p {
      color: #444444 !important;
      font-size: 0.72rem !important;
    }

    /* Win98 Buttons */
    body.theme-win98 .btn-tactile,
    body.theme-win98 button {
      background: #c0c0c0 !important;
      color: #000000 !important;
      border-top: 2px solid #ffffff !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #000000 !important;
      border-bottom: 2px solid #000000 !important;
      box-shadow: inset 1px 1px 0px #dfdfdf, inset -1px -1px 0px #808080 !important;
      border-radius: 0 !important;
      font-family: 'Tahoma', system-ui, sans-serif !important;
      font-weight: bold !important;
      font-size: 0.8rem !important;
      text-shadow: none !important;
      transform: none !important;
    }
    body.theme-win98 .btn-tactile:hover,
    body.theme-win98 button:hover {
      transform: none !important;
      filter: brightness(1.05);
    }
    body.theme-win98 .btn-tactile:active,
    body.theme-win98 button:active {
      border-top: 2px solid #000000 !important;
      border-left: 2px solid #000000 !important;
      border-right: 2px solid #ffffff !important;
      border-bottom: 2px solid #ffffff !important;
      box-shadow: inset 1px 1px 0px #808080 !important;
      padding-top: 1px !important;
      padding-left: 1px !important;
    }
    body.theme-win98 .btn-tactile.btn-cyan,
    body.theme-win98 .btn-tactile.btn-gold {
      outline: 1px dotted #000000 !important;
      outline-offset: -4px !important;
    }

    /* Win98 Inputs */
    body.theme-win98 .studio-input,
    body.theme-win98 input,
    body.theme-win98 textarea,
    body.theme-win98 select {
      background: #ffffff !important;
      color: #000000 !important;
      border-top: 2px solid #808080 !important;
      border-left: 2px solid #808080 !important;
      border-right: 2px solid #ffffff !important;
      border-bottom: 2px solid #ffffff !important;
      box-shadow: inset 1px 1px 0px #000000, inset -1px -1px 0px #dfdfdf !important;
      border-radius: 0 !important;
      font-family: 'Tahoma', 'Fira Code', monospace !important;
    }

    /* Win98 Lobby Cards */
    body.theme-win98 .lobby-card {
      background: #c0c0c0 !important;
      border-top: 2px solid #ffffff !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #000000 !important;
      border-bottom: 2px solid #000000 !important;
      box-shadow: inset 1px 1px 0px #dfdfdf, inset -1px -1px 0px #808080 !important;
      border-radius: 0 !important;
      color: #000000 !important;
      transition: none !important;
    }
    body.theme-win98 .lobby-card:hover {
      background: #000080 !important;
      color: #ffffff !important;
      outline: 1px dotted #ffffff !important;
      outline-offset: -3px !important;
      transform: none !important;
    }
    body.theme-win98 .lobby-card:hover h3,
    body.theme-win98 .lobby-card:hover p,
    body.theme-win98 .lobby-card:hover span {
      color: #ffffff !important;
    }
    body.theme-win98 .lobby-card-tag {
      background: #000080 !important;
      color: #ffffff !important;
      border: 1px solid #ffffff !important;
      border-radius: 0 !important;
    }

    /* 3. WINDOWS XP THEME SPECIFIC */
    body.theme-winxp {
      background:
        radial-gradient(ellipse 95% 45% at 50% 100%, #3e8823 0%, #4da228 35%, #5ebc32 60%, transparent 62%),
        radial-gradient(ellipse 110% 50% at 85% 102%, #2d6b18 0%, #3e8823 45%, #4da228 70%, transparent 72%),
        radial-gradient(ellipse 80% 42% at 15% 103%, #2d6b18 0%, #3c8421 50%, transparent 52%),
        radial-gradient(ellipse 65% 25% at 30% 32%, rgba(255,255,255,0.7) 0%, rgba(255,255,255,0.3) 40%, transparent 75%),
        radial-gradient(ellipse 70% 30% at 75% 25%, rgba(255,255,255,0.65) 0%, rgba(255,255,255,0.25) 45%, transparent 75%),
        linear-gradient(180deg, #1852c0 0%, #2f72dc 25%, #4e95ec 52%, #86c4f8 70%, #b2e0fc 82%, #4da228 85%, #3b8420 100%) !important;
      background-attachment: fixed !important;
      background-size: cover !important;
      color: #000000 !important;
    }

    /* WinXP Panels and Windows */
    body.theme-winxp .glass-panel,
    body.theme-winxp .modal-window,
    body.theme-winxp .view-section,
    body.theme-winxp .profile-card,
    body.theme-winxp .att-row-card {
      background: #ece9d8 !important;
      color: #000000 !important;
      border: 3px solid #0055ea !important;
      border-radius: 8px 8px 3px 3px !important;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45) !important;
      backdrop-filter: none !important;
    }

    /* WinXP Titlebar */
    body.theme-winxp .modal-window > div:first-child,
    body.theme-winxp .lobby-hero-card > div:first-child,
    body.theme-winxp .retro-win-header {
      background: linear-gradient(180deg, #0058ee 0%, #3593ff 45%, #288eff 50%, #0055ea 100%) !important;
      color: #ffffff !important;
      font-weight: bold !important;
      font-size: 0.92rem !important;
      padding: 6px 12px !important;
      border-radius: 5px 5px 0 0 !important;
      display: flex !important;
      align-items: center !important;
      justify-content: space-between !important;
      text-shadow: 1px 1px 2px rgba(0,0,0,0.6) !important;
      border-bottom: 1px solid #002d96 !important;
      margin-bottom: 12px !important;
    }
    body.theme-winxp .modal-window > div:first-child *,
    body.theme-winxp .lobby-hero-card > div:first-child * {
      color: #ffffff !important;
    }

    /* WinXP Top Navigation Taskbar */
    body.theme-winxp .top-nav {
      background: linear-gradient(180deg, #245edb 0%, #3f8cf3 9%, #245edb 18%, #2050c2 92%, #1941a5 100%) !important;
      border: none !important;
      border-bottom: 2px solid #16368c !important;
      box-shadow: 0 4px 16px rgba(0,0,0,0.4) !important;
      border-radius: 0 0 8px 8px !important;
    }
    body.theme-winxp .brand-cluster {
      background: linear-gradient(180deg, #388e3c 0%, #4caf50 50%, #2e7d32 100%) !important;
      border-radius: 0 16px 16px 0 !important;
      padding: 6px 16px !important;
      border: 1px solid #1b5e20 !important;
      box-shadow: inset 0 1px 0 #81c784, 2px 0 6px rgba(0,0,0,0.3) !important;
      cursor: pointer;
    }
    body.theme-winxp .brand-titles h1 {
      color: #ffffff !important;
      font-style: italic !important;
      text-shadow: 1px 1px 2px #0a3d0c !important;
      font-weight: 900 !important;
    }
    body.theme-winxp .brand-titles p {
      color: #e8f5e9 !important;
      font-size: 0.72rem !important;
    }

    /* WinXP Buttons */
    body.theme-winxp .btn-tactile,
    body.theme-winxp button {
      background: linear-gradient(180deg, #ffffff 0%, #ece9d8 75%, #dedcd0 100%) !important;
      color: #000000 !important;
      border: 1px solid #003c74 !important;
      border-radius: 3px !important;
      box-shadow: inset 0 1px 0 #ffffff, 0 1px 2px rgba(0,0,0,0.15) !important;
      font-family: 'Tahoma', system-ui, sans-serif !important;
      font-size: 0.82rem !important;
      font-weight: 700 !important;
      text-shadow: none !important;
      transform: none !important;
    }
    body.theme-winxp .btn-tactile:hover,
    body.theme-winxp button:hover {
      border-color: #ff9900 !important;
      box-shadow: inset 0 1px 0 #ffffff, 0 0 5px #ffaa00 !important;
      transform: none !important;
    }
    body.theme-winxp .btn-tactile:active,
    body.theme-winxp button:active {
      background: linear-gradient(180deg, #dedcd0 0%, #ece9d8 100%) !important;
      box-shadow: inset 1px 1px 2px rgba(0,0,0,0.3) !important;
    }
    body.theme-winxp .btn-red,
    body.theme-winxp .modal-window button.btn-red {
      background: linear-gradient(180deg, #e05338 0%, #c43218 50%, #b02010 100%) !important;
      border: 1px solid #701000 !important;
      box-shadow: inset 1px 1px 0 #ff8a70 !important;
      color: #ffffff !important;
      border-radius: 3px !important;
      font-weight: 900 !important;
      text-shadow: 0 1px 1px rgba(0,0,0,0.5) !important;
    }

    /* WinXP Inputs */
    body.theme-winxp .studio-input,
    body.theme-winxp input,
    body.theme-winxp textarea,
    body.theme-winxp select {
      background: #ffffff !important;
      color: #000000 !important;
      border: 1px solid #7f9db9 !important;
      border-radius: 2px !important;
      box-shadow: inset 1px 1px 1px rgba(0,0,0,0.12) !important;
      font-family: 'Tahoma', 'Fira Code', monospace !important;
    }

    /* WinXP Lobby Cards */
    body.theme-winxp .lobby-card {
      background: rgba(255, 255, 255, 0.88) !important;
      border: 2px solid #7ba7e1 !important;
      border-radius: 6px !important;
      box-shadow: 0 4px 10px rgba(0,0,0,0.2) !important;
      color: #000000 !important;
    }
    body.theme-winxp .lobby-card:hover {
      background: #ffffff !important;
      border-color: #ff9900 !important;
      box-shadow: 0 6px 16px rgba(255, 153, 0, 0.35) !important;
      transform: translateY(-2px) !important;
    }
    body.theme-winxp .lobby-card h3 {
      color: #003399 !important;
    }
    body.theme-winxp .lobby-card p {
      color: #333333 !important;
    }
    body.theme-winxp .lobby-card-tag {
      background: #2a6ed8 !important;
      color: #ffffff !important;
      border-radius: 3px !important;
    }

    /* 4. RETRO SCOREBOARD & STATUS */
    body.theme-retro #globalScoreboard {
      background: #c0c0c0 !important;
      border: 3px solid #808080 !important;
      box-shadow: inset 2px 2px 0 #404040, inset -2px -2px 0 #ffffff !important;
      border-radius: 0 !important;
    }
    body.theme-retro .squad-score {
      background: #000000 !important;
      color: #ff2222 !important;
      font-family: 'Fira Code', monospace !important;
      border: 2px inset #ffffff !important;
      padding: 4px 14px !important;
      border-radius: 2px !important;
      text-shadow: 0 0 6px #ff0000 !important;
      letter-spacing: 2px !important;
      font-size: 1.8rem !important;
    }
    body.theme-retro .squad-card-name {
      color: #000000 !important;
      font-weight: 800 !important;
    }

    /* 5. RETRO BAMBOOZLE MINESWEEPER TILES */
    body.theme-retro .bam-tile {
      background: #c0c0c0 !important;
      color: #000080 !important;
      border-top: 4px solid #ffffff !important;
      border-left: 4px solid #ffffff !important;
      border-right: 4px solid #7b7b7b !important;
      border-bottom: 4px solid #7b7b7b !important;
      box-shadow: inset 1px 1px 0 #dfdfdf !important;
      border-radius: 0 !important;
      font-family: 'Tahoma', 'Fira Code', monospace !important;
      font-weight: 900 !important;
      text-shadow: none !important;
    }
    body.theme-retro .bam-tile:active {
      border-top: 4px solid #7b7b7b !important;
      border-left: 4px solid #7b7b7b !important;
      border-right: 4px solid #ffffff !important;
      border-bottom: 4px solid #ffffff !important;
    }
    body.theme-retro .bam-tile.revealed {
      background: #bdbdbd !important;
      border: 2px solid #7b7b7b !important;
      box-shadow: none !important;
    }

    /* 6. RETRO START BUTTON & START MENU */
    .retro-start-btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: #c0c0c0;
      border-top: 2px solid #ffffff;
      border-left: 2px solid #ffffff;
      border-right: 2px solid #000000;
      border-bottom: 2px solid #000000;
      padding: 4px 12px;
      font-weight: 900;
      font-size: 0.9rem;
      color: #000000;
      cursor: pointer;
      box-shadow: inset 1px 1px 0 #dfdfdf;
      margin-right: 8px;
    }
    body.theme-winxp .retro-start-btn {
      background: linear-gradient(180deg, #388e3c 0%, #4caf50 50%, #2e7d32 100%);
      border: 1px solid #1b5e20;
      border-radius: 0 14px 14px 0;
      color: #ffffff;
      font-style: italic;
      text-shadow: 1px 1px 2px #0a3d0c;
      box-shadow: inset 0 1px 0 #81c784, 2px 0 6px rgba(0,0,0,0.3);
    }
    .retro-start-btn:active {
      border-top: 2px solid #000000;
      border-left: 2px solid #000000;
      border-right: 2px solid #ffffff;
      border-bottom: 2px solid #ffffff;
    }
    .retro-start-menu {
      display: none;
      position: fixed;
      top: 60px;
      left: 14px;
      z-index: 100005;
      background: #c0c0c0;
      border-top: 2px solid #ffffff;
      border-left: 2px solid #ffffff;
      border-right: 2px solid #000000;
      border-bottom: 2px solid #000000;
      box-shadow: 4px 4px 14px rgba(0,0,0,0.5);
      grid-template-columns: 28px 240px;
    }
    body.theme-winxp .retro-start-menu {
      background: #ffffff;
      border: 2px solid #0055ea;
      border-radius: 8px;
      box-shadow: 0 8px 25px rgba(0,0,0,0.5);
    }
    .retro-start-menu.active {
      display: grid;
    }
    .start-menu-sidebar {
      background: linear-gradient(180deg, #000080 0%, #1084d0 100%);
      display: flex;
      align-items: flex-end;
      padding: 8px 4px;
    }
    body.theme-winxp .start-menu-sidebar {
      background: linear-gradient(180deg, #245edb 0%, #1941a5 100%);
    }
    .start-sidebar-text {
      writing-mode: vertical-rl;
      transform: rotate(180deg);
      color: #ffffff;
      font-size: 1.15rem;
      letter-spacing: 2px;
      font-family: 'Tahoma', sans-serif;
    }
    .start-menu-items {
      padding: 4px;
      display: flex;
      flex-direction: column;
    }
    .start-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 12px;
      font-size: 0.85rem;
      color: #000000;
      cursor: pointer;
      border-radius: 2px;
    }
    .start-item:hover {
      background: #000080;
      color: #ffffff;
    }
    body.theme-winxp .start-item:hover {
      background: #2f72dc;
      color: #ffffff;
    }
    .start-divider {
      height: 2px;
      background: #808080;
      border-bottom: 1px solid #ffffff;
      margin: 4px 6px;
    }
    .retro-tray {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 4px 10px;
      background: #c0c0c0;
      border-top: 2px solid #808080;
      border-left: 2px solid #808080;
      border-right: 2px solid #ffffff;
      border-bottom: 2px solid #ffffff;
      font-family: 'Tahoma', monospace;
      font-size: 0.78rem;
      color: #000000;
    }
    body.theme-winxp .retro-tray {
      background: #0c3ea8;
      border: 1px solid #082975;
      color: #ffffff;
      border-radius: 4px;
    }
    .retro-tray-btn {
      background: none;
      border: none;
      cursor: pointer;
      font-size: 1rem;
    }

    /* 7. RETRO SCROLLBARS */
    body.theme-win98 ::-webkit-scrollbar {
      width: 16px;
      height: 16px;
    }
    body.theme-win98 ::-webkit-scrollbar-track {
      background: #e0e0e0;
    }
    body.theme-win98 ::-webkit-scrollbar-thumb {
      background: #c0c0c0;
      border-top: 2px solid #ffffff;
      border-left: 2px solid #ffffff;
      border-right: 2px solid #000000;
      border-bottom: 2px solid #000000;
      border-radius: 0;
    }
    body.theme-winxp ::-webkit-scrollbar {
      width: 16px;
      height: 16px;
    }
    body.theme-winxp ::-webkit-scrollbar-track {
      background: #ece9d8;
    }
    body.theme-winxp ::-webkit-scrollbar-thumb {
      background: linear-gradient(180deg, #c3d9ff 0%, #70a0e0 100%);
      border: 1px solid #003c74;
      border-radius: 3px;
    }

    /* 8. RETRO SCANLINES */
    .retro-scanlines {
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: 99998;
      background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.22) 50%);
      background-size: 100% 4px;
      opacity: 0.6;
    }
    """

    # Inject retro CSS before line 1053 (before </style>\n</head>)
    if "</style>\n</head>" in html:
        html = html.replace("</style>\n</head>", retro_css + "\n</style>\n</head>", 1)
        print("Injected retro CSS successfully.")
    else:
        print("Warning: could not find exact </style>\\n</head>, searching...")
        html = re.sub(r'</style>\s*</head>', retro_css + '\n</style>\n</head>', html, count=1)

    # 2. Add retroScanlines div and retroStartMenu div and Retro Start button into body
    # Let's see: after <div id="crimsonVignette"></div>:
    scanlines_html = """
  <div id="retroScanlines" class="retro-scanlines" aria-hidden="true" style="display:none;"></div>
  
  <!-- RETRO WINDOWS START MENU -->
  <div id="retroStartMenu" class="retro-start-menu" aria-hidden="true">
    <div class="start-menu-sidebar">
      <div class="start-sidebar-text"><b>Windows</b> <span id="retroSidebarVer">Retro</span></div>
    </div>
    <div class="start-menu-items">
      <div class="start-item" onclick="App.openStudio('theme'); RetroSystem.closeStartMenu();">
        <span>🪟</span>
        <span><b>Theme Manager (XP / 98)</b></span>
      </div>
      <div class="start-item" onclick="App.openStudio('branding'); RetroSystem.closeStartMenu();">
        <span>🛠️</span>
        <span>Universal Studio</span>
      </div>
      <div class="start-item" onclick="App.launchView('viewAttendance'); RetroSystem.closeStartMenu();">
        <span>📋</span>
        <span>Attendance Hub</span>
      </div>
      <div class="start-item" onclick="ProfileManager.openModal(); RetroSystem.closeStartMenu();">
        <span>👤</span>
        <span>Profiles &amp; Rosters</span>
      </div>
      <div class="start-item" onclick="App.goLobby(); RetroSystem.closeStartMenu();">
        <span>🏠</span>
        <span>Arcade Lobby</span>
      </div>
      <div class="start-divider"></div>
      <div class="start-item" onclick="App.cycleTheme(); RetroSystem.closeStartMenu();">
        <span>🎨</span>
        <span>Cycle Theme (98 / XP / Cosmos)</span>
      </div>
      <div class="start-divider"></div>
      <div class="start-item" onclick="App.triggerWrapUpCeremony(); RetroSystem.closeStartMenu();">
        <span>🏁</span>
        <span>Shut Down Arcade...</span>
      </div>
    </div>
  </div>
"""
    if '<div id="crimsonVignette"></div>' in html:
        html = html.replace('<div id="crimsonVignette"></div>', '<div id="crimsonVignette"></div>' + scanlines_html, 1)
        print("Injected scanlines and retroStartMenu successfully.")

    # 3. Add retro start button and retro tray to header.top-nav
    # In header: <div class="brand-cluster" ...
    old_brand_cluster = """    <header class="top-nav glass-panel edge-cyan">
      <div class="brand-cluster" onclick="App.goLobby()" title="Return to Animated Lobby">"""
    new_brand_cluster = """    <header class="top-nav glass-panel edge-cyan">
      <button class="retro-start-btn" id="retroStartBtn" onclick="RetroSystem.toggleStartMenu(event)" title="Windows Start Menu">
        <span>🪟</span>
        <span>Start</span>
      </button>
      <div class="brand-cluster" onclick="App.goLobby()" title="Return to Animated Lobby">"""
    if old_brand_cluster in html:
        html = html.replace(old_brand_cluster, new_brand_cluster, 1)
        print("Injected retroStartBtn into header.")
    else:
        print("Warning: old_brand_cluster exact string not found, trying regex...")
        html = re.sub(r'(<header class="top-nav[^>]*>)\s*(<div class="brand-cluster")', r'\1\n      <button class="retro-start-btn" id="retroStartBtn" onclick="RetroSystem.toggleStartMenu(event)" title="Windows Start Menu"><span>🪟</span><span>Start</span></button>\n      \2', html, count=1)

    # In header right cluster: add tray clock and theme quick button
    old_nav_cluster = """        <button class="btn-tactile btn-gold" onclick="App.openStudio('branding')">🛠️ Studio</button>"""
    new_nav_cluster = """        <button class="btn-tactile btn-gold" id="btnStudioNav" onclick="App.openStudio('theme')" title="Universal Studio & Theme Settings">🛠️ Studio</button>
        <button class="btn-tactile" id="btnThemeNav" onclick="App.cycleTheme()" title="Quick Switch Operating System Theme: Cosmos / Windows 98 / Windows XP" style="font-weight:800;">🪟 <span id="navThemeLabel">Theme</span></button>"""
    if old_nav_cluster in html:
        html = html.replace(old_nav_cluster, new_nav_cluster, 1)
        print("Injected btnThemeNav into header cluster.")

    # 4. In Studio modal HTML:
    # Add tab button: <button class="btn-tactile" id="tabBtnTheme" onclick="StudioUI.switchTab('theme')">🪟 Windows XP / 98</button>
    # And in studio header add quick theme switch button
    old_studio_header = """          <h2 style="font-size:1.4rem; font-weight:900; color:var(--gold);">🛠️ Universal Live Studio &amp; Config Manager</h2>
          <p style="font-size:0.78rem; color:var(--text-dim);">Includes Live Search, Bulk Paste Parser, Bamboozle tiles, Vocab Cross-Out, PIQ Time, PyTest 60 Qs, and Arena prompts.</p>
        </div>
        <button class="btn-tactile btn-red" onclick="App.closeStudio()">✕ Close Studio</button>"""
    new_studio_header = """          <h2 style="font-size:1.4rem; font-weight:900; color:var(--gold);">🛠️ Universal Live Studio &amp; Config Manager</h2>
          <p style="font-size:0.78rem; color:var(--text-dim);">Includes Live Search, Windows XP / 98 Retro Themes, Bulk Paste, Bamboozle, Vocab, PIQ Time, PyTest 60 Qs, and Arena prompts.</p>
        </div>
        <div style="display:flex; gap:8px; align-items:center;">
          <button class="btn-tactile btn-gold" id="studioQuickThemeBtn" onclick="App.cycleTheme()" title="Quick-Switch Theme: Cosmos / Windows 98 / Windows XP">🪟 Theme: Cosmos</button>
          <button class="btn-tactile btn-red" onclick="App.closeStudio()">✕ Close Studio</button>
        </div>"""
    if old_studio_header in html:
        html = html.replace(old_studio_header, new_studio_header, 1)
        print("Updated studio header.")

    old_studio_tabs = """        <button class="btn-tactile btn-cyan" id="tabBtnBranding" onclick="StudioUI.switchTab('branding')">🎨 Titles, Emojis &amp; FX</button>"""
    new_studio_tabs = """        <button class="btn-tactile btn-cyan" id="tabBtnBranding" onclick="StudioUI.switchTab('branding')">🎨 Titles, Emojis &amp; FX</button>
        <button class="btn-tactile" id="tabBtnTheme" onclick="StudioUI.switchTab('theme')">🪟 Windows XP / 98 Retro</button>"""
    if old_studio_tabs in html:
        html = html.replace(old_studio_tabs, new_studio_tabs, 1)
        print("Injected tabBtnTheme into studio tabs.")

    # 5. In DEFAULT_APP_CONFIG:
    # Add theme: "cosmos", retroOptions: { sounds: true, scanlines: false },
    old_default_cfg = """  activeTeamCount: 2,
  fx: { starfield: true, meteors: true, nebula: true, glassBlur: true, screenShake: true, confetti: true, soundMuted: false },"""
    new_default_cfg = """  activeTeamCount: 2,
  theme: "cosmos",
  retroOptions: { sounds: true, scanlines: false },
  fx: { starfield: true, meteors: true, nebula: true, glassBlur: true, screenShake: true, confetti: true, soundMuted: false },"""
    if old_default_cfg in html:
        html = html.replace(old_default_cfg, new_default_cfg, 1)
        print("Updated DEFAULT_APP_CONFIG.")

    # 6. Add RetroAudio and RetroSystem implementations
    retro_scripts = """
/* ====================================================================
   RETRO AUDIO & OPERATING SYSTEM INTEGRATION
   Synthesizes authentic Windows 98 & Windows XP chimes & UI sounds via Web Audio API (100% Offline)
   ==================================================================== */
const RetroAudio = (function() {
  let ctx = null;
  function getCtx() {
    if (!ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (AudioCtx) ctx = new AudioCtx();
    }
    if (ctx && ctx.state === "suspended") {
      ctx.resume().catch(() => {});
    }
    return ctx;
  }

  function playTone(freq, type, startTime, duration, gainVal = 0.18) {
    const c = getCtx();
    if (!c) return;
    try {
      const osc = c.createOscillator();
      const g = c.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, startTime);
      g.gain.setValueAtTime(gainVal, startTime);
      g.gain.exponentialRampToValueAtTime(0.0001, startTime + duration);
      osc.connect(g);
      g.connect(c.destination);
      osc.start(startTime);
      osc.stop(startTime + duration);
    } catch(e) {}
  }

  // Windows 98 / 95 Startup Chime (Synthesized Arpeggio: G#3, D#4, G#4, A#4, C5, D#5, G#5)
  function playWin98Startup() {
    const c = getCtx();
    if (!c) return;
    const now = c.currentTime;
    const notes = [
      { f: 207.65, t: 0.00, d: 2.2 },
      { f: 311.13, t: 0.12, d: 2.0 },
      { f: 415.30, t: 0.28, d: 1.8 },
      { f: 466.16, t: 0.44, d: 1.6 },
      { f: 523.25, t: 0.60, d: 1.9 },
      { f: 622.25, t: 0.76, d: 2.4 },
      { f: 830.61, t: 0.96, d: 2.8 }
    ];
    notes.forEach(n => {
      playTone(n.f, "sine", now + n.t, n.d, 0.14);
      playTone(n.f * 2, "triangle", now + n.t, n.d * 0.7, 0.04);
    });
  }

  // Windows XP Startup Fanfare (Synthesized: Eb3, Bb3, Eb4, G4, Ab4, Bb4, Eb5)
  function playWinXPStartup() {
    const c = getCtx();
    if (!c) return;
    const now = c.currentTime;
    const notes = [
      { f: 155.56, t: 0.00, d: 1.4 },
      { f: 233.08, t: 0.15, d: 1.5 },
      { f: 311.13, t: 0.30, d: 1.6 },
      { f: 392.00, t: 0.48, d: 1.7 },
      { f: 415.30, t: 0.65, d: 1.8 },
      { f: 466.16, t: 0.82, d: 1.9 },
      { f: 622.25, t: 1.05, d: 2.5 }
    ];
    notes.forEach(n => {
      playTone(n.f, "triangle", now + n.t, n.d, 0.18);
      playTone(n.f * 1.002, "sine", now + n.t, n.d, 0.12);
    });
  }

  function playClick() {
    const c = getCtx();
    if (!c) return;
    playTone(1200, "square", c.currentTime, 0.02, 0.06);
  }

  function playDing() {
    const c = getCtx();
    if (!c) return;
    playTone(987.77, "sine", c.currentTime, 0.45, 0.22);
  }

  function playChord() {
    const c = getCtx();
    if (!c) return;
    const now = c.currentTime;
    playTone(440, "sawtooth", now, 0.45, 0.14);
    playTone(554.37, "sawtooth", now, 0.45, 0.11);
    playTone(659.25, "sawtooth", now, 0.45, 0.09);
  }

  function playTada() {
    const c = getCtx();
    if (!c) return;
    const now = c.currentTime;
    playTone(523.25, "triangle", now, 0.18, 0.16);
    playTone(659.25, "triangle", now + 0.15, 0.18, 0.16);
    playTone(783.99, "triangle", now + 0.30, 0.55, 0.20);
  }

  return { playWin98Startup, playWinXPStartup, playClick, playDing, playChord, playTada };
})();
window.RetroAudio = RetroAudio;

const RetroSystem = (function() {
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
})();
window.RetroSystem = RetroSystem;
"""
    # Insert RetroAudio before FXEngine
    if "const FXEngine = (function() {" in html:
        html = html.replace("const FXEngine = (function() {", retro_scripts + "\nconst FXEngine = (function() {", 1)
        print("Injected RetroAudio & RetroSystem before FXEngine.")

    # 7. Update FXEngine: check if theme is retro to disable starfield rasterization and meteors
    old_fx_interval = """  setInterval(() => {
    if (window.App && window.App.state && window.App.state.config.fx.meteors && Math.random() < 0.85) {"""
    new_fx_interval = """  setInterval(() => {
    const isRetroTheme = (window.App && window.App.state && window.App.state.config && (window.App.state.config.theme === 'win98' || window.App.state.config.theme === 'winxp'));
    if (isRetroTheme) return; // Temporarily disable meteors in retro theme
    if (window.App && window.App.state && window.App.state.config.fx.meteors && Math.random() < 0.85) {"""
    if old_fx_interval in html:
        html = html.replace(old_fx_interval, new_fx_interval, 1)
        print("Updated FXEngine meteors interval.")

    old_fx_loop = """    if (starfieldPaused) {
      if (hadStarfieldDrawn) {
        sCtx.clearRect(0, 0, W, H);
        hadStarfieldDrawn = false;
      }
    } else if (!now || now - lastStarFrame >= 32) {"""
    new_fx_loop = """    const isRetroMode = (window.App && window.App.state && window.App.state.config && (window.App.state.config.theme === 'win98' || window.App.state.config.theme === 'winxp'));
    if (starfieldPaused || isRetroMode) {
      if (hadStarfieldDrawn) {
        sCtx.clearRect(0, 0, W, H);
        hadStarfieldDrawn = false;
      }
    } else if (!now || now - lastStarFrame >= 32) {"""
    if old_fx_loop in html:
        html = html.replace(old_fx_loop, new_fx_loop, 1)
        print("Updated FXEngine loop to honor isRetroMode.")

    # 8. In StudioUI:
    # Update ALL_TABS to include "theme"
    old_all_tabs = """  const ALL_TABS = [
    "branding", "questions", "bamboozle", "vocab", "syntax", "wheel",
    "attendance", "piq", "pyexam", "meteor", "ttt", "football", "codebreaker", "backup"
  ];"""
    new_all_tabs = """  const ALL_TABS = [
    "branding", "theme", "questions", "bamboozle", "vocab", "syntax", "wheel",
    "attendance", "piq", "pyexam", "meteor", "ttt", "football", "codebreaker", "backup"
  ];"""
    if old_all_tabs in html:
        html = html.replace(old_all_tabs, new_all_tabs, 1)
        print("Added 'theme' to ALL_TABS in StudioUI.")

    # In StudioUI.renderTab:
    # In "branding", inject Theme Switcher Card right at the top
    branding_theme_card = """
        <div class="glass-panel" style="padding:16px; margin-bottom:14px; border:2px solid var(--neon-cyan);">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; flex-wrap:wrap; gap:8px;">
            <div>
              <h4 style="color:var(--gold); margin:0; font-size:1.05rem;">🪟 Retro Operating System Theme</h4>
              <p style="font-size:0.75rem; color:var(--text-dim); margin-top:2px;">Switch whole classroom between Modern Cosmos and authentic Windows 98 / Windows XP aesthetics.</p>
            </div>
            <span style="font-size:0.78rem; font-weight:800; padding:4px 10px; border-radius:12px; background:rgba(255,255,255,0.06); border:1px solid var(--glass-border);">
              Active: <span style="color:var(--neon-cyan);">${c.theme === 'win98' ? '🖥️ Windows 98 Classic' : c.theme === 'winxp' ? '🪟 Windows XP Luna' : '🌌 Deep Cosmos'}</span>
            </span>
          </div>
          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:10px;">
            <button class="btn-tactile ${(!c.theme || c.theme==='cosmos') ? 'btn-cyan' : ''}" onclick="App.setTheme('cosmos')" style="padding:10px; display:flex; align-items:center; gap:10px; text-align:left;">
              <span style="font-size:1.6rem;">🌌</span>
              <div>
                <div style="font-weight:900; font-size:0.85rem;">Deep Cosmos</div>
                <div style="font-size:0.68rem; opacity:0.8;">Neon Glow &amp; Starfield</div>
              </div>
            </button>
            <button class="btn-tactile ${c.theme==='win98' ? 'btn-green' : ''}" onclick="App.setTheme('win98')" style="padding:10px; display:flex; align-items:center; gap:10px; text-align:left;">
              <span style="font-size:1.6rem;">🖥️</span>
              <div>
                <div style="font-weight:900; font-size:0.85rem;">Windows 98</div>
                <div style="font-size:0.68rem; opacity:0.8;">Teal Desktop &amp; 3D Bevels</div>
              </div>
            </button>
            <button class="btn-tactile ${c.theme==='winxp' ? 'btn-gold' : ''}" onclick="App.setTheme('winxp')" style="padding:10px; display:flex; align-items:center; gap:10px; text-align:left;">
              <span style="font-size:1.6rem;">🪟</span>
              <div>
                <div style="font-weight:900; font-size:0.85rem;">Windows XP Luna</div>
                <div style="font-size:0.68rem; opacity:0.8;">Bliss Hills &amp; Royal Blue</div>
              </div>
            </button>
          </div>
        </div>
"""
    old_branding_start = """    if (currentTab === "branding") {
      box.innerHTML = `"""
    new_branding_start = """    if (currentTab === "branding") {
      box.innerHTML = `""" + branding_theme_card
    if old_branding_start in html:
        html = html.replace(old_branding_start, new_branding_start, 1)
        print("Injected theme switcher card into branding tab.")

    # Add currentTab === "theme" handler in StudioUI.renderTab
    theme_tab_markup = """
    // 1B. DEDICATED RETRO OS THEME TAB
    else if (currentTab === "theme") {
      if (!c.retroOptions) c.retroOptions = { sounds: true, scanlines: false };
      box.innerHTML = `
        <div style="display:flex; flex-direction:column; gap:16px;">
          <div class="glass-panel" style="padding:20px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
              <div>
                <h3 style="font-size:1.3rem; font-weight:900; color:var(--gold); margin-bottom:4px;">🪟 Operating System Retro Suite (Windows 98 &amp; XP)</h3>
                <p style="font-size:0.82rem; color:var(--text-dim);">Select a retro theme to transform the entire arcade into authentic 90s/2000s desktop computing nostalgia. When applied, cosmic starfields and heavy shaders are temporarily paused for maximum speed and authenticity.</p>
              </div>
              <button class="btn-tactile btn-cyan" onclick="App.cycleTheme()">🔀 Cycle Next Theme</button>
            </div>

            <!-- THREE THEME TILES -->
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:14px; margin-top:16px;">
              
              <!-- 1. Deep Cosmos -->
              <div class="glass-panel" style="padding:16px; border:2px solid ${(!c.theme || c.theme==='cosmos') ? 'var(--neon-cyan)' : 'var(--glass-border)'}; display:flex; flex-direction:column; justify-content:space-between; background:${(!c.theme || c.theme==='cosmos') ? 'rgba(0,240,255,0.12)' : 'rgba(255,255,255,0.02)'};">
                <div>
                  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                    <span style="font-size:2rem;">🌌</span>
                    ${(!c.theme || c.theme==='cosmos') ? '<span style="font-size:0.75rem; background:var(--neon-cyan); color:#000; font-weight:900; padding:2px 8px; border-radius:10px;">CURRENTLY ACTIVE</span>' : ''}
                  </div>
                  <h4 style="font-size:1.1rem; font-weight:900; color:var(--neon-cyan);">Deep Cosmos Arcade</h4>
                  <p style="font-size:0.78rem; color:var(--text-dim); margin-top:4px;">Original futuristic arcade theme with 210 drifting stars, shooting meteors, cosmic nebula clouds, glassmorphism, and neon glow accents.</p>
                </div>
                <button class="btn-tactile ${(!c.theme || c.theme==='cosmos') ? 'btn-cyan' : ''}" style="margin-top:14px; width:100%;" onclick="App.setTheme('cosmos')">
                  ${(!c.theme || c.theme==='cosmos') ? '✓ Active Theme' : 'Activate Cosmos'}
                </button>
              </div>

              <!-- 2. Windows 98 -->
              <div class="glass-panel" style="padding:16px; border:2px solid ${c.theme==='win98' ? 'var(--green)' : 'var(--glass-border)'}; display:flex; flex-direction:column; justify-content:space-between; background:${c.theme==='win98' ? 'rgba(76,255,76,0.12)' : 'rgba(255,255,255,0.02)'};">
                <div>
                  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                    <span style="font-size:2rem;">🖥️</span>
                    ${c.theme==='win98' ? '<span style="font-size:0.75rem; background:var(--green); color:#000; font-weight:900; padding:2px 8px; border-radius:10px;">CURRENTLY ACTIVE</span>' : ''}
                  </div>
                  <h4 style="font-size:1.1rem; font-weight:900; color:#5cff88;">Windows 98 Classic</h4>
                  <p style="font-size:0.78rem; color:var(--text-dim); margin-top:4px;">Iconic #008080 teal desktop wallpaper, 3D raised and sunken bevels, navy-to-blue titlebars, grey window frames, classic start menu, and Minesweeper Bamboozle tiles.</p>
                </div>
                <button class="btn-tactile ${c.theme==='win98' ? 'btn-green' : ''}" style="margin-top:14px; width:100%;" onclick="App.setTheme('win98')">
                  ${c.theme==='win98' ? '✓ Active Theme' : 'Activate Windows 98'}
                </button>
              </div>

              <!-- 3. Windows XP -->
              <div class="glass-panel" style="padding:16px; border:2px solid ${c.theme==='winxp' ? 'var(--gold)' : 'var(--glass-border)'}; display:flex; flex-direction:column; justify-content:space-between; background:${c.theme==='winxp' ? 'rgba(255,217,102,0.12)' : 'rgba(255,255,255,0.02)'};">
                <div>
                  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                    <span style="font-size:2rem;">🪟</span>
                    ${c.theme==='winxp' ? '<span style="font-size:0.75rem; background:var(--gold); color:#000; font-weight:900; padding:2px 8px; border-radius:10px;">CURRENTLY ACTIVE</span>' : ''}
                  </div>
                  <h4 style="font-size:1.1rem; font-weight:900; color:var(--gold);">Windows XP Luna</h4>
                  <p style="font-size:0.78rem; color:var(--text-dim); margin-top:4px;">Legendary "Bliss" green rolling hills and azure sky wallpaper, glossy Luna Royal Blue window headers, bold green Start button, and soft sand window frames.</p>
                </div>
                <button class="btn-tactile ${c.theme==='winxp' ? 'btn-gold' : ''}" style="margin-top:14px; width:100%;" onclick="App.setTheme('winxp')">
                  ${c.theme==='winxp' ? '✓ Active Theme' : 'Activate Windows XP'}
                </button>
              </div>

            </div>
          </div>

          <!-- RETRO SOUNDS & EFFECTS CONTROL -->
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px;">
            <div class="glass-panel" style="padding:16px;">
              <h4 style="color:var(--neon-pink); margin-bottom:8px;">🔊 Authentic Synthesized Retro Sounds</h4>
              <p style="font-size:0.75rem; color:var(--text-dim); margin-bottom:10px;">Synthesized real-time using Web Audio API oscillators. Zero external audio downloads needed!</p>
              <div class="toggle-row" style="margin-bottom:12px;">
                <span style="font-size:0.85rem; font-weight:600;">Play Startup Fanfare on Theme Switch</span>
                <div class="switch-toggle ${c.retroOptions.sounds !== false ? 'on' : ''}" onclick="App.state.config.retroOptions.sounds = !App.state.config.retroOptions.sounds; App.saveState(); StudioUI.renderTab();"></div>
              </div>
              <div style="display:flex; gap:8px; flex-wrap:wrap;">
                <button class="btn-tactile" onclick="RetroAudio.playWin98Startup()">🎵 Test Win 98</button>
                <button class="btn-tactile" onclick="RetroAudio.playWinXPStartup()">🎵 Test Win XP</button>
                <button class="btn-tactile" onclick="RetroAudio.playDing()">🔔 Ding</button>
                <button class="btn-tactile" onclick="RetroAudio.playTada()">🎉 Tada</button>
                <button class="btn-tactile" onclick="RetroAudio.playChord()">⚠️ Chord</button>
              </div>
            </div>

            <div class="glass-panel" style="padding:16px;">
              <h4 style="color:var(--neon-cyan); margin-bottom:8px;">📺 Retro Display Shaders &amp; Features</h4>
              <p style="font-size:0.75rem; color:var(--text-dim); margin-bottom:10px;">Toggle vintage CRT hardware scanlines and shortcuts.</p>
              <div class="toggle-row" style="margin-bottom:12px;">
                <span style="font-size:0.85rem; font-weight:600;">CRT Scanlines Scan Overlay</span>
                <div class="switch-toggle ${c.retroOptions.scanlines ? 'on' : ''}" onclick="App.state.config.retroOptions.scanlines = !App.state.config.retroOptions.scanlines; App.applyConfigToDOM(); App.saveState(); StudioUI.renderTab();"></div>
              </div>
              <div style="font-size:0.75rem; color:var(--text-dim); line-height:1.4;">
                💡 <b>Pro-Tip:</b> In retro mode, you can also click the <b>🪟 Start</b> button on the top left navigation bar to open the authentic Windows Start Menu!
              </div>
            </div>
          </div>
        </div>
      `;
    }
"""
    # Insert theme_tab_markup before questions tab
    old_questions_start = '    else if (currentTab === "questions") {'
    if old_questions_start in html:
        html = html.replace(old_questions_start, theme_tab_markup + "\n    " + old_questions_start, 1)
        print("Injected currentTab === 'theme' into StudioUI.renderTab.")

    # 9. Update App.applyConfigToDOM to handle c.theme and starfield pausing/resuming
    old_apply_config = """  function applyConfigToDOM() {
    const c = state.config;
    document.getElementById("navAppEmoji").textContent = c.appEmoji || "🌌";
    document.getElementById("navAppTitle").textContent = c.appTitle || "Nexus Classroom Arcade";
    document.getElementById("navAppSubtitle").textContent = c.appSubtitle || "";
    document.getElementById("lobbyHeroHeading").textContent = c.lobbyHeading || "";
    document.getElementById("lobbyHeroDesc").textContent = c.lobbyDesc || "";
    const quickInp = document.getElementById("bamTileCountQuick");
    if (quickInp) quickInp.value = c.bamboozleTileCount || 25;
    const badge = document.getElementById("studioBamCount");
    if (badge) badge.textContent = c.bamboozleTileCount || 25;
    document.getElementById("nebulaLayer").classList.toggle("disabled", !c.fx.nebula);
    document.body.classList.toggle("no-blur", !c.fx.glassBlur);
    document.body.classList.toggle("projector-mode", !!c.projectorMode);
    document.body.classList.toggle("focus-mode-active", !!c.focusMode);"""

    new_apply_config = """  function applyConfigToDOM() {
    const c = state.config;
    if (!c.theme) c.theme = "cosmos";
    if (!c.retroOptions) c.retroOptions = { sounds: true, scanlines: false };

    document.getElementById("navAppEmoji").textContent = c.appEmoji || "🌌";
    document.getElementById("navAppTitle").textContent = c.appTitle || "Nexus Classroom Arcade";
    document.getElementById("navAppSubtitle").textContent = c.appSubtitle || "";
    document.getElementById("lobbyHeroHeading").textContent = c.lobbyHeading || "";
    document.getElementById("lobbyHeroDesc").textContent = c.lobbyDesc || "";
    const quickInp = document.getElementById("bamTileCountQuick");
    if (quickInp) quickInp.value = c.bamboozleTileCount || 25;
    const badge = document.getElementById("studioBamCount");
    if (badge) badge.textContent = c.bamboozleTileCount || 25;

    // RETRO THEME MANAGEMENT & STARFIELD DISABLING
    const isRetro = c.theme === "win98" || c.theme === "winxp";
    document.body.classList.toggle("theme-win98", c.theme === "win98");
    document.body.classList.toggle("theme-winxp", c.theme === "winxp");
    document.body.classList.toggle("theme-retro", isRetro);

    const sCanvas = document.getElementById("starsCanvas");
    const neb = document.getElementById("nebulaLayer");

    if (isRetro) {
      // Temporarily disable starfield and nebula
      if (sCanvas) sCanvas.style.display = "none";
      if (neb) neb.style.display = "none";
      if (window.FXEngine && typeof FXEngine.pauseStarfield === "function") {
        FXEngine.pauseStarfield();
      }
    } else {
      // Restore starfield and nebula
      if (sCanvas) sCanvas.style.display = "";
      if (neb) {
        neb.style.display = "";
        neb.classList.toggle("disabled", !c.fx.nebula);
      }
      if (window.FXEngine && typeof FXEngine.resumeStarfield === "function" && c.fx.starfield) {
        FXEngine.resumeStarfield();
      }
    }

    const scanlinesEl = document.getElementById("retroScanlines");
    if (scanlinesEl) {
      scanlinesEl.style.display = (isRetro && c.retroOptions.scanlines) ? "block" : "none";
    }

    const quickThemeBtn = document.getElementById("studioQuickThemeBtn");
    if (quickThemeBtn) {
      quickThemeBtn.textContent = c.theme === 'win98' ? '🖥️ Win 98' : c.theme === 'winxp' ? '🪟 Win XP' : '🌌 Cosmos';
    }
    const navThemeLabel = document.getElementById("navThemeLabel");
    if (navThemeLabel) {
      navThemeLabel.textContent = c.theme === 'win98' ? 'Win 98' : c.theme === 'winxp' ? 'Win XP' : 'Cosmos';
    }
    const sideVer = document.getElementById("retroSidebarVer");
    if (sideVer) {
      sideVer.textContent = c.theme === 'winxp' ? 'XP' : '98';
    }

    document.body.classList.toggle("no-blur", !c.fx.glassBlur || isRetro);
    document.body.classList.toggle("projector-mode", !!c.projectorMode);
    document.body.classList.toggle("focus-mode-active", !!c.focusMode);"""

    if old_apply_config in html:
        html = html.replace(old_apply_config, new_apply_config, 1)
        print("Updated applyConfigToDOM.")

    # 10. Add App.setTheme and App.cycleTheme
    app_theme_methods = """
  function setTheme(t) {
    if (t !== "cosmos" && t !== "win98" && t !== "winxp") t = "cosmos";
    state.config.theme = t;
    applyConfigToDOM();
    if (typeof RetroAudio !== "undefined" && state.config.retroOptions?.sounds !== false) {
      if (t === "win98") RetroAudio.playWin98Startup();
      else if (t === "winxp") RetroAudio.playWinXPStartup();
      else RetroAudio.playDing();
    }
    saveState();
    if (window.StudioUI && typeof StudioUI.renderTab === "function") {
      StudioUI.renderTab();
    }
    const nameMap = { cosmos: "🌌 Deep Cosmos (Arcade)", win98: "🖥️ Windows 98 Classic", winxp: "🪟 Windows XP Luna" };
    showToast(`🪟 Theme switched to: ${nameMap[t] || t}`);
  }

  function cycleTheme() {
    const cur = state.config.theme || "cosmos";
    const next = cur === "cosmos" ? "win98" : cur === "win98" ? "winxp" : "cosmos";
    setTheme(next);
  }
"""
    # Insert app_theme_methods before openStudio
    if "function openStudio(" in html:
        html = html.replace("function openStudio(", app_theme_methods + "\n  function openStudio(", 1)
        print("Injected setTheme and cycleTheme into App.")

    # Export setTheme and cycleTheme in App return object
    old_app_return = "return { exportSingleHTML, state, loadState, saveState, getFilteredArenaPool,"
    new_app_return = "return { setTheme, cycleTheme, exportSingleHTML, state, loadState, saveState, getFilteredArenaPool,"
    if old_app_return in html:
        html = html.replace(old_app_return, new_app_return, 1)
        print("Exported setTheme and cycleTheme from App.")

    # 11. Write back index.html and update Nima_s_arcade_V3-4.html and public copies
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Updated index.html, new size: {len(html)}")

    with open("Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Updated root Nima_s_arcade_V3-4.html")

    with open("public/Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Updated public/Nima_s_arcade_V3-4.html")

if __name__ == "__main__":
    main()
