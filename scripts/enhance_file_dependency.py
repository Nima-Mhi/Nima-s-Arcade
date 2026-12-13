#!/usr/bin/env python3
import sys
import shutil

INDEX_PATH = "index.html"
with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

print(f"Original index.html size: {len(content)} characters")

# 1. Update DataLoader block to include native File Picker, Drag & Drop, and Export JSON
old_dataloader = """const DataLoader = (function() {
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
})();"""

new_dataloader = """const DataLoader = (function() {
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

  function updateAllUIAfterBankChange() {
    const totalCount = (window.App && window.App.state && window.App.state.vocabBank) ? window.App.state.vocabBank.length : data.vocabBank.length;
    
    // Update navigation counter
    const navCounter = document.getElementById("navVocabCount");
    if (navCounter) navCounter.textContent = totalCount;
    
    // Update God deck counter
    const godCounter = document.getElementById("godVocabCount");
    if (godCounter) godCounter.textContent = totalCount;
    
    // Update studio counter
    const studioCounter = document.getElementById("studioVocabCounterBadge");
    if (studioCounter) studioCounter.textContent = totalCount;

    // If Studio is open on vocab tab, re-render it
    if (typeof StudioUI !== "undefined" && StudioUI.renderTab) {
      const modal = document.getElementById("studioModal");
      if (modal && modal.classList.contains("active")) {
        StudioUI.renderTab();
      }
    }

    // If VocabPro is currently active, re-initialize its stage
    const vocabView = document.getElementById("viewVocabPro");
    if (vocabView && vocabView.classList.contains("active") && typeof VocabMod !== "undefined" && VocabMod.showMenu) {
      VocabMod.showMenu();
    }
  }

  function loadFileFromDisk(file) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = function(e) {
      try {
        const text = e.target.result;
        const parsed = JSON.parse(text);
        const name = (file.name || "").toLowerCase();

        // 1. Vocabulary bank
        if (name.includes("vocab") || (Array.isArray(parsed) && parsed.length && (parsed[0].word || parsed[0].definition))) {
          if (Array.isArray(parsed)) {
            const normalized = normalizeVocab(parsed);
            updateArrayInPlace(data.vocabBank, normalized);
            if (window.App && window.App.state) {
              window.App.state.vocabBank = syncBankWithFile(data.vocabBank, window.App.state.vocabBank, 'word');
              window.App.saveState();
              updateAllUIAfterBankChange();
            }
            if (window.App && window.App.showToast) {
              window.App.showToast(`✨ Loaded ${data.vocabBank.length} words directly from ${file.name}!`);
            }
            if (typeof SoundEngine !== "undefined" && SoundEngine.powerup) SoundEngine.powerup();
            return;
          }
        }

        // 2. Arena questions bank
        if (name.includes("arena") || (Array.isArray(parsed) && parsed.length && parsed[0].domain)) {
          if (Array.isArray(parsed)) {
            updateArrayInPlace(data.arenaBank, parsed);
            if (window.App && window.App.state) {
              window.App.state.arenaBank = syncBankWithFile(data.arenaBank, window.App.state.arenaBank, 'id');
              window.App.saveState();
            }
            if (window.App && window.App.showToast) {
              window.App.showToast(`✨ Loaded ${data.arenaBank.length} questions from ${file.name}!`);
            }
            if (typeof SoundEngine !== "undefined" && SoundEngine.powerup) SoundEngine.powerup();
            return;
          }
        }

        // 3. Bamboozle tiles
        if (name.includes("bamboozle") || (Array.isArray(parsed) && parsed.length && parsed[0].type)) {
          if (Array.isArray(parsed)) {
            updateArrayInPlace(data.bamboozleTiles, parsed);
            if (window.App && window.App.state) {
              window.App.state.bamboozleTiles = syncBankWithFile(data.bamboozleTiles, window.App.state.bamboozleTiles, 'id');
              window.App.saveState();
              if (typeof BamboozleMod !== "undefined" && BamboozleMod.renderBoard) BamboozleMod.renderBoard();
            }
            if (window.App && window.App.showToast) {
              window.App.showToast(`✨ Loaded ${data.bamboozleTiles.length} tiles from ${file.name}!`);
            }
            return;
          }
        }

        // 4. PyTest 60
        if (name.includes("pytest") || name.includes("python")) {
          if (Array.isArray(parsed)) {
            updateArrayInPlace(data.pytestQuestions, parsed);
            if (window.App && window.App.state) {
              window.App.state.pyExamBank = syncBankWithFile(data.pytestQuestions, window.App.state.pyExamBank, 'id');
              window.App.saveState();
            }
            if (window.App && window.App.showToast) {
              window.App.showToast(`✨ Loaded ${data.pytestQuestions.length} Python questions from ${file.name}!`);
            }
            return;
          }
        }

        // 5. Syntax Alchemist
        if (name.includes("syntax")) {
          if (Array.isArray(parsed)) {
            updateArrayInPlace(data.syntaxQuestions, parsed);
            if (typeof SyntaxAlchemistMod !== "undefined" && SyntaxAlchemistMod.init) SyntaxAlchemistMod.init();
            if (window.App && window.App.showToast) {
              window.App.showToast(`✨ Loaded ${data.syntaxQuestions.length} syntax tasks from ${file.name}!`);
            }
            return;
          }
        }

        // 6. Generic array or object with words
        if (Array.isArray(parsed) && parsed.length && (parsed[0].word || parsed[0].term)) {
          const normalized = normalizeVocab(parsed);
          updateArrayInPlace(data.vocabBank, normalized);
          if (window.App && window.App.state) {
            window.App.state.vocabBank = syncBankWithFile(data.vocabBank, window.App.state.vocabBank, 'word');
            window.App.saveState();
            updateAllUIAfterBankChange();
          }
          if (window.App && window.App.showToast) {
            window.App.showToast(`✨ Loaded ${data.vocabBank.length} items from ${file.name}!`);
          }
          return;
        }

        if (window.App && window.App.showToast) {
          window.App.showToast(`⚠️ Parsed ${file.name}, but schema was not recognized.`);
        }
      } catch (err) {
        console.error("Failed to parse JSON file:", err);
        if (window.App && window.App.showToast) {
          window.App.showToast(`❌ Error reading ${file.name}: Invalid JSON format.`);
        }
      }
    };
    reader.readAsText(file);
  }

  function promptUserToPickFile() {
    let input = document.getElementById("hiddenJsonFileInput");
    if (!input) {
      input = document.createElement("input");
      input.type = "file";
      input.id = "hiddenJsonFileInput";
      input.accept = ".json,application/json";
      input.multiple = true;
      input.style.display = "none";
      document.body.appendChild(input);
      input.addEventListener("change", function(e) {
        const files = Array.from(e.target.files || []);
        files.forEach(f => loadFileFromDisk(f));
        input.value = "";
      });
    }
    input.click();
  }

  function exportVocabJson() {
    const list = (window.App && window.App.state && window.App.state.vocabBank) ? window.App.state.vocabBank : data.vocabBank;
    const blob = new Blob([JSON.stringify(list, null, 2)], { type: "application/json;charset=utf-8" });
    const u = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = u;
    a.download = "vocab_bank.json";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(u);
    if (window.App && window.App.showToast) {
      window.App.showToast("💾 Downloaded updated vocab_bank.json!");
    }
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
    const loadedData = await loadAll(true);
    if (window.App && window.App.loadState) {
      window.App.loadState();
    }
    updateAllUIAfterBankChange();

    const count = (window.App && window.App.state && window.App.state.vocabBank) ? window.App.state.vocabBank.length : data.vocabBank.length;
    if (data.vocabBank && data.vocabBank.length > 0) {
      if (window.App && window.App.showToast) {
        window.App.showToast(`✅ Synced from files: ${count} total words active!`);
      }
      if (typeof SoundEngine !== "undefined" && SoundEngine.chirp) SoundEngine.chirp();
    } else {
      if (window.App && window.App.showToast) {
        window.App.showToast("📂 Direct file mode: please choose your vocab_bank.json file to load!");
      }
      promptUserToPickFile();
    }
    return loadedData;
  }

  // Setup Global Drag and Drop for JSON bank files
  if (typeof window !== "undefined") {
    window.addEventListener("dragover", function(e) {
      e.preventDefault();
      e.stopPropagation();
      let overlay = document.getElementById("jsonDropOverlay");
      if (!overlay) {
        overlay = document.createElement("div");
        overlay.id = "jsonDropOverlay";
        overlay.style.cssText = "position:fixed; inset:0; z-index:99999; background:rgba(0,10,30,0.85); backdrop-filter:blur(6px); border:4px dashed var(--neon-cyan); display:flex; flex-direction:column; align-items:center; justify-content:center; color:#fff; font-size:1.4rem; font-weight:900; pointer-events:none;";
        overlay.innerHTML = "<div style='font-size:3rem; margin-bottom:12px;'>📥</div><div>Drop vocab_bank.json or any JSON bank here to load!</div><div style='font-size:0.9rem; color:var(--text-dim); margin-top:8px;'>Recognizes vocab, arena, bamboozle, and pytest files immediately</div>";
        document.body.appendChild(overlay);
      }
      overlay.style.display = "flex";
    });

    window.addEventListener("dragleave", function(e) {
      if (e.clientX <= 0 || e.clientY <= 0) {
        const overlay = document.getElementById("jsonDropOverlay");
        if (overlay) overlay.style.display = "none";
      }
    });

    window.addEventListener("drop", function(e) {
      e.preventDefault();
      e.stopPropagation();
      const overlay = document.getElementById("jsonDropOverlay");
      if (overlay) overlay.style.display = "none";
      if (e.dataTransfer && e.dataTransfer.files) {
        const files = Array.from(e.dataTransfer.files);
        files.forEach(f => loadFileFromDisk(f));
      }
    });
  }

  return {
    data,
    loadAll,
    reloadAll,
    fetchJson,
    loadFileFromDisk,
    promptUserToPickFile,
    exportVocabJson,
    updateAllUIAfterBankChange,
    isLoaded: () => loaded
  };
})();"""

assert old_dataloader in content, "old_dataloader not found"
content = content.replace(old_dataloader, new_dataloader, 1)
print("1. Replaced DataLoader with enhanced disk loader, file picker, drag & drop, and reloadAll.")

# 2. Add Top Navigation Bar Buttons: [ 📂 Load JSON ] and [ 🔄 Sync (884) ]
old_nav = """        <button class="btn-tactile btn-cyan" onclick="App.goLobby()">🏠 Lobby</button>
        <button class="btn-tactile btn-green" onclick="App.launchView('viewAttendance')">📋 Attendance</button>"""

new_nav = """        <button class="btn-tactile btn-cyan" onclick="App.goLobby()">🏠 Lobby</button>
        <button class="btn-tactile btn-gold" onclick="DataLoader.promptUserToPickFile()" title="📂 Pick vocab_bank.json or any JSON bank from your computer (Works everywhere, even offline!)">📂 Load JSON</button>
        <button class="btn-tactile btn-green" onclick="DataLoader.reloadAll()" title="🔄 Re-sync from vocab_bank.json on disk/server">🔄 Sync (<span id="navVocabCount">884</span>)</button>
        <button class="btn-tactile btn-green" onclick="App.launchView('viewAttendance')">📋 Attendance</button>"""

assert old_nav in content, "old_nav not found"
content = content.replace(old_nav, new_nav, 1)
print("2. Added top navigation bar Load JSON and Sync buttons.")

# 3. Add God Deck Files Group: [ 📂 Load Bank ] and [ 🔄 Sync ]
old_god = """      <button class="btn-tactile btn-god btn-red" onclick="App.resetAll()">↺ Reset App</button>
      <button class="btn-tactile btn-god btn-red" onclick="App.toggleGodDeck()">✕</button>
    </div>"""

new_god = """      <button class="btn-tactile btn-god btn-red" onclick="App.resetAll()">↺ Reset App</button>
      <button class="btn-tactile btn-god btn-red" onclick="App.toggleGodDeck()">✕</button>
    </div>
    <div class="god-group" style="border-left:1px solid rgba(255,255,255,0.15); padding-left:10px;">
      <span class="god-label">📁 Files:</span>
      <button class="btn-tactile btn-god btn-gold" onclick="DataLoader.promptUserToPickFile()" title="📂 Pick local vocab_bank.json directly from your computer">📂 Load Bank</button>
      <button class="btn-tactile btn-god btn-green" onclick="DataLoader.reloadAll()" title="🔄 Re-sync from disk/server">🔄 Sync (<span id="godVocabCount">884</span>)</button>
    </div>"""

assert old_god in content, "old_god not found"
content = content.replace(old_god, new_god, 1)
print("3. Added God Deck file controls.")

# 4. Enhance Studio Vocab Tab Header: Add [ 📂 Choose File ], [ 🔄 Sync ], and [ 💾 Export ]
old_studio_vocab = """        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:10px;">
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

new_studio_vocab = """        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:12px; padding:12px; background:rgba(255,255,255,0.03); border-radius:10px; border:1px solid var(--glass-border);">
          <div>
            <h4 style="margin:0 0 2px 0;">📚 Vocab Bank (<span id="studioVocabCounterBadge">${App.state.vocabBank.length}</span> Words)</h4>
            <span style="font-size:0.75rem; color:var(--text-dim);">Source of truth: <code>vocab_bank.json</code> · Drag &amp; drop any JSON bank file anywhere!</span>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
            <button class="btn-tactile btn-gold" onclick="DataLoader.promptUserToPickFile()" title="📂 Pick vocab_bank.json directly from your computer (Works 100% offline & on file://)">📂 Choose File</button>
            <button class="btn-tactile btn-cyan" onclick="DataLoader.reloadAll()" title="🔄 Re-fetch vocab_bank.json from server/disk">🔄 Sync File</button>
            <button class="btn-tactile" onclick="DataLoader.exportVocabJson()" title="💾 Export current wordbank to a new vocab_bank.json file">💾 Export JSON</button>
            <input type="text" class="studio-input" style="width:160px;" placeholder="🔎 Search words..." value="${escapeHtml(vocabSearchQuery)}" oninput="StudioUI.setVocabSearch(this.value)">
            <button class="btn-tactile btn-green" onclick="App.state.vocabBank.unshift({word:'new word', deck:'B2_C1', definition:'Meaning', example:'Example sentence.', exampleBlank:'___ sentence.', active:true, userCreated:true}); StudioUI.renderTab(); App.saveState();">➕ Add 1 Word</button>
          </div>
        </div>"""

assert old_studio_vocab in content, "old_studio_vocab not found"
content = content.replace(old_studio_vocab, new_studio_vocab, 1)
print("4. Enhanced Studio Vocab tab header with file picker, sync, and export buttons.")

# 5. Add Windows 98 Start Menu items
old_start = """      <div class="start-menu-row" onclick="App.goLobby(); RetroSystem.closeStartMenu();">"""
new_start = """      <div class="start-menu-row" onclick="DataLoader.promptUserToPickFile(); RetroSystem.closeStartMenu();">
        <span class="start-icon">📂</span>
        <span>Load JSON Bank Files...</span>
      </div>
      <div class="start-menu-row" onclick="DataLoader.reloadAll(); RetroSystem.closeStartMenu();">
        <span class="start-icon">🔄</span>
        <span>Sync JSON Bank Files</span>
      </div>
      <div class="start-menu-row" onclick="App.goLobby(); RetroSystem.closeStartMenu();">"""

assert old_start in content, "old_start not found"
content = content.replace(old_start, new_start, 1)
print("5. Added Start Menu Load and Sync rows.")

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Updated {INDEX_PATH} ({len(content)} characters)")

# Sync duplicates
shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
print("Synced Nima_s_arcade_V3-4.html and public/Nima_s_arcade_V3-4.html.")
