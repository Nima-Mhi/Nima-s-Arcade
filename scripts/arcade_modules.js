/* ====================================================================
   NEXUS CLASSROOM ARCADE · EXPANDED MASTER SUITE MODULES (V3-4 ENHANCED)
   Includes: ProfileManager, AttendanceMod, WheelAndDiceMod,
   CyberCodebreakerMod, MeteorDefenseMod, Repaired App.resetAll(),
   and 10-Animation Ronin Kombat Engine.
   ==================================================================== */

// ==========================================
// 1. CLASSROOM PROFILE MANAGER
// ==========================================
const ProfileManager = (function() {
  const STORAGE_KEY_PROFILES = "nexus_profiles_list";
  const STORAGE_KEY_ACTIVE = "nexus_current_profile";
  const STORAGE_KEY_SKIP = "nexus_skip_profile_startup";

  const DEFAULT_PROFILES = [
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
  ];

  let profiles = [];
  let currentProfileId = "prof_c1_esl";

  function init() {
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
  }

  function saveProfilesList() {
    try {
      localStorage.setItem(STORAGE_KEY_PROFILES, JSON.stringify(profiles));
    } catch (e) {}
  }

  function getCurrentProfile() {
    return profiles.find(p => p.id === currentProfileId) || profiles[0];
  }

  function openModal() {
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
    renderCards();
    const cur = getCurrentProfile();
    const lbl = document.getElementById("profileCurrentActiveName");
    if (lbl) lbl.textContent = cur.name;
    const chk = document.getElementById("profileSkipStartupCheck");
    if (chk) chk.checked = localStorage.getItem(STORAGE_KEY_SKIP) === "true";
    document.getElementById("profileModal")?.classList.add("active");
  }

  function closeModal() {
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
    document.getElementById("profileModal")?.classList.remove("active");
  }

  function renderCards() {
    const box = document.getElementById("profileCardsContainer");
    if (!box) return;
    box.innerHTML = profiles.map(p => {
      const isCur = p.id === currentProfileId;
      const t1 = p.teams && p.teams[1] ? p.teams[1].name : "Team 1";
      const t2 = p.teams && p.teams[2] ? p.teams[2].name : "Team 2";
      return `
        <div class="profile-card ${isCur ? "active-profile" : ""}" onclick="ProfileManager.selectProfile('${p.id}')">
          <div style="display:flex; justify-content:space-between; align-items:flex-start;">
            <strong style="color:${isCur ? "var(--gold)" : "var(--white)"}; font-size:1.05rem;">
              ${isCur ? "⭐ " : ""}${escapeHtml(p.name)}
            </strong>
            <span class="perk-badge">${escapeHtml(p.domain || "ALL")}</span>
          </div>
          <p style="font-size:0.78rem; color:var(--text-dim); margin:8px 0; line-height:1.4;">${escapeHtml(p.desc)}</p>
          <div style="font-size:0.74rem; color:var(--neon-cyan); margin-bottom:10px;">
            👥 Squads: <strong>${escapeHtml(t1)}</strong> vs <strong>${escapeHtml(t2)}</strong> · Last: ${p.lastModified}
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;" onclick="event.stopPropagation();">
            <button class="btn-tactile ${isCur ? "btn-gold" : "btn-cyan"}" style="padding:5px 12px; font-size:0.75rem;" onclick="ProfileManager.loadAndLaunchProfile('${p.id}')">
              ${isCur ? "🚀 Active (Launch)" : "⚡ Load Profile"}
            </button>
            <button class="btn-tactile" style="padding:5px 10px; font-size:0.75rem;" onclick="ProfileManager.duplicateProfile('${p.id}')" title="Duplicate Profile">📋 Copy</button>
            ${profiles.length > 1 ? `<button class="btn-tactile btn-red" style="padding:5px 10px; font-size:0.75rem;" onclick="ProfileManager.deleteProfile('${p.id}')" title="Delete Profile">🗑️</button>` : ""}
          </div>
        </div>
      `;
    }).join("");
  }

  function selectProfile(id) {
    currentProfileId = id;
    localStorage.setItem(STORAGE_KEY_ACTIVE, id);
    renderCards();
    const cur = getCurrentProfile();
    const lbl = document.getElementById("profileCurrentActiveName");
    if (lbl) lbl.textContent = cur.name;
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
  }

  function loadAndLaunchProfile(id) {
    selectProfile(id);
    const p = getCurrentProfile();
    if (window.App && window.App.state) {
      if (p.teams) {
        window.App.state.teams = JSON.parse(JSON.stringify(p.teams));
      }
      if (p.domain) {
        window.App.state.config.domainFilter = p.domain;
      }
      window.App.updateScoreboardDOM();
      window.App.applyConfigToDOM();
      window.App.saveState();
      window.App.showToast(`👤 Loaded Profile: ${p.name}`);
    }
    closeModal();
  }

  function saveCurrentConfigurationPrompt() {
    const cur = getCurrentProfile();
    if (!window.App || !window.App.state) return;
    cur.teams = JSON.parse(JSON.stringify(window.App.state.teams));
    cur.domain = window.App.state.config.domainFilter || "ALL";
    cur.lastModified = new Date().toLocaleDateString();
    saveProfilesList();
    renderCards();
    if (typeof SoundEngine !== "undefined") SoundEngine.correct();
    if (window.App) window.App.showToast(`💾 Saved current configuration to: ${cur.name}!`);
  }

  function createNewProfilePrompt() {
    const name = prompt("Enter new Class Profile name (e.g. 'Grade 11 Honors ESL'):", "New Class Profile");
    if (!name || !name.trim()) return;
    const desc = prompt("Enter brief description:", "Custom classroom tournament profile.") || "";
    const newProf = {
      id: "prof_" + Date.now(),
      name: name.trim(),
      desc: desc.trim(),
      domain: (window.App && window.App.state) ? (window.App.state.config.domainFilter || "ALL") : "ALL",
      teamCount: 2,
      teams: (window.App && window.App.state) ? JSON.parse(JSON.stringify(window.App.state.teams)) : {
        1: { name: "Team 1", roster: "", score: 0, perks: [] },
        2: { name: "Team 2", roster: "", score: 0, perks: [] }
      },
      lastModified: new Date().toLocaleDateString()
    };
    profiles.push(newProf);
    saveProfilesList();
    selectProfile(newProf.id);
    if (window.App) window.App.showToast(`✨ Created new profile: ${newProf.name}`);
  }

  function duplicateProfile(id) {
    const src = profiles.find(p => p.id === id);
    if (!src) return;
    const clone = JSON.parse(JSON.stringify(src));
    clone.id = "prof_" + Date.now();
    clone.name = src.name + " (Copy)";
    clone.lastModified = new Date().toLocaleDateString();
    profiles.push(clone);
    saveProfilesList();
    renderCards();
    if (window.App) window.App.showToast(`📋 Duplicated: ${clone.name}`);
  }

  function deleteProfile(id) {
    if (profiles.length <= 1) return;
    const target = profiles.find(p => p.id === id);
    if (!confirm(`Delete profile "${target?.name}"?`)) return;
    profiles = profiles.filter(p => p.id !== id);
    if (currentProfileId === id) currentProfileId = profiles[0].id;
    saveProfilesList();
    renderCards();
    if (window.App) window.App.showToast("🗑️ Profile removed.");
  }

  function toggleSkipStartup(val) {
    localStorage.setItem(STORAGE_KEY_SKIP, val ? "true" : "false");
  }

  function checkStartupModal() {
    init();
    if (localStorage.getItem(STORAGE_KEY_SKIP) !== "true") {
      setTimeout(() => openModal(), 450);
    }
  }

  return {
    init,
    openModal,
    closeModal,
    renderCards,
    selectProfile,
    loadAndLaunchProfile,
    saveCurrentConfigurationPrompt,
    createNewProfilePrompt,
    duplicateProfile,
    deleteProfile,
    toggleSkipStartup,
    checkStartupModal,
    getCurrentProfile
  };
})();

// ==========================================
// 2. ATTENDANCE & BEHAVIOR TRACKING MODULE
// ==========================================
const AttendanceMod = (function() {
  const STORAGE_KEY_ATT = "nexus_attendance_data";

  let sessionData = {
    classTitle: "ESL & Python Master Class",
    date: new Date().toISOString().split("T")[0],
    students: [
      { id: "s1", name: "Alex Chen", squad: 1, status: "present", score: 15, notes: "Excellent work on conditionals.", badges: ["🌟 Participation", "💡 Great Insight"] },
      { id: "s2", name: "Liam Miller", squad: 1, status: "present", score: 10, notes: "", badges: ["🤝 Teamwork"] },
      { id: "s3", name: "Emma Watson", squad: 1, status: "late", score: 5, notes: "Arrived 5m late, active oral practice.", badges: ["🎯 Pronunciation"] },
      { id: "s4", name: "Sophia Davis", squad: 1, status: "present", score: 20, notes: "Solved C1 inversion prompt.", badges: ["⚡ Quick Answer", "📖 Homework"] },
      { id: "s5", name: "Lucas Vance", squad: 2, status: "present", score: 15, notes: "Mastered Python slice challenge.", badges: ["💡 Great Insight"] },
      { id: "s6", name: "Noah Taylor", squad: 2, status: "present", score: 10, notes: "", badges: ["🌟 Participation"] },
      { id: "s7", name: "Olivia Brown", squad: 2, status: "absent", score: 0, notes: "Excused absence.", badges: [] },
      { id: "s8", name: "Mia Johnson", squad: 2, status: "present", score: 15, notes: "Great peer helper.", badges: ["🤝 Teamwork", "⚡ Quick Answer"] }
    ]
  };

  const POSITIVE_BADGES = [
    { label: "🌟 Participation", pts: 5 },
    { label: "💡 Great Insight", pts: 5 },
    { label: "🤝 Teamwork", pts: 5 },
    { label: "🎯 Pronunciation", pts: 5 },
    { label: "📖 Homework", pts: 5 },
    { label: "⚡ Quick Answer", pts: 5 }
  ];

  const NEGATIVE_BADGES = [
    { label: "⚠️ Off Task", pts: -2 },
    { label: "📱 Phone", pts: -2 },
    { label: "🔇 Unprepared", pts: -2 },
    { label: "🗣️ Disruptive", pts: -2 }
  ];

  function init() {
    loadData();
    // Populate students from active squad rosters if empty
    if (!sessionData.students || !sessionData.students.length) {
      populateFromSquadRosters();
    }
  }

  function loadData() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY_ATT);
      if (raw) {
        const parsed = JSON.parse(raw);
        sessionData = Object.assign(sessionData, parsed);
      }
    } catch (e) {}
  }

  function saveData() {
    try {
      localStorage.setItem(STORAGE_KEY_ATT, JSON.stringify(sessionData));
    } catch (e) {}
  }

  function populateFromSquadRosters() {
    if (!window.App || !window.App.state || !window.App.state.teams) return;
    const students = [];
    const teams = window.App.state.teams;
    for (let k = 1; k <= 4; k++) {
      const rosterStr = teams[k]?.roster || "";
      const names = rosterStr.split(",").map(n => n.trim()).filter(Boolean);
      names.forEach((name, i) => {
        students.push({
          id: `s_${k}_${i}_${Date.now()}`,
          name: name,
          squad: k,
          status: "present",
          score: 0,
          notes: "",
          badges: []
        });
      });
    }
    if (students.length) {
      sessionData.students = students;
      saveData();
    }
  }

  function saveHeader() {
    const titleEl = document.getElementById("attClassTitleInput");
    const dateEl = document.getElementById("attDateInput");
    if (titleEl) sessionData.classTitle = titleEl.value;
    if (dateEl) sessionData.date = dateEl.value;
    saveData();
  }

  function renderTable() {
    const titleEl = document.getElementById("attClassTitleInput");
    const dateEl = document.getElementById("attDateInput");
    if (titleEl && !titleEl.value) titleEl.value = sessionData.classTitle || "";
    if (dateEl && !dateEl.value) dateEl.value = sessionData.date || "";

    const squadFilter = document.getElementById("attFilterSquad")?.value || "ALL";
    const searchQuery = (document.getElementById("attSearchInput")?.value || "").toLowerCase().trim();

    let list = sessionData.students || [];
    if (squadFilter !== "ALL") {
      list = list.filter(s => String(s.squad) === squadFilter);
    }
    if (searchQuery) {
      list = list.filter(s => s.name.toLowerCase().includes(searchQuery) || (s.notes || "").toLowerCase().includes(searchQuery));
    }

    // Stats
    const total = (sessionData.students || []).length;
    const present = (sessionData.students || []).filter(s => s.status === "present").length;
    const late = (sessionData.students || []).filter(s => s.status === "late").length;
    const absent = (sessionData.students || []).filter(s => s.status === "absent").length;
    const pts = (sessionData.students || []).reduce((sum, s) => sum + (s.score || 0), 0);

    const sTot = document.getElementById("attStatTotal");
    const sPres = document.getElementById("attStatPresent");
    const sLate = document.getElementById("attStatLate");
    const sAbs = document.getElementById("attStatAbsent");
    const sPts = document.getElementById("attStatPoints");
    if (sTot) sTot.textContent = String(total);
    if (sPres) sPres.textContent = String(present);
    if (sLate) sLate.textContent = String(late);
    if (sAbs) sAbs.textContent = String(absent);
    if (sPts) sPts.textContent = String(pts);

    const box = document.getElementById("attStudentListBox");
    if (!box) return;

    if (!list.length) {
      box.innerHTML = `
        <div style="text-align:center; padding:30px; color:var(--text-dim);">
          No students found matching your filter. Click <strong>➕ Add Student</strong> or populate from squad rosters!
        </div>
      `;
      return;
    }

    const teamNames = (window.App && window.App.state && window.App.state.teams)
      ? window.App.state.teams
      : { 1: { name: "Team 1" }, 2: { name: "Team 2" }, 3: { name: "Team 3" }, 4: { name: "Team 4" } };

    box.innerHTML = list.map(s => {
      const sqName = teamNames[s.squad] ? teamNames[s.squad].name : `Team ${s.squad}`;
      const statusColor = s.status === "present" ? "var(--green)" : (s.status === "late" ? "var(--gold)" : (s.status === "absent" ? "var(--red)" : "var(--neon-cyan)"));
      return `
        <div class="att-row-card">
          <!-- Name -->
          <div>
            <input type="text" class="studio-input" style="font-weight:800; font-size:0.95rem; padding:6px 10px;" value="${escapeHtml(s.name)}" onchange="AttendanceMod.updateStudentName('${s.id}', this.value)">
          </div>

          <!-- Squad -->
          <div>
            <select class="status-select" style="width:100%;" onchange="AttendanceMod.updateStudentSquad('${s.id}', this.value)">
              <option value="1" ${s.squad == 1 ? "selected" : ""}>T1: ${escapeHtml(teamNames[1]?.name || "Team 1")}</option>
              <option value="2" ${s.squad == 2 ? "selected" : ""}>T2: ${escapeHtml(teamNames[2]?.name || "Team 2")}</option>
              <option value="3" ${s.squad == 3 ? "selected" : ""}>T3: ${escapeHtml(teamNames[3]?.name || "Team 3")}</option>
              <option value="4" ${s.squad == 4 ? "selected" : ""}>T4: ${escapeHtml(teamNames[4]?.name || "Team 4")}</option>
            </select>
          </div>

          <!-- Status -->
          <div>
            <select class="status-select" style="width:100%; border-color:${statusColor}; color:${statusColor};" onchange="AttendanceMod.updateStudentStatus('${s.id}', this.value)">
              <option value="present" ${s.status === "present" ? "selected" : ""}>🟢 Present</option>
              <option value="late" ${s.status === "late" ? "selected" : ""}>🟡 Late</option>
              <option value="absent" ${s.status === "absent" ? "selected" : ""}>🔴 Absent</option>
              <option value="excused" ${s.status === "excused" ? "selected" : ""}>🔵 Excused</option>
            </select>
          </div>

          <!-- Score -->
          <div style="display:flex; align-items:center; gap:6px;">
            <button class="btn-tactile btn-red" style="padding:4px 8px; font-size:0.7rem;" onclick="AttendanceMod.adjustStudentScore('${s.id}', -5)">−</button>
            <strong style="color:var(--gold); font-size:1.1rem; min-width:32px; text-align:center;">${s.score || 0}</strong>
            <button class="btn-tactile btn-green" style="padding:4px 8px; font-size:0.7rem;" onclick="AttendanceMod.adjustStudentScore('${s.id}', 5)">+</button>
          </div>

          <!-- Behavior Badges -->
          <div class="att-badge-cluster">
            ${POSITIVE_BADGES.map(b => `
              <button class="badge-btn pos" onclick="AttendanceMod.addBadge('${s.id}', '${b.label}', ${b.pts})" title="+${b.pts} points">${b.label}</button>
            `).join("")}
            ${NEGATIVE_BADGES.map(b => `
              <button class="badge-btn neg" onclick="AttendanceMod.addBadge('${s.id}', '${b.label}', ${b.pts})" title="${b.pts} points">${b.label}</button>
            `).join("")}
          </div>

          <!-- Teacher Notes -->
          <div>
            <input type="text" class="studio-input" style="font-size:0.82rem; padding:6px 10px;" placeholder="Teacher note..." value="${escapeHtml(s.notes || "")}" oninput="AttendanceMod.updateStudentNotes('${s.id}', this.value)">
          </div>

          <!-- Delete -->
          <div>
            <button class="btn-tactile btn-red" style="padding:6px; font-size:0.75rem;" onclick="AttendanceMod.deleteStudent('${s.id}')" title="Remove student">🗑️</button>
          </div>
        </div>
      `;
    }).join("");
  }

  function updateStudentName(id, val) {
    const s = sessionData.students.find(x => x.id === id);
    if (s) { s.name = val.trim(); saveData(); }
  }

  function updateStudentSquad(id, val) {
    const s = sessionData.students.find(x => x.id === id);
    if (s) { s.squad = parseInt(val, 10); saveData(); renderTable(); }
  }

  function updateStudentStatus(id, val) {
    const s = sessionData.students.find(x => x.id === id);
    if (s) {
      s.status = val;
      saveData();
      renderTable();
      if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
    }
  }

  function adjustStudentScore(id, delta) {
    const s = sessionData.students.find(x => x.id === id);
    if (s) {
      s.score = Math.max(0, (s.score || 0) + delta);
      saveData();
      renderTable();
      if (typeof SoundEngine !== "undefined") {
        if (delta > 0) SoundEngine.correct(); else SoundEngine.wrong();
      }
    }
  }

  function addBadge(id, badgeLabel, pts) {
    const s = sessionData.students.find(x => x.id === id);
    if (s) {
      s.score = Math.max(0, (s.score || 0) + pts);
      s.badges = s.badges || [];
      s.badges.push(badgeLabel);
      saveData();
      renderTable();
      if (typeof SoundEngine !== "undefined") {
        if (pts > 0) SoundEngine.correct(); else SoundEngine.wrong();
      }
      if (window.App) window.App.showToast(`${s.name}: ${badgeLabel} (${pts > 0 ? "+" + pts : pts} pts)`);
    }
  }

  function updateStudentNotes(id, val) {
    const s = sessionData.students.find(x => x.id === id);
    if (s) { s.notes = val; saveData(); }
  }

  function deleteStudent(id) {
    sessionData.students = sessionData.students.filter(x => x.id !== id);
    saveData();
    renderTable();
  }

  function markAllPresent() {
    (sessionData.students || []).forEach(s => s.status = "present");
    saveData();
    renderTable();
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
    if (window.App) window.App.showToast("🟢 All students marked present!");
  }

  function addNewStudentPrompt() {
    const name = prompt("Enter student name:", "Student Name");
    if (!name || !name.trim()) return;
    const squad = parseInt(prompt("Assign to Squad (1, 2, 3, or 4):", "1") || "1", 10) || 1;
    sessionData.students.push({
      id: "s_" + Date.now(),
      name: name.trim(),
      squad: Math.min(4, Math.max(1, squad)),
      status: "present",
      score: 0,
      notes: "",
      badges: []
    });
    saveData();
    renderTable();
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();
  }

  function syncScoresToTeams() {
    if (!window.App || !window.App.state || !window.App.state.teams) return;
    const totals = { 1: 0, 2: 0, 3: 0, 4: 0 };
    (sessionData.students || []).forEach(s => {
      const sq = s.squad || 1;
      totals[sq] = (totals[sq] || 0) + (s.score || 0);
    });
    for (let k = 1; k <= 4; k++) {
      if (window.App.state.teams[k]) {
        window.App.state.teams[k].score += totals[k];
      }
    }
    window.App.updateScoreboardDOM();
    window.App.saveState();
    if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
    if (window.App) window.App.showToast("🔄 Student merits synced to Team Scoreboards!");
  }

  function exportCSV() {
    const rows = [
      ["Student Name", "Squad", "Status", "Total Score", "Badges", "Teacher Notes", "Date", "Class Title"]
    ];
    (sessionData.students || []).forEach(s => {
      rows.push([
        `"${s.name.replace(/"/g, '""')}"`,
        s.squad,
        s.status,
        s.score || 0,
        `"${(s.badges || []).join("; ").replace(/"/g, '""')}"`,
        `"${(s.notes || "").replace(/"/g, '""')}"`,
        sessionData.date,
        `"${sessionData.classTitle.replace(/"/g, '""')}"`
      ]);
    });
    const csvContent = rows.map(r => r.join(",")).join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `Attendance_${sessionData.date || "Class"}.csv`;
    link.click();
    URL.revokeObjectURL(url);
    if (window.App) window.App.showToast("📥 Exported Attendance CSV!");
  }

  function resetTodayNotes() {
    if (!confirm("Clear teacher notes for all students today?")) return;
    (sessionData.students || []).forEach(s => s.notes = "");
    saveData();
    renderTable();
    if (window.App) window.App.showToast("🗑️ Today's notes cleared.");
  }

  function resetData() {
    sessionData = {
      classTitle: "ESL & Python Master Class",
      date: new Date().toISOString().split("T")[0],
      students: []
    };
    populateFromSquadRosters();
    saveData();
    renderTable();
  }

  return {
    init,
    saveHeader,
    renderTable,
    updateStudentName,
    updateStudentSquad,
    updateStudentStatus,
    adjustStudentScore,
    addBadge,
    updateStudentNotes,
    deleteStudent,
    markAllPresent,
    addNewStudentPrompt,
    syncScoresToTeams,
    exportCSV,
    resetTodayNotes,
    resetData
  };
})();

// ==========================================
// 3. UNIFIED WHEEL OF FORTUNE & DICE MODULE
// ==========================================
const WheelAndDiceMod = (function() {
  const STORAGE_KEY_WHEEL = "nexus_wheel_data";

  const DEFAULT_SECTORS = [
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
  ];

  let sectors = [];
  let currentRotation = 0;
  let isSpinning = false;
  let lastWheelResult = null;
  let diceMode = "2d6";
  let lastDiceSum = 9;
  let isRollingDice = false;

  function init() {
    loadSectors();
    drawWheel();
  }

  function loadSectors() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY_WHEEL);
      if (raw) sectors = JSON.parse(raw);
      if (!sectors || !sectors.length) sectors = JSON.parse(JSON.stringify(DEFAULT_SECTORS));
    } catch (e) {
      sectors = JSON.parse(JSON.stringify(DEFAULT_SECTORS));
    }
  }

  function saveSectorsToStorage() {
    try {
      localStorage.setItem(STORAGE_KEY_WHEEL, JSON.stringify(sectors));
    } catch (e) {}
  }

  function drawWheel() {
    const canvas = document.getElementById("wheelCanvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const W = canvas.width, H = canvas.height;
    const cx = W / 2, cy = H / 2;
    const radius = cx - 12;
    const numSectors = sectors.length;
    const arc = (Math.PI * 2) / numSectors;

    ctx.clearRect(0, 0, W, H);
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(currentRotation);

    sectors.forEach((sec, i) => {
      const angle = i * arc;
      ctx.beginPath();
      ctx.fillStyle = sec.color || "#00f0ff";
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, radius, angle, angle + arc);
      ctx.closePath();
      ctx.fill();

      ctx.strokeStyle = "rgba(0, 0, 0, 0.4)";
      ctx.lineWidth = 2;
      ctx.stroke();

      // Sector Text
      ctx.save();
      ctx.rotate(angle + arc / 2);
      ctx.textAlign = "right";
      ctx.fillStyle = "#050814";
      ctx.font = "900 13px 'Poppins', sans-serif";
      ctx.fillText(sec.label, radius - 20, 5);
      ctx.restore();
    });

    // Outer Rim Pegs
    for (let p = 0; p < numSectors; p++) {
      const pAngle = p * arc;
      const px = Math.cos(pAngle) * (radius - 4);
      const py = Math.sin(pAngle) * (radius - 4);
      ctx.fillStyle = "#ffd966";
      ctx.beginPath();
      ctx.arc(px, py, 4, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.restore();

    // Center Hub
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, 32, 0, Math.PI * 2);
    ctx.fillStyle = "#090d24";
    ctx.fill();
    ctx.lineWidth = 3;
    ctx.strokeStyle = "#ffd966";
    ctx.stroke();

    ctx.font = "900 12px 'Poppins', sans-serif";
    ctx.fillStyle = "#ffd966";
    ctx.textAlign = "center";
    ctx.fillText("SPIN", cx, cy + 4);
    ctx.restore();
  }

  function spinWheel(onDone) {
    if (isSpinning) return;
    isSpinning = true;
    if (typeof SoundEngine !== "undefined") SoundEngine.laser();

    const resultBox = document.getElementById("wheelResultDisplay");
    if (resultBox) resultBox.textContent = "🌀 Spinning the Prize Wheel...";

    const extraSpins = 4 + Math.random() * 4;
    const randomStop = Math.random() * (Math.PI * 2);
    const targetRotation = currentRotation + extraSpins * (Math.PI * 2) + randomStop;
    const duration = 3200;
    const startTime = performance.now();
    const startRot = currentRotation;

    function animate(now) {
      const elapsed = now - startTime;
      const t = Math.min(1, elapsed / duration);
      // Ease out cubic
      const ease = 1 - Math.pow(1 - t, 3);
      currentRotation = startRot + (targetRotation - startRot) * ease;
      drawWheel();

      // Peg click sound
      if (Math.random() < 0.25 && typeof SoundEngine !== "undefined") {
        SoundEngine.tick(false);
      }

      if (t < 1) {
        requestAnimationFrame(animate);
      } else {
        isSpinning = false;
        resolveWheelStop(onDone);
      }
    }
    requestAnimationFrame(animate);
  }

  function resolveWheelStop(onDone) {
    const numSectors = sectors.length;
    const arc = (Math.PI * 2) / numSectors;
    // Pointer is at top (-PI/2)
    const normalized = (Math.PI * 2 - (currentRotation % (Math.PI * 2)) - Math.PI / 2 + Math.PI * 4) % (Math.PI * 2);
    const winningIndex = Math.floor(normalized / arc) % numSectors;
    const win = sectors[winningIndex];
    lastWheelResult = win;

    const resultBox = document.getElementById("wheelResultDisplay");
    if (resultBox) {
      resultBox.textContent = `🎯 Landed On: ${win.label}!`;
      resultBox.style.color = win.pts >= 0 ? "var(--green)" : "var(--red)";
    }

    if (typeof SoundEngine !== "undefined") {
      if (win.pts >= 0) SoundEngine.correct(); else SoundEngine.wrong();
    }
    if (typeof onDone === "function") onDone(win);
  }

  function applyWheelResult(isAward) {
    if (!lastWheelResult) {
      if (window.App) window.App.showToast("Spin the wheel first!");
      return;
    }
    const win = lastWheelResult;
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;
    if (win.action === "points") {
      const delta = isAward ? win.pts : -Math.abs(win.pts);
      if (window.App) window.App.adjustScore(activeTeam, delta, true);
    } else if (win.action === "perk_2x") {
      if (window.App && window.App.state.teams[activeTeam]) {
        window.App.state.teams[activeTeam].perks.push("⚡ 2x Boost");
        window.App.updateScoreboardDOM();
        window.App.showToast("⚡ 2x Boost Perk applied to active squad!");
      }
    } else if (win.action === "shield") {
      if (window.App && window.App.state.teams[activeTeam]) {
        window.App.state.teams[activeTeam].perks.push("🛡️ Shield");
        window.App.updateScoreboardDOM();
        window.App.showToast("🛡️ Shield Perk applied to active squad!");
      }
    } else if (win.action === "swap_turn") {
      if (window.App) window.App.switchTurn(true);
    } else if (win.action === "roll_dice") {
      rollDice();
    } else if (win.action === "challenge") {
      if (window.ChallengeEngine && window.App) {
        const pool = window.App.getFilteredArenaPool();
        const q = pool[Math.floor(Math.random() * pool.length)];
        window.ChallengeEngine.openChallenge(q, {
          pointsOverride: 30,
          onResult: (ok) => {
            if (ok) window.App.adjustScore(activeTeam, 30, true);
          }
        });
      }
    }
  }

  function setDiceMode(mode) {
    diceMode = mode;
    const dContainer = document.getElementById("diceContainer");
    if (!dContainer) return;
    if (mode === "1d6") {
      dContainer.innerHTML = `<div class="dice-cube" id="die1">⚄</div>`;
    } else if (mode === "2d6") {
      dContainer.innerHTML = `<div class="dice-cube" id="die1">⚅</div><div class="dice-cube" id="die2">⚂</div>`;
    } else if (mode === "1d20") {
      dContainer.innerHTML = `<div class="dice-cube" id="die1" style="font-size:1.8rem;">20</div>`;
    }
    const resEl = document.getElementById("diceResultDisplay");
    if (resEl) resEl.textContent = `Mode: ${mode.toUpperCase()}`;
  }

  const PIP_SYMBOLS = ["", "⚀", "⚁", "⚂", "⚃", "⚄", "⚅"];

  function rollDice(onDone) {
    if (isRollingDice) return;
    isRollingDice = true;
    if (typeof SoundEngine !== "undefined") SoundEngine.chirp();

    const d1 = document.getElementById("die1");
    const d2 = document.getElementById("die2");
    if (d1) d1.classList.add("rolling");
    if (d2) d2.classList.add("rolling");

    const resEl = document.getElementById("diceResultDisplay");
    if (resEl) resEl.textContent = "🎲 Rolling...";

    let rollsLeft = 8;
    const interval = setInterval(() => {
      rollsLeft--;
      if (diceMode === "1d6") {
        const v = Math.floor(Math.random() * 6) + 1;
        if (d1) d1.textContent = PIP_SYMBOLS[v];
      } else if (diceMode === "2d6") {
        const v1 = Math.floor(Math.random() * 6) + 1;
        const v2 = Math.floor(Math.random() * 6) + 1;
        if (d1) d1.textContent = PIP_SYMBOLS[v1];
        if (d2) d2.textContent = PIP_SYMBOLS[v2];
      } else {
        const v = Math.floor(Math.random() * 20) + 1;
        if (d1) d1.textContent = String(v);
      }
      if (rollsLeft <= 0) {
        clearInterval(interval);
        finalizeDice(onDone);
      }
    }, 85);
  }

  function finalizeDice(onDone) {
    isRollingDice = false;
    const d1 = document.getElementById("die1");
    const d2 = document.getElementById("die2");
    if (d1) d1.classList.remove("rolling");
    if (d2) d2.classList.remove("rolling");

    let sum = 0;
    if (diceMode === "1d6") {
      const v = Math.floor(Math.random() * 6) + 1;
      if (d1) d1.textContent = PIP_SYMBOLS[v];
      sum = v;
    } else if (diceMode === "2d6") {
      const v1 = Math.floor(Math.random() * 6) + 1;
      const v2 = Math.floor(Math.random() * 6) + 1;
      if (d1) d1.textContent = PIP_SYMBOLS[v1];
      if (d2) d2.textContent = PIP_SYMBOLS[v2];
      sum = v1 + v2;
    } else {
      const v = Math.floor(Math.random() * 20) + 1;
      if (d1) d1.textContent = String(v);
      sum = v;
    }
    lastDiceSum = sum;
    const resEl = document.getElementById("diceResultDisplay");
    if (resEl) resEl.textContent = `🎯 Rolled: ${sum} Total!`;

    if (typeof SoundEngine !== "undefined") SoundEngine.correct();
    if (typeof onDone === "function") onDone(sum);
  }

  function awardDicePoints() {
    const pts = lastDiceSum * 10;
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;
    if (window.App) {
      window.App.adjustScore(activeTeam, pts, true);
      window.App.showToast(`⭐ Awarded ${pts} Pts (${lastDiceSum} x 10) to ${window.App.state.teams[activeTeam].name}!`);
    }
  }

  function pickRandomStudentFromDice() {
    if (!window.App || !window.App.state) return;
    const activeTeam = window.App.state.activeTeam;
    const sq = window.App.state.teams[activeTeam];
    const roster = (sq.roster || "").split(",").map(n => n.trim()).filter(Boolean);
    if (!roster.length) {
      window.App.showToast(`No student roster found for ${sq.name}!`);
      return;
    }
    const idx = (lastDiceSum - 1) % roster.length;
    const student = roster[idx];
    if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
    if (window.App) window.App.showToast(`🎯 Dice Selected Student: ${student} (#${idx + 1} from ${sq.name})!`);
  }

  function spinAndRollCombo() {
    const bannerBox = document.getElementById("comboBannerBox");
    const bannerTitle = document.getElementById("comboBannerTitle");
    const bannerSub = document.getElementById("comboBannerSub");
    if (bannerBox) bannerBox.style.display = "block";
    if (bannerTitle) bannerTitle.textContent = "🔥 COMBO LAUNCHED!";
    if (bannerSub) bannerSub.textContent = "Spinning wheel for prize type & rolling dice for multiplier...";

    spinWheel((wheelWin) => {
      rollDice((diceVal) => {
        const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;
        const sqName = (window.App && window.App.state.teams[activeTeam]) ? window.App.state.teams[activeTeam].name : "Active Squad";
        const basePts = wheelWin.pts !== 0 ? wheelWin.pts : 10;
        const total = basePts * diceVal;

        if (bannerTitle) bannerTitle.textContent = `🏆 ${wheelWin.label} × ${diceVal} PIPS!`;
        if (bannerSub) bannerSub.textContent = `Awarded ${total >= 0 ? "+" + total : total} Points to ${sqName}!`;

        if (window.App) {
          window.App.adjustScore(activeTeam, total, true);
        }
        if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
      });
    });
  }

  function openSectorEditor() {
    const box = document.getElementById("wheelSectorListContainer");
    if (!box) return;
    box.innerHTML = sectors.map((s, i) => `
      <div style="display:grid; grid-template-columns:140px 95px 120px 140px auto; gap:8px; align-items:center; background:rgba(255,255,255,0.03); padding:8px 12px; border-radius:12px;">
        <input type="text" class="studio-input" id="wSecLabel_${i}" value="${escapeHtml(s.label)}">
        <input type="number" class="studio-input" id="wSecPts_${i}" value="${s.pts}">
        <input type="color" class="studio-input" style="height:38px; padding:2px;" id="wSecColor_${i}" value="${s.color || "#00f0ff"}">
        <select class="studio-input" id="wSecAct_${i}">
          <option value="points" ${s.action==="points"?"selected":""}>Points Award</option>
          <option value="perk_2x" ${s.action==="perk_2x"?"selected":""}>2x Boost Perk</option>
          <option value="shield" ${s.action==="shield"?"selected":""}>Shield Perk</option>
          <option value="swap_turn" ${s.action==="swap_turn"?"selected":""}>Swap Turn</option>
          <option value="roll_dice" ${s.action==="roll_dice"?"selected":""}>Roll Dice</option>
          <option value="challenge" ${s.action==="challenge"?"selected":""}>Challenge</option>
        </select>
        <button class="btn-tactile btn-red" onclick="WheelAndDiceMod.removeSector(${i})">🗑️</button>
      </div>
    `).join("");
    document.getElementById("wheelEditorModal")?.classList.add("active");
  }

  function saveSectors() {
    sectors.forEach((s, i) => {
      const lEl = document.getElementById(`wSecLabel_${i}`);
      const pEl = document.getElementById(`wSecPts_${i}`);
      const cEl = document.getElementById(`wSecColor_${i}`);
      const aEl = document.getElementById(`wSecAct_${i}`);
      if (lEl) s.label = lEl.value.trim();
      if (pEl) s.pts = parseInt(pEl.value, 10) || 0;
      if (cEl) s.color = cEl.value;
      if (aEl) s.action = aEl.value;
    });
    saveSectorsToStorage();
    drawWheel();
    document.getElementById("wheelEditorModal")?.classList.remove("active");
    if (window.App) window.App.showToast("💾 Wheel sectors saved!");
  }

  function removeSector(i) {
    if (sectors.length <= 4) {
      if (window.App) window.App.showToast("Wheel needs at least 4 sectors!");
      return;
    }
    sectors.splice(i, 1);
    openSectorEditor();
    drawWheel();
  }

  function restoreDefaultSectors() {
    sectors = JSON.parse(JSON.stringify(DEFAULT_SECTORS));
    saveSectorsToStorage();
    openSectorEditor();
    drawWheel();
  }

  function resetData() {
    sectors = JSON.parse(JSON.stringify(DEFAULT_SECTORS));
    saveSectorsToStorage();
    currentRotation = 0;
    drawWheel();
  }

  return {
    init,
    drawWheel,
    spinWheel,
    applyWheelResult,
    setDiceMode,
    rollDice,
    awardDicePoints,
    pickRandomStudentFromDice,
    spinAndRollCombo,
    openSectorEditor,
    saveSectors,
    removeSector,
    restoreDefaultSectors,
    resetData
  };
})();

// ==========================================
// 4. NEW GAME 1: CYBER CODEBREAKER
// ==========================================
const CyberCodebreakerMod = (function() {
  const DEFAULT_PUZZLES = [
    {
      type: "python_bug",
      title: "Syntax Glitch in Core Reactor",
      code: "for i in range(5)\n    print('Reactor online:', i)",
      question: "Which character is missing at the end of line 1?",
      options: [": (colon)", "; (semicolon)", ", (comma)", "{ (brace)"],
      correct: 0,
      expl: "In Python, for-loop headers must terminate with a colon (:)."
    },
    {
      type: "anagram",
      title: "Encrypted Vault Password Cipher",
      cipher: "E S P M T E T",
      hint: "Meaning: A violent tropical storm with gale-force winds.",
      answer: "TEMPEST",
      expl: "Scrambled anagram for TEMPEST."
    },
    {
      type: "syntax",
      title: "Database Firewall Breach Protocol",
      code: "data = {'user': 'admin', 'status': 'locked'}\nif data._________('role', 'guest') == 'admin':\n    grant_access()",
      question: "Which dictionary method safely retrieves keys with a fallback?",
      options: ["get", "pop", "find", "fetch"],
      correct: 0,
      expl: "dict.get(key, default) avoids KeyError when keys are absent."
    },
    {
      type: "python_bug",
      title: "Index Pointer Exception in Security Grid",
      code: "nodes = ['A1', 'B2', 'C3']\nprint(nodes[3])",
      question: "What runtime error will line 2 trigger?",
      options: ["IndexError", "KeyError", "ValueError", "TypeError"],
      correct: 0,
      expl: "nodes has 3 items (indices 0, 1, 2). Accessing index 3 raises IndexError."
    },
    {
      type: "anagram",
      title: "Mainframe Encryption Cipher Key",
      cipher: "P S O R O S P U E",
      hint: "Meaning: Flourishing, successful and wealthy (C1).",
      answer: "PROSPEROUS",
      expl: "Scrambled anagram for PROSPEROUS."
    }
  ];

  let puzzles = [];
  let currentIdx = 0;
  let traceTimer = 25;
  let timerInterval = null;
  let isFrozen = false;

  function init() {
    puzzles = JSON.parse(JSON.stringify(DEFAULT_PUZZLES));
  }

  function startPuzzle() {
    if (timerInterval) clearInterval(timerInterval);
    const mode = document.getElementById("codebreakerModeSelect")?.value || "mixed";
    let pool = puzzles;
    if (mode !== "mixed") {
      pool = puzzles.filter(p => p.type === mode);
    }
    if (!pool.length) pool = puzzles;

    const p = pool[currentIdx % pool.length];
    currentIdx++;
    traceTimer = 25;
    isFrozen = false;

    const stage = document.getElementById("codebreakerTerminalStage");
    if (!stage) return;

    let bodyHtml = "";
    if (p.type === "python_bug" || p.type === "syntax") {
      bodyHtml = `
        <div style="background:#02050b; border:1px solid #00f0ff; border-radius:12px; padding:12px; margin:14px 0;">
          <pre style="color:#b0ffb0; font-size:1rem; margin:0; font-family:'Fira Code',monospace;">${escapeHtml(p.code)}</pre>
        </div>
        <div style="font-size:1.15rem; font-weight:700; margin:12px 0;">${escapeHtml(p.question)}</div>
        <div class="mc-options-grid">
          ${p.options.map((opt, i) => `
            <button class="btn-tactile btn-cyan" style="padding:14px;" onclick="CyberCodebreakerMod.checkMC(${i === p.correct}, '${escapeHtml(p.expl)}')">
              <span class="keycap-badge">${i + 1}</span> ${escapeHtml(opt)}
            </button>
          `).join("")}
        </div>
      `;
    } else {
      // Anagram cipher
      bodyHtml = `
        <div style="font-size:2.4rem; font-weight:900; letter-spacing:8px; color:var(--gold); margin:18px 0; text-align:center;">
          ${escapeHtml(p.cipher)}
        </div>
        <div style="color:var(--text-dim); font-size:0.95rem; margin-bottom:14px; text-align:center;">
          💡 Decryption Clue: "${escapeHtml(p.hint)}"
        </div>
        <div style="display:flex; justify-content:center; gap:10px;">
          <input type="text" id="cipherInput" class="studio-input" style="max-width:320px; font-size:1.2rem; text-align:center; text-transform:uppercase;" placeholder="ENTER CIPHER DECRYPTION...">
          <button class="btn-tactile btn-green" onclick="CyberCodebreakerMod.checkAnagram('${p.answer}', '${escapeHtml(p.expl)}')">🔓 Breach Node</button>
        </div>
      `;
      setTimeout(() => {
        const inp = document.getElementById("cipherInput");
        if (inp) {
          inp.focus();
          inp.onkeydown = (e) => { if (e.key === "Enter") CyberCodebreakerMod.checkAnagram(p.answer, p.expl); };
        }
      }, 50);
    }

    stage.innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(0,240,255,0.3); padding-bottom:8px; margin-bottom:12px;">
        <span style="font-size:0.85rem; font-weight:800; color:var(--gold);">⚡ NODE #${(currentIdx)} · ${escapeHtml(p.title)}</span>
        <span id="traceTimerDisplay" style="font-size:1.1rem; font-weight:900; color:var(--red);">🚨 TRACE: ${traceTimer}s</span>
      </div>
      ${bodyHtml}
      <div style="display:flex; justify-content:space-between; align-items:center; margin-top:18px; padding-top:12px; border-top:1px dashed rgba(0,240,255,0.25); flex-wrap:wrap; gap:8px;">
        <div style="display:flex; gap:6px;">
          <button class="btn-tactile" style="font-size:0.75rem; padding:6px 12px;" onclick="CyberCodebreakerMod.powerupFreeze()">❄️ Freeze Trace (+10s)</button>
          <button class="btn-tactile" style="font-size:0.75rem; padding:6px 12px;" onclick="CyberCodebreakerMod.powerupBypass()">⚡ Bypass Firewall</button>
        </div>
        <div id="codebreakerFeedback" style="font-weight:800; font-size:1rem;"></div>
      </div>
    `;

    timerInterval = setInterval(() => {
      if (isFrozen) return;
      traceTimer--;
      const tEl = document.getElementById("traceTimerDisplay");
      if (tEl) tEl.textContent = `🚨 TRACE: ${traceTimer}s`;
      if (traceTimer <= 0) {
        clearInterval(timerInterval);
        handleTimeout();
      }
    }, 1000);
  }

  function checkMC(isOk, expl) {
    if (timerInterval) clearInterval(timerInterval);
    const fb = document.getElementById("codebreakerFeedback");
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;
    if (isOk) {
      if (fb) { fb.style.color = "var(--green)"; fb.textContent = `✅ NODE COMPROMISED! ${expl} (+25 Pts)`; }
      if (typeof SoundEngine !== "undefined") SoundEngine.correct();
      if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
      if (window.App) window.App.adjustScore(activeTeam, 25, true);
    } else {
      if (fb) { fb.style.color = "var(--red)"; fb.textContent = `❌ TRACE FAILED! ${expl}`; }
      if (typeof SoundEngine !== "undefined") SoundEngine.wrong();
      if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
    }
    setTimeout(startPuzzle, 1800);
  }

  function checkAnagram(target, expl) {
    if (timerInterval) clearInterval(timerInterval);
    const inp = document.getElementById("cipherInput")?.value.trim().toUpperCase() || "";
    const fb = document.getElementById("codebreakerFeedback");
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;
    if (inp === target.toUpperCase()) {
      if (fb) { fb.style.color = "var(--green)"; fb.textContent = `✅ CIPHER DECRYPTED: ${target}! (+30 Pts)`; }
      if (typeof SoundEngine !== "undefined") SoundEngine.correct();
      if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
      if (window.App) window.App.adjustScore(activeTeam, 30, true);
    } else {
      if (fb) { fb.style.color = "var(--red)"; fb.textContent = `❌ ACCESS DENIED! Target: ${target}. ${expl}`; }
      if (typeof SoundEngine !== "undefined") SoundEngine.wrong();
      if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
    }
    setTimeout(startPuzzle, 1900);
  }

  function powerupFreeze() {
    isFrozen = true;
    traceTimer += 10;
    const tEl = document.getElementById("traceTimerDisplay");
    if (tEl) tEl.textContent = `❄️ FROZEN: ${traceTimer}s`;
    if (typeof SoundEngine !== "undefined") SoundEngine.laser();
    setTimeout(() => { isFrozen = false; }, 8000);
  }

  function powerupBypass() {
    checkMC(true, "Firewall bypassed via ICE breaker.");
  }

  function handleTimeout() {
    const fb = document.getElementById("codebreakerFeedback");
    if (fb) { fb.style.color = "var(--red)"; fb.textContent = "⏰ TRACE TRAPPED! Node locked out."; }
    if (typeof SoundEngine !== "undefined") SoundEngine.wrong();
    setTimeout(startPuzzle, 1600);
  }

  function openEditor() {
    alert("Teacher Puzzle Editor available in Studio ➔ 💻 Cyber Codebreaker tab!");
  }

  return { init, startPuzzle, checkMC, checkAnagram, powerupFreeze, powerupBypass, openEditor };
})();

// ==========================================
// 5. NEW GAME 2: GALACTIC METEOR DEFENSE
// ==========================================
const MeteorDefenseMod = (function() {
  const DEFAULT_TARGETS = [
    { target: "RESILIENT", prompt: "Which word means: Able to recover quickly from difficult conditions?", options: ["Resilient", "Fragile", "Obsolete", "Sedentary"], correct: 0 },
    { target: "print(2**3)", prompt: "What is the output of print(2 ** 3) in Python?", options: ["8", "6", "9", "5"], correct: 0 },
    { target: "BITE THE BULLET", prompt: "Which idiom means: To bravely face a painful or difficult situation?", options: ["Bite the bullet", "Spill the beans", "Break a leg", "Jump the gun"], correct: 0 },
    { target: "int('15')", prompt: "What does int('15') + 5 evaluate to?", options: ["20", "'155'", "Error", "15.5"], correct: 0 },
    { target: "UNPRECEDENTED", prompt: "Which word means: Never done or known before?", options: ["Unprecedented", "Predictable", "Routine", "Ancient"], correct: 0 }
  ];

  let waveList = [];
  let currentWaveIdx = 0;
  let streak = 0;
  let shieldHp = 100;
  let animLoop = false;
  let comets = [];
  let particles = [];

  function init() {
    waveList = JSON.parse(JSON.stringify(DEFAULT_TARGETS));
  }

  function startWave() {
    shieldHp = 100;
    streak = 0;
    updateHUD();
    spawnNextComet();
    if (!animLoop) {
      animLoop = true;
      requestAnimationFrame(renderCanvasLoop);
    }
  }

  function updateHUD() {
    const stEl = document.getElementById("meteorStreakBadge");
    const shEl = document.getElementById("meteorShieldBadge");
    if (stEl) stEl.textContent = `🔥 Streak: ${streak}`;
    if (shEl) {
      shEl.textContent = `🛡️ Shield: ${shieldHp}%`;
      shEl.style.color = shieldHp > 30 ? "var(--neon-cyan)" : "var(--red)";
    }
  }

  function spawnNextComet() {
    const item = waveList[currentWaveIdx % waveList.length];
    currentWaveIdx++;

    comets = [{
      x: 100 + Math.random() * 700,
      y: 30,
      vy: 0.65 + Math.random() * 0.45,
      r: 28,
      label: item.target,
      item: item
    }];

    const pText = document.getElementById("meteorPromptText");
    const gBox = document.getElementById("meteorOptionsGrid");
    if (pText) pText.textContent = item.prompt;
    if (gBox) {
      const opts = shuffleArray([...item.options]);
      gBox.innerHTML = opts.map((opt, i) => `
        <button class="btn-tactile btn-cyan" style="padding:14px; font-size:1.05rem;" onclick="MeteorDefenseMod.chooseDefenseTarget('${escapeHtml(opt)}', '${escapeHtml(item.options[item.correct])}')">
          <span class="keycap-badge">${i + 1}</span> ${escapeHtml(opt)}
        </button>
      `).join("");
    }
  }

  function chooseDefenseTarget(selected, correct) {
    const isOk = selected.toLowerCase() === correct.toLowerCase();
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;

    if (isOk) {
      streak++;
      if (typeof SoundEngine !== "undefined") SoundEngine.laser();
      // Explode comet
      if (comets.length) {
        const c = comets[0];
        spawnCometExplosion(c.x, c.y, "#ff5e9c", "#00f0ff");
      }
      comets = [];
      if (typeof triggerCorrectConfetti === "function") triggerCorrectConfetti();
      if (window.App) window.App.adjustScore(activeTeam, 20, true);
      updateHUD();
      setTimeout(spawnNextComet, 700);
    } else {
      streak = 0;
      shieldHp = Math.max(0, shieldHp - 25);
      if (typeof SoundEngine !== "undefined") SoundEngine.wrong();
      if (typeof FXEngine !== "undefined") FXEngine.triggerErrorShake();
      updateHUD();
      if (shieldHp <= 0) {
        if (window.App) window.App.showToast("🚨 PLANETARY SHIELD BREACHED! Emergency reset.");
        shieldHp = 100;
      }
    }
  }

  function triggerEMP() {
    if (typeof SoundEngine !== "undefined") SoundEngine.laser();
    if (comets.length) {
      const c = comets[0];
      spawnCometExplosion(c.x, c.y, "#ffd966", "#ffffff");
      comets = [];
    }
    const activeTeam = (window.App && window.App.state) ? window.App.state.activeTeam : 1;
    if (window.App) window.App.adjustScore(activeTeam, 10, true);
    setTimeout(spawnNextComet, 600);
  }

  function spawnCometExplosion(x, y, col1, col2) {
    for (let i = 0; i < 35; i++) {
      const a = Math.random() * Math.PI * 2;
      const sp = 2 + Math.random() * 8;
      particles.push({
        x, y,
        vx: Math.cos(a) * sp, vy: Math.sin(a) * sp,
        r: 3 + Math.random() * 4,
        color: i % 2 === 0 ? col1 : col2,
        alpha: 1
      });
    }
  }

  function renderCanvasLoop() {
    const canvas = document.getElementById("meteorCanvas");
    const parent = document.getElementById("viewMeteorDefense");
    if (!canvas || !parent || !parent.classList.contains("active") || document.hidden) {
      animLoop = false;
      return;
    }

    const ctx = canvas.getContext("2d");
    const W = canvas.width, H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    // Planetary Shield Arc at Bottom
    ctx.save();
    ctx.strokeStyle = shieldHp > 30 ? "rgba(0, 240, 255, 0.65)" : "rgba(255, 71, 71, 0.75)";
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.arc(W / 2, H + 180, 260, Math.PI * 1.15, Math.PI * 1.85);
    ctx.stroke();
    ctx.restore();

    // Render & Move Comets
    for (let i = comets.length - 1; i >= 0; i--) {
      const c = comets[i];
      c.y += c.vy;

      // Comet tail
      ctx.save();
      const grad = ctx.createLinearGradient(c.x, c.y, c.x, c.y - 70);
      grad.addColorStop(0, "#ff5e9c");
      grad.addColorStop(1, "transparent");
      ctx.strokeStyle = grad;
      ctx.lineWidth = 8;
      ctx.beginPath();
      ctx.moveTo(c.x, c.y);
      ctx.lineTo(c.x, c.y - 65);
      ctx.stroke();

      // Comet Head
      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.arc(c.x, c.y, c.r, 0, Math.PI * 2);
      ctx.fill();

      // Label
      ctx.fillStyle = "#050814";
      ctx.font = "900 12px 'Fira Code', monospace";
      ctx.textAlign = "center";
      ctx.fillText(c.label.slice(0, 14), c.x, c.y + 4);
      ctx.restore();

      // Breach check
      if (c.y >= H - 50) {
        shieldHp = Math.max(0, shieldHp - 25);
        spawnCometExplosion(c.x, c.y, "#ff4747", "#ff9900");
        comets.splice(i, 1);
        updateHUD();
        setTimeout(spawnNextComet, 800);
      }
    }

    // Render Particles
    for (let p of particles) {
      p.x += p.vx;
      p.y += p.vy;
      p.alpha -= 0.025;
      if (p.alpha > 0) {
        ctx.save();
        ctx.globalAlpha = p.alpha;
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }
    particles = particles.filter(p => p.alpha > 0);

    requestAnimationFrame(renderCanvasLoop);
  }

  return { init, startWave, chooseDefenseTarget, triggerEMP };
})();

// Assign to global
window.ProfileManager = ProfileManager;
window.AttendanceMod = AttendanceMod;
window.WheelAndDiceMod = WheelAndDiceMod;
window.CyberCodebreakerMod = CyberCodebreakerMod;
window.MeteorDefenseMod = MeteorDefenseMod;
