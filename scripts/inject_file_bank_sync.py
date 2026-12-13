#!/usr/bin/env python3
import sys
import shutil

INDEX_PATH = "index.html"
with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

print(f"Original index.html size: {len(content)} characters")

# 1. Update DataLoader exports
old_dl_return = "return { data, loadAll, reloadAll, fetchJson, isLoaded: () => loaded };"
new_dl_return = "return { data, loadAll, reloadAll, fetchJson, normalizeVocab, isLoaded: () => loaded };"
if old_dl_return in content:
    content = content.replace(old_dl_return, new_dl_return, 1)
    print("1. Updated DataLoader export.")

# 2. Add FileBankSync after DataLoader declaration
file_bank_sync_code = """
/* ====================================================================
   NEXUS CLASSROOM ARCADE · UNIVERSAL FILE BANK SYNC MANAGER
   Supports:
   1. Live Workspace HTTP Sync (Vite / Dev Server / Cloud Run)
   2. Offline Native File Picker (FileReader API for file:/// and local disks)
   3. Drag-and-Drop JSON anywhere on the browser window
   ==================================================================== */
const FileBankSync = (function() {
  function getStatusSummary() {
    const v = (window.App && window.App.state && window.App.state.vocabBank) ? window.App.state.vocabBank.length : (window.DataLoader ? window.DataLoader.data.vocabBank.length : 0);
    const a = (window.App && window.App.state && window.App.state.arenaBank) ? window.App.state.arenaBank.length : (window.DataLoader ? window.DataLoader.data.arenaBank.length : 0);
    const b = (window.App && window.App.state && window.App.state.bamboozleTiles) ? window.App.state.bamboozleTiles.length : (window.DataLoader ? window.DataLoader.data.bamboozleTiles.length : 0);
    const p = (window.App && window.App.state && window.App.state.pyExamBank) ? window.App.state.pyExamBank.length : (window.DataLoader ? window.DataLoader.data.pytestQuestions.length : 0);
    const c = (window.DataLoader && window.DataLoader.data && window.DataLoader.data.codebreakerPuzzles) ? window.DataLoader.data.codebreakerPuzzles.length : 0;
    return { vocab: v, arena: a, bamboozle: b, pytest: p, codebreaker: c };
  }

  function updateBadgeUI() {
    const s = getStatusSummary();
    const navB = document.getElementById("navVocabBankCount");
    if (navB) navB.textContent = s.vocab;
    const vpB = document.getElementById("vpActiveWordCountBadge");
    if (vpB) vpB.textContent = s.vocab;
  }

  async function syncFromServer(showToastNotice = true) {
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
    if (showToastNotice && typeof App !== "undefined" && App.showToast) {
      App.showToast("⏳ Live syncing from workspace JSON files...");
    }

    try {
      const prevCount = (window.App && window.App.state && window.App.state.vocabBank) ? window.App.state.vocabBank.length : 0;
      const data = await DataLoader.reloadAll();

      if (!data || !data.vocabBank || !data.vocabBank.length) {
        throw new Error("Empty response or file protocol block");
      }

      if (typeof App !== "undefined" && App.loadState) {
        App.loadState();
      }

      if (typeof StudioUI !== "undefined" && StudioUI.renderTab) StudioUI.renderTab();
      if (typeof VocabMod !== "undefined" && VocabMod.showMenu) {
        const vView = document.getElementById("viewVocabPro");
        if (vView && vView.classList.contains("active")) VocabMod.showMenu();
      }
      if (typeof BamboozleMod !== "undefined" && BamboozleMod.renderBoard) BamboozleMod.renderBoard();

      const newCount = (window.App && window.App.state && window.App.state.vocabBank) ? window.App.state.vocabBank.length : 0;
      const diff = newCount - prevCount;
      const diffStr = diff > 0 ? ` (+${diff} new words recognized!)` : (diff === 0 ? " (all up-to-date)" : ` (${diff} words)`);
      const msg = `✅ Live Sync Success: ${newCount} words in vocab_bank.json${diffStr}`;

      if (showToastNotice && typeof App !== "undefined" && App.showToast) App.showToast(msg);
      updateBadgeUI();
      renderModalContent(msg, "success");
      return true;
    } catch (err) {
      console.warn("[FileBankSync] Server fetch issue:", err);
      const isFileProto = window.location.protocol === "file:";
      const msg = isFileProto
        ? "⚠️ Notice: Browser security blocks fetch() on local file:// URLs.\\n\\nUse the '📂 Choose vocab_bank.json' button below to load your file directly with 1 click!"
        : `⚠️ Sync notice: Could not fetch files directly. Use '📂 Choose vocab_bank.json' below to load from disk!`;
      if (showToastNotice && typeof App !== "undefined" && App.showToast) App.showToast(msg);
      renderModalContent(msg, "warning");
      return false;
    }
  }

  function handleFileText(filename, text) {
    try {
      const parsed = JSON.parse(text);
      const lower = filename.toLowerCase();
      let importedCount = 0;
      let targetName = "";

      if (lower.includes("vocab") || (Array.isArray(parsed) && parsed.length && (parsed[0].word || parsed[0].definition))) {
        targetName = "vocab_bank.json";
        const normalized = DataLoader.normalizeVocab ? DataLoader.normalizeVocab(parsed) : parsed;
        DataLoader.data.vocabBank.length = 0;
        DataLoader.data.vocabBank.push(...normalized);
        if (window.App && window.App.state) {
          window.App.state.vocabBank = syncBankWithFile(DataLoader.data.vocabBank, null, 'word');
          window.App.saveState();
        }
        importedCount = DataLoader.data.vocabBank.length;
      } else if (lower.includes("arena") || (Array.isArray(parsed) && parsed.length && parsed[0].options && parsed[0].question)) {
        targetName = "arena_bank.json";
        DataLoader.data.arenaBank.length = 0;
        DataLoader.data.arenaBank.push(...parsed);
        if (window.App && window.App.state) {
          window.App.state.arenaBank = syncBankWithFile(DataLoader.data.arenaBank, null, 'id');
          window.App.saveState();
        }
        importedCount = DataLoader.data.arenaBank.length;
      } else if (lower.includes("bamboozle") || lower.includes("tile")) {
        targetName = "bamboozle_tiles.json";
        DataLoader.data.bamboozleTiles.length = 0;
        DataLoader.data.bamboozleTiles.push(...parsed);
        if (window.App && window.App.state) {
          window.App.state.bamboozleTiles = syncBankWithFile(DataLoader.data.bamboozleTiles, null, 'id');
          window.App.saveState();
        }
        importedCount = DataLoader.data.bamboozleTiles.length;
      } else if (lower.includes("pytest") || lower.includes("python_exam") || lower.includes("pyexam")) {
        targetName = "pytest_questions.json";
        DataLoader.data.pytestQuestions.length = 0;
        DataLoader.data.pytestQuestions.push(...parsed);
        if (window.App && window.App.state) {
          window.App.state.pyExamBank = syncBankWithFile(DataLoader.data.pytestQuestions, null, 'id');
          window.App.saveState();
        }
        importedCount = DataLoader.data.pytestQuestions.length;
      } else if (lower.includes("codebreaker")) {
        targetName = "codebreaker_puzzles.json";
        DataLoader.data.codebreakerPuzzles.length = 0;
        DataLoader.data.codebreakerPuzzles.push(...parsed);
        importedCount = DataLoader.data.codebreakerPuzzles.length;
      } else if (lower.includes("syntax")) {
        targetName = "syntax_questions.json";
        DataLoader.data.syntaxQuestions.length = 0;
        DataLoader.data.syntaxQuestions.push(...parsed);
        importedCount = DataLoader.data.syntaxQuestions.length;
      } else if (lower.includes("meteor")) {
        targetName = "meteor_targets.json";
        Object.assign(DataLoader.data.meteorTargets, parsed);
        importedCount = Object.keys(DataLoader.data.meteorTargets).length;
      } else if (lower.includes("wheel")) {
        targetName = "wheel_sectors.json";
        DataLoader.data.wheelSectors.length = 0;
        DataLoader.data.wheelSectors.push(...parsed);
        importedCount = DataLoader.data.wheelSectors.length;
      } else if (lower.includes("profile")) {
        targetName = "classroom_profiles.json";
        DataLoader.data.classroomProfiles.length = 0;
        DataLoader.data.classroomProfiles.push(...parsed);
        importedCount = DataLoader.data.classroomProfiles.length;
      } else {
        return { success: false, error: "Unrecognized JSON format. File must contain vocabulary words or quiz questions." };
      }

      if (typeof StudioUI !== "undefined" && StudioUI.renderTab) StudioUI.renderTab();
      if (typeof VocabMod !== "undefined" && VocabMod.showMenu) {
        const vView = document.getElementById("viewVocabPro");
        if (vView && vView.classList.contains("active")) VocabMod.showMenu();
      }
      if (typeof BamboozleMod !== "undefined" && BamboozleMod.renderBoard) BamboozleMod.renderBoard();
      updateBadgeUI();

      return { success: true, targetName, count: importedCount };
    } catch (err) {
      return { success: false, error: err.message };
    }
  }

  function loadFromFileList(fileList) {
    if (!fileList || !fileList.length) return;
    const files = Array.from(fileList);
    let successCount = 0;
    let messages = [];

    files.forEach(f => {
      const reader = new FileReader();
      reader.onload = function(e) {
        const text = e.target.result;
        const res = handleFileText(f.name, text);
        if (res.success) {
          successCount++;
          messages.push(`✨ Successfully loaded ${res.targetName} (${res.count} items)!`);
        } else {
          messages.push(`⚠️ ${f.name}: ${res.error}`);
        }
        if (messages.length === files.length) {
          const finalMsg = messages.join("\\n");
          if (typeof SoundEngine !== "undefined") SoundEngine.powerup();
          if (typeof App !== "undefined" && App.showToast) App.showToast(messages[0]);
          renderModalContent(finalMsg, successCount > 0 ? "success" : "warning");
        }
      };
      reader.readAsText(f);
    });
  }

  function openModal() {
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
    renderModalContent();
    const modal = document.getElementById("fileBankSyncModal");
    if (modal) modal.classList.add("active");
  }

  function closeModal() {
    const modal = document.getElementById("fileBankSyncModal");
    if (modal) modal.classList.remove("active");
  }

  function renderModalContent(statusMsg = "", statusType = "info") {
    const content = document.getElementById("fileBankSyncContent");
    if (!content) return;
    const s = getStatusSummary();

    let banner = "";
    if (statusMsg) {
      const bg = statusType === "success" ? "rgba(76, 255, 76, 0.15)" : (statusType === "warning" ? "rgba(255, 170, 0, 0.15)" : "rgba(0, 240, 255, 0.15)");
      const border = statusType === "success" ? "var(--green)" : (statusType === "warning" ? "var(--gold)" : "var(--neon-cyan)");
      banner = `
        <div style="padding:12px 16px; border-radius:10px; background:${bg}; border:1.5px solid ${border}; margin-bottom:16px; font-size:0.88rem; line-height:1.4; white-space:pre-wrap;">
          ${statusMsg}
        </div>
      `;
    }

    content.innerHTML = `
      ${banner}
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:12px; margin-bottom:20px;">
        <div class="glass-panel" style="padding:14px; border:1px solid var(--neon-cyan);">
          <div style="font-size:1.4rem;">📚</div>
          <div style="font-weight:900; font-size:1.1rem; color:var(--neon-cyan);">${s.vocab} Words</div>
          <div style="font-size:0.75rem; color:var(--text-dim);"><code>vocab_bank.json</code></div>
        </div>
        <div class="glass-panel" style="padding:14px;">
          <div style="font-size:1.4rem;">🧠</div>
          <div style="font-weight:900; font-size:1.1rem; color:var(--gold);">${s.arena} Qs</div>
          <div style="font-size:0.75rem; color:var(--text-dim);"><code>arena_bank.json</code></div>
        </div>
        <div class="glass-panel" style="padding:14px;">
          <div style="font-size:1.4rem;">🛸</div>
          <div style="font-weight:900; font-size:1.1rem; color:var(--green);">${s.bamboozle} Tiles</div>
          <div style="font-size:0.75rem; color:var(--text-dim);"><code>bamboozle_tiles.json</code></div>
        </div>
        <div class="glass-panel" style="padding:14px;">
          <div style="font-size:1.4rem;">🐍</div>
          <div style="font-weight:900; font-size:1.1rem; color:var(--magenta);">${s.pytest} Qs</div>
          <div style="font-size:0.75rem; color:var(--text-dim);"><code>pytest_questions.json</code></div>
        </div>
      </div>

      <div class="glass-panel" style="padding:18px; margin-bottom:16px;">
        <h4 style="color:var(--gold); margin-bottom:6px; font-size:1.05rem;">Method 1: Direct File Picker (100% Offline &amp; Works Everywhere)</h4>
        <p style="font-size:0.82rem; color:var(--text-dim); margin-bottom:12px;">
          If you added words to <code>vocab_bank.json</code> on your computer, click below to pick the file directly from your disk, or drag &amp; drop it anywhere onto the window.
        </p>
        <div style="display:flex; gap:10px; flex-wrap:wrap; align-items:center;">
          <label class="btn-tactile btn-gold" style="cursor:pointer; display:inline-flex; align-items:center; gap:8px; padding:10px 18px; font-weight:800;">
            <span>📂 Choose vocab_bank.json from Computer</span>
            <input type="file" accept=".json" multiple style="display:none;" onchange="FileBankSync.loadFromFileList(this.files)">
          </label>
          <span style="font-size:0.75rem; color:var(--text-dim);">Supports multiple files at once</span>
        </div>
      </div>

      <div class="glass-panel" style="padding:18px;">
        <h4 style="color:var(--neon-cyan); margin-bottom:6px; font-size:1.05rem;">Method 2: Live Server Re-sync (Development &amp; Cloud)</h4>
        <p style="font-size:0.82rem; color:var(--text-dim); margin-bottom:12px;">
          Re-fetches the latest JSON files directly from the workspace with cache-busting.
        </p>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
          <button class="btn-tactile btn-cyan" onclick="FileBankSync.syncFromServer(true)" style="padding:10px 18px; font-weight:800;">
            🔄 Live Re-sync from Workspace Files
          </button>
        </div>
      </div>
    `;
  }

  function init() {
    window.addEventListener("dragover", e => {
      e.preventDefault();
      document.body.classList.add("file-drag-active");
    });
    window.addEventListener("dragleave", e => {
      if (e.relatedTarget === null) {
        document.body.classList.remove("file-drag-active");
      }
    });
    window.addEventListener("drop", e => {
      e.preventDefault();
      document.body.classList.remove("file-drag-active");
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
        loadFromFileList(e.dataTransfer.files);
      }
    });

    updateBadgeUI();
  }

  return { init, syncFromServer, loadFromFileList, handleFileText, openModal, closeModal, getStatusSummary, updateBadgeUI };
})();
window.FileBankSync = FileBankSync;
"""

target_after_dl = "window.DataLoader = DataLoader;"
if "window.FileBankSync = FileBankSync;" not in content:
    assert target_after_dl in content, "target_after_dl not found"
    content = content.replace(target_after_dl, target_after_dl + "\n" + file_bank_sync_code, 1)
    print("2. Added FileBankSync module.")

# 3. Add buttons to Top Navigation Bar
old_nav = """        <button class="btn-tactile btn-cyan" onclick="App.goLobby()">🏠 Lobby</button>
        <button class="btn-tactile btn-green" onclick="App.launchView('viewAttendance')">📋 Attendance</button>"""

new_nav = """        <button class="btn-tactile btn-cyan" onclick="App.goLobby()">🏠 Lobby</button>
        <button class="btn-tactile btn-cyan" onclick="FileBankSync.openModal()" title="View & Sync External JSON Bank Files">📁 JSON Files (<span id="navVocabBankCount">884</span>)</button>
        <button class="btn-tactile btn-green" onclick="FileBankSync.syncFromServer()" title="Re-sync from workspace files">🔄 Sync Files</button>
        <button class="btn-tactile btn-green" onclick="App.launchView('viewAttendance')">📋 Attendance</button>"""

if old_nav in content:
    content = content.replace(old_nav, new_nav, 1)
    print("3. Added JSON Files buttons to Top Nav Bar.")

# 4. Add Quick Actions to Vocab Pro View Header
old_vp_header = """            <button class="btn-tactile btn-cyan" onclick="VocabMod.showMenu()">🏠 Suite Menu</button>"""
new_vp_header = """            <button class="btn-tactile btn-green" onclick="FileBankSync.syncFromServer()" title="Live reload from vocab_bank.json">🔄 Re-sync File</button>
            <label class="btn-tactile btn-gold" style="cursor:pointer; display:inline-flex; align-items:center; gap:6px;" title="Pick vocab_bank.json directly from your computer">
              <span>📂 Choose vocab_bank.json</span>
              <input type="file" accept=".json" style="display:none;" onchange="FileBankSync.loadFromFileList(this.files)">
            </label>
            <button class="btn-tactile btn-cyan" onclick="FileBankSync.openModal()">📁 Bank Files</button>
            <button class="btn-tactile btn-cyan" onclick="VocabMod.showMenu()">🏠 Suite Menu</button>"""

if old_vp_header in content:
    content = content.replace(old_vp_header, new_vp_header, 1)
    print("4. Added file sync buttons to Vocab Pro Header.")

# 5. In Studio UI Vocab Tab: Update button to call FileBankSync
old_studio_btn = """<button class="btn-tactile btn-cyan" onclick="DataLoader.reloadAll().then(() => { App.loadState(); StudioUI.renderTab(); App.showToast('✅ Synced with vocab_bank.json!'); });">🔄 Re-sync File</button>"""
new_studio_btn = """<button class="btn-tactile btn-cyan" onclick="FileBankSync.syncFromServer()">🔄 Re-sync File</button>
            <label class="btn-tactile btn-gold" style="cursor:pointer; display:inline-flex; align-items:center; gap:6px;">
              <span>📂 Choose vocab_bank.json</span>
              <input type="file" accept=".json" style="display:none;" onchange="FileBankSync.loadFromFileList(this.files)">
            </label>"""
if old_studio_btn in content:
    content = content.replace(old_studio_btn, new_studio_btn, 1)
    print("5. Updated Studio UI Vocab tab buttons.")

# 6. Inject Modal Markup before </body>
modal_html = """
  <!-- FILE BANK SYNC MODAL -->
  <div class="modal-overlay" id="fileBankSyncModal" onclick="if(event.target===this)FileBankSync.closeModal()">
    <div class="modal-box glass-panel" style="max-width:680px; width:92%; padding:24px; border:2px solid var(--neon-cyan); max-height:90vh; overflow-y:auto;">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px;">
        <h3 style="font-size:1.3rem; font-weight:900; color:var(--neon-cyan); margin:0;">📁 External JSON Files &amp; Bank Sync</h3>
        <button class="btn-tactile" onclick="FileBankSync.closeModal()" style="padding:4px 10px;">✕</button>
      </div>
      <div id="fileBankSyncContent"></div>
      <div style="display:flex; justify-content:flex-end; margin-top:20px;">
        <button class="btn-tactile btn-cyan" onclick="FileBankSync.closeModal()">Close</button>
      </div>
    </div>
  </div>

  <!-- DRAG AND DROP VISUAL OVERLAY -->
  <div id="dragDropFileOverlay" style="display:none; position:fixed; inset:0; z-index:999999; background:rgba(0, 240, 255, 0.25); backdrop-filter:blur(8px); border:4px dashed var(--neon-cyan); pointer-events:none; align-items:center; justify-content:center;">
    <div style="text-align:center; padding:30px 50px; background:rgba(10,15,30,0.9); border-radius:18px; border:2px solid var(--neon-cyan);">
      <div style="font-size:3.5rem; margin-bottom:10px;">📥</div>
      <h2 style="font-size:1.6rem; font-weight:900; color:var(--neon-cyan);">Drop JSON Bank File Here</h2>
      <p style="color:#fff; font-size:0.95rem;">Release to instantly load and sync vocab_bank.json or question banks!</p>
    </div>
  </div>
"""

if "id=\"fileBankSyncModal\"" not in content:
    assert "</body>" in content, "</body> not found"
    content = content.replace("</body>", modal_html + "\n</body>", 1)
    print("6. Injected Modal and Drag-and-Drop overlay HTML.")

# 7. Add drag overlay CSS
drag_css = """
  body.file-drag-active #dragDropFileOverlay {
    display: flex !important;
  }
"""
if "file-drag-active" not in content:
    assert "</style>" in content, "</style> not found"
    content = content.replace("</style>", drag_css + "\n</style>", 1)
    print("7. Injected Drag-and-Drop CSS.")

# 8. Call FileBankSync.init() on DOMContentLoaded
old_dom_ready = "window.addEventListener(\"DOMContentLoaded\", async () => {"
new_dom_ready = """window.addEventListener("DOMContentLoaded", async () => {
  if (typeof FileBankSync !== "undefined") FileBankSync.init();"""
if "FileBankSync.init()" not in content:
    assert old_dom_ready in content, "old_dom_ready not found"
    content = content.replace(old_dom_ready, new_dom_ready, 1)
    print("8. Initialized FileBankSync on DOMContentLoaded.")

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Updated {INDEX_PATH} ({len(content)} characters)")

# Sync copies
shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
print("Synced Nima_s_arcade_V3-4.html and public/Nima_s_arcade_V3-4.html.")
