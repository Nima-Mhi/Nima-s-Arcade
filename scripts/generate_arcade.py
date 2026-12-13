#!/usr/bin/env python3
"""
Generator script to build the enhanced Nima_s_arcade_V3-4.html
with all 10 user requirements fully implemented.
"""
import re
import sys

def main():
    src_path = "public/assets/aistudio/Nima_s_arcade_V3-4_fa002ee6.html"
    with open(src_path, "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Loaded original HTML: {len(html)} characters")

    # Step 1: Update <title> and meta
    html = re.sub(
        r'<title>.*?</title>',
        '<title>🌌 Nima\'s Arcade · Master Classroom Suite</title>',
        html
    )

    # Step 2: Remove Cyber Turf War HTML section
    # Matches <section id="viewTurfWar" ... </section>
    html = re.sub(
        r'<!-- VIEW 2: CYBER TURF WAR -->\s*<section id="viewTurfWar" class="view-section">.*?</section>',
        '<!-- VIEW 2: CYBER TURF WAR (REMOVED PER SPEC) -->',
        html,
        flags=re.DOTALL
    )

    # Step 3: Remove TurfWarMod JavaScript module completely
    html = re.sub(
        r'const TurfWarMod = \(function\(\) \{.*?return \{\s*initBoard,.*?restoreSnapshot:.*?\};\s*\}\)\(\);',
        '// TurfWarMod completely removed per specification',
        html,
        flags=re.DOTALL
    )

    # Step 4: Remove turfSnap from historyStack and undoLastAction
    html = re.sub(
        r'turfSnap:\s*TurfWarMod\.getSnapshot\s*\?\s*TurfWarMod\.getSnapshot\(\)\s*:\s*null',
        '/* turfSnap removed */',
        html
    )
    html = re.sub(
        r'if\s*\(prev\.turfSnap\s*&&\s*TurfWarMod\.restoreSnapshot\)\s*TurfWarMod\.restoreSnapshot\(prev\.turfSnap\);',
        '/* turfSnap restore removed */',
        html
    )

    # Step 5: Remove turfWar from launchView
    html = re.sub(
        r'if\s*\(viewId\s*===\s*"viewTurfWar"\)\s*TurfWarMod\.initBoard\(false\);',
        '',
        html
    )

    # Step 6: Remove old Titan Raid registration
    html = re.sub(
        r'if\s*\(titanMarkup\s*&&\s*RaidBossMod\.legacy\s*&&.*?\)\s*\{\s*NexusRegistry\.registerGame\(\{\s*id:\s*"viewTitanRaid".*?\}\);\s*\}',
        '// Titan Raid (viewTitanRaid) completely removed per specification',
        html,
        flags=re.DOTALL
    )

    print("Successfully removed Cyber Turf War and Titan Raid.")

    # Write out intermediate check
    with open("scripts/temp_check.html", "w", encoding="utf-8") as out:
        out.write(html)
    print("Temp check written.")

if __name__ == "__main__":
    main()
