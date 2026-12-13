import os

INDEX_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "index.html"))

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. SyntaxAlchemistMod
old_alch_default = """const SyntaxAlchemistMod = (function() {
  const DEFAULT_ALCHEMIST_QUESTIONS = [
    { id: "sa1", type: "yes_no", base: "She is your mother.", task: "❓ TRANSFORM TO YES / NO QUESTION", target: "Is she your mother?", tokens: ["Is", "she", "your", "mother?"] },
    { id: "sa2", type: "negative", base: "They aren't my classmates.", task: "➕ TRANSFORM TO POSITIVE STATEMENT", target: "They are my classmates.", tokens: ["They", "are", "my", "classmates."] },
    { id: "sa3", type: "wh_question", base: "He is a doctor.", task: "👤 ASK A 'WHAT' OCCUPATION QUESTION", target: "What does he do?", tokens: ["What", "does", "he", "do?"] },
    { id: "sa4", type: "negative", base: "She lives in Tehran.", task: "➖ TRANSFORM TO NEGATIVE SENTENCE", target: "She does not live in Tehran.", tokens: ["She", "does", "not", "live", "in", "Tehran."] },
    { id: "sa5", type: "inversion", base: "I have witnessed such a breathtaking performance.", task: "🔀 C1 NEGATIVE INVERSION (START WITH 'NEVER')", target: "Never have I witnessed such a breathtaking performance.", tokens: ["Never", "have", "I", "witnessed", "such", "a", "breathtaking", "performance."] },
    { id: "sa6", type: "conditional", base: "If she studied harder, she would pass.", task: "⏪ SHIFT TO THIRD CONDITIONAL (PAST REGRET)", target: "If she had studied harder, she would have passed.", tokens: ["If", "she", "had", "studied", "harder,", "she", "would", "have", "passed."] },
    { id: "sa7", type: "passive", base: "The city council constructed a new bridge.", task: "🔄 CONVERT TO PASSIVE VOICE", target: "A new bridge was constructed by the city council.", tokens: ["A", "new", "bridge", "was", "constructed", "by", "the", "city", "council."] },
    { id: "sa8", type: "subjunctive", base: "My older sister is bossy.", task: "✨ SUBJUNCTIVE WISH (USE 'WERE')", target: "I wish my older sister were less bossy.", tokens: ["I", "wish", "my", "older", "sister", "were", "less", "bossy."] }
  ];"""

new_alch_default = """const SyntaxAlchemistMod = (function() {
  // Pure decoupled dataset loaded from /data/syntax_questions.json
  const DEFAULT_ALCHEMIST_QUESTIONS = DataLoader.data.syntaxQuestions;"""

assert old_alch_default in content, "old_alch_default not found"
content = content.replace(old_alch_default, new_alch_default, 1)

# 2. ProfileManager
old_profile_default = """  const DEFAULT_PROFILES = [
    {
      id: "prof_c1_esl",
      name: "Period 1: Advanced ESL (C1/B2)",
      desc: "Academic vocabulary, C1 grammar inversions, idioms, and CAE speaking prep.",
      domain: "ESL",
      teamCount: 2,
      teams: {
        1: { name: "Red Dragons", roster: "Alex, Liam, Emma, Sophia", score: 0, perks: [] },
        2: { name: "Blue Phantoms", roster: "Lucas, Noah, Olivia, Mia", score: 0, perks: [] }
      },
      lastModified: new Date().toLocaleDateString()
    },
    {
      id: "prof_python_club",
      name: "Period 2: Python Space Academy",
      desc: "Python operators, functions, data structures, and live code playground.",
      domain: "PYTHON",
      teamCount: 2,
      teams: {
        1: { name: "Cyber Knights", roster: "David, Ethan, Mason", score: 0, perks: [] },
        2: { name: "Byte Force", roster: "Aiden, James, Ella", score: 0, perks: [] }
      },
      lastModified: new Date().toLocaleDateString()
    },
    {
      id: "prof_general_arena",
      name: "Period 3: Classroom Tournament",
      desc: "All-in-one suite combining ESL modules, Ronin Duel, Wheel & Dice, and Mystery Box.",
      domain: "ALL",
      teamCount: 2,
      teams: {
        1: { name: "Team Alpha", roster: "", score: 0, perks: [] },
        2: { name: "Team Omega", roster: "", score: 0, perks: [] }
      },
      lastModified: new Date().toLocaleDateString()
    }
  ];"""

new_profile_default = """  // Pure decoupled dataset loaded from /data/classroom_profiles.json
  const DEFAULT_PROFILES = DataLoader.data.classroomProfiles;"""

assert old_profile_default in content, "old_profile_default not found"
content = content.replace(old_profile_default, new_profile_default, 1)

# 3. WheelAndDiceMod
old_wheel_default = """  const DEFAULT_SECTORS = [
    { label: "+50 Jackpot", pts: 50, color: "#ffd966", action: "points" },
    { label: "−30 Hazard", pts: -30, color: "#ff4747", action: "points" },
    { label: "⚡ 2x Boost", pts: 0, color: "#00f0ff", action: "perk_2x" },
    { label: "🎁 Mystery (+40)", pts: 40, color: "#ff5e9c", action: "points" },
    { label: "🔄 Turn Swap", pts: 0, color: "#a06bff", action: "swap_turn" },
    { label: "🎲 Roll Dice!", pts: 0, color: "#4cff4c", action: "roll_dice" },
    { label: "💣 5s Bomb", pts: 0, color: "#ff8800", action: "bomb" },
    { label: "🛡️ Aegis Shield", pts: 0, color: "#00f0ff", action: "shield" },
    { label: "+25 Boost", pts: 25, color: "#ffd966", action: "points" },
    { label: "💥 Bankrupt (-50)", pts: -50, color: "#d60000", action: "points" },
    { label: "⭐ Star (+75)", pts: 75, color: "#ffd966", action: "points" },
    { label: "❓ Challenge (+30)", pts: 30, color: "#55ff33", action: "challenge" }
  ];"""

new_wheel_default = """  // Pure decoupled dataset loaded from /data/wheel_sectors.json
  const DEFAULT_SECTORS = DataLoader.data.wheelSectors;"""

assert old_wheel_default in content, "old_wheel_default not found"
content = content.replace(old_wheel_default, new_wheel_default, 1)

# 4. MeteorDefenseMod
old_meteor_default = """  const PRESET_PACKS = {
    c1_vocab: [
      { target: "RESILIENT", prompt: "Which word means: Able to recover quickly from difficult conditions?", options: ["Resilient", "Fragile", "Obsolete", "Sedentary"], correct: 0 },
      { target: "UNPRECEDENTED", prompt: "Which word means: Never done or known before?", options: ["Unprecedented", "Predictable", "Routine", "Ancient"], correct: 0 },
      { target: "UBIQUITOUS", prompt: "Which word means: Present, appearing, or found everywhere?", options: ["Ubiquitous", "Scarce", "Fleeting", "Obscure"], correct: 0 },
      { target: "EPHEMERAL", prompt: "Which word means: Lasting for a very short time?", options: ["Ephemeral", "Eternal", "Perpetual", "Enduring"], correct: 0 },
      { target: "PERNICIOUS", prompt: "Which word means: Having a harmful effect, especially in a gradual way?", options: ["Pernicious", "Beneficial", "Innocuous", "Salubrious"], correct: 0 },
      { target: "EQUANIMITY", prompt: "Which word means: Mental calmness and composure in a difficult situation?", options: ["Equanimity", "Hysteria", "Agitation", "Trepidation"], correct: 0 },
      { target: "METICULOUS", prompt: "Which word means: Showing great attention to detail; very careful?", options: ["Meticulous", "Sloppy", "Cursory", "Negligent"], correct: 0 }
    ],
    python: [
      { target: "print(2 ** 3)", prompt: "What is the output of print(2 ** 3) in Python?", options: ["8", "6", "9", "5"], correct: 0 },
      { target: "int('15') + 5", prompt: "What does int('15') + 5 evaluate to in Python?", options: ["20", "'155'", "Error", "15.5"], correct: 0 },
      { target: "len([1, 2, 3, 4])", prompt: "What is the result of len([1, 2, 3, 4])?", options: ["4", "3", "5", "0"], correct: 0 },
      { target: "type([])", prompt: "What is the output of type([]) in Python?", options: ["<class 'list'>", "<class 'dict'>", "<class 'tuple'>", "<class 'set'>"], correct: 0 },
      { target: "'python'[0:2].upper()", prompt: "What does 'python'[0:2].upper() evaluate to in Python?", options: ["'PY'", "'py'", "'PYTHON'", "'P'"], correct: 0 },
      { target: "bool(0)", prompt: "What is the boolean value of bool(0) in Python?", options: ["False", "True", "None", "Error"], correct: 0 }
    ],
    idioms: [
      { target: "BITE THE BULLET", prompt: "Which idiom means: To bravely face a painful or difficult situation?", options: ["Bite the bullet", "Spill the beans", "Break a leg", "Jump the gun"], correct: 0 },
      { target: "BREAK A LEG", prompt: "Which idiom is used to wish performers good luck before a show?", options: ["Break a leg", "Bite the dust", "Call it a day", "Hit the road"], correct: 0 },
      { target: "SPILL THE BEANS", prompt: "Which idiom means: To disclose a secret or reveal confidential info prematurely?", options: ["Spill the beans", "Bark up wrong tree", "Cut corners", "Blow hot & cold"], correct: 0 },
      { target: "HIT THE SACK", prompt: "Which idiom means: To go to bed or go to sleep?", options: ["Hit the sack", "Hit the ceiling", "Bite the bullet", "Hit the fan"], correct: 0 },
      { target: "BURN MIDNIGHT OIL", prompt: "Which idiom means: To work or study late into the night?", options: ["Burn the midnight oil", "See eye to eye", "Under the weather", "Miss the boat"], correct: 0 }
    ]
  };"""

new_meteor_default = """  // Pure decoupled dataset loaded from /data/meteor_targets.json
  const PRESET_PACKS = DataLoader.data.meteorTargets || {};"""

assert old_meteor_default in content, "old_meteor_default not found"
content = content.replace(old_meteor_default, new_meteor_default, 1)

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Successfully decoupled all remaining datasets from index.html!")
