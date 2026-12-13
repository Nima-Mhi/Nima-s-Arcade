const fs = require('fs');
const path = require('path');

const html = fs.readFileSync('index.html', 'utf-8');

function extractArray(varName, endMarker) {
  const startIdx = html.indexOf(varName);
  if (startIdx === -1) {
    console.error(`Variable ${varName} not found!`);
    return null;
  }
  const eqIdx = html.indexOf('=', startIdx);
  const endIdx = html.indexOf(endMarker, eqIdx);
  const rawJs = html.slice(eqIdx + 1, endIdx).trim();
  // Evaluate raw JS to get object
  try {
    const fn = new Function(`return (${rawJs});`);
    return fn();
  } catch (e) {
    console.error(`Failed to eval ${varName}:`, e.message);
    return null;
  }
}

// 1. VOCAB_PRO_WORDBANK
const vocab = extractArray('const VOCAB_PRO_WORDBANK', '];\n');
if (vocab) {
  fs.writeFileSync('public/data/vocab_bank.json', JSON.stringify(vocab, null, 2));
  console.log(`Saved vocab_bank.json with ${vocab.length} words.`);
}

// 2. STARTER_ARENA_BANK
const arena = extractArray('const STARTER_ARENA_BANK', '];\n');
if (arena) {
  fs.writeFileSync('public/data/arena_bank.json', JSON.stringify(arena, null, 2));
  console.log(`Saved arena_bank.json with ${arena.length} questions.`);
}

// 3. STARTER_BAMBOOZLE_TILES
const bamboozle = extractArray('const STARTER_BAMBOOZLE_TILES', '];\n');
if (bamboozle) {
  fs.writeFileSync('public/data/bamboozle_tiles.json', JSON.stringify(bamboozle, null, 2));
  console.log(`Saved bamboozle_tiles.json with ${bamboozle.length} tiles.`);
}

// 4. STARTER_PIQ_ITEMS
const piq = extractArray('const STARTER_PIQ_ITEMS', '];\n');
if (piq) {
  fs.writeFileSync('public/data/piq_items.json', JSON.stringify(piq, null, 2));
  console.log(`Saved piq_items.json with ${piq.length} items.`);
}

// 5. STARTER_PYTEST60_QUESTIONS
const pytest = extractArray('const STARTER_PYTEST60_QUESTIONS', '];\n');
if (pytest) {
  fs.writeFileSync('public/data/pytest_questions.json', JSON.stringify(pytest, null, 2));
  console.log(`Saved pytest_questions.json with ${pytest.length} questions.`);
}

// 6. DEFAULT_ALCHEMIST_QUESTIONS
const syntax = extractArray('const DEFAULT_ALCHEMIST_QUESTIONS', '];\n');
if (syntax) {
  fs.writeFileSync('public/data/syntax_questions.json', JSON.stringify(syntax, null, 2));
  console.log(`Saved syntax_questions.json with ${syntax.length} questions.`);
}

// 7. PRESET_PACKS (Meteor Defense)
const meteor = extractArray('const PRESET_PACKS', '};\n');
if (meteor) {
  fs.writeFileSync('public/data/meteor_targets.json', JSON.stringify(meteor, null, 2));
  console.log(`Saved meteor_targets.json.`);
}

// 8. DEFAULT_PROFILES
const profiles = extractArray('const DEFAULT_PROFILES', '];\n');
if (profiles) {
  fs.writeFileSync('public/data/classroom_profiles.json', JSON.stringify(profiles, null, 2));
  console.log(`Saved classroom_profiles.json with ${profiles.length} profiles.`);
}

// 9. DEFAULT_SECTORS
const sectors = extractArray('const DEFAULT_SECTORS', '];\n');
if (sectors) {
  fs.writeFileSync('public/data/wheel_sectors.json', JSON.stringify(sectors, null, 2));
  console.log(`Saved wheel_sectors.json with ${sectors.length} sectors.`);
}
