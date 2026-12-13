#!/usr/bin/env python3
import sys
import shutil

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    # Fix openEditor in CyberCodebreakerMod
    old_cb_editor = """  let editorPuzzleDraft = [];

  function openEditor() {
    editorPuzzleDraft = JSON.parse(JSON.stringify(PUZZLE_BANK));
    renderEditorList();
    const modal = document.getElementById("codebreakerEditorModal");
    if (modal) modal.classList.add("active");
  }"""

    new_cb_editor = """  let editorPuzzleDraft = [];

  function openEditor() {
    if (!puzzles || !puzzles.length) init();
    editorPuzzleDraft = JSON.parse(JSON.stringify(puzzles && puzzles.length ? puzzles : DEFAULT_PUZZLES));
    renderEditorList();
    const modal = document.getElementById("codebreakerEditorModal");
    if (modal) modal.classList.add("active");
  }"""

    if old_cb_editor in html:
        html = html.replace(old_cb_editor, new_cb_editor)
        print("Fixed openEditor in CyberCodebreakerMod.")
    else:
        print("Notice: old_cb_editor literal not found, checking with regex...")
        import re
        html = re.sub(
            r'let editorPuzzleDraft = \[\];\s*function openEditor\(\)\s*\{\s*editorPuzzleDraft = JSON\.parse\(JSON\.stringify\(PUZZLE_BANK\)\);',
            'let editorPuzzleDraft = [];\n  function openEditor() {\n    if (!puzzles || !puzzles.length) init();\n    editorPuzzleDraft = JSON.parse(JSON.stringify(puzzles && puzzles.length ? puzzles : DEFAULT_PUZZLES));',
            html
        )
        print("Replaced PUZZLE_BANK in openEditor.")

    # Fix saveEditorPuzzles in CyberCodebreakerMod
    old_save_cb = """  function saveEditorPuzzles() {
    PUZZLE_BANK.length = 0;
    editorPuzzleDraft.forEach(p => PUZZLE_BANK.push(p));
    try {
      localStorage.setItem("nexus_codebreaker_puzzles_v4", JSON.stringify(PUZZLE_BANK));
    } catch(e) {}
    document.getElementById("codebreakerEditorModal")?.classList.remove("active");
    startPuzzle();
    if (window.App) window.App.showToast(`Saved ${PUZZLE_BANK.length} Codebreaker puzzles!`);
  }"""

    new_save_cb = """  function saveEditorPuzzles() {
    puzzles = JSON.parse(JSON.stringify(editorPuzzleDraft));
    try {
      localStorage.setItem("nexus_codebreaker_puzzles_v4", JSON.stringify(puzzles));
    } catch(e) {}
    document.getElementById("codebreakerEditorModal")?.classList.remove("active");
    startPuzzle();
    if (window.App) window.App.showToast(`Saved ${puzzles.length} Codebreaker puzzles!`);
  }"""

    if old_save_cb in html:
        html = html.replace(old_save_cb, new_save_cb)
        print("Fixed saveEditorPuzzles in CyberCodebreakerMod.")
    else:
        import re
        html = re.sub(
            r'function saveEditorPuzzles\(\)\s*\{\s*PUZZLE_BANK\.length = 0;[^}]+document\.getElementById\("codebreakerEditorModal"\)\?\.classList\.remove\("active"\);',
            'function saveEditorPuzzles() {\n    puzzles = JSON.parse(JSON.stringify(editorPuzzleDraft));\n    try { localStorage.setItem("nexus_codebreaker_puzzles_v4", JSON.stringify(puzzles)); } catch(e) {}\n    document.getElementById("codebreakerEditorModal")?.classList.remove("active");',
            html
        )
        print("Replaced PUZZLE_BANK in saveEditorPuzzles.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
    shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
    print("Files synced.")

if __name__ == "__main__":
    main()
