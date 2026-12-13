import os
import re

INDEX_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "index.html"))

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. GPU Bottleneck: CSS Blur replacements
# Replace .nebula-blob blur and .nebula-layer styles
old_nebula = """.nebula-layer { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict; isolation: isolate; }
    .nebula-layer.disabled { display: none; }
    .nebula-blob { position: absolute; border-radius: 50%; opacity: 0.28; filter: blur(32px); pointer-events: none; }
    .nebula-1 { width: 62vmax; height: 62vmax; left: -14vmax; top: -18vmax; background: radial-gradient(circle, rgba(108,92,231,0.42), transparent 62%); animation: drift1 90s ease-in-out infinite; }
    .nebula-2 { width: 56vmax; height: 56vmax; right: -16vmax; top: 6vmax; background: radial-gradient(circle, rgba(0,240,255,0.24), transparent 62%); animation: drift2 115s ease-in-out infinite; }
    .nebula-3 { width: 52vmax; height: 52vmax; left: 18vmax; bottom: -22vmax; background: radial-gradient(circle, rgba(255,94,156,0.22), transparent 62%); animation: drift3 135s ease-in-out infinite; }"""

new_nebula = """.nebula-layer { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict; isolation: isolate; }
    .nebula-layer.disabled, body.theme-win98 .nebula-layer, body.theme-winxp .nebula-layer { display: none !important; }
    /* GPU Bottleneck Fix: Feathered radial gradients without filter:blur(32px) completely eliminate GPU rasterizer overload */
    .nebula-blob { position: absolute; border-radius: 50%; opacity: 0.32; filter: none; pointer-events: none; will-change: transform; }
    .nebula-1 { width: 62vmax; height: 62vmax; left: -14vmax; top: -18vmax; background: radial-gradient(circle, rgba(108,92,231,0.36) 0%, rgba(108,92,231,0.16) 40%, transparent 72%); animation: drift1 90s ease-in-out infinite; }
    .nebula-2 { width: 56vmax; height: 56vmax; right: -16vmax; top: 6vmax; background: radial-gradient(circle, rgba(0,240,255,0.22) 0%, rgba(0,240,255,0.09) 40%, transparent 72%); animation: drift2 115s ease-in-out infinite; }
    .nebula-3 { width: 52vmax; height: 52vmax; left: 18vmax; bottom: -22vmax; background: radial-gradient(circle, rgba(255,94,156,0.20) 0%, rgba(255,94,156,0.08) 40%, transparent 72%); animation: drift3 135s ease-in-out infinite; }"""

assert old_nebula in content, "old_nebula pattern not found in index.html"
content = content.replace(old_nebula, new_nebula, 1)

# Replace backdrop-filters that cause frame-buffer stall
content = content.replace(
    "backdrop-filter: blur(15px); -webkit-backdrop-filter: blur(15px);",
    "backdrop-filter: none; -webkit-backdrop-filter: none;",
    1
)
content = content.replace(
    "backdrop-filter: blur(28px); -webkit-backdrop-filter: blur(28px);",
    "backdrop-filter: none; -webkit-backdrop-filter: none;",
    1
)

# 2. Decouple Inline Datasets to dedicated DataLoader
data_start_marker = "/* ================= INLINED FROM: src/arcade-words.js ================= */"
data_end_marker = "const DEFAULT_APP_CONFIG = {"

start_pos = content.find(data_start_marker)
end_pos = content.find(data_end_marker)
assert start_pos != -1 and end_pos != -1 and start_pos < end_pos, "Dataset markers not found"

dataloader_code = """/* ====================================================================
   NEXUS CLASSROOM ARCADE · EXTERNAL DEDICATED DATA LOADER
   Loads all app datasets from /data/*.json as the single source of truth.
   ==================================================================== */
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
const STARTER_PYTEST60_QUESTIONS = DataLoader.data.pytestQuestions;

"""

content = content[:start_pos] + dataloader_code + content[end_pos:]

# 3. FXEngine Overhaul: Stop idle rAF, GPU-friendly clamping, and overhaul meteors
old_fxengine_start = "const FXEngine = (function() {"
old_fxengine_end = "window.FXEngine = FXEngine;"

fx_start_pos = content.find(old_fxengine_start)
fx_end_pos = content.find(old_fxengine_end, fx_start_pos)
assert fx_start_pos != -1 and fx_end_pos != -1, "FXEngine markers not found"

new_fxengine = """const FXEngine = (function() {
  const sCanvas = document.getElementById("starsCanvas"), sCtx = sCanvas ? sCanvas.getContext("2d") : null;
  const cCanvas = document.getElementById("confettiCanvas"), cCtx = cCanvas ? cCanvas.getContext("2d") : null;
  let W = window.innerWidth, H = window.innerHeight, stars = [], meteors = [], confetti = [];
  let animRunning = false;
  let animFrameId = null;
  let hadConfetti = false;
  let lastStarFrame = 0;
  let starfieldPaused = false;
  let hadStarfieldDrawn = true;

  function resize() {
    if (!sCanvas || !cCanvas) return;
    // GPU Clamp: prevent fillrate explosion on 4K/high-DPI screens
    W = sCanvas.width = cCanvas.width = Math.min(window.innerWidth, 1920);
    H = sCanvas.height = cCanvas.height = Math.min(window.innerHeight, 1080);
  }
  window.addEventListener("resize", resize);
  resize();

  for (let i = 0; i < 200; i++) {
    stars.push({
      x: Math.random() * W,
      y: Math.random() * H,
      r: Math.random() * 1.8 + 0.3,
      alpha: Math.random(),
      tw: (Math.random() * 0.02 + 0.004) * (Math.random() < 0.5 ? 1 : -1),
      vx: (Math.random() - 0.5) * 0.12,
      vy: (Math.random() - 0.5) * 0.12
    });
  }

  // Meteor / Shooting Star overhaul: spawn across entire screen, graceful longer lifespan (3-4 seconds)
  function spawnMeteor() {
    const isRetroTheme = (window.App && window.App.state && window.App.state.config && (window.App.state.config.theme === 'win98' || window.App.state.config.theme === 'winxp'));
    if (isRetroTheme) return;
    if (!window.App || !window.App.state || !window.App.state.config || !window.App.state.config.fx.meteors) return;

    // Spawn across top, middle, and full viewport depth
    const spawnLoc = Math.random();
    let sx, sy;
    if (spawnLoc < 0.35) {
      sx = Math.random() * W * 0.85;
      sy = -20 - Math.random() * 30;
    } else if (spawnLoc < 0.65) {
      sx = -30 - Math.random() * 30;
      sy = Math.random() * H * 0.65;
    } else {
      sx = Math.random() * W * 0.6;
      sy = Math.random() * H * 0.65;
    }

    meteors.push({
      x: sx,
      y: sy,
      vx: 3.2 + Math.random() * 3.0,
      vy: 1.9 + Math.random() * 2.2,
      len: 150 + Math.random() * 130,
      life: 1.0,
      age: 0
    });
    wakeLoop();
  }

  // Periodic meteor spawner
  setInterval(spawnMeteor, 1100);

  // Initial meteors
  for (let k = 0; k < 3; k++) {
    meteors.push({
      x: Math.random() * W * 0.7,
      y: Math.random() * H * 0.6,
      vx: 3.2 + Math.random() * 2.8,
      vy: 2.0 + Math.random() * 2.0,
      len: 140 + Math.random() * 110,
      life: Math.random() * 0.6 + 0.4,
      age: 0.2
    });
  }

  function burstConfetti() {
    if (window.App && window.App.state && !window.App.state.config.fx.confetti) return;
    const cols = ["#00f0ff", "#ff2a85", "#ffd966", "#4cff4c", "#a06bff", "#ffffff"];
    for (let i = 0; i < 90; i++) {
      const a = Math.random() * Math.PI * 2, sp = 4 + Math.random() * 11;
      confetti.push({
        x: W * (0.25 + Math.random() * 0.5),
        y: H * 0.35,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - 5,
        size: 6 + Math.random() * 6,
        color: cols[i % cols.length],
        rot: Math.random() * Math.PI,
        vRot: (Math.random() - 0.5) * 0.25,
        life: 1
      });
    }
    ["squadCard1", "squadCard2", "globalScoreboard"].forEach(id => {
      const el = document.getElementById(id);
      if (el) { el.classList.remove("holo-glint"); void el.offsetWidth; el.classList.add("holo-glint"); setTimeout(() => el.classList.remove("holo-glint"), 2400); }
    });
    wakeLoop();
  }

  function triggerErrorShake() {
    if (window.App && window.App.state && !window.App.state.config.fx.screenShake) return;
    document.body.classList.remove("screen-shake"); void document.body.offsetWidth; document.body.classList.add("screen-shake");
    const v = document.getElementById("crimsonVignette");
    if (v) { v.classList.add("active"); setTimeout(() => v.classList.remove("active"), 310); }
    setTimeout(() => document.body.classList.remove("screen-shake"), 310);
  }

  function pauseStarfield() { starfieldPaused = true; }
  function resumeStarfield() { starfieldPaused = false; wakeLoop(); }

  function wakeLoop() {
    if (!animRunning) {
      animRunning = true;
      animFrameId = requestAnimationFrame(loop);
    }
  }

  function loop(now) {
    if (!sCtx || !cCtx) { animRunning = false; return; }
    if (document.hidden) {
      animFrameId = requestAnimationFrame(loop);
      return;
    }

    const isRetroMode = (window.App && window.App.state && window.App.state.config && (window.App.state.config.theme === 'win98' || window.App.state.config.theme === 'winxp'));
    const fx = (window.App && window.App.state && window.App.state.config) ? window.App.state.config.fx : { starfield: true, meteors: true };
    const starfieldActive = !isRetroMode && !starfieldPaused && fx && fx.starfield;
    const meteorsActive = !isRetroMode && fx && fx.meteors && meteors.length > 0;
    const confettiActive = confetti.length > 0;

    // GPU Bottleneck Fix: Stop scheduling rAF if all visual FX are disabled or done!
    if (!starfieldActive && !meteorsActive && !confettiActive) {
      if (hadStarfieldDrawn) {
        sCtx.clearRect(0, 0, W, H);
        hadStarfieldDrawn = false;
      }
      if (hadConfetti) {
        cCtx.clearRect(0, 0, W, H);
        hadConfetti = false;
      }
      animRunning = false;
      return; // 0% GPU utilization when studio toggles are OFF or retro theme active!
    }

    // Starfield & Meteors rasterization (throttled to 30 FPS to save fillrate)
    if (!starfieldActive && !meteorsActive) {
      if (hadStarfieldDrawn) {
        sCtx.clearRect(0, 0, W, H);
        hadStarfieldDrawn = false;
      }
    } else if (!now || now - lastStarFrame >= 32) {
      lastStarFrame = now || performance.now();
      hadStarfieldDrawn = true;
      sCtx.clearRect(0, 0, W, H);

      if (starfieldActive) {
        for (let s of stars) {
          s.x = (s.x + s.vx + W) % W;
          s.y = (s.y + s.vy + H) % H;
          s.alpha += s.tw;
          if (s.alpha > 1 || s.alpha < 0.15) s.tw *= -1;
          sCtx.fillStyle = `rgba(235, 245, 255, ${Math.max(0.1, Math.min(1, s.alpha))})`;
          const sz = s.r * 1.6;
          sCtx.fillRect(s.x, s.y, sz, sz);
        }
      }

      if (meteorsActive) {
        for (let i = meteors.length - 1; i >= 0; i--) {
          const m = meteors[i];
          m.x += m.vx;
          m.y += m.vy;
          m.life -= 0.0055; // Lasts 3-4 full seconds across screen
          m.age = (m.age || 0) + 0.0055;

          if (m.life <= 0 || m.x > W + 200 || m.y > H + 200) {
            meteors.splice(i, 1);
            continue;
          }

          const fadeAlpha = Math.min(1, Math.min(m.age / 0.15, m.life / 0.25));
          const g = sCtx.createLinearGradient(m.x, m.y, m.x - m.len, m.y - m.len * 0.65);
          g.addColorStop(0, `rgba(255, 255, 255, ${fadeAlpha})`);
          g.addColorStop(0.25, `rgba(0, 240, 255, ${fadeAlpha * 0.85})`);
          g.addColorStop(0.7, `rgba(160, 107, 255, ${fadeAlpha * 0.4})`);
          g.addColorStop(1, "rgba(0, 240, 255, 0)");

          sCtx.strokeStyle = g;
          sCtx.lineWidth = 2.4;
          sCtx.beginPath();
          sCtx.moveTo(m.x, m.y);
          sCtx.lineTo(m.x - m.len, m.y - m.len * 0.65);
          sCtx.stroke();

          // Sparkle head
          sCtx.fillStyle = `rgba(255, 255, 255, ${fadeAlpha * 0.95})`;
          sCtx.beginPath();
          sCtx.arc(m.x, m.y, 2.0, 0, Math.PI * 2);
          sCtx.fill();
        }
      }
    }

    if (confettiActive) {
      hadConfetti = true;
      cCtx.clearRect(0, 0, W, H);
      for (let i = confetti.length - 1; i >= 0; i--) {
        const p = confetti[i];
        p.x += p.vx;
        p.y += p.vy;
        p.vy += 0.28;
        p.vx *= 0.99;
        p.rot += p.vRot;
        p.life -= 0.008;
        if (p.life <= 0 || p.y > H + 40) { confetti.splice(i, 1); continue; }
        cCtx.save();
        cCtx.translate(p.x, p.y);
        cCtx.rotate(p.rot);
        cCtx.globalAlpha = Math.max(0, p.life);
        cCtx.fillStyle = p.color;
        cCtx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.65);
        cCtx.restore();
      }
    } else if (hadConfetti) {
      cCtx.clearRect(0, 0, W, H);
      hadConfetti = false;
    }

    animFrameId = requestAnimationFrame(loop);
  }

  // Initial loop start
  wakeLoop();

  return { burstConfetti, triggerErrorShake, pauseStarfield, resumeStarfield, wakeLoop, spawnMeteor };
})();
"""

content = content[:fx_start_pos] + new_fxengine + content[fx_end_pos:]

# 4. StudioUI Tab Overhaul: PyTest V4 question type and correct answer editing, Arena Bank MC options
# Find tab 2 (questions) and tab 10 (meteor)
tab2_search = 'else if (currentTab === "questions") {'
tab10_search = 'else if (currentTab === "meteor") {'

t2_pos = content.find(tab2_search)
t10_pos = content.find(tab10_search, t2_pos)
assert t2_pos != -1 and t10_pos != -1, "Studio tabs not found"

new_studio_middle_tabs = """    // 2. ARENA QUESTIONS BANK
    else if (currentTab === "questions") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; margin-bottom:12px; align-items:center; flex-wrap:wrap; gap:8px;">
          <div>
            <h4 style="color:var(--gold); margin:0;">⚔️ Arena Questions Bank (${App.state.arenaBank.length})</h4>
            <p style="font-size:0.75rem; color:var(--text-dim); margin:2px 0 0 0;">Configure question types, prompt texts, multiple-choice options, and target answers.</p>
          </div>
          <button class="btn-tactile btn-green" onclick="App.state.arenaBank.unshift({id:'custom_'+Date.now(), domain:'ESL', type:'mc', category:'General', difficulty:'Medium', points:20, timeLimit:20, question:'New Question?', options:['Choice A', 'Choice B', 'Choice C', 'Choice D'], answer:'Choice A'}); StudioUI.renderTab(); App.saveState();">➕ Add Arena Question</button>
        </div>
        <div style="display:flex; flex-direction:column; gap:12px;">
          ${App.state.arenaBank.map((q, i) => {
            const isMC = q.type === "mc";
            if (!Array.isArray(q.options) || q.options.length === 0) {
              q.options = isMC ? ["Choice A", "Choice B", "Choice C", "Choice D"] : [];
            }
            return `
              <div class="glass-panel" style="padding:14px; border:1px solid rgba(255,217,102,0.25); border-radius:14px; background:rgba(10,14,34,0.7);">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; gap:8px; flex-wrap:wrap;">
                  <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                    <span style="font-weight:900; color:var(--gold); font-size:0.85rem;">Q #${i + 1}</span>
                    <select class="studio-input" style="width:160px;" onchange="App.state.arenaBank[${i}].type=this.value; if(this.value==='mc' && (!App.state.arenaBank[${i}].options || !App.state.arenaBank[${i}].options.length)) App.state.arenaBank[${i}].options=['Choice A','Choice B','Choice C','Choice D']; StudioUI.renderTab(); App.saveState();">
                      <option value="mc" ${q.type==="mc"?"selected":""}>🔘 Multiple Choice</option>
                      <option value="fill" ${q.type==="fill"?"selected":""}>✍️ Fill / Typing</option>
                      <option value="scramble" ${q.type==="scramble"?"selected":""}>🔀 Scramble</option>
                      <option value="error" ${q.type==="error"?"selected":""}>⚠️ Error Detection</option>
                    </select>
                    <input class="studio-input" style="width:180px;" placeholder="Category" value="${escapeHtml(q.category || '')}" oninput="App.state.arenaBank[${i}].category=this.value; App.saveState();">
                  </div>
                  <button class="btn-tactile btn-red" style="padding:4px 10px; font-size:0.8rem;" onclick="App.state.arenaBank.splice(${i},1); StudioUI.renderTab(); App.saveState();">🗑️ Delete</button>
                </div>

                <div style="margin-bottom:8px;">
                  <label style="font-size:0.74rem; color:var(--text-dim); display:block; margin-bottom:2px;">Question Text:</label>
                  <textarea class="studio-input" rows="2" style="width:100%;" oninput="App.state.arenaBank[${i}].question=this.value; App.saveState();">${escapeHtml(q.question || "")}</textarea>
                </div>

                ${isMC ? `
                  <div style="margin-bottom:8px; background:rgba(0,0,0,0.25); padding:10px; border-radius:10px; border:1px solid rgba(255,255,255,0.07);">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                      <label style="font-size:0.74rem; color:var(--gold); font-weight:700;">Multiple Choice Options (Select radio for correct answer):</label>
                      <span style="font-size:0.7rem; color:var(--neon-cyan);">Correct: ${escapeHtml(q.answer || "None selected")}</span>
                    </div>
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                      ${[0, 1, 2, 3].map(optIdx => {
                        const optVal = (q.options && q.options[optIdx]) || "";
                        const isCorrect = q.answer === optVal && optVal !== "";
                        return `
                          <div style="display:flex; align-items:center; gap:6px; background:rgba(255,255,255,0.04); padding:4px 8px; border-radius:8px; border:${isCorrect ? '1px solid var(--gold)' : '1px solid transparent'};">
                            <input type="radio" id="arena_corr_${i}_${optIdx}" name="arena_correct_${i}" ${isCorrect ? "checked" : ""} onchange="App.state.arenaBank[${i}].answer = App.state.arenaBank[${i}].options[${optIdx}]; StudioUI.renderTab(); App.saveState();">
                            <label for="arena_corr_${i}_${optIdx}" style="cursor:pointer; font-weight:800; font-size:0.75rem; color:${isCorrect ? 'var(--gold)' : 'var(--text-dim)'}; min-width:18px;">${optIdx + 1}.</label>
                            <input class="studio-input" style="flex:1; padding:4px 8px; font-size:0.8rem;" placeholder="Option ${optIdx + 1}" value="${escapeHtml(optVal)}" oninput="const oldVal=App.state.arenaBank[${i}].options[${optIdx}]; App.state.arenaBank[${i}].options[${optIdx}]=this.value; if(App.state.arenaBank[${i}].answer===oldVal) App.state.arenaBank[${i}].answer=this.value; App.saveState();">
                          </div>
                        `;
                      }).join("")}
                    </div>
                  </div>
                ` : `
                  <div style="margin-bottom:8px;">
                    <label style="font-size:0.74rem; color:var(--green); font-weight:700; display:block; margin-bottom:2px;">Target Answer:</label>
                    <input class="studio-input" style="width:100%; border-color:rgba(76,255,76,0.4);" placeholder="Target answer..." value="${escapeHtml(q.answer || "")}" oninput="App.state.arenaBank[${i}].answer=this.value; App.saveState();">
                  </div>
                `}
              </div>
            `;
          }).join("")}
        </div>
      `;
    }

    // 3. BAMBOOZLE TILES
    else if (currentTab === "bamboozle") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; align-items:center;">
          <h4>🛸 Bamboozle Tiles (${App.state.bamboozleTiles.length})</h4>
          <button class="btn-tactile btn-green" onclick="const maxId=App.state.bamboozleTiles.filter(t=>!t.golden).reduce((m,t)=>Math.max(m,t.id||0),0); App.state.bamboozleTiles.push({id:maxId+1, type:'question', golden:false, points:10, timeLimit:10, question:'New Tile?', answer:'Answer'}); StudioUI.renderTab(); App.saveState();">➕ Add Tile</button>
        </div>
        ${App.state.bamboozleTiles.map((t, i) => `
          <div style="display:grid; grid-template-columns:80px 1fr 1fr auto; gap:8px; margin-bottom:6px; align-items:center;">
            <span style="font-weight:800; color:${t.golden?"var(--gold)":"var(--neon-cyan)"};">${t.golden?"★ Gold":"#"+t.id}</span>
            <textarea class="studio-input" rows="2" oninput="if(App.state.bamboozleTiles[${i}].type==='powerup') App.state.bamboozleTiles[${i}].title=this.value; else App.state.bamboozleTiles[${i}].question=this.value; App.saveState();">${escapeHtml(t.question || t.title || "")}</textarea>
            <textarea class="studio-input" rows="2" oninput="if(App.state.bamboozleTiles[${i}].type==='powerup') App.state.bamboozleTiles[${i}].instruction=this.value; else App.state.bamboozleTiles[${i}].answer=this.value; App.saveState();">${escapeHtml(t.answer || t.instruction || "")}</textarea>
            <button class="btn-tactile btn-red" onclick="App.state.bamboozleTiles.splice(${i},1); StudioUI.renderTab(); App.saveState();">🗑️</button>
          </div>
        `).join("")}
      `;
    }

    // 4. VOCABULARY & BULK PASTE
    else if (currentTab === "vocab") {
      const filteredVocab = App.state.vocabBank.filter(w => {
        if (!vocabSearchQuery.trim()) return true;
        const q = vocabSearchQuery.toLowerCase();
        return w.word.toLowerCase().includes(q) || (w.definition || "").toLowerCase().includes(q);
      });
      box.innerHTML = `
        <div class="glass-panel" style="padding:14px; margin-bottom:14px;">
          <h4 style="color:var(--gold); margin-bottom:6px;">📋 Quick Bulk Paste Parser (Auto-Generates Cloze Blanks)</h4>
          <p style="font-size:0.76rem; color:var(--text-dim); margin-bottom:8px;">Paste lines formatted as: <code>word | definition | example sentence</code></p>
          <textarea id="bulkVocabTextarea" class="studio-input" rows="3" placeholder="ephemeral | Lasting for a very short time. | Fashion trends are often ephemeral."></textarea>
          <div style="display:flex; gap:10px; margin-top:8px; align-items:center;">
            <select id="bulkVocabDeck" class="studio-input" style="width:180px;">
              <option value="B2_C1">Deck: Academic (B2-C1)</option>
              <option value="IDIOMS">Deck: Idioms &amp; Phrases</option>
              <option value="A1_VISUAL">Deck: Visual / Young (A1)</option>
            </select>
            <button class="btn-tactile btn-gold" onclick="StudioUI.bulkImportVocab()">⚡ Parse &amp; Import Lines</button>
          </div>
        </div>

        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:10px;">
          <h4>📚 Vocab Bank (${filteredVocab.length} / ${App.state.vocabBank.length})</h4>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <input type="text" class="studio-input" style="width:210px;" placeholder="🔎 Search wordbank..." value="${escapeHtml(vocabSearchQuery)}" oninput="StudioUI.setVocabSearch(this.value)">
            <button class="btn-tactile btn-green" onclick="App.state.vocabBank.unshift({word:'new word', deck:'B2_C1', definition:'Meaning', example:'Example sentence.', exampleBlank:'___ sentence.', active:true}); StudioUI.renderTab(); App.saveState();">➕ Add 1 Word</button>
          </div>
        </div>
        ${filteredVocab.slice(0, 80).map((w) => {
          const realIdx = App.state.vocabBank.indexOf(w);
          return `
            <div class="vocab-word-row ${w.active === false ? "crossed-out" : ""}">
              <input class="studio-input" style="max-width:170px;" value="${escapeHtml(w.word || "")}" oninput="App.state.vocabBank[${realIdx}].word=this.value; App.saveState();">
              <input class="studio-input" style="flex:1;" value="${escapeHtml(w.definition || "")}" oninput="App.state.vocabBank[${realIdx}].definition=this.value; App.saveState();">
              <button class="btn-tactile ${w.active===false?"btn-green":"btn-red"}" onclick="App.state.vocabBank[${realIdx}].active=(App.state.vocabBank[${realIdx}].active===false); StudioUI.renderTab(); App.saveState();">${w.active===false?"↩ Restore":"✂️ Cross Out"}</button>
              <button class="btn-tactile btn-red" onclick="App.state.vocabBank.splice(${realIdx},1); StudioUI.renderTab(); App.saveState();">🗑️</button>
            </div>
          `;
        }).join("")}
      `;
    }

    // 5. SYNTAX ALCHEMIST
    else if (currentTab === "syntax") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>🧬 Syntax Alchemist Transformation Manager</h4>
          <div style="display:flex; gap:8px;">
            <button class="btn-tactile btn-cyan" onclick="SyntaxAlchemistMod.openManagerModal()">✏️ Open Questions Manager Modal</button>
            <button class="btn-tactile btn-red" onclick="SyntaxAlchemistMod.resetDefaults()">↺ Reset Presets</button>
          </div>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">The interactive question manager allows you to configure base sentences, mutated transformation targets, task badges, and tokens.</p>
          <button class="btn-tactile btn-green" style="padding:12px 20px; font-size:0.95rem;" onclick="SyntaxAlchemistMod.openManagerModal()">🚀 Launch Full Syntax Manager</button>
        </div>
      `;
    }

    // 6. WHEEL & DICE
    else if (currentTab === "wheel") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>🎡 Wheel of Fortune &amp; Neon 3D Dice Customizer</h4>
          <div style="display:flex; gap:8px;">
            <button class="btn-tactile btn-gold" onclick="WheelAndDiceMod.openSectorEditor()">✏️ Edit Wheel Sectors Modal</button>
            <button class="btn-tactile btn-red" onclick="WheelAndDiceMod.restoreDefaultSectors()">↺ Defaults</button>
          </div>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">Customize sector slice points, neon colors, challenge triggers, turn swaps, and multiplier bonuses.</p>
          <button class="btn-tactile btn-cyan" style="padding:12px 20px; font-size:0.95rem;" onclick="WheelAndDiceMod.openSectorEditor()">🚀 Launch Wheel Sector Editor</button>
        </div>
      `;
    }

    // 7. ATTENDANCE & BEHAVIOR
    else if (currentTab === "attendance") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
          <h4>📋 Attendance &amp; Classroom Conduct Hub</h4>
          <button class="btn-tactile btn-green" onclick="App.launchView('viewAttendance'); App.closeStudio();">🚀 Open Full Attendance Page</button>
        </div>
        <div class="glass-panel" style="padding:16px;">
          <p style="color:var(--text-dim); font-size:0.85rem; margin-bottom:14px;">Manage student presence rosters, positive participation merits (+5), disciplinary docks (-2), and session log exports.</p>
          <button class="btn-tactile btn-cyan" style="padding:12px 20px;" onclick="App.launchView('viewAttendance'); App.closeStudio();">Go to Attendance View ➔</button>
        </div>
      `;
    }

    // 8. PIQ TIME
    else if (currentTab === "piq") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; margin-bottom:10px; align-items:center;">
          <h4>📋 PIQ TIIIIIIME Items (${App.state.piqItems.length})</h4>
          <button class="btn-tactile btn-green" onclick="App.state.piqItems.unshift({text:'New question?', pairAnswer:'Matching answer.', correct:true}); StudioUI.renderTab(); App.saveState();">➕ Add Item</button>
        </div>
        ${App.state.piqItems.map((item, i) => `
          <div style="display:grid; grid-template-columns:1fr 1fr auto; gap:8px; margin-bottom:6px;">
            <input class="studio-input" value="${escapeHtml(item.text || "")}" oninput="App.state.piqItems[${i}].text=this.value; App.saveState();">
            <input class="studio-input" placeholder="Paired Q or A..." value="${escapeHtml(item.pairAnswer || item.pairQuestion || "")}" oninput="if(App.state.piqItems[${i}].text.trim().endsWith('?')) App.state.piqItems[${i}].pairAnswer=this.value; else App.state.piqItems[${i}].pairQuestion=this.value; App.saveState();">
            <button class="btn-tactile btn-red" onclick="App.state.piqItems.splice(${i},1); StudioUI.renderTab(); App.saveState();">🗑️</button>
          </div>
        `).join("")}
      `;
    }

    // 9. PYTEST EXAM (60 QS) - FULL QUESTION TYPE & ANSWER CUSTOMIZER
    else if (currentTab === "pyexam") {
      box.innerHTML = `
        <div style="display:flex; justify-content:space-between; margin-bottom:12px; align-items:center; flex-wrap:wrap; gap:8px;">
          <div>
            <h4 style="color:var(--neon-cyan); margin:0;">🐍 PyTest V4 Exam Questions (${App.state.pyExamBank.length})</h4>
            <p style="font-size:0.75rem; color:var(--text-dim); margin:2px 0 0 0;">Easily customize question types (Fill vs Multiple Choice), prompts, Python code, options, correct answers, and explanations.</p>
          </div>
          <button class="btn-tactile btn-green" onclick="App.state.pyExamBank.unshift({type:'fill', concept:'Custom', code:'print(1 + 1)', q:'What is printed?', correctAnswers:['2'], opts:['2', '11', '0', 'Error'], correct:0, expl:'1 + 1 equals 2.'}); StudioUI.renderTab(); App.saveState();">➕ Add Py Question</button>
        </div>
        <div style="display:flex; flex-direction:column; gap:12px;">
          ${App.state.pyExamBank.map((q, i) => {
            const isMC = q.type === "mc";
            if (!Array.isArray(q.opts) || q.opts.length === 0) {
              q.opts = ["Option 1", "Option 2", "Option 3", "Option 4"];
            }
            if (typeof q.correct !== "number") q.correct = 0;
            if (!Array.isArray(q.correctAnswers) || q.correctAnswers.length === 0) {
              q.correctAnswers = [q.opts[q.correct] || "Answer"];
            }
            return `
              <div class="glass-panel" style="padding:14px; border:1px solid rgba(0,240,255,0.22); border-radius:14px; background:rgba(10,14,34,0.7);">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; gap:8px; flex-wrap:wrap;">
                  <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                    <span style="font-weight:900; color:var(--gold); font-size:0.85rem;">Q #${i + 1}</span>
                    <input class="studio-input" style="width:130px;" placeholder="Concept" value="${escapeHtml(q.concept || "")}" oninput="App.state.pyExamBank[${i}].concept=this.value; App.saveState();">
                    <select class="studio-input" style="width:170px;" onchange="App.state.pyExamBank[${i}].type=this.value; if(this.value==='mc' && (!App.state.pyExamBank[${i}].opts || !App.state.pyExamBank[${i}].opts.length)) App.state.pyExamBank[${i}].opts=['Option 1','Option 2','Option 3','Option 4']; StudioUI.renderTab(); App.saveState();">
                      <option value="fill" ${!isMC ? "selected" : ""}>✍️ Fill in the Blank</option>
                      <option value="mc" ${isMC ? "selected" : ""}>🔘 Multiple Choice</option>
                    </select>
                  </div>
                  <button class="btn-tactile btn-red" style="padding:4px 10px; font-size:0.8rem;" onclick="App.state.pyExamBank.splice(${i},1); StudioUI.renderTab(); App.saveState();">🗑️ Delete</button>
                </div>

                <div style="margin-bottom:8px;">
                  <label style="font-size:0.74rem; color:var(--text-dim); display:block; margin-bottom:2px;">Question Prompt:</label>
                  <input class="studio-input" style="width:100%;" placeholder="e.g. What does this output?" value="${escapeHtml(q.q || "")}" oninput="App.state.pyExamBank[${i}].q=this.value; App.saveState();">
                </div>

                <div style="margin-bottom:8px;">
                  <label style="font-size:0.74rem; color:var(--text-dim); display:block; margin-bottom:2px;">Python Code Snippet:</label>
                  <textarea class="studio-input" rows="2" style="width:100%; font-family:'Fira Code',monospace;" placeholder="print(...)" oninput="App.state.pyExamBank[${i}].code=this.value; App.saveState();">${escapeHtml(q.code || "")}</textarea>
                </div>

                ${isMC ? `
                  <div style="margin-bottom:8px; background:rgba(0,0,0,0.25); padding:10px; border-radius:10px; border:1px solid rgba(255,255,255,0.07);">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                      <label style="font-size:0.74rem; color:var(--neon-cyan); font-weight:700;">Multiple Choice Options (Select radio for correct answer):</label>
                      <span style="font-size:0.7rem; color:var(--gold);">Correct Choice: Option ${q.correct + 1}</span>
                    </div>
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                      ${[0, 1, 2, 3].map(optIdx => `
                        <div style="display:flex; align-items:center; gap:6px; background:rgba(255,255,255,0.04); padding:4px 8px; border-radius:8px; border:${q.correct === optIdx ? '1px solid var(--neon-cyan)' : '1px solid transparent'};">
                          <input type="radio" id="py_corr_${i}_${optIdx}" name="py_correct_${i}" ${q.correct === optIdx ? "checked" : ""} onchange="App.state.pyExamBank[${i}].correct=${optIdx}; StudioUI.renderTab(); App.saveState();">
                          <label for="py_corr_${i}_${optIdx}" style="cursor:pointer; font-weight:800; font-size:0.75rem; color:${q.correct === optIdx ? 'var(--neon-cyan)' : 'var(--text-dim)'}; min-width:18px;">${optIdx + 1}.</label>
                          <input class="studio-input" style="flex:1; padding:4px 8px; font-size:0.8rem;" placeholder="Option ${optIdx + 1}" value="${escapeHtml(q.opts[optIdx] || "")}" oninput="App.state.pyExamBank[${i}].opts[${optIdx}]=this.value; App.saveState();">
                        </div>
                      `).join("")}
                    </div>
                  </div>
                ` : `
                  <div style="margin-bottom:8px;">
                    <label style="font-size:0.74rem; color:var(--green); font-weight:700; display:block; margin-bottom:2px;">Correct Answer(s) (comma-separated for accepted variations):</label>
                    <input class="studio-input" style="width:100%; border-color:rgba(76,255,76,0.4);" placeholder="e.g. 11, eleven" value="${escapeHtml((q.correctAnswers || []).join(', '))}" oninput="App.state.pyExamBank[${i}].correctAnswers=this.value.split(',').map(s=>s.trim()).filter(Boolean); App.saveState();">
                  </div>
                `}

                <div>
                  <label style="font-size:0.74rem; color:var(--text-dim); display:block; margin-bottom:2px;">Explanation (Shown after answering):</label>
                  <input class="studio-input" style="width:100%;" placeholder="Explanation..." value="${escapeHtml(q.expl || "")}" oninput="App.state.pyExamBank[${i}].expl=this.value; App.saveState();">
                </div>
              </div>
            `;
          }).join("")}
        </div>
      `;
    }
"""

content = content[:t2_pos] + new_studio_middle_tabs + content[t10_pos:]

# 5. Connect DataLoader to App.loadState and DOMContentLoaded
# In App.loadState: ensure fallback to DataLoader.data
old_loadstate_start = '        if (p.activeTeam) state.activeTeam = p.activeTeam;\n        if (Array.isArray(p.arenaBank) && p.arenaBank.length) state.arenaBank = p.arenaBank;\n        if (Array.isArray(p.vocabBank) && p.vocabBank.length) {\n          if (p.vocabBank.length < STARTER_VOCAB_PLACEHOLDER.length) {\n            state.vocabBank = JSON.parse(JSON.stringify(STARTER_VOCAB_PLACEHOLDER));\n          } else {\n            state.vocabBank = p.vocabBank;\n          }\n        } else {\n          state.vocabBank = JSON.parse(JSON.stringify(STARTER_VOCAB_PLACEHOLDER));\n        }\n        if (p.vocabProgress) state.vocabProgress = Object.assign({ mastered: [], favorites: [], missed: [], streak: 1, srs: {} }, p.vocabProgress);\n        if (Array.isArray(p.bamboozleTiles) && p.bamboozleTiles.length) state.bamboozleTiles = p.bamboozleTiles;\n        if (Array.isArray(p.bamboozlePlayed)) state.bamboozlePlayed = p.bamboozlePlayed;\n        if (Array.isArray(p.piqItems) && p.piqItems.length) state.piqItems = p.piqItems;\n        if (Array.isArray(p.pyExamBank) && p.pyExamBank.length) state.pyExamBank = p.pyExamBank;'

new_loadstate_body = """        if (p.activeTeam) state.activeTeam = p.activeTeam;
        state.arenaBank = (Array.isArray(p.arenaBank) && p.arenaBank.length) ? p.arenaBank : JSON.parse(JSON.stringify(DataLoader.data.arenaBank));
        state.vocabBank = (Array.isArray(p.vocabBank) && p.vocabBank.length) ? p.vocabBank : JSON.parse(JSON.stringify(DataLoader.data.vocabBank));
        if (p.vocabProgress) state.vocabProgress = Object.assign({ mastered: [], favorites: [], missed: [], streak: 1, srs: {} }, p.vocabProgress);
        state.bamboozleTiles = (Array.isArray(p.bamboozleTiles) && p.bamboozleTiles.length) ? p.bamboozleTiles : JSON.parse(JSON.stringify(DataLoader.data.bamboozleTiles));
        if (Array.isArray(p.bamboozlePlayed)) state.bamboozlePlayed = p.bamboozlePlayed;
        state.piqItems = (Array.isArray(p.piqItems) && p.piqItems.length) ? p.piqItems : JSON.parse(JSON.stringify(DataLoader.data.piqItems));
        state.pyExamBank = (Array.isArray(p.pyExamBank) && p.pyExamBank.length) ? p.pyExamBank : JSON.parse(JSON.stringify(DataLoader.data.pytestQuestions));"""

if old_loadstate_start in content:
    content = content.replace(old_loadstate_start, new_loadstate_body, 1)

# In DOMContentLoaded: await DataLoader.loadAll() before App.loadState()
old_domcontentloaded = """window.addEventListener("DOMContentLoaded", () => {
  App.loadState();"""

new_domcontentloaded = """window.addEventListener("DOMContentLoaded", async () => {
  await DataLoader.loadAll();
  App.loadState();"""

content = content.replace(old_domcontentloaded, new_domcontentloaded, 1)

# Write back to index.html
with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Successfully updated index.html with decoupled datasets, GPU optimizations, meteor overhaul, and PyTest question customizer!")
