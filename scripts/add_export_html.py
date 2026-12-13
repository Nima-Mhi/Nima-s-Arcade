#!/usr/bin/env python3
import re
import shutil

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Add exportSingleHTML button to top navigation bar
    old_sound_btn = '<button class="btn-tactile" id="btnGlobalSound" onclick="SoundEngine.toggleMute()">🔊 Sound</button>'
    new_sound_btn = '<button class="btn-tactile btn-cyan" onclick="App.exportSingleHTML()" title="Download entire self-contained app as a single standalone HTML file">💾 Download HTML</button>\n        <button class="btn-tactile" id="btnGlobalSound" onclick="SoundEngine.toggleMute()">🔊 Sound</button>'
    if old_sound_btn in html and "App.exportSingleHTML()" not in html[:html.find("</header>")]:
        html = html.replace(old_sound_btn, new_sound_btn, 1)
        print("Added Download HTML button to top nav.")

    # 2. Add export button to StudioUI backup tab
    old_backup_tab = '<button class="btn-tactile btn-green" onclick="StudioUI.exportJSON()">📥 Export JSON</button>'
    new_backup_tab = '<button class="btn-tactile btn-gold" onclick="App.exportSingleHTML()">💾 Export Standalone HTML</button>\n            <button class="btn-tactile btn-green" onclick="StudioUI.exportJSON()">📥 Export JSON</button>'
    if old_backup_tab in html and "App.exportSingleHTML()" not in html[html.find("currentTab === \"backup\""):html.find("currentTab === \"backup\"")+1500]:
        html = html.replace(old_backup_tab, new_backup_tab, 1)
        print("Added Export Standalone HTML button to StudioUI backup tab.")

    # 3. Add exportSingleHTML implementation to App
    app_func = """  function exportSingleHTML() {
    const fullHtml = "<!DOCTYPE html>\\n" + document.documentElement.outerHTML;
    const blob = new Blob([fullHtml], { type: "text/html;charset=utf-8" });
    const u = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = u;
    a.download = "Nima_s_arcade_V3-4.html";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(u);
    showToast("💾 Downloaded complete standalone HTML file!");
  }
"""
    if "function exportSingleHTML()" not in html:
        # Insert before `return { state, loadState,`
        idx = html.find("return { state, loadState,")
        if idx != -1:
            html = html[:idx] + app_func + "\n  " + html[idx:]
            # And add exportSingleHTML to return
            html = html.replace("return { state, loadState,", "return { exportSingleHTML, state, loadState,", 1)
            print("Added exportSingleHTML function to App.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    # Sync standalone copies
    shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
    shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
    print("Synced Nima_s_arcade_V3-4.html and public/Nima_s_arcade_V3-4.html.")

if __name__ == "__main__":
    main()
