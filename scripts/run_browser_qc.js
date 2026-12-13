// Full Automated Quality Control Script for Nima's Classroom Arcade
(async function runFullQC() {
  const results = {
    total: 0,
    passed: 0,
    failed: 0,
    failures: []
  };

  function assert(condition, name) {
    results.total++;
    if (condition) {
      results.passed++;
      console.log(`✓ PASS: ${name}`);
    } else {
      results.failed++;
      results.failures.push(name);
      console.error(`✗ FAIL: ${name}`);
    }
  }

  console.log("=== STARTING FULL THOROUGH QC ===");

  // 1. Core State & App checks
  assert(Boolean(window.App), "App object exists");
  assert(Boolean(window.App.state), "App.state exists");
  assert(Boolean(window.App.state.config), "App.state.config exists");
  assert(Boolean(window.SoundEngine), "SoundEngine exists");
  assert(Boolean(window.FXEngine), "FXEngine exists");
  assert(Boolean(window.RetroAudio), "RetroAudio exists");
  assert(Boolean(window.RetroSystem), "RetroSystem exists");
  assert(Boolean(window.Win98Desktop), "Win98Desktop exists");

  // 2. Theme Switching & Starfield Disabling QC
  // A. Windows 98 Theme
  App.setTheme('win98');
  assert(document.body.classList.contains("theme-win98"), "Body has theme-win98 class");
  assert(document.body.classList.contains("theme-retro"), "Body has theme-retro class");
  assert(document.getElementById("starsCanvas").style.display === "none", "starsCanvas is hidden in win98");
  assert(document.getElementById("nebulaLayer").style.display === "none", "nebulaLayer is hidden in win98");
  assert(Boolean(document.getElementById("win98Taskbar")), "win98Taskbar exists in DOM");
  assert(Boolean(document.getElementById("win98StartMenuOverlay")), "win98StartMenuOverlay exists in DOM");

  // B. Windows XP Theme
  App.setTheme('winxp');
  assert(document.body.classList.contains("theme-winxp"), "Body has theme-winxp class");
  assert(document.body.classList.contains("theme-retro"), "Body has theme-retro class");
  assert(document.getElementById("starsCanvas").style.display === "none", "starsCanvas is hidden in winxp");
  assert(document.getElementById("nebulaLayer").style.display === "none", "nebulaLayer is hidden in winxp");

  // C. Space Theme (Restores starfield)
  App.setTheme('space');
  assert(!document.body.classList.contains("theme-win98"), "Body no longer has theme-win98");
  assert(!document.body.classList.contains("theme-winxp"), "Body no longer has theme-winxp");
  assert(!document.body.classList.contains("theme-retro"), "Body no longer has theme-retro");
  assert(document.getElementById("starsCanvas").style.display === "", "starsCanvas is restored in space");
  assert(document.getElementById("nebulaLayer").style.display === "", "nebulaLayer is restored in space");

  // Switch back to Win98 to test Win98 desktop features
  App.setTheme('win98');

  // 3. Desktop Icons QC
  const desktopContainer = document.getElementById("win98DesktopIconsContainer");
  assert(Boolean(desktopContainer), "win98DesktopIconsContainer exists");
  const icons = desktopContainer.querySelectorAll(".win98-icon");
  assert(icons.length >= 20, `Desktop has ${icons.length} icons (expected >= 20)`);

  // 4. Test View Launching for all 17 Games
  const viewsToTest = [
    "viewBamboozle", "viewRaidBoss", "viewTitanRaid", "viewWheelAndDice",
    "viewVocabPro", "viewMysteryBoxCAE", "viewSyntaxAlchemist", "viewMeteorDefense",
    "viewTicTacToe", "viewFootballArena", "viewCyberCodebreaker", "viewPythonAcademy",
    "viewHighRoller", "viewPhantomDojo", "viewCyberAlibi", "viewPhoneticRadar",
    "viewAttendance"
  ];

  for (const vId of viewsToTest) {
    App.launchView(vId, true);
    const el = document.getElementById(vId);
    assert(Boolean(el && el.classList.contains("active")), `View ${vId} launched and marked active`);
    const taskTitle = document.getElementById("taskbarWinTitle")?.textContent;
    assert(Boolean(taskTitle && taskTitle.length > 0), `Taskbar title updated for ${vId}: ${taskTitle}`);
  }

  // Return to lobby/desktop
  App.goLobby(true);
  const lobbySec = document.getElementById("viewLobby");
  assert(Boolean(lobbySec && lobbySec.classList.contains("active")), "Returned to viewLobby desktop");

  // 5. Studio Modal Tabs QC
  App.openStudio('theme');
  const studioModal = document.getElementById("studioModal");
  assert(Boolean(studioModal && studioModal.classList.contains("active")), "Studio modal opened");

  const studioTabs = [
    "branding", "theme", "questions", "bamboozle", "vocab", "syntax", "wheel",
    "attendance", "piq", "pyexam", "meteor", "ttt", "football", "codebreaker", "backup"
  ];

  for (const tab of studioTabs) {
    StudioUI.switchTab(tab);
    const content = document.getElementById("studioContentArea")?.innerHTML;
    assert(Boolean(content && content.length > 50), `Studio tab '${tab}' rendered valid content`);
  }
  App.closeStudio();
  assert(!studioModal.classList.contains("active"), "Studio modal closed successfully");

  // 6. Profiles Modal QC
  ProfileManager.openModal();
  const profileModal = document.getElementById("profileModal");
  assert(Boolean(profileModal && profileModal.classList.contains("active")), "Profile modal opened");
  ProfileManager.closeModal();
  assert(!profileModal.classList.contains("active"), "Profile modal closed");

  // 7. Team Edit Modal QC
  App.openTeamModal();
  const teamModal = document.getElementById("teamEditModal");
  assert(Boolean(teamModal && teamModal.classList.contains("active")), "Team modal opened");
  teamModal.classList.remove("active");

  // 8. Scoreboard & History Stack QC
  const initT1Score = App.state.teams[1].score;
  App.adjustScore(1, 10);
  assert(App.state.teams[1].score === initT1Score + 10, "Score incremented by +10");
  App.undoLastAction();
  assert(App.state.teams[1].score === initT1Score, "Undo reverted score change");

  // 9. Retro Audio Synthesis QC
  try {
    RetroAudio.playClick();
    RetroAudio.playDing();
    RetroAudio.playTada();
    RetroAudio.playChord();
    assert(true, "RetroAudio synthesis functions executed safely without errors");
  } catch (err) {
    assert(false, `RetroAudio error: ${err.message}`);
  }

  // 10. Start Menu Toggle QC
  RetroSystem.toggleStartMenu();
  const menuOverlay = document.getElementById("win98StartMenuOverlay");
  assert(Boolean(menuOverlay && menuOverlay.classList.contains("open")), "Start Menu opened via toggleStartMenu");
  RetroSystem.closeStartMenu();
  assert(!menuOverlay.classList.contains("open"), "Start Menu closed via closeStartMenu");

  console.log(`=== FULL QC FINISHED: ${results.passed}/${results.total} PASSED, ${results.failed} FAILED ===`);
  window.__QC_RESULTS__ = results;
  return results;
})();
