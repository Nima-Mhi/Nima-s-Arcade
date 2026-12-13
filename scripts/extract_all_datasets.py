#!/usr/bin/env python3
import json
import re

with open("index.html", "r", encoding="utf-8") as f:
    text = f.read()

def extract_js_block(var_name):
    # Find e.g. "const VOCAB_PRO_WORDBANK ="
    pos = text.find(var_name)
    if pos == -1:
        print(f"Warning: {var_name} not found")
        return None
    eq_pos = text.find("=", pos)
    if eq_pos == -1:
        return None
    
    # Find start of array or object
    i = eq_pos + 1
    while i < len(text) and text[i] in ' \t\r\n':
        i += 1
    
    start_char = text[i]
    if start_char == '[':
        end_char = ']'
    elif start_char == '{':
        end_char = '}'
    else:
        print(f"Unknown start char {start_char} for {var_name}")
        return None
    
    # Balanced bracket parser respecting strings
    depth = 0
    in_str = False
    str_char = ''
    escape = False
    start_pos = i
    
    for idx in range(i, len(text)):
        ch = text[idx]
        if in_str:
            if escape:
                escape = False
            elif ch == '\\':
                escape = True
            elif ch == str_char:
                in_str = False
        else:
            if ch in ('"', "'", '`'):
                in_str = True
                str_char = ch
            elif ch == start_char:
                depth += 1
            elif ch == end_char:
                depth -= 1
                if depth == 0:
                    raw_val = text[start_pos:idx+1]
                    return raw_val
    return None

import subprocess

configs = [
    ("VOCAB_PRO_WORDBANK", "public/data/vocab_bank.json"),
    ("STARTER_ARENA_BANK", "public/data/arena_bank.json"),
    ("STARTER_BAMBOOZLE_TILES", "public/data/bamboozle_tiles.json"),
    ("STARTER_PIQ_ITEMS", "public/data/piq_items.json"),
    ("STARTER_PYTEST60_QUESTIONS", "public/data/pytest_questions.json"),
    ("DEFAULT_ALCHEMIST_QUESTIONS", "public/data/syntax_questions.json"),
    ("PRESET_PACKS", "public/data/meteor_targets.json"),
    ("DEFAULT_PROFILES", "public/data/classroom_profiles.json"),
    ("DEFAULT_SECTORS", "public/data/wheel_sectors.json")
]

for var_name, out_file in configs:
    raw = extract_js_block(var_name)
    if raw:
        # Evaluate via node to get pristine JSON
        node_code = f"console.log(JSON.stringify({raw}));"
        res = subprocess.run(["node", "-e", node_code], capture_output=True, text=True)
        if res.returncode == 0:
            parsed = json.loads(res.stdout)
            with open(out_file, "w", encoding="utf-8") as out_f:
                json.dump(parsed, out_f, indent=2)
            length_info = len(parsed) if isinstance(parsed, (list, dict)) else "?"
            print(f"Successfully extracted {var_name} -> {out_file} ({length_info} entries)")
        else:
            print(f"Node eval error for {var_name}: {res.stderr[:200]}")
    else:
        print(f"Could not extract raw text for {var_name}")
