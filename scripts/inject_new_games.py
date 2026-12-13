#!/usr/bin/env python3
import re
import sys

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Update DEFAULT_APP_CONFIG.lobbyCards around line 2934
    meteor_card = '{ id: "viewMeteorDefense", domain: "ALL", emoji: "☄️", tag: "Velocity Laser Defense", title: "Galactic Meteor Defense", desc: "Defend your classroom outpost from descending vocabulary asteroids! Blast correct linguistic comets and trigger EMP shields." },'
    
    new_cards = """{ id: "viewMeteorDefense", domain: "ALL", emoji: "☄️", tag: "Velocity Laser Defense", title: "Galactic Meteor Defense", desc: "Defend your classroom outpost from descending vocabulary asteroids! Blast correct linguistic comets and trigger EMP shields." },
    { id: "viewTicTacToe", domain: "ALL", emoji: "❌", tag: "Numbered 1–9 · Zero Questions", title: "Galactic Tic-Tac-Toe", desc: "Giant glowing 1–9 grid for CEFR A1! Includes Classic 3-in-a-Row, Infinity 3-Mark Mode (no ties!), and Mystery Power-Blocks." },
    { id: "viewFootballArena", domain: "ALL", emoji: "⚽", tag: "Saved 4-Pass Chain · Zones 1–6", title: "Galactic Striker Football", desc: "Answer 4 questions to pass across your animated allies (progress stays saved on turnovers!), then shout a Goal Corner (1–6)!" },"""

    if meteor_card in html and "viewTicTacToe" not in html[:html.find("DEFAULT_APP_CONFIG") + 3500]:
        html = html.replace(meteor_card, new_cards, 1)
        print("Inserted viewTicTacToe and viewFootballArena into DEFAULT_APP_CONFIG.")
    else:
        print("Notice: looking for viewMeteorDefense card via regex...")
        html = re.sub(
            r'(\{ id: "viewMeteorDefense", domain: "ALL", emoji: "☄️",.*?\},\n)',
            r'\1    { id: "viewTicTacToe", domain: "ALL", emoji: "❌", tag: "Numbered 1–9 · Zero Questions", title: "Galactic Tic-Tac-Toe", desc: "Giant glowing 1–9 grid for CEFR A1! Includes Classic 3-in-a-Row, Infinity 3-Mark Mode (no ties!), and Mystery Power-Blocks." },\n    { id: "viewFootballArena", domain: "ALL", emoji: "⚽", tag: "Saved 4-Pass Chain · Zones 1–6", title: "Galactic Striker Football", desc: "Answer 4 questions to pass across your animated allies (progress stays saved on turnovers!), then shout a Goal Corner (1–6)!" },\n',
            html,
            count=1
        )

    # 2. Extract Javascript from attachment
    with open("public/assets/aistudio/Paste_October_24__2026_-_1_48PM_127da879", "r", encoding="utf-8") as fa:
        asset_text = fa.read()

    # Extract ArcadeSFX
    sfx_match = re.search(r'const ArcadeSFX = \(function\(\) \{.*?return \{ whistle, passKick, kickBall, stadiumGoalHorn, crossbarClang \};\s*\}\)\(\);', asset_text, re.DOTALL)
    arcade_sfx_code = sfx_match.group(0) if sfx_match else ""

    # Extract TicTacToeMod code
    ttt_match = re.search(r'window\.TicTacToeMod = \(function\(\) \{.*?\n  \}\)\(\);', asset_text, re.DOTALL)
    ttt_code = ttt_match.group(0) if ttt_match else ""

    # Add customizer methods to TicTacToeMod: openEditor, saveConfig
    ttt_customizer = """
    function openEditor() {
      const modeSel = document.getElementById("tttConfigModeSelect");
      const giftEl = document.getElementById("tttPerkGiftPts");
      const doubleEl = document.getElementById("tttPerkDoubleTurnPts");
      const stealEl = document.getElementById("tttPerkStealPts");
      const phraseEl = document.getElementById("tttCustomPhrases");

      if (modeSel) modeSel.value = ruleMode;
      if (giftEl) giftEl.value = (powerMap && powerMap[0] && powerMap[0].pts) || 15;
      if (doubleEl) doubleEl.value = 5;
      if (stealEl) stealEl.value = 10;
      if (phraseEl) phraseEl.value = 'Number 5, please!\\nI want block 1 (Top Left)!\\nBlock 9 to win!\\nBlock them on number 3!';

      const modal = document.getElementById("tttEditorModal");
      if (modal) modal.classList.add("active");
    }

    function saveConfig() {
      const modeSel = document.getElementById("tttConfigModeSelect");
      if (modeSel) {
        ruleMode = modeSel.value || "classic";
        const ruleSel = document.getElementById("tttRuleModeSelect");
        if (ruleSel) ruleSel.value = ruleMode;
      }
      resetBoard();
      document.getElementById("tttEditorModal")?.classList.remove("active");
      if (typeof App !== "undefined") App.showToast("Saved Tic-Tac-Toe settings!");
    }
"""

    # Inject into TicTacToeMod before return
    ttt_code = ttt_code.replace(
        "return { setRuleMode, shufflePowerTiles, resetBoard, claimCell, undoMove, render };",
        ttt_customizer + "\n    return { setRuleMode, shufflePowerTiles, resetBoard, claimCell, undoMove, render, openEditor, saveConfig };"
    )

    # Extract FootballArenaMod code
    fb_match = re.search(r'window\.FootballArenaMod = \(function\(\) \{.*?\n  \}\)\(\);', asset_text, re.DOTALL)
    fb_code = fb_match.group(0) if fb_match else ""

    # Add customizer methods to FootballArenaMod: openEditor, saveConfig
    fb_customizer = """
    let requiredPasses = 4;

    function openEditor() {
      const pSel = document.getElementById("fbConfigPassesReq");
      const fbMult = document.getElementById("fbConfigFireballMult");
      if (pSel) pSel.value = String(requiredPasses);
      if (fbMult) fbMult.value = fireballActive ? "3" : "2";

      for (let i = 1; i <= 6; i++) {
        const inp = document.getElementById(`fbZonePts${i}`);
        const z = ZONES.find(item => item.id === i);
        if (inp && z) inp.value = z.pts;
      }

      const modal = document.getElementById("fbEditorModal");
      if (modal) modal.classList.add("active");
    }

    function saveConfig() {
      const pSel = document.getElementById("fbConfigPassesReq");
      if (pSel) requiredPasses = parseInt(pSel.value, 10) || 4;

      for (let i = 1; i <= 6; i++) {
        const inp = document.getElementById(`fbZonePts${i}`);
        const z = ZONES.find(item => item.id === i);
        if (inp && z) z.pts = parseInt(inp.value, 10) || z.pts;
      }

      const col1 = document.getElementById("fbKitCol1")?.value;
      const col2 = document.getElementById("fbKitCol2")?.value;
      if (col1 && TEAM_KITS[1]) TEAM_KITS[1].jersey = col1;
      if (col2 && TEAM_KITS[2]) TEAM_KITS[2].jersey = col2;

      document.getElementById("fbEditorModal")?.classList.remove("active");
      renderHUD();
      if (typeof App !== "undefined") App.showToast("Saved Galactic Football settings!");
    }
"""

    # In FootballArenaMod, ensure drawStadium pauses when view is inactive!
    fb_code = fb_code.replace(
        "const canvas = document.getElementById(\"fbPitchCanvas\");\n        if (canvas) {",
        """const fbSec = document.getElementById("viewFootballArena");
        if (!fbSec || !fbSec.classList.contains("active") || document.hidden) {
          animLoopRunning = false;
          return; // Pause canvas loop when inactive to eliminate GPU bottleneck!
        }
        const canvas = document.getElementById("fbPitchCanvas");
        if (canvas) {"""
    )

    # Inject into FootballArenaMod before return
    fb_code = fb_code.replace(
        "return {\n      toggleKeeperColorMode,",
        fb_customizer + "\n    return {\n      openEditor,\n      saveConfig,\n      toggleKeeperColorMode,"
    )

    # Keyboard shortcuts & registration script block
    combined_script = f"""
/* ====================================================================
   EXPANSION PACK: GALACTIC TIC-TAC-TOE & GALACTIC STRIKER FOOTBALL
   ==================================================================== */
(function() {{
  {arcade_sfx_code}

  {ttt_code}

  {fb_code}

  // Register both games with NexusRegistry
  function registerExpansionGames() {{
    if (typeof NexusRegistry !== "undefined" && typeof NexusRegistry.registerGame === "function") {{
      NexusRegistry.registerGame({{
        id: "viewTicTacToe",
        domain: "ALL",
        emoji: "❌",
        tag: "Numbered 1–9 · Zero Questions",
        title: "Galactic Tic-Tac-Toe",
        desc: "Giant glowing 1–9 grid for CEFR A1! Includes Classic 3-in-a-Row, Infinity 3-Mark Mode (no ties!), and Mystery Power-Blocks.",
        onInit: () => {{
          if (window.TicTacToeMod) TicTacToeMod.resetBoard();
        }},
        onLaunch: () => {{
          if (window.TicTacToeMod) TicTacToeMod.render();
        }}
      }});

      NexusRegistry.registerGame({{
        id: "viewFootballArena",
        domain: "ALL",
        emoji: "⚽",
        tag: "Saved 4-Pass Chain · Zones 1–6",
        title: "Galactic Striker Football",
        desc: "Answer 4 questions to pass across your animated allies (progress stays saved on turnovers!), then shout a Goal Corner (1–6)!",
        onInit: () => {{
          if (window.FootballArenaMod) FootballArenaMod.syncPitchToActiveTeam();
        }},
        onLaunch: () => {{
          if (window.FootballArenaMod) {{
            FootballArenaMod.syncPitchToActiveTeam();
            FootballArenaMod.renderHUD();
            FootballArenaMod.startLoop();
          }}
        }}
      }});
    }}

    // Ensure lobby cards container has these cards
    if (window.App && typeof window.App.syncLobbyCards === "function") {{
      window.App.syncLobbyCards();
    }}
  }}

  // Teacher Keyboard Shortcuts
  window.addEventListener("keydown", (e) => {{
    const tag = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : "";
    if (tag === "input" || tag === "textarea" || tag === "select" || e.target.isContentEditable) return;
    if (document.querySelector(".modal-backdrop.active")) return;

    const tttSec = document.getElementById("viewTicTacToe");
    if (tttSec && tttSec.classList.contains("active")) {{
      if (/^[1-9]$/.test(e.key)) {{
        e.preventDefault();
        TicTacToeMod.claimCell(parseInt(e.key, 10) - 1);
      }} else if (e.key === "Backspace" || e.key.toLowerCase() === "u") {{
        e.preventDefault();
        TicTacToeMod.undoMove();
      }}
      return;
    }}

    const fbSec = document.getElementById("viewFootballArena");
    if (fbSec && fbSec.classList.contains("active")) {{
      if (e.key.toLowerCase() === "c" || e.key === "Enter") {{
        e.preventDefault();
        FootballArenaMod.recordAnswer(true);
      }} else if (e.key.toLowerCase() === "x" || e.key.toLowerCase() === "w") {{
        e.preventDefault();
        FootballArenaMod.recordAnswer(false);
      }} else if (/^[1-6]$/.test(e.key)) {{
        e.preventDefault();
        FootballArenaMod.selectZone(parseInt(e.key, 10));
      }}
    }}
  }});

  if (document.readyState === "loading") {{
    document.addEventListener("DOMContentLoaded", registerExpansionGames);
  }} else {{
    registerExpansionGames();
  }}
}})();
"""

    if "window.TicTacToeMod" not in html:
        html = html.replace("</body>", f"<script>\n{combined_script}\n</script>\n</body>", 1)
        print("Injected TicTacToeMod, FootballArenaMod, SFX, and keyboard shortcuts.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Step 4 complete. index.html now has full games and customizers.")

if __name__ == "__main__":
    main()
