import os

INDEX_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "index.html"))

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. In MeteorDefenseMod: dynamic presets lookup
old_meteor_init = """  function init() {
    try {
      const saved = localStorage.getItem("nexus_meteor_targets_v4");
      if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed) && parsed.length > 0) {
          waveList = parsed;
        } else {
          waveList = JSON.parse(JSON.stringify(PRESET_PACKS.c1_vocab));
        }
      } else {
        waveList = JSON.parse(JSON.stringify(PRESET_PACKS.c1_vocab));
      }
      const savedSpeed = localStorage.getItem("nexus_meteor_speed_v4");
      if (savedSpeed) cometSpeedMultiplier = parseFloat(savedSpeed) || 0.75;
      const savedShield = localStorage.getItem("nexus_meteor_shield_v4");
      if (savedShield) {
        maxShieldHp = parseInt(savedShield, 10) || 100;
        shieldHp = maxShieldHp;
      }
    } catch (e) {
      waveList = JSON.parse(JSON.stringify(PRESET_PACKS.c1_vocab));
    }
  }"""

new_meteor_init = """  function getPresetPacks() {
    return (window.DataLoader && window.DataLoader.data && window.DataLoader.data.meteorTargets) ? window.DataLoader.data.meteorTargets : {};
  }

  function init() {
    const packs = getPresetPacks();
    const defaultPack = packs.c1_vocab || [];
    try {
      const saved = localStorage.getItem("nexus_meteor_targets_v4");
      if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed) && parsed.length > 0) {
          waveList = parsed;
        } else {
          waveList = JSON.parse(JSON.stringify(defaultPack));
        }
      } else {
        waveList = JSON.parse(JSON.stringify(defaultPack));
      }
      const savedSpeed = localStorage.getItem("nexus_meteor_speed_v4");
      if (savedSpeed) cometSpeedMultiplier = parseFloat(savedSpeed) || 0.75;
      const savedShield = localStorage.getItem("nexus_meteor_shield_v4");
      if (savedShield) {
        maxShieldHp = parseInt(savedShield, 10) || 100;
        shieldHp = maxShieldHp;
      }
    } catch (e) {
      waveList = JSON.parse(JSON.stringify(defaultPack));
    }
  }"""

assert old_meteor_init in content, "old_meteor_init not found"
content = content.replace(old_meteor_init, new_meteor_init, 1)

# In loadPreset and cyclePreset in MeteorDefenseMod, ensure getPresetPacks() is used
content = content.replace(
    "const pack = PRESET_PACKS[presetKey];",
    "const packs = getPresetPacks(); const pack = packs[presetKey];"
)
content = content.replace(
    "const keys = Object.keys(PRESET_PACKS);",
    "const packs = getPresetPacks(); const keys = Object.keys(packs);"
)

# 2. In WheelAndDiceMod: dynamic sectors lookup
content = content.replace(
    "if (!sectors || !sectors.length) sectors = JSON.parse(JSON.stringify(DEFAULT_SECTORS));",
    "if (!sectors || !sectors.length) { const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.wheelSectors) || []; sectors = JSON.parse(JSON.stringify(def)); }"
)
content = content.replace(
    "sectors = JSON.parse(JSON.stringify(DEFAULT_SECTORS));",
    "const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.wheelSectors) || []; sectors = JSON.parse(JSON.stringify(def));"
)

# 3. In SyntaxAlchemistMod: dynamic questions lookup
content = content.replace(
    "if (!questions || !questions.length) questions = JSON.parse(JSON.stringify(DEFAULT_ALCHEMIST_QUESTIONS));",
    "if (!questions || !questions.length) { const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.syntaxQuestions) || []; questions = JSON.parse(JSON.stringify(def)); }"
)
content = content.replace(
    "questions = JSON.parse(JSON.stringify(DEFAULT_ALCHEMIST_QUESTIONS));",
    "const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.syntaxQuestions) || []; questions = JSON.parse(JSON.stringify(def));"
)

# 4. In ProfileManager: dynamic profiles lookup
content = content.replace(
    "if (!profiles || !profiles.length) {\n        profiles = JSON.parse(JSON.stringify(DEFAULT_PROFILES));\n      }",
    "if (!profiles || !profiles.length) { const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.classroomProfiles) || []; profiles = JSON.parse(JSON.stringify(def)); }"
)

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Dynamic data access configured successfully!")
