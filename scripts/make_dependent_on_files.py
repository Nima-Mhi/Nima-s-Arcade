#!/usr/bin/env python3
import sys
import shutil

INDEX_PATH = "index.html"
with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

print(f"Original index.html size: {len(content)} characters")

# 1. DataLoader & syncBankWithFile
old_dataloader_block = """const DataLoader = (function() {
  const data = {
    vocabBank: [],
    pytestQuestions: [],
    arenaBank: [],
    bamboozleTiles: [],
    piqItems: [],
    syntaxQuestions: [],
    meteorTargets: {},
    wheelSectors: [],
    classroomProfiles: []
  };

  let loaded = false;

  async function fetchJson(path) {
    try {
      const res = await fetch(path);
      if (!res.ok) throw new Error(`HTTP ${res.status} fetching ${path}`);
      return await res.json();
    } catch (err) {
      console.warn(`[DataLoader] Failed to fetch ${path}:`, err);
      return null;
    }
  }

  async function loadAll() {
    if (loaded) return data;
    try {
      const [
        vocab,
        pytest,
        arena,
        bamboozle,
        piq,
        syntax,
        meteor,
        wheel,
        profiles
      ] = await Promise.all([
        fetchJson('/data/vocab_bank.json'),
        fetchJson('/data/pytest_questions.json'),
        fetchJson('/data/arena_bank.json'),
        fetchJson('/data/bamboozle_tiles.json'),
        fetchJson('/data/piq_items.json'),
        fetchJson('/data/syntax_questions.json'),
        fetchJson('/data/meteor_targets.json'),
        fetchJson('/data/wheel_sectors.json'),
        fetchJson('/data/classroom_profiles.json')
      ]);

      if (Array.isArray(vocab)) data.vocabBank = vocab;
      if (Array.isArray(pytest)) data.pytestQuestions = pytest;
      if (Array.isArray(arena)) data.arenaBank = arena;
      if (Array.isArray(bamboozle)) data.bamboozleTiles = bamboozle;
      if (Array.isArray(piq)) data.piqItems = piq;
      if (Array.isArray(syntax)) data.syntaxQuestions = syntax;
      if (meteor && typeof meteor === 'object') data.meteorTargets = meteor;
      if (Array.isArray(wheel)) data.wheelSectors = wheel;
      if (Array.isArray(profiles)) data.classroomProfiles = profiles;

      loaded = true;
      console.log(`[DataLoader] Loaded external datasets: ${data.vocabBank.length} vocab, ${data.pytestQuestions.length} pytest, ${data.arenaBank.length} arena, ${data.bamboozleTiles.length} tiles.`);
    } catch (e) {
      console.error("[DataLoader] Error loading datasets:", e);
    }
    return data;
  }

  return { data, loadAll, fetchJson, isLoaded: () => loaded };
})();
window.DataLoader = DataLoader;

// Placeholder variables populated from DataLoader
const VOCAB_PRO_WORDBANK = DataLoader.data.vocabBank;
const STARTER_ARENA_BANK = DataLoader.data.arenaBank;
const STARTER_VOCAB_PLACEHOLDER = DataLoader.data.vocabBank;
const STARTER_BAMBOOZLE_TILES = DataLoader.data.bamboozleTiles;
const STARTER_PIQ_ITEMS = DataLoader.data.piqItems;
const STARTER_PYTEST60_QUESTIONS = DataLoader.data.pytestQuestions;"""

new_dataloader_block = """/* ====================================================================
   NEXUS CLASSROOM ARCADE · EXTERNAL DEDICATED DATA LOADER & FILE SYNC
   The external JSON files (vocab_bank.json, arena_bank.json, etc.)
   are the definitive source of truth. The application directly depends
   on these files.
   ==================================================================== */
function syncBankWithFile(fileItems, savedItems, keyProp = 'id') {
  if (!Array.isArray(fileItems) || fileItems.length === 0) {
    return Array.isArray(savedItems) ? JSON.parse(JSON.stringify(savedItems)) : [];
  }
  // The file is the single source of truth for items and their definitions
  const result = fileItems.map(item => Object.assign({}, item));

  if (Array.isArray(savedItems) && savedItems.length > 0) {
    const savedMap = new Map();
    savedItems.forEach(s => {
      if (!s) return;
      const k = s[keyProp] || s.word || s.id || s.target || s.base || s.label;
      if (k !== undefined && k !== null) savedMap.set(String(k).trim().toLowerCase(), s);
    });

    result.forEach(item => {
      const k = item[keyProp] || item.word || item.id || item.target || item.base || item.label;
      if (k !== undefined && k !== null) {
        const saved = savedMap.get(String(k).trim().toLowerCase());
        if (saved) {
          // If teacher previously toggled active or marked an item in UI, preserve that flag
          if (saved.active === false) {
            item.active = false;
          }
        }
      }
    });

    // Also preserve purely user-created items added via in-app UI (flagged with userCreated)
    const fileKeys = new Set(
      result.map(r => {
        const k = r[keyProp] || r.word || r.id || r.target || r.base || r.label;
        return k !== undefined && k !== null ? String(k).trim().toLowerCase() : "";
      })
    );
    savedItems.forEach(s => {
      if (!s) return;
      const k = s[keyProp] || s.word || s.id || s.target || s.base || s.label;
      if (k && !fileKeys.has(String(k).trim().toLowerCase()) && s.userCreated) {
        result.unshift(Object.assign({}, s));
      }
    });
  }

  return result;
}
window.syncBankWithFile = syncBankWithFile;

const DataLoader = (function() {
  const data = {
    vocabBank: [],
    pytestQuestions: [],
    arenaBank: [],
    bamboozleTiles: [],
    piqItems: [],
    syntaxQuestions: [],
    meteorTargets: {},
    wheelSectors: [],
    classroomProfiles: [],
    codebreakerPuzzles: []
  };

  let loaded = false;

  async function fetchJson(filename) {
    const candidatePaths = [
      `/data/${filename}`,
      `/${filename}`,
      `./data/${filename}`,
      `./${filename}`,
      filename
    ];
    for (const p of candidatePaths) {
      try {
        const url = `${p}?_t=${Date.now()}`;
        const res = await fetch(url, { cache: "no-store" });
        if (res.ok) {
          const json = await res.json();
          if (json !== null && json !== undefined) return json;
        }
      } catch (err) {}
    }
    console.warn(`[DataLoader] Could not load ${filename} from candidate paths.`);
    return null;
  }

  function updateArrayInPlace(target, source) {
    if (Array.isArray(source) && source.length) {
      target.length = 0;
      target.push(...source);
    }
  }

  function normalizeVocab(items) {
    if (!Array.isArray(items)) return [];
    return items.map(w => {
      const word = String(w.word || "").trim();
      const def = String(w.definition || "").trim();
      const ex = w.example || (word ? `We reviewed the term "${word}" in today's lesson.` : "");
      const blank = w.exampleBlank || (ex && word ? ex.replace(new RegExp(word.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&'), 'gi'), '___') : '___');
      return {
        word,
        definition: def,
        example: ex,
        exampleBlank: blank,
        deck: w.deck || "B2_C1",
        cefr: w.cefr || "medium",
        active: w.active !== false
      };
    });
  }

  async function loadAll(force = false) {
    if (loaded && !force) return data;
    try {
      const [
        vocab,
        pytest,
        arena,
        bamboozle,
        piq,
        syntax,
        meteor,
        wheel,
        profiles,
        codebreaker
      ] = await Promise.all([
        fetchJson('vocab_bank.json'),
        fetchJson('pytest_questions.json'),
        fetchJson('arena_bank.json'),
        fetchJson('bamboozle_tiles.json'),
        fetchJson('piq_items.json'),
        fetchJson('syntax_questions.json'),
        fetchJson('meteor_targets.json'),
        fetchJson('wheel_sectors.json'),
        fetchJson('classroom_profiles.json'),
        fetchJson('codebreaker_puzzles.json')
      ]);

      if (Array.isArray(vocab) && vocab.length) {
        updateArrayInPlace(data.vocabBank, normalizeVocab(vocab));
      }
      updateArrayInPlace(data.pytestQuestions, pytest);
      updateArrayInPlace(data.arenaBank, arena);
      updateArrayInPlace(data.bamboozleTiles, bamboozle);
      updateArrayInPlace(data.piqItems, piq);
      updateArrayInPlace(data.syntaxQuestions, syntax);
      if (meteor && typeof meteor === 'object') {
        Object.assign(data.meteorTargets, meteor);
      }
      updateArrayInPlace(data.wheelSectors, wheel);
      updateArrayInPlace(data.classroomProfiles, profiles);
      updateArrayInPlace(data.codebreakerPuzzles, codebreaker);

      loaded = true;
      console.log(`[DataLoader] Live file sync complete: ${data.vocabBank.length} vocab, ${data.pytestQuestions.length} pytest, ${data.arenaBank.length} arena, ${data.bamboozleTiles.length} tiles, ${data.codebreakerPuzzles.length} codebreakers.`);
    } catch (e) {
      console.error("[DataLoader] Error loading datasets:", e);
    }
    return data;
  }

  async function reloadAll() {
    return await loadAll(true);
  }

  return { data, loadAll, reloadAll, fetchJson, isLoaded: () => loaded };
})();
window.DataLoader = DataLoader;

// Dynamic variables bound to DataLoader live datasets
const VOCAB_PRO_WORDBANK = DataLoader.data.vocabBank;
const STARTER_ARENA_BANK = DataLoader.data.arenaBank;
const STARTER_VOCAB_PLACEHOLDER = DataLoader.data.vocabBank;
const STARTER_BAMBOOZLE_TILES = DataLoader.data.bamboozleTiles;
const STARTER_PIQ_ITEMS = DataLoader.data.piqItems;
const STARTER_PYTEST60_QUESTIONS = DataLoader.data.pytestQuestions;"""

assert old_dataloader_block in content, "old_dataloader_block not found in index.html"
content = content.replace(old_dataloader_block, new_dataloader_block, 1)
print("1. Replaced DataLoader block with live syncing DataLoader & syncBankWithFile.")

# 2. SyntaxAlchemistMod loadQuestions
old_alch = """  function loadQuestions() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY_ALCH);
      if (raw) questions = JSON.parse(raw);
      if (!questions || !questions.length) { const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.syntaxQuestions) || []; questions = JSON.parse(JSON.stringify(def)); }
    } catch (e) {
      const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.syntaxQuestions) || []; questions = JSON.parse(JSON.stringify(def));
    }
  }"""

new_alch = """  function loadQuestions() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY_ALCH);
      const saved = raw ? JSON.parse(raw) : null;
      const fileData = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.syntaxQuestions && window.DataLoader.data.syntaxQuestions.length)
        ? window.DataLoader.data.syntaxQuestions
        : DEFAULT_ALCHEMIST_QUESTIONS;
      questions = syncBankWithFile(fileData, saved, 'id');
    } catch (e) {
      const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.syntaxQuestions) || [];
      questions = JSON.parse(JSON.stringify(def));
    }
  }"""

assert old_alch in content, "old_alch not found in index.html"
content = content.replace(old_alch, new_alch, 1)
print("2. Replaced SyntaxAlchemistMod.loadQuestions with file sync.")

# 3. Studio Vocab Bank Tab UI
old_studio_vocab = """        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:10px;">
          <h4>📚 Vocab Bank (${filteredVocab.length} / ${App.state.vocabBank.length})</h4>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <input type="text" class="studio-input" style="width:210px;" placeholder="🔎 Search wordbank..." value="${escapeHtml(vocabSearchQuery)}" oninput="StudioUI.setVocabSearch(this.value)">
            <button class="btn-tactile btn-green" onclick="App.state.vocabBank.unshift({word:'new word', deck:'B2_C1', definition:'Meaning', example:'Example sentence.', exampleBlank:'___ sentence.', active:true}); StudioUI.renderTab(); App.saveState();">➕ Add 1 Word</button>
          </div>
        </div>"""

new_studio_vocab = """        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:10px;">
          <div>
            <h4>📚 Vocab Bank (${filteredVocab.length} / ${App.state.vocabBank.length})</h4>
            <span style="font-size:0.75rem; color:var(--text-dim);">Source of truth: <code>vocab_bank.json</code> (${DataLoader.data.vocabBank.length} file entries)</span>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
            <button class="btn-tactile btn-cyan" onclick="DataLoader.reloadAll().then(() => { App.loadState(); StudioUI.renderTab(); App.showToast('✅ Synced with vocab_bank.json!'); });">🔄 Re-sync File</button>
            <input type="text" class="studio-input" style="width:190px;" placeholder="🔎 Search wordbank..." value="${escapeHtml(vocabSearchQuery)}" oninput="StudioUI.setVocabSearch(this.value)">
            <button class="btn-tactile btn-green" onclick="App.state.vocabBank.unshift({word:'new word', deck:'B2_C1', definition:'Meaning', example:'Example sentence.', exampleBlank:'___ sentence.', active:true, userCreated:true}); StudioUI.renderTab(); App.saveState();">➕ Add 1 Word</button>
          </div>
        </div>"""

assert old_studio_vocab in content, "old_studio_vocab not found in index.html"
content = content.replace(old_studio_vocab, new_studio_vocab, 1)
print("3. Replaced Studio UI Vocab tab header with Re-sync button and file dependency badge.")

# 4. App.loadState
old_app_loadstate = """        if (p.activeTeam) state.activeTeam = p.activeTeam;
        state.arenaBank = (Array.isArray(p.arenaBank) && p.arenaBank.length) ? p.arenaBank : JSON.parse(JSON.stringify(DataLoader.data.arenaBank));
        state.vocabBank = (Array.isArray(p.vocabBank) && p.vocabBank.length) ? p.vocabBank : JSON.parse(JSON.stringify(DataLoader.data.vocabBank));
        if (p.vocabProgress) state.vocabProgress = Object.assign({ mastered: [], favorites: [], missed: [], streak: 1, srs: {} }, p.vocabProgress);
        state.bamboozleTiles = (Array.isArray(p.bamboozleTiles) && p.bamboozleTiles.length) ? p.bamboozleTiles : JSON.parse(JSON.stringify(DataLoader.data.bamboozleTiles));
        if (Array.isArray(p.bamboozlePlayed)) state.bamboozlePlayed = p.bamboozlePlayed;
        state.piqItems = (Array.isArray(p.piqItems) && p.piqItems.length) ? p.piqItems : JSON.parse(JSON.stringify(DataLoader.data.piqItems));
        state.pyExamBank = (Array.isArray(p.pyExamBank) && p.pyExamBank.length) ? p.pyExamBank : JSON.parse(JSON.stringify(DataLoader.data.pytestQuestions));
      }
    } catch (e) { console.warn(e); }

    // Fallback if no localStorage or empty arrays (fresh session from dedicated files)
    if (!state.arenaBank || !state.arenaBank.length) state.arenaBank = JSON.parse(JSON.stringify(DataLoader.data.arenaBank || []));
    if (!state.vocabBank || !state.vocabBank.length) state.vocabBank = JSON.parse(JSON.stringify(DataLoader.data.vocabBank || []));
    if (!state.bamboozleTiles || !state.bamboozleTiles.length) state.bamboozleTiles = JSON.parse(JSON.stringify(DataLoader.data.bamboozleTiles || []));
    if (!state.piqItems || !state.piqItems.length) state.piqItems = JSON.parse(JSON.stringify(DataLoader.data.piqItems || []));
    if (!state.pyExamBank || !state.pyExamBank.length) state.pyExamBank = JSON.parse(JSON.stringify(DataLoader.data.pytestQuestions || []));"""

new_app_loadstate = """        if (p.activeTeam) state.activeTeam = p.activeTeam;
        state.arenaBank = syncBankWithFile(DataLoader.data.arenaBank, p.arenaBank, 'id');
        state.vocabBank = syncBankWithFile(DataLoader.data.vocabBank, p.vocabBank, 'word');
        if (p.vocabProgress) state.vocabProgress = Object.assign({ mastered: [], favorites: [], missed: [], streak: 1, srs: {} }, p.vocabProgress);
        state.bamboozleTiles = syncBankWithFile(DataLoader.data.bamboozleTiles, p.bamboozleTiles, 'id');
        if (Array.isArray(p.bamboozlePlayed)) state.bamboozlePlayed = p.bamboozlePlayed;
        state.piqItems = syncBankWithFile(DataLoader.data.piqItems, p.piqItems, 'id');
        state.pyExamBank = syncBankWithFile(DataLoader.data.pytestQuestions, p.pyExamBank, 'id');
      } else {
        state.arenaBank = syncBankWithFile(DataLoader.data.arenaBank, null, 'id');
        state.vocabBank = syncBankWithFile(DataLoader.data.vocabBank, null, 'word');
        state.bamboozleTiles = syncBankWithFile(DataLoader.data.bamboozleTiles, null, 'id');
        state.piqItems = syncBankWithFile(DataLoader.data.piqItems, null, 'id');
        state.pyExamBank = syncBankWithFile(DataLoader.data.pytestQuestions, null, 'id');
      }
    } catch (e) { console.warn(e); }

    // Fallback if no localStorage or empty arrays (fresh session from dedicated files)
    if (!state.arenaBank || !state.arenaBank.length) state.arenaBank = JSON.parse(JSON.stringify(DataLoader.data.arenaBank || []));
    if (!state.vocabBank || !state.vocabBank.length) state.vocabBank = JSON.parse(JSON.stringify(DataLoader.data.vocabBank || []));
    if (!state.bamboozleTiles || !state.bamboozleTiles.length) state.bamboozleTiles = JSON.parse(JSON.stringify(DataLoader.data.bamboozleTiles || []));
    if (!state.piqItems || !state.piqItems.length) state.piqItems = JSON.parse(JSON.stringify(DataLoader.data.piqItems || []));
    if (!state.pyExamBank || !state.pyExamBank.length) state.pyExamBank = JSON.parse(JSON.stringify(DataLoader.data.pytestQuestions || []));"""

assert old_app_loadstate in content, "old_app_loadstate not found in index.html"
content = content.replace(old_app_loadstate, new_app_loadstate, 1)
print("4. Replaced App.loadState with syncBankWithFile.")

# 5. ProfileManager.init
old_profile_init = """  function init() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY_PROFILES);
      if (raw) {
        profiles = JSON.parse(raw);
      }
      if (!profiles || !profiles.length) {
        profiles = JSON.parse(JSON.stringify(DEFAULT_PROFILES));
        saveProfilesList();
      }
      currentProfileId = localStorage.getItem(STORAGE_KEY_ACTIVE) || profiles[0].id;
    } catch (e) {
      profiles = JSON.parse(JSON.stringify(DEFAULT_PROFILES));
    }
  }"""

new_profile_init = """  function init() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY_PROFILES);
      const saved = raw ? JSON.parse(raw) : null;
      const fileData = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.classroomProfiles && window.DataLoader.data.classroomProfiles.length)
        ? window.DataLoader.data.classroomProfiles
        : DEFAULT_PROFILES;
      profiles = syncBankWithFile(fileData, saved, 'id');
      currentProfileId = localStorage.getItem(STORAGE_KEY_ACTIVE) || (profiles[0] && profiles[0].id) || "prof_c1_esl";
    } catch (e) {
      profiles = JSON.parse(JSON.stringify(DEFAULT_PROFILES));
    }
  }"""

assert old_profile_init in content, "old_profile_init not found in index.html"
content = content.replace(old_profile_init, new_profile_init, 1)
print("5. Replaced ProfileManager.init with file sync.")

# 6. WheelAndDiceMod.loadSectors
old_wheel_init = """  function loadSectors() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY_WHEEL);
      if (raw) sectors = JSON.parse(raw);
      if (!sectors || !sectors.length) { const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.wheelSectors) || []; sectors = JSON.parse(JSON.stringify(def)); }
    } catch (e) {
      const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.wheelSectors) || []; sectors = JSON.parse(JSON.stringify(def));
    }
  }"""

new_wheel_init = """  function loadSectors() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY_WHEEL);
      const saved = raw ? JSON.parse(raw) : null;
      const fileData = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.wheelSectors && window.DataLoader.data.wheelSectors.length)
        ? window.DataLoader.data.wheelSectors
        : DEFAULT_SECTORS;
      sectors = syncBankWithFile(fileData, saved, 'label');
    } catch (e) {
      const def = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.wheelSectors) || [];
      sectors = JSON.parse(JSON.stringify(def));
    }
  }"""

assert old_wheel_init in content, "old_wheel_init not found in index.html"
content = content.replace(old_wheel_init, new_wheel_init, 1)
print("6. Replaced WheelAndDiceMod.loadSectors with file sync.")

# 7. CyberCodebreakerMod.init
old_cb_init = """  function init() {
    puzzles = JSON.parse(JSON.stringify(DEFAULT_PUZZLES));
  }"""

new_cb_init = """  function init() {
    try {
      const raw = localStorage.getItem("nexus_codebreaker_puzzles_v4");
      const saved = raw ? JSON.parse(raw) : null;
      const fileData = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.codebreakerPuzzles && window.DataLoader.data.codebreakerPuzzles.length)
        ? window.DataLoader.data.codebreakerPuzzles
        : DEFAULT_PUZZLES;
      puzzles = syncBankWithFile(fileData, saved, 'title');
    } catch (e) {
      puzzles = JSON.parse(JSON.stringify(DEFAULT_PUZZLES));
    }
  }"""

assert old_cb_init in content, "old_cb_init not found in index.html"
content = content.replace(old_cb_init, new_cb_init, 1)
print("7. Replaced CyberCodebreakerMod.init with file sync.")

# 8. PhantomDojo bank fallback
old_phantom_bank = """      const bank = (typeof App !== "undefined" && App.state && App.state.vocabWords && App.state.vocabWords.length)
        ? App.state.vocabWords
        : VOCAB_PRO_WORDBANK;"""

new_phantom_bank = """      const bank = (typeof App !== "undefined" && App.state && App.state.vocabBank && App.state.vocabBank.length)
        ? App.state.vocabBank
        : (DataLoader.data.vocabBank.length ? DataLoader.data.vocabBank : VOCAB_PRO_WORDBANK);"""

assert old_phantom_bank in content, "old_phantom_bank not found in index.html"
content = content.replace(old_phantom_bank, new_phantom_bank, 1)
print("8. Fixed PhantomDojo bank selection.")

# 9. MysteryBoxMod pickSmartPromptForCategory
old_mbx_prompt = """    function pickSmartPromptForCategory(category, sourceType) {
      if (sourceType === "vocab" && typeof VOCAB_PRO_WORDBANK !== "undefined" && VOCAB_PRO_WORDBANK.length) {
        const pool = VOCAB_PRO_WORDBANK.filter(w => w.cefr === "hard" || w.cefr === "medium");
        const wordItem = pool[Math.floor(Math.random() * pool.length)] || VOCAB_PRO_WORDBANK[0];"""

new_mbx_prompt = """    function pickSmartPromptForCategory(category, sourceType) {
      const vocabList = (typeof App !== "undefined" && App.state && App.state.vocabBank && App.state.vocabBank.length)
        ? App.state.vocabBank
        : (DataLoader.data.vocabBank.length ? DataLoader.data.vocabBank : (typeof VOCAB_PRO_WORDBANK !== "undefined" ? VOCAB_PRO_WORDBANK : []));
      if (sourceType === "vocab" && vocabList.length) {
        const pool = vocabList.filter(w => w.cefr === "hard" || w.cefr === "medium");
        const wordItem = (pool.length ? pool[Math.floor(Math.random() * pool.length)] : null) || vocabList[0];"""

assert old_mbx_prompt in content, "old_mbx_prompt not found in index.html"
content = content.replace(old_mbx_prompt, new_mbx_prompt, 1)
print("9. Fixed MysteryBoxMod prompt selection to use live vocabBank.")

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Updated {INDEX_PATH} ({len(content)} characters)")

# Sync duplicates
shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
print("Synced Nima_s_arcade_V3-4.html and public/Nima_s_arcade_V3-4.html.")
