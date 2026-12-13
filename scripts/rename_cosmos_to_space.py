#!/usr/bin/env python3
import re
import sys

def rename_in_html(content):
    # 1. CSS variable definitions and comments
    content = content.replace("ULTRA-DEEP COSMOS AESTHETIC", "ULTRA-DEEP SPACE AESTHETIC")
    content = content.replace("--cosmos-1:", "--space-1:")
    content = content.replace("--cosmos-2:", "--space-2:")
    content = content.replace("/* Hide Cosmos top navbar in Windows 98", "/* Hide Space top navbar in Windows 98")

    # 2. Config & Theme IDs
    content = content.replace('theme: "cosmos"', 'theme: "space"')
    content = content.replace("if (!c.theme) c.theme = \"cosmos\";", "if (!c.theme || c.theme === \"cosmos\") c.theme = \"space\";")
    
    # 3. Quick Theme Buttons & Labels
    content = content.replace(
        'title="Quick Switch Operating System Theme: Cosmos / Windows 98 / Windows XP"',
        'title="Quick Switch Operating System Theme: Space / Windows 98 / Windows XP"'
    )
    content = content.replace(
        'title="Quick-Switch Theme: Cosmos / Windows 98 / Windows XP">🪟 Theme: Cosmos</button>',
        'title="Quick-Switch Theme: Space / Windows 98 / Windows XP">🪟 Theme: Space</button>'
    )
    content = content.replace(
        'title="Quick-Switch Theme: Space / Windows 98 / Windows XP">🪟 Theme: Cosmos</button>',
        'title="Quick-Switch Theme: Space / Windows 98 / Windows XP">🪟 Theme: Space</button>'
    )
    content = content.replace(
        'title="Quick-Switch Theme: Cosmos / Windows 98 / Windows XP"',
        'title="Quick-Switch Theme: Space / Windows 98 / Windows XP"'
    )
    content = content.replace('(Click to Cycle: 98 / XP / Cosmos)', '(Click to Cycle: 98 / XP / Space)')
    content = content.replace('Cycle Theme (98 / XP / Cosmos)', 'Cycle Theme (98 / XP / Space)')
    content = content.replace('Change Theme (XP/98/Cosmos)', 'Change Theme (XP/98/Space)')
    content = content.replace('OS Theme Manager (XP/98/Cosmos)', 'OS Theme Manager (XP/98/Space)')

    # 4. In Studio Theme UI
    content = content.replace('Switch whole classroom between Modern Cosmos and authentic Windows 98', 'Switch whole classroom between Modern Space and authentic Windows 98')
    content = content.replace(
        "Active: <span style=\"color:var(--neon-cyan);\">${c.theme === 'win98' ? '🖥️ Windows 98 Classic' : c.theme === 'winxp' ? '🪟 Windows XP Luna' : '🌌 Deep Cosmos'}</span>",
        "Active: <span style=\"color:var(--neon-cyan);\">${c.theme === 'win98' ? '🖥️ Windows 98 Classic' : c.theme === 'winxp' ? '🪟 Windows XP Luna' : '🌌 Deep Space'}</span>"
    )
    content = content.replace(
        "onclick=\"App.setTheme('cosmos')\"",
        "onclick=\"App.setTheme('space')\""
    )
    content = content.replace(
        "${(!c.theme || c.theme==='cosmos')",
        "${(!c.theme || c.theme==='space' || c.theme==='cosmos')"
    )
    content = content.replace("<!-- 1. Deep Cosmos -->", "<!-- 1. Deep Space -->")
    content = content.replace("Deep Cosmos Arcade", "Deep Space Arcade")
    content = content.replace("Deep Cosmos", "Deep Space")
    content = content.replace("Activate Cosmos", "Activate Space")
    content = content.replace("Cosmos Arcade", "Space Arcade")

    # 5. Javascript App logic
    content = content.replace(
        "quickThemeBtn.textContent = c.theme === 'win98' ? '🖥️ Win 98' : c.theme === 'winxp' ? '🪟 Win XP' : '🌌 Cosmos';",
        "quickThemeBtn.textContent = c.theme === 'win98' ? '🖥️ Win 98' : c.theme === 'winxp' ? '🪟 Win XP' : '🌌 Space';"
    )
    content = content.replace(
        "navThemeLabel.textContent = c.theme === 'win98' ? 'Win 98' : c.theme === 'winxp' ? 'Win XP' : 'Cosmos';",
        "navThemeLabel.textContent = c.theme === 'win98' ? 'Win 98' : c.theme === 'winxp' ? 'Win XP' : 'Space';"
    )
    content = content.replace(
        'if (t !== "cosmos" && t !== "win98" && t !== "winxp") t = "cosmos";',
        'if (t === "cosmos") t = "space";\n    if (t !== "space" && t !== "win98" && t !== "winxp") t = "space";'
    )
    content = content.replace(
        'const nameMap = { cosmos: "🌌 Deep Cosmos (Arcade)", win98: "🖥️ Windows 98 Classic", winxp: "🪟 Windows XP Luna" };',
        'const nameMap = { space: "🌌 Deep Space (Arcade)", cosmos: "🌌 Deep Space (Arcade)", win98: "🖥️ Windows 98 Classic", winxp: "🪟 Windows XP Luna" };'
    )
    content = content.replace(
        'const cur = state.config.theme || "cosmos";',
        'const cur = (state.config.theme === "cosmos" || !state.config.theme) ? "space" : state.config.theme;'
    )
    content = content.replace(
        'const next = cur === "cosmos" ? "win98" : cur === "win98" ? "winxp" : "cosmos";',
        'const next = (cur === "space" || cur === "cosmos") ? "win98" : cur === "win98" ? "winxp" : "space";'
    )

    return content

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    new_html = rename_in_html(html)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(new_html)
    with open("Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(new_html)
    with open("public/Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(new_html)

    print("Successfully updated index.html and HTML copies with Space naming.")

    # Update src/arcade-engine.test.ts
    with open("src/arcade-engine.test.ts", "r", encoding="utf-8") as f:
        test_code = f.read()

    test_code = test_code.replace(
        'export function cycleThemeState(currentTheme: string): "cosmos" | "win98" | "winxp" {',
        'export function cycleThemeState(currentTheme: string): "space" | "win98" | "winxp" {'
    )
    test_code = test_code.replace('if (currentTheme === "cosmos") return "win98";', 'if (currentTheme === "space" || currentTheme === "cosmos") return "win98";')
    test_code = test_code.replace('return "cosmos";', 'return "space";')
    test_code = test_code.replace("Theme cycling rotates sequentially through Cosmos -> Win98 -> WinXP -> Cosmos", "Theme cycling rotates sequentially through Space -> Win98 -> WinXP -> Space")
    test_code = test_code.replace('assert.equal(cycleThemeState("cosmos"), "win98");', 'assert.equal(cycleThemeState("space"), "win98");\n  assert.equal(cycleThemeState("cosmos"), "win98");')
    test_code = test_code.replace('assert.equal(cycleThemeState("winxp"), "cosmos");', 'assert.equal(cycleThemeState("winxp"), "space");')
    test_code = test_code.replace('assert.equal(cycleThemeState("unknown"), "cosmos");', 'assert.equal(cycleThemeState("unknown"), "space");')
    test_code = test_code.replace('assert.equal(shouldDisableStarfield("cosmos"), false);', 'assert.equal(shouldDisableStarfield("space"), false);\n  assert.equal(shouldDisableStarfield("cosmos"), false);')
    test_code = test_code.replace('const cosmos = getThemeBodyClasses("cosmos");', 'const space = getThemeBodyClasses("space");')
    test_code = test_code.replace('assert.equal(cosmos.isWin98, false);', 'assert.equal(space.isWin98, false);')
    test_code = test_code.replace('assert.equal(cosmos.isWinXp, false);', 'assert.equal(space.isWinXp, false);')
    test_code = test_code.replace('assert.equal(cosmos.isRetro, false);', 'assert.equal(space.isRetro, false);')

    with open("src/arcade-engine.test.ts", "w", encoding="utf-8") as f:
        f.write(test_code)
    print("Successfully updated src/arcade-engine.test.ts.")

    # Update scripts/run_browser_qc.js
    with open("scripts/run_browser_qc.js", "r", encoding="utf-8") as f:
        qc_code = f.read()

    qc_code = qc_code.replace("// C. Cosmos Theme (Restores starfield)", "// C. Space Theme (Restores starfield)")
    qc_code = qc_code.replace("App.setTheme('cosmos');", "App.setTheme('space');")
    qc_code = qc_code.replace('"starsCanvas is restored in cosmos"', '"starsCanvas is restored in space"')
    qc_code = qc_code.replace('"nebulaLayer is restored in cosmos"', '"nebulaLayer is restored in space"')
    qc_code = qc_code.replace("Cosmos", "Space")

    with open("scripts/run_browser_qc.js", "w", encoding="utf-8") as f:
        f.write(qc_code)
    print("Successfully updated scripts/run_browser_qc.js.")

if __name__ == "__main__":
    main()
