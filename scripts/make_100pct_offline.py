#!/usr/bin/env python3
import re
import sys
import shutil

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Loaded index.html: {len(html)} bytes")

    # 1. Remove all external Google Fonts links and CDN Skulpt scripts from <head>
    # Find head section
    head_start = html.find("<head>")
    head_style = html.find("<style>")

    if head_start == -1 or head_style == -1:
        print("Error: Could not locate <head> or <style> tags!")
        sys.exit(1)

    head_chunk = html[head_start:head_style]
    print("Original head chunk:\n", head_chunk)

    # Read local_fonts.css
    with open("fonts/local_fonts.css", "r", encoding="utf-8") as f:
        local_fonts_css = f.read()

    new_head_chunk = f"""<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>🌌 Nima's Arcade · Master Classroom Suite</title>
  
  <!-- 100% Offline Local Fonts & Web-Safe System Fallbacks (Zero External Network Requests) -->
  <style>
{local_fonts_css}
  </style>

  <!-- Local Vendored Skulpt (Dual-Engine: Uses Local Skulpt if present, with Instant Inlined OfflinePythonRuntime Fallback) -->
  <script src="js/skulpt.min.js" onerror="console.info('Using inlined OfflinePythonRuntime')"></script>
  <script src="js/skulpt-stdlib.js" onerror="console.info('Using inlined OfflinePythonRuntime')"></script>
"""

    html = html[:head_start] + new_head_chunk + html[head_style:]
    print("Replaced head chunk with 100% local, zero-external-network assets.")

    # Check for any remaining http:// or https:// URLs
    remaining_urls = re.findall(r'https?://[^\s\"\'\<\>\)]+', html)
    print("Remaining external URLs in index.html:", remaining_urls)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    shutil.copy("index.html", "Nima_s_arcade_V3-4.html")
    shutil.copy("index.html", "public/Nima_s_arcade_V3-4.html")
    print("Files index.html, Nima_s_arcade_V3-4.html, and public/Nima_s_arcade_V3-4.html synced.")

if __name__ == "__main__":
    main()
