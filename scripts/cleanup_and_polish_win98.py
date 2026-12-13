#!/usr/bin/env python3
import sys

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        text = f.read()

    # 1. Remove legacy retroStartMenu
    idx = text.find('id="retroStartMenu"')
    if idx != -1:
        start = text.rfind('<!-- RETRO WINDOWS START MENU -->', 0, idx)
        if start == -1:
            start = text.rfind('<div id="retroStartMenu"', 0, idx + 20)
        end = text.find('</div>\n  </div>', idx)
        if end != -1:
            end += len('</div>\n  </div>')
            text = text[:start] + text[end:]
            print("Removed legacy retroStartMenu successfully.")

    # 2. Refine .start-submenu positioning to bottom: 0
    old_sub_css = """.start-submenu {
      display: none;
      position: absolute;
      left: 100%;
      top: -2px;"""
    new_sub_css = """.start-submenu {
      display: none;
      position: absolute;
      left: 100%;
      bottom: 0;"""
    if old_sub_css in text:
        text = text.replace(old_sub_css, new_sub_css, 1)
        print("Updated start-submenu position to bottom: 0.")

    # 3. Add single/double click & Enter key support in Win98Desktop controller
    old_win98_desktop = """const Win98Desktop = (function() {
  let selectedIconEl = null;

  function selectIcon(el) {
    if (selectedIconEl) selectedIconEl.classList.remove("selected");
    selectedIconEl = el;
    if (el) el.classList.add("selected");
    if (typeof RetroAudio !== "undefined" && window.App?.state?.config?.retroOptions?.sounds !== false) {
      RetroAudio.playClick();
    }
  }"""

    new_win98_desktop = """const Win98Desktop = (function() {
  let selectedIconEl = null;
  let lastClickTime = 0;

  function selectIcon(el) {
    const now = Date.now();
    const isDouble = (selectedIconEl === el) && (now - lastClickTime < 450);
    lastClickTime = now;

    if (isDouble) {
      // Trigger double click action
      launchSelected(el);
      return;
    }

    if (selectedIconEl && selectedIconEl !== el) {
      selectedIconEl.classList.remove("selected");
    }
    selectedIconEl = el;
    if (el) el.classList.add("selected");
    if (typeof RetroAudio !== "undefined" && window.App?.state?.config?.retroOptions?.sounds !== false) {
      RetroAudio.playClick();
    }
  }

  function launchSelected(el) {
    const target = el || selectedIconEl;
    if (!target) return;
    const act = target.getAttribute("data-action");
    const actionMap = {
      profiles: () => ProfileManager.openModal(),
      studio: () => App.openStudio('theme'),
      attendance: () => App.launchView('viewAttendance'),
      recycle: () => App.confirmMatchReset(),
      bamboozle: () => App.launchView('viewBamboozle'),
      ronin: () => App.launchView('viewRaidBoss'),
      titan: () => App.launchView('viewTitanRaid'),
      wheel: () => App.launchView('viewWheelAndDice'),
      vocab: () => App.launchView('viewVocabPro'),
      mysterybox: () => App.launchView('viewMysteryBoxCAE'),
      syntax: () => App.launchView('viewSyntaxAlchemist'),
      meteor: () => App.launchView('viewMeteorDefense'),
      ttt: () => App.launchView('viewTicTacToe'),
      football: () => App.launchView('viewFootballArena'),
      codebreaker: () => App.launchView('viewCyberCodebreaker'),
      python: () => App.launchView('viewPythonAcademy'),
      highroller: () => App.launchView('viewHighRoller'),
      dojo: () => App.launchView('viewPhantomDojo'),
      detective: () => App.launchView('viewCyberAlibi'),
      phonetics: () => App.launchView('viewPhoneticRadar'),
      xray: () => TeacherConsole.openPopup()
    };
    if (actionMap[act]) {
      if (typeof RetroAudio !== "undefined" && window.App?.state?.config?.retroOptions?.sounds !== false) {
        RetroAudio.playClick();
      }
      actionMap[act]();
    }
  }

  // Keyboard Enter launches selected icon
  window.addEventListener("keydown", function(e) {
    if (!document.body.classList.contains("theme-win98")) return;
    const activeSection = document.querySelector(".view-section.active");
    if (activeSection && activeSection.id === "viewLobby" && selectedIconEl && e.key === "Enter") {
      e.preventDefault();
      launchSelected();
    }
  });"""

    if old_win98_desktop in text:
        text = text.replace(old_win98_desktop, new_win98_desktop, 1)
        print("Updated Win98Desktop controller with smart launch.")

    # 4. In RetroSystem, add toggleSubmenu for touch screens
    old_retro_system_end = "return { toggleStartMenu, closeStartMenu, onTaskbarCurrentClick };"
    new_retro_system_end = """  function toggleSubmenu(e, rowEl) {
    if (e) e.stopPropagation();
    const rows = document.querySelectorAll(".start-menu-row");
    rows.forEach(r => { if (r !== rowEl) r.classList.remove("open-sub"); });
    rowEl.classList.toggle("open-sub");
  }

  return { toggleStartMenu, closeStartMenu, onTaskbarCurrentClick, toggleSubmenu };"""
    if old_retro_system_end in text:
        text = text.replace(old_retro_system_end, new_retro_system_end, 1)
        print("Added toggleSubmenu to RetroSystem.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(text)
    with open("Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(text)
    with open("public/Nima_s_arcade_V3-4.html", "w", encoding="utf-8") as f:
        f.write(text)

    print("Cleanup and enhancements saved successfully.")

if __name__ == "__main__":
    main()
