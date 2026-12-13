with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# -------------------------------------------------------------------------
# 1. FIX FXEngine.pauseStarfield TO CANCEL rAF IMMEDIATELY (0% GPU USAGE)
# -------------------------------------------------------------------------

old_pause_fx = '''  function pauseStarfield() { starfieldPaused = true; }
  function resumeStarfield() { starfieldPaused = false; wakeLoop(); }'''

new_pause_fx = '''  function pauseStarfield() {
    starfieldPaused = true;
    if (animFrameId) {
      cancelAnimationFrame(animFrameId);
      animFrameId = null;
    }
    animRunning = false;
    const sc = document.getElementById("starsCanvas");
    if (sc) {
      const cx = sc.getContext("2d");
      if (cx) cx.clearRect(0, 0, sc.width, sc.height);
    }
  }
  function resumeStarfield() {
    starfieldPaused = false;
    wakeLoop();
  }'''

if old_pause_fx in content:
    content = content.replace(old_pause_fx, new_pause_fx)
    print("Updated FXEngine.pauseStarfield with immediate cancelAnimationFrame!")

# -------------------------------------------------------------------------
# 2. ENHANCE WIN98 CSS FOR 100% RETRO FIDELITY AND ZERO GPU BOTTLENECK
# -------------------------------------------------------------------------

css_win98_start = content.find('    /* 2. WINDOWS 98 THEME SPECIFIC */')
css_win98_end = content.find('    /* 3. WINDOWS XP THEME SPECIFIC */')

if css_win98_start == -1 or css_win98_end == -1:
    raise ValueError("Could not find win98 CSS boundaries")

new_win98_css = '''    /* 2. WINDOWS 98 THEME SPECIFIC - 100% AUTHENTIC LEGACY ZERO-GPU OVERHAUL */
    body.theme-win98 {
      background: #008080 !important; /* Iconic Classic Teal Desktop */
      color: #000000 !important;
      font-family: 'Tahoma', 'MS Sans Serif', 'Segoe UI', system-ui, sans-serif !important;
    }

    /* ZERO GPU USAGE: Eliminate all multi-pass fragment shaders, blurs, and glows in Win98 */
    body.theme-win98,
    body.theme-win98 *,
    body.theme-win98 *::before,
    body.theme-win98 *::after {
      backdrop-filter: none !important;
      -webkit-backdrop-filter: none !important;
      text-shadow: none !important;
      filter: none !important;
      box-shadow: none !important;
      transition: none !important;
    }

    /* Completely suppress ambient space layers in Windows 98 */
    body.theme-win98 #starsCanvas,
    body.theme-win98 #confettiCanvas,
    body.theme-win98 #nebulaLayer,
    body.theme-win98 .nebula-blob,
    body.theme-win98 #crimsonVignette,
    body.theme-win98 .scene-transition-overlay {
      display: none !important;
      opacity: 0 !important;
      animation: none !important;
      will-change: auto !important;
    }

    /* Modal Backdrop in Win98: Simple 25% tint without expensive GPU blur */
    body.theme-win98 .modal-backdrop {
      background: rgba(0, 0, 0, 0.35) !important;
      backdrop-filter: none !important;
      -webkit-backdrop-filter: none !important;
    }

    /* Authentic 3D Beveled Window Frames */
    body.theme-win98 .glass-panel,
    body.theme-win98 .modal-window,
    body.theme-win98 .view-section,
    body.theme-win98 .profile-card,
    body.theme-win98 .att-row-card,
    body.theme-win98 .hud-card,
    body.theme-win98 .team-pod,
    body.theme-win98 .dice-stage-box,
    body.theme-win98 .xray-drawer {
      background: #c0c0c0 !important;
      color: #000000 !important;
      border-top: 2px solid #ffffff !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #000000 !important;
      border-bottom: 2px solid #000000 !important;
      box-shadow: inset 1px 1px 0px #dfdfdf, inset -1px -1px 0px #808080, 2px 2px 0px rgba(0,0,0,0.5) !important;
      border-radius: 0 !important;
      font-family: 'Tahoma', 'MS Sans Serif', sans-serif !important;
    }

    /* Remove neon border wrappers in Win98 */
    body.theme-win98 .edge-gold,
    body.theme-win98 .edge-magenta,
    body.theme-win98 .edge-cyan {
      box-shadow: inset 1px 1px 0px #dfdfdf, inset -1px -1px 0px #808080, 2px 2px 0px rgba(0,0,0,0.5) !important;
      border-color: #000000 !important;
    }

    /* Authentic Windows 98 Gradient Titlebars */
    body.theme-win98 .modal-window > div:first-child,
    body.theme-win98 .lobby-hero-card > div:first-child,
    body.theme-win98 .retro-win-header,
    body.theme-win98 .xray-drawer > div:first-child {
      background: linear-gradient(90deg, #000080 0%, #1084d0 100%) !important;
      color: #ffffff !important;
      font-family: 'Tahoma', 'MS Sans Serif', sans-serif !important;
      font-weight: bold !important;
      font-size: 0.82rem !important;
      padding: 3px 6px !important;
      border-radius: 0 !important;
      display: flex !important;
      align-items: center !important;
      justify-content: space-between !important;
      letter-spacing: 0.2px !important;
      margin: 0 0 8px 0 !important;
      border-bottom: 1px solid #000000 !important;
    }
    body.theme-win98 .modal-window > div:first-child *,
    body.theme-win98 .lobby-hero-card > div:first-child *,
    body.theme-win98 .retro-win-header *,
    body.theme-win98 .xray-drawer > div:first-child * {
      color: #ffffff !important;
      font-family: 'Tahoma', 'MS Sans Serif', sans-serif !important;
    }

    /* Authentic Windows 98 Square Close Button */
    body.theme-win98 .modal-window > div:first-child button,
    body.theme-win98 .xray-drawer > div:first-child button {
      width: 18px !important;
      height: 16px !important;
      min-width: 18px !important;
      padding: 0 !important;
      background: #c0c0c0 !important;
      color: #000000 !important;
      border-top: 1px solid #ffffff !important;
      border-left: 1px solid #ffffff !important;
      border-right: 1px solid #000000 !important;
      border-bottom: 1px solid #000000 !important;
      box-shadow: inset 1px 1px 0px #dfdfdf !important;
      font-family: monospace !important;
      font-size: 10px !important;
      font-weight: 900 !important;
      line-height: 14px !important;
      text-align: center !important;
      border-radius: 0 !important;
      margin: 0 !important;
    }
    body.theme-win98 .modal-window > div:first-child button:active,
    body.theme-win98 .xray-drawer > div:first-child button:active {
      border-top: 1px solid #000000 !important;
      border-left: 1px solid #000000 !important;
      border-right: 1px solid #ffffff !important;
      border-bottom: 1px solid #ffffff !important;
    }

    /* Windows 98 Property Sheet Tabs (Studio Modal) */
    body.theme-win98 .studio-tabs {
      display: flex !important;
      flex-wrap: wrap !important;
      gap: 2px !important;
      border-bottom: 2px solid #ffffff !important;
      background: #c0c0c0 !important;
      padding: 2px 4px 0 !important;
      margin-bottom: 0 !important;
    }
    body.theme-win98 .studio-tabs button {
      background: #c0c0c0 !important;
      color: #000000 !important;
      border-top: 2px solid #ffffff !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #000000 !important;
      border-bottom: none !important;
      border-radius: 3px 3px 0 0 !important;
      box-shadow: none !important;
      padding: 4px 9px !important;
      font-size: 0.76rem !important;
      font-family: 'Tahoma', sans-serif !important;
      font-weight: normal !important;
      margin-bottom: -2px !important;
      cursor: pointer !important;
    }
    body.theme-win98 .studio-tabs button.btn-cyan,
    body.theme-win98 .studio-tabs button.active {
      font-weight: bold !important;
      border-bottom: 2px solid #c0c0c0 !important;
      padding-top: 6px !important;
      z-index: 2 !important;
      outline: none !important;
    }
    body.theme-win98 #studioContentArea {
      background: #c0c0c0 !important;
      color: #000000 !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #000000 !important;
      border-bottom: 2px solid #000000 !important;
      box-shadow: inset 1px 1px 0px #dfdfdf, inset -1px -1px 0px #808080 !important;
      padding: 14px !important;
    }

    /* Windows 98 Authentic Tactile Buttons */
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
      font-family: 'Tahoma', 'MS Sans Serif', sans-serif !important;
      font-weight: bold !important;
      font-size: 0.8rem !important;
      text-shadow: none !important;
      transform: none !important;
    }
    body.theme-win98 .btn-tactile:hover,
    body.theme-win98 button:hover {
      background: #d4d4d4 !important;
      transform: none !important;
      filter: none !important;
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

    /* Windows 98 Recessed White Text Inputs */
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
      font-family: 'Tahoma', 'Courier New', monospace !important;
      font-size: 0.84rem !important;
    }

    /* Windows 98 Challenge Prompt Box */
    body.theme-win98 #chPromptText {
      background: #ffffff !important;
      color: #000000 !important;
      border-top: 2px solid #808080 !important;
      border-left: 2px solid #808080 !important;
      border-right: 2px solid #ffffff !important;
      border-bottom: 2px solid #ffffff !important;
      box-shadow: inset 1px 1px 0px #000000 !important;
      padding: 14px !important;
      font-family: 'Tahoma', sans-serif !important;
      border-radius: 0 !important;
    }
    body.theme-win98 #chTaskBadgeArea .task-badge-pill,
    body.theme-win98 .task-badge-pill {
      background: #000080 !important;
      color: #ffffff !important;
      border: 1px solid #ffffff !important;
      border-radius: 0 !important;
      font-family: 'Tahoma', sans-serif !important;
      font-size: 0.74rem !important;
    }

    /* Windows 98 MS-DOS Prompt Style for Terminal Screen */
    body.theme-win98 .terminal-screen {
      background: #000000 !important;
      color: #c0c0c0 !important;
      border-top: 2px solid #808080 !important;
      border-left: 2px solid #808080 !important;
      border-right: 2px solid #ffffff !important;
      border-bottom: 2px solid #ffffff !important;
      box-shadow: inset 1px 1px 0px #000000 !important;
      border-radius: 0 !important;
      font-family: 'Courier New', monospace !important;
    }

    /* All text in Win98 defaults to readable black */
    body.theme-win98 h1,
    body.theme-win98 h2,
    body.theme-win98 h3,
    body.theme-win98 h4,
    body.theme-win98 h5,
    body.theme-win98 p,
    body.theme-win98 label,
    body.theme-win98 span:not(.win98-icon-label):not(.win98-app-titlebar *):not(#chTaskBadgeArea *) {
      color: #000000 !important;
      font-family: 'Tahoma', 'MS Sans Serif', sans-serif !important;
    }

    /* Win98 Global Scoreboard */
    body.theme-win98 #globalScoreboard {
      background: #c0c0c0 !important;
      border-top: 2px solid #ffffff !important;
      border-left: 2px solid #ffffff !important;
      border-right: 2px solid #000000 !important;
      border-bottom: 2px solid #000000 !important;
      box-shadow: inset 1px 1px 0px #dfdfdf, inset -1px -1px 0px #808080, 2px 2px 0px rgba(0,0,0,0.5) !important;
      border-radius: 0 !important;
    }
    body.theme-win98 .team-pod {
      background: #dfdfdf !important;
      border: 1px solid #808080 !important;
      color: #000000 !important;
      border-radius: 0 !important;
    }
    body.theme-win98 .team-pod.active-turn {
      background: #000080 !important;
      border: 1px solid #000000 !important;
      color: #ffffff !important;
    }
    body.theme-win98 .team-pod.active-turn * {
      color: #ffffff !important;
    }
'''

content = content[:css_win98_start] + new_win98_css + content[css_win98_end:]
print("Updated Win98 CSS block for 100% retro fidelity and zero GPU bottleneck!")

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Stage 5 (Win98 Overhaul) complete!")
