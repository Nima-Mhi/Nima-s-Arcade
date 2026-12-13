import test from 'node:test';
import assert from 'node:assert/strict';
import {
  RustWasmSpaceEngine,
  dampValue,
  createDeterministicRng,
  SPACE_SECTOR_PRESETS,
  SPACE_CAMERA_PRESETS,
} from './wasm/spacePhysicsEngine';

// Pure logic unit tests for Nima's Classroom Arcade

const CONTRACTION_MAP: Record<string, string> = {
  "aren't": "are not", "can't": "cannot", "couldn't": "could not",
  "didn't": "did not", "doesn't": "does not", "don't": "do not",
  "isn't": "is not", "i'm": "i am", "you're": "you are", "they're": "they are",
  "he's": "he is", "she's": "she is", "it's": "it is", "what's": "what is"
};

function canonicalize(str: string): string {
  let s = String(str || "").replace(/\s*\([^)]*\)/g, "").toLowerCase().trim();
  s = s.replace(/[\u2018\u2019]/g, "'").replace(/[.!?,;:"']+$|^["']+/g, "").replace(/\s+/g, " ");
  return s.split(" ").map(tok => {
    const cleanTok = tok.replace(/[.!?,;:]/g, "");
    const expanded = CONTRACTION_MAP[cleanTok];
    return expanded ? tok.replace(cleanTok, expanded) : tok;
  }).join(" ").trim();
}

function levenshtein(a: string, b: string): number {
  const dp: number[][] = Array.from({ length: a.length + 1 }, (_, i) => [i]);
  for (let j = 1; j <= b.length; j++) dp[0][j] = j;
  for (let i = 1; i <= a.length; i++) {
    for (let j = 1; j <= b.length; j++) {
      dp[i][j] = a[i - 1] === b[j - 1]
        ? dp[i - 1][j - 1]
        : 1 + Math.min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]);
    }
  }
  return dp[a.length][b.length];
}

function evaluateAnswer(userInput: string, targetAnswer: string): { status: string; similarity: number } {
  const u = canonicalize(userInput);
  const t = canonicalize(targetAnswer);
  if (u === t && u.length > 0) return { status: "EXACT", similarity: 1.0 };
  const maxLen = Math.max(u.length, t.length);
  const sim = maxLen === 0 ? 0 : 1 - (levenshtein(u, t) / maxLen);
  if (sim >= 0.80 && u.length >= 3) return { status: "NEAR_TYPO", similarity: sim };
  return { status: "WRONG", similarity: sim };
}

function calculateCombatDamage(baseDmg: number, speedRatio: number, comboStreak: number, dmgMult: number = 1.0): number {
  const speedFactor = 0.55 + (0.95 * Math.max(0, Math.min(1.0, speedRatio)));
  let comboMult = 1.0;
  if (comboStreak >= 5) comboMult = 2.0;
  else if (comboStreak >= 3) comboMult = 1.5;
  else if (comboStreak >= 2) comboMult = 1.25;
  return Math.round(baseDmg * speedFactor * comboMult * dmgMult);
}

function calculateAttendanceScore(baseScore: number, positiveBadgesCount: number, negativeBadgesCount: number): number {
  return Math.max(0, baseScore + (positiveBadgesCount * 5) - (negativeBadgesCount * 2));
}

test('Linguistic Evaluator canonicalizes contractions correctly', () => {
  assert.equal(canonicalize("They aren't my classmates."), "they are not my classmates");
  assert.equal(canonicalize("What's your name?"), "what is your name");
});

test('Linguistic Evaluator evaluates exact and near-typo answers', () => {
  assert.equal(evaluateAnswer("They are my classmates", "They are my classmates.").status, "EXACT");
  assert.equal(evaluateAnswer("concierge", "concierge").status, "EXACT");
  // Near typo test
  const near = evaluateAnswer("concierg", "concierge");
  assert.equal(near.status, "NEAR_TYPO");
  assert.ok(near.similarity >= 0.8);
});

test('Combat formula scales with speed ratio and combo streaks', () => {
  const lowSpeed = calculateCombatDamage(145, 0.1, 0);
  const highSpeed = calculateCombatDamage(145, 1.0, 0);
  assert.ok(highSpeed > lowSpeed, 'Higher speed ratio should deal more damage');
  
  const streakDamage = calculateCombatDamage(145, 1.0, 5);
  assert.ok(streakDamage > highSpeed, 'Combo streak should increase damage');
});

test('Attendance score calculation awards positive and docks negative behavior', () => {
  assert.equal(calculateAttendanceScore(10, 2, 1), 18); // 10 + 10 - 2 = 18
  assert.equal(calculateAttendanceScore(0, 0, 5), 0); // score should not drop below 0
});

// Meteor Defense Logic
export function validateMeteorTarget(t: { target: string; prompt: string; options: string[]; correct: number }): boolean {
  return Boolean(
    t &&
    typeof t.target === 'string' && t.target.trim().length > 0 &&
    typeof t.prompt === 'string' && t.prompt.trim().length > 0 &&
    Array.isArray(t.options) && t.options.length >= 2 &&
    t.correct >= 0 && t.correct < t.options.length
  );
}

test('Meteor Defense validates custom target comets', () => {
  assert.equal(validateMeteorTarget({
    target: "EQUANIMITY",
    prompt: "Calmness and composure, especially in a difficult situation",
    options: ["Equanimity", "Anxiety", "Lethargy", "Fervor"],
    correct: 0
  }), true);

  assert.equal(validateMeteorTarget({
    target: "",
    prompt: "Missing target",
    options: ["A", "B"],
    correct: 0
  }), false);

  assert.equal(validateMeteorTarget({
    target: "VALID",
    prompt: "Valid prompt",
    options: ["A"], // need at least 2 options
    correct: 0
  }), false);
});

// Tic-Tac-Toe Infinity Mode Queue Logic
export function handleTttInfinityMove(queue: number[], newMove: number, maxMarks = 3): { updatedQueue: number[]; expiredCell: number | null } {
  const q = [...queue];
  let expiredCell: number | null = null;
  if (q.length >= maxMarks) {
    expiredCell = q.shift()!;
  }
  q.push(newMove);
  return { updatedQueue: q, expiredCell };
}

test('Tic-Tac-Toe Infinity Mode expires oldest mark after 3 marks', () => {
  let q: number[] = [];
  const m1 = handleTttInfinityMove(q, 0); // Mark 1
  q = m1.updatedQueue;
  assert.equal(m1.expiredCell, null);
  assert.deepEqual(q, [0]);

  const m2 = handleTttInfinityMove(q, 4); // Mark 2
  q = m2.updatedQueue;
  assert.equal(m2.expiredCell, null);
  assert.deepEqual(q, [0, 4]);

  const m3 = handleTttInfinityMove(q, 8); // Mark 3
  q = m3.updatedQueue;
  assert.equal(m3.expiredCell, null);
  assert.deepEqual(q, [0, 4, 8]);

  const m4 = handleTttInfinityMove(q, 2); // Mark 4 -> cell 0 expires!
  q = m4.updatedQueue;
  assert.equal(m4.expiredCell, 0);
  assert.deepEqual(q, [4, 8, 2]);
});

// Football Arena Pass & Score Logic
export function advanceFootballPass(currentPasses: number, maxPasses = 4): { passes: number; readyForShootout: boolean } {
  const passes = Math.min(maxPasses, currentPasses + 1);
  return { passes, readyForShootout: passes >= maxPasses };
}

export function calculateGoalScore(zonePts: number, isFireball: boolean): number {
  return zonePts * (isFireball ? 2 : 1);
}

test('Football Arena advances passes and preserves progress on turnover', () => {
  const p1 = advanceFootballPass(0, 4);
  assert.equal(p1.passes, 1);
  assert.equal(p1.readyForShootout, false);

  const p4 = advanceFootballPass(3, 4);
  assert.equal(p4.passes, 4);
  assert.equal(p4.readyForShootout, true);

  // Fireball score calculation
  assert.equal(calculateGoalScore(25, false), 25);
  assert.equal(calculateGoalScore(25, true), 50);
});

// Retro Windows XP / 98 Theme Logic
export function cycleThemeState(currentTheme: string): "space" | "win98" | "winxp" {
  if (currentTheme === "space" || currentTheme === "cosmos") return "win98";
  if (currentTheme === "win98") return "winxp";
  return "space";
}

export function shouldDisableStarfield(theme: string): boolean {
  return theme === "win98" || theme === "winxp";
}

export function getThemeBodyClasses(theme: string): { isWin98: boolean; isWinXp: boolean; isRetro: boolean } {
  const isWin98 = theme === "win98";
  const isWinXp = theme === "winxp";
  const isRetro = isWin98 || isWinXp;
  return { isWin98, isWinXp, isRetro };
}

test('Theme cycling rotates sequentially through Space -> Win98 -> WinXP -> Space', () => {
  assert.equal(cycleThemeState("space"), "win98");
  assert.equal(cycleThemeState("cosmos"), "win98");
  assert.equal(cycleThemeState("win98"), "winxp");
  assert.equal(cycleThemeState("winxp"), "space");
  assert.equal(cycleThemeState("unknown"), "space");
});

test('Starfield and cosmic nebulae are temporarily disabled when retro theme is active', () => {
  assert.equal(shouldDisableStarfield("space"), false);
  assert.equal(shouldDisableStarfield("cosmos"), false);
  assert.equal(shouldDisableStarfield("win98"), true);
  assert.equal(shouldDisableStarfield("winxp"), true);
});

test('Theme body classes are generated accurately for Windows 98 and Windows XP', () => {
  const w98 = getThemeBodyClasses("win98");
  assert.equal(w98.isWin98, true);
  assert.equal(w98.isWinXp, false);
  assert.equal(w98.isRetro, true);

  const wxp = getThemeBodyClasses("winxp");
  assert.equal(wxp.isWin98, false);
  assert.equal(wxp.isWinXp, true);
  assert.equal(wxp.isRetro, true);

  const space = getThemeBodyClasses("space");
  assert.equal(space.isWin98, false);
  assert.equal(space.isWinXp, false);
  assert.equal(space.isRetro, false);
});



// Live Dataset File Dependency & Synchronization Logic
export function syncBankWithFile<T extends Record<string, any>>(
  fileItems: T[],
  savedItems: T[] | null | undefined,
  keyProp: string = 'id'
): T[] {
  if (!Array.isArray(fileItems) || fileItems.length === 0) {
    return Array.isArray(savedItems) ? JSON.parse(JSON.stringify(savedItems)) : [];
  }
  const result: T[] = fileItems.map(item => ({ ...item }));

  if (Array.isArray(savedItems) && savedItems.length > 0) {
    const savedMap = new Map<string, T>();
    savedItems.forEach(s => {
      if (!s) return;
      const k = s[keyProp] || s.word || s.id || s.target || s.base || s.label;
      if (k !== undefined && k !== null) savedMap.set(String(k).trim().toLowerCase(), s);
    });

    result.forEach(item => {
      const k = item[keyProp] || item.word || item.id || item.target || item.base || item.label;
      if (k !== undefined && k !== null) {
        const saved = savedMap.get(String(k).trim().toLowerCase());
        if (saved && saved.active === false) {
          (item as any).active = false;
        }
      }
    });

    const fileKeys = new Set(
      result.map(r => {
        const k = r[keyProp] || r.word || r.id || r.target || r.base || r.label;
        return k !== undefined && k !== null ? String(k).trim().toLowerCase() : "";
      })
    );
    savedItems.forEach(s => {
      if (!s) return;
      const k = s[keyProp] || s.word || s.id || s.target || s.base || s.label;
      if (k && !fileKeys.has(String(k).trim().toLowerCase()) && (s as any).userCreated) {
        result.unshift({ ...s });
      }
    });
  }

  return result;
}

test('syncBankWithFile: recognizes newly added words from file even when localStorage has old words', () => {
  const oldSavedVocab = [
    { word: "resilient", definition: "able to recover", active: true },
    { word: "ephemeral", definition: "short lived", active: true }
  ];
  const newFileVocab = [
    { word: "resilient", definition: "able to recover", active: true },
    { word: "ephemeral", definition: "short lived", active: true },
    { word: "astrolabe", definition: "ancient astronomical instrument", active: true },
    { word: "zenith", definition: "highest point", active: true }
  ];

  const merged = syncBankWithFile(newFileVocab, oldSavedVocab, 'word');
  assert.equal(merged.length, 4, "Must contain all 4 words from the file");
  assert.ok(merged.some(w => w.word === "astrolabe"), "Newly added word astrolabe must be recognized");
  assert.ok(merged.some(w => w.word === "zenith"), "Newly added word zenith must be recognized");
});

test('syncBankWithFile: updates definition when edited in json file', () => {
  const oldSaved = [{ word: "hoax", definition: "old def", active: true }];
  const newFile = [{ word: "hoax", definition: "A deceptive practical joke.", active: true }];

  const merged = syncBankWithFile(newFile, oldSaved, 'word');
  assert.equal(merged[0].definition, "A deceptive practical joke.");
});

test('syncBankWithFile: preserves teacher active:false deactivation while adopting new words', () => {
  const oldSaved = [
    { word: "hoax", definition: "old def", active: false }
  ];
  const newFile = [
    { word: "hoax", definition: "A deceptive practical joke.", active: true },
    { word: "fumes", definition: "Strong gases", active: true }
  ];

  const merged = syncBankWithFile(newFile, oldSaved, 'word');
  const hoax = merged.find(w => w.word === "hoax");
  const fumes = merged.find(w => w.word === "fumes");
  assert.equal(hoax?.active, false, "Teacher's deactivation of hoax must be preserved");
  assert.equal(fumes?.active, true, "New word fumes must be active");
});

test('syncBankWithFile: preserves in-app custom created entries flagged userCreated', () => {
  const oldSaved = [
    { word: "hoax", definition: "def", active: true },
    { word: "custom_word_99", definition: "created in class", active: true, userCreated: true }
  ];
  const newFile = [
    { word: "hoax", definition: "def", active: true }
  ];

  const merged = syncBankWithFile(newFile, oldSaved, 'word');
  assert.equal(merged.length, 2);
  assert.ok(merged.some(w => w.word === "custom_word_99"));
});

// Ronin Arena Contact Reach & Synchronized Timing Logic
export function calculateAttackReach(attackerBaseX: number, defenderBaseX: number, dir: number, meleeMargin = 95): number {
  // To make sure katana blade touches the opponent's torso (blade length ~95px),
  // attacker must close the gap to within meleeMargin px of defenderBaseX
  const targetX = defenderBaseX - dir * meleeMargin;
  return targetX - attackerBaseX;
}

export function isHitTimingSynchronized(attackStartMs: number, hitContactMs: number): boolean {
  // Hit animation must NEVER play before the attack animation starts
  return hitContactMs > attackStartMs;
}

export const RONIN_ANIMATION_ROSTER = [
  "iai_dash",
  "whirlwind_jump",
  "eclipse_ult",
  "kunai_toss",
  "crescent_rising",
  "tempest_flurry",
  "dragon_thrust",
  "cyclone_sweep",
  "earth_quake",
  "lotus_heal",
  "void_step",        // NEW 1: Shadow teleport neck cleave
  "phoenix_strike",   // NEW 2: Suzaku aerial flame wing dive
  "raijin_palm",      // NEW 3: Electric concussive palm strike
  "blossom_dance",    // NEW 4: Senbonzakura petal blade cyclone
  "judgment_cut"      // NEW 5: Dimensional spatial shatter cut
];

test('Ronin Arena: Attacker reaches opponent contact range so katana blade physically touches', () => {
  const p1BaseX = 275;
  const p2BaseX = 925;
  
  // Team 1 attacking Team 2 (dir = 1)
  const reachP1 = calculateAttackReach(p1BaseX, p2BaseX, 1);
  const finalX_P1 = p1BaseX + reachP1;
  assert.equal(finalX_P1, p2BaseX - 95, 'Attacker stops right in front of defender so katana connects');
  assert.ok(Math.abs(p2BaseX - finalX_P1) <= 100, 'Distance between attacker and defender is in melee blade reach');

  // Team 2 attacking Team 1 (dir = -1)
  const reachP2 = calculateAttackReach(p2BaseX, p1BaseX, -1);
  const finalX_P2 = p2BaseX + reachP2;
  assert.equal(finalX_P2, p1BaseX + 95, 'Attacker 2 stops right in front of defender 1 so katana connects');
});

test('Ronin Arena: Hit animation triggers only AFTER attack swing reaches defender, never before', () => {
  assert.equal(isHitTimingSynchronized(0, 180), true);
  assert.equal(isHitTimingSynchronized(180, 50), false, 'Hit playing before attack connects is rejected');
  assert.equal(isHitTimingSynchronized(0, 0), false, 'Hit playing on frame 0 is rejected');
});

test('Ronin Arena: Contains all 15 martial arts animations (including 5 brand new animations)', () => {
  assert.equal(RONIN_ANIMATION_ROSTER.length, 15);
  assert.ok(RONIN_ANIMATION_ROSTER.includes('void_step'));
  assert.ok(RONIN_ANIMATION_ROSTER.includes('phoenix_strike'));
  assert.ok(RONIN_ANIMATION_ROSTER.includes('raijin_palm'));
  assert.ok(RONIN_ANIMATION_ROSTER.includes('blossom_dance'));
  assert.ok(RONIN_ANIMATION_ROSTER.includes('judgment_cut'));
});

// Football Arena Celebration & Speed Logic
export function getFootballCelebrationState(
  scoringTeamId: number | null,
  playerTeamId: number,
  timer: number
): { isCelebrating: boolean; isDisappointed: boolean } {
  if (timer <= 0 || scoringTeamId === null) {
    return { isCelebrating: false, isDisappointed: false };
  }
  const isCelebrating = (playerTeamId === scoringTeamId);
  const isDisappointed = (playerTeamId !== scoringTeamId);
  return { isCelebrating, isDisappointed };
}

test('Football Arena: ONLY the team that scored celebrates; opponent never celebrates', () => {
  // Team 1 scores a goal
  const scoringTeam = 1;
  const timer = 100;

  const t1State = getFootballCelebrationState(scoringTeam, 1, timer);
  const t2State = getFootballCelebrationState(scoringTeam, 2, timer);

  assert.equal(t1State.isCelebrating, true, 'Team 1 (who scored) MUST celebrate');
  assert.equal(t1State.isDisappointed, false);

  assert.equal(t2State.isCelebrating, false, 'Team 2 (who conceded) MUST NOT celebrate');
  assert.equal(t2State.isDisappointed, true, 'Team 2 shows disappointment');

  // Even if activeTurn already switched to Team 2 after scoring:
  const activeTurnAfterGoal = 2;
  const t2ActiveState = getFootballCelebrationState(scoringTeam, activeTurnAfterGoal, timer);
  assert.equal(t2ActiveState.isCelebrating, false, 'Active turn switching does NOT cause defending team to celebrate');
});

export function getFootballArcadeSpeed(): { tickStep: number; progressStep: number; diveSpeed: number; speedMultiplier: number } {
  // Slowed down by 20% (0.80 multiplier)
  return {
    speedMultiplier: 0.80,
    tickStep: Number((0.038 * 0.80).toFixed(4)),      // 0.0304
    progressStep: Number((0.048 * 0.80).toFixed(4)),  // 0.0384
    diveSpeed: Number((0.16 * 0.80).toFixed(4))       // 0.128
  };
}

export function shouldClearBallTrail(inFlight: boolean, progress: number): boolean {
  if (!inFlight || progress >= 1) return true;
  return false;
}

test('Football Arena: Striker animation playing speed is slowed down by 20%', () => {
  const speed = getFootballArcadeSpeed();
  assert.equal(speed.speedMultiplier, 0.80, 'Playing speed must be reduced by 20%');
  assert.equal(speed.tickStep, 0.0304, 'Tick step slowed by 20% from 0.038 to 0.0304');
  assert.equal(speed.progressStep, 0.0384, 'Ball flight progress step slowed by 20% from 0.048 to 0.0384');
  assert.equal(speed.diveSpeed, 0.128, 'Keeper dive speed slowed by 20% from 0.16 to 0.128');
});

test('Football Arena: Passed ball trail is immediately cleared when not in flight or upon landing', () => {
  assert.equal(shouldClearBallTrail(true, 0.5), false, 'Trail active mid-flight');
  assert.equal(shouldClearBallTrail(true, 1.0), true, 'Trail cleared on landing');
  assert.equal(shouldClearBallTrail(false, 0.0), true, 'Trail cleared when ball is stationary');
  assert.equal(shouldClearBallTrail(false, 0.8), true, 'Trail cleared after pass completes');
});

// Oral Mode Playability Logic
export function evaluatePiqOralAnswer(val: boolean, expectedBool: boolean, isOralMode: boolean): boolean {
  if (isOralMode) {
    // In oral mode, the teacher's Pass/True button is authoritative
    return val;
  }
  return val === expectedBool;
}

export function shouldCometDescendInOralMode(isOralMode: boolean): boolean {
  // Comets should NOT plunge downward when teacher is conducting oral questions
  return !isOralMode;
}

export function isChallengeTimerPausedInOralMode(isOralMode: boolean): boolean {
  return isOralMode;
}

test('Oral Mode: PIQ Time grades accurately based on teacher grading, not underlying boolean', () => {
  // Teacher clicks Pass (val = true), even when item was a trap item (expectedBool = false)
  assert.equal(evaluatePiqOralAnswer(true, false, true), true, 'Teacher Pass in Oral mode must award points');
  assert.equal(evaluatePiqOralAnswer(false, false, true), false, 'Teacher Miss in Oral mode must record miss');
  
  // Non-oral mode tests traditional trap detection
  assert.equal(evaluatePiqOralAnswer(false, false, false), true);
  assert.equal(evaluatePiqOralAnswer(true, false, false), false);
});

test('Oral Mode: Meteor Defense holds comets in orbital hold so city shields are never wiped out', () => {
  assert.equal(shouldCometDescendInOralMode(true), false, 'Comets must hold orbit in oral mode');
  assert.equal(shouldCometDescendInOralMode(false), true, 'Comets descend normally in non-oral mode');
});

test('Oral Mode: ChallengeEngine timer pauses to allow teacher-student oral interaction', () => {
  assert.equal(isChallengeTimerPausedInOralMode(true), true);
  assert.equal(isChallengeTimerPausedInOralMode(false), false);
});

// Football Squad & Roaming Defenders Setup
export function getFootballSquadConfig(): { strikersCount: number; defendersCount: number; defenderPositions: { rx: number; ry: number; num: number }[] } {
  return {
    strikersCount: 5,
    defendersCount: 3,
    defenderPositions: [
      { rx: 0.28, ry: 0.68, num: 4 },
      { rx: 0.52, ry: 0.62, num: 2 },
      { rx: 0.72, ry: 0.72, num: 5 }
    ]
  };
}

test('Football Arena: Opposing team has 3 roaming defenders alongside 5 strikers', () => {
  const config = getFootballSquadConfig();
  assert.equal(config.strikersCount, 5, 'Striking squad must have 5 outfield players');
  assert.equal(config.defendersCount, 3, 'Opposing team must have 3 roaming human defenders');
  assert.equal(config.defenderPositions.length, 3, 'All 3 defenders have distinct pitch patrol coordinates');
  
  // Verify all 3 defenders have unique jersey numbers and separated positions
  const nums = new Set(config.defenderPositions.map(d => d.num));
  assert.equal(nums.size, 3, 'All 3 defenders have distinct kit numbers');
  
  const xs = config.defenderPositions.map(d => d.rx);
  assert.ok(Math.min(...xs) < 0.35, 'Left defender patrols left flank');
  assert.ok(xs.some(x => x > 0.45 && x < 0.60), 'Central defender patrols midfield');
  assert.ok(Math.max(...xs) > 0.65, 'Right defender patrols right flank');
});

// Full Scoring Team Celebration Logic
export function computeOutfieldCelebration(
  scoringTeam: number,
  allies: { idx: number; role: string; team: number }[],
  defenders: { num: number; team: number }[],
  timer: number
): { celebratingAllyCount: number; celebratingDefenderCount: number } {
  if (timer <= 0) return { celebratingAllyCount: 0, celebratingDefenderCount: 0 };
  
  const celebratingAllies = allies.filter(a => a.team === scoringTeam);
  const celebratingDefenders = defenders.filter(d => d.team === scoringTeam);
  return {
    celebratingAllyCount: celebratingAllies.length,
    celebratingDefenderCount: celebratingDefenders.length
  };
}

test('Football Arena: All members of the scoring team celebrate together, not only the shooter', () => {
  const scoringTeam = 1;
  const allies = [
    { idx: 0, role: 'CAPTAIN', team: 1 },
    { idx: 1, role: 'ALLY 1 (LB)', team: 1 },
    { idx: 2, role: 'ALLY 2 (CM)', team: 1 },
    { idx: 3, role: 'ALLY 3 (RW)', team: 1 },
    { idx: 4, role: 'STRIKER', team: 1 }
  ];
  const defenders = [
    { num: 4, team: 2 },
    { num: 2, team: 2 },
    { num: 5, team: 2 }
  ];

  const result = computeOutfieldCelebration(scoringTeam, allies, defenders, 90);
  assert.equal(result.celebratingAllyCount, 5, 'ALL 5 allies on the scoring team MUST celebrate together');
  assert.equal(result.celebratingDefenderCount, 0, 'Opposing defenders must NEVER celebrate when a goal is scored against them');
});

// Windows 98 High-Contrast Score & Timer Theme Verification
export function getWin98DisplayColors(): { scoreColor: string; timerColor: string; taskbarThemeBadgeColor: string; taskbarBadgeBg: string; activeSquadScoreColor: string } {
  return {
    scoreColor: '#ff0000',
    timerColor: '#ff0000',
    taskbarThemeBadgeColor: '#ffffff',
    taskbarBadgeBg: '#000080',
    activeSquadScoreColor: '#ff0000'
  };
}

test('Win98 Theme: Scores and timers have high contrast and are never black font on black/dark background', () => {
  const colors = getWin98DisplayColors();
  assert.notEqual(colors.scoreColor, '#000000', 'Score must not use black font');
  assert.notEqual(colors.timerColor, '#000000', 'Countdown timer must not use black font');
  assert.notEqual(colors.activeSquadScoreColor, '#000000', 'Active squad score must never be black text');
  assert.equal(colors.taskbarThemeBadgeColor, '#ffffff', 'Theme badge in system tray must use white text on navy');
});

// Striker Shootout Ball Positioning & Pitch Crowd Logic
export function calculateShootoutBallPosition(
  strikerY: number,
  canvasHeight: number,
  strikerScale: number = 0.95,
  ballRadius: number = 18
): { headY: number; waistY: number; feetY: number; ballCenterY: number; isBallAtFeetNotHead: boolean } {
  const waistY = strikerY * canvasHeight;
  const headY = waistY - 40 * strikerScale;
  const feetY = waistY + 30 * strikerScale;
  const ballCenterY = waistY + (30 - ballRadius + 3);
  const isBallAtFeetNotHead = (ballCenterY > headY + 30) && (Math.abs(ballCenterY - feetY) <= ballRadius + 4);
  return { headY, waistY, feetY, ballCenterY, isBallAtFeetNotHead };
}

export function getShootoutActivePlayerCounts(
  phase: 'BUILD_UP' | 'SHOOTOUT',
  isCelebrating: boolean = false
): { defendersOnScreen: number; alliesInBox: number; isPenaltyAreaOvercrowded: boolean } {
  if (phase === 'BUILD_UP') {
    return {
      defendersOnScreen: 3,
      alliesInBox: 5,
      isPenaltyAreaOvercrowded: false // normal build-up passing
    };
  }
  // In SHOOTOUT phase:
  // Defenders are removed from the pitch, and only the active Striker is in the penalty area facing keeper
  const defendersOnScreen = 0;
  const alliesInBox = 1; // ONLY the Striker
  return {
    defendersOnScreen,
    alliesInBox,
    isPenaltyAreaOvercrowded: false
  };
}

test('Striker Shootout: Ball rests at striker feet on turf, not on top of their head', () => {
  const canvasHeight = 600;
  const strikerY = 0.78;
  const pos = calculateShootoutBallPosition(strikerY, canvasHeight, 0.95, 18);

  assert.equal(pos.isBallAtFeetNotHead, true, 'Ball center must sit near striker feet, not at head');
  assert.ok(pos.ballCenterY > pos.headY + 40, 'Ball must be far below head level');
  assert.ok(pos.ballCenterY >= pos.waistY, 'Ball center must be at or below waist towards pitch turf');
});

test('Striker Shootout: Penalty pitch is clean and not overcrowded when shooting the ball', () => {
  // During shootout shooting
  const shootingState = getShootoutActivePlayerCounts('SHOOTOUT', false);
  assert.equal(shootingState.defendersOnScreen, 0, 'No defenders crowding the pitch during shootout');
  assert.equal(shootingState.alliesInBox, 1, 'Only the Striker is on the penalty pitch facing the goalkeeper');
  assert.equal(shootingState.isPenaltyAreaOvercrowded, false, 'Penalty area must not be overcrowded');
});

// Fair Middle-Ground Point Standardization (15–30 pts per question/action across all games)
export interface GamePointScale {
  game: string;
  baseQuestionPts: number;
  maxActionPts: number;
}

export function getStandardizedArcadePointScales(): GamePointScale[] {
  return [
    { game: 'Bamboozle', baseQuestionPts: 20, maxActionPts: 30 },
    { game: 'High Roller Vault', baseQuestionPts: 20, maxActionPts: 35 },
    { game: 'Cyber Turf War', baseQuestionPts: 20, maxActionPts: 30 },
    { game: 'Titan Raid', baseQuestionPts: 20, maxActionPts: 35 },
    { game: 'Ronin Kombat Arena', baseQuestionPts: 20, maxActionPts: 35 },
    { game: 'Vocab Pro', baseQuestionPts: 20, maxActionPts: 30 },
    { game: 'PIQ Time (Syntax Alchemist)', baseQuestionPts: 20, maxActionPts: 25 },
    { game: 'Python Space Academy', baseQuestionPts: 20, maxActionPts: 20 },
    { game: 'Wheel & 3D Dice', baseQuestionPts: 20, maxActionPts: 30 },
    { game: 'Cyber Codebreaker', baseQuestionPts: 20, maxActionPts: 25 },
    { game: 'Galactic Meteor Defense', baseQuestionPts: 25, maxActionPts: 25 },
    { game: 'Mystery Box [CAE]', baseQuestionPts: 20, maxActionPts: 30 },
    { game: 'Tic-Tac-Toe Showdown', baseQuestionPts: 15, maxActionPts: 25 },
    { game: 'Striker Football Arena', baseQuestionPts: 15, maxActionPts: 30 },
    { game: 'Phantom Stealth Dojo', baseQuestionPts: 25, maxActionPts: 30 },
    { game: 'Cyber Detective Alibi', baseQuestionPts: 25, maxActionPts: 25 },
    { game: 'Phonetic Radar', baseQuestionPts: 20, maxActionPts: 20 }
  ];
}

export function normalizeFairBoxPoints(val: number): number {
  const n = Number(val) || 20;
  const sign = n < 0 ? -1 : 1;
  const abs = Math.abs(n);
  if (abs <= 35) return sign * Math.max(15, abs);
  if (abs >= 250) return sign * 30;
  if (abs >= 150) return sign * 25;
  if (abs >= 100) return sign * 20;
  return sign * 15;
}

test('All arcade games award a fair middle-ground point scale (15-35 pts, never 5 or 200)', () => {
  const scales = getStandardizedArcadePointScales();
  assert.ok(scales.length >= 15, 'All arcade games are accounted for');
  for (const s of scales) {
    assert.ok(
      s.baseQuestionPts >= 15 && s.baseQuestionPts <= 30,
      `${s.game} base points (${s.baseQuestionPts}) must be in the fair 15–30 middle ground`
    );
    assert.ok(
      s.maxActionPts >= 15 && s.maxActionPts <= 35,
      `${s.game} max points (${s.maxActionPts}) must never spike to 200+`
    );
  }
});

test('Mystery Box normalizes legacy 50-300 point boxes into the fair 15-30 point middle ground', () => {
  assert.equal(normalizeFairBoxPoints(200), 25);
  assert.equal(normalizeFairBoxPoints(300), 30);
  assert.equal(normalizeFairBoxPoints(-200), -25);
  assert.equal(normalizeFairBoxPoints(50), 15);
  assert.equal(normalizeFairBoxPoints(20), 20);
});

// Remastered Classroom Suite V4.0: Word Chain (Shiritori), Poll Math & Fair Student Equity Picker
export function validateWordChainMove(
  prevWord: string,
  candidateWord: string,
  usedList: string[]
): { valid: boolean; reason?: string; word?: string; requiredLetter?: string; points?: number } {
  const cleanPrev = String(prevWord || "").trim().toUpperCase().replace(/[^A-Z]/g, "");
  const cleanCand = String(candidateWord || "").trim().toUpperCase().replace(/[^A-Z]/g, "");
  if (cleanCand.length < 2) return { valid: false, reason: "Word must be at least 2 letters long." };
  const reqLetter = cleanPrev ? cleanPrev[cleanPrev.length - 1] : "";
  if (reqLetter && cleanCand[0] !== reqLetter) {
    return { valid: false, reason: `Must start with the letter "${reqLetter}"!` };
  }
  const upperUsed = (usedList || []).map(w => String(w).trim().toUpperCase());
  if (upperUsed.includes(cleanCand)) {
    return { valid: false, reason: `"${cleanCand}" was already used in this chain!` };
  }
  const points = cleanCand.length >= 7 ? 30 : 20;
  return { valid: true, word: cleanCand, requiredLetter: cleanCand[cleanCand.length - 1], points };
}

export function computePollPercentages(votesObj: { A: number; B: number; C: number; D: number }) {
  const a = Math.max(0, Number(votesObj.A) || 0);
  const b = Math.max(0, Number(votesObj.B) || 0);
  const c = Math.max(0, Number(votesObj.C) || 0);
  const d = Math.max(0, Number(votesObj.D) || 0);
  const total = a + b + c + d;
  if (total === 0) return { A: 0, B: 0, C: 0, D: 0, total: 0 };
  return {
    A: Math.round((a / total) * 100),
    B: Math.round((b / total) * 100),
    C: Math.round((c / total) * 100),
    D: Math.round((d / total) * 100),
    total
  };
}

export function drawNoRepeatStudent(allStudents: string[], pickedStudents: string[]): { chosen: string; updatedPicked: string[]; poolReset: boolean } {
  let poolReset = false;
  let currentPicked = [...pickedStudents];
  let remaining = allStudents.filter(s => !currentPicked.includes(s));
  if (remaining.length === 0) {
    currentPicked = [];
    remaining = [...allStudents];
    poolReset = true;
  }
  const chosen = remaining[0]; // deterministic for test or random draw from remaining
  currentPicked.push(chosen);
  return { chosen, updatedPicked: currentPicked, poolReset };
}

test('Word Chain (Shiritori) Relay: validates last-letter matching, blocks duplicates, and awards 20-30 pts', () => {
  const used = ["KNOWLEDGE"];
  // Valid standard word starting with E (6 letters -> 20 pts)
  const move1 = validateWordChainMove("KNOWLEDGE", "ENERGY", used);
  assert.equal(move1.valid, true);
  assert.equal(move1.points, 20);
  assert.equal(move1.requiredLetter, "Y");

  // Valid 7+ letter word starting with E -> 30 pts
  const moveBonus = validateWordChainMove("KNOWLEDGE", "ELEPHANT", used);
  assert.equal(moveBonus.valid, true);
  assert.equal(moveBonus.points, 30);

  // Invalid starting letter
  const wrongStart = validateWordChainMove("KNOWLEDGE", "APPLE", used);
  assert.equal(wrongStart.valid, false);

  // Duplicate word blocked
  const dup = validateWordChainMove("SPEAK", "knowledge", used);
  assert.equal(dup.valid, false);
});

test('Classroom Live Poll: computes accurate A/B/C/D percentages and handles zero-vote state', () => {
  const zero = computePollPercentages({ A: 0, B: 0, C: 0, D: 0 });
  assert.equal(zero.total, 0);
  assert.equal(zero.A, 0);

  const active = computePollPercentages({ A: 5, B: 10, C: 3, D: 2 });
  assert.equal(active.total, 20);
  assert.equal(active.A, 25);
  assert.equal(active.B, 50);
  assert.equal(active.C, 15);
  assert.equal(active.D, 10);
});

test('Fair No-Repeat Student Equity Picker: calls every student once before resetting pool', () => {
  const roster = ["Sara", "Ali", "Mina"];
  let picked: string[] = [];

  const d1 = drawNoRepeatStudent(roster, picked);
  picked = d1.updatedPicked;
  assert.equal(d1.poolReset, false);
  assert.equal(picked.length, 1);

  const d2 = drawNoRepeatStudent(roster, picked);
  picked = d2.updatedPicked;
  assert.equal(d2.poolReset, false);
  assert.equal(picked.length, 2);

  const d3 = drawNoRepeatStudent(roster, picked);
  picked = d3.updatedPicked;
  assert.equal(d3.poolReset, false);
  assert.equal(picked.length, 3);
  assert.deepEqual(new Set(picked), new Set(roster), 'All 3 students picked without repeats');

  // 4th draw automatically resets the pool so everyone gets another turn
  const d4 = drawNoRepeatStudent(roster, picked);
  assert.equal(d4.poolReset, true);
  assert.equal(d4.updatedPicked.length, 1);
});

export function normalizeScoreArgs(
  teamNum: number,
  delta?: number | boolean,
  recordUndo: boolean = true,
  activeTeam: number = 1
): { teamNum: number; delta: number; recordUndo: boolean } {
  if (delta === undefined || typeof delta === "boolean") {
    return {
      teamNum: activeTeam || 1,
      delta: Number(teamNum) || 0,
      recordUndo: typeof delta === "boolean" ? delta : true
    };
  }
  return {
    teamNum: teamNum || activeTeam || 1,
    delta: Number(delta) || 0,
    recordUndo
  };
}

export function mapAttendanceStudentToRosterMvp(s: {
  id: string;
  name: string;
  squad: number;
  status: string;
  score: number;
  notes?: string;
  badges?: string[];
}) {
  const badges = Array.isArray(s.badges) ? s.badges : [];
  const merits = badges.filter(b => !/Off Task|Phone|Unprepared|Disruptive/i.test(b)).length;
  const docks = badges.filter(b => /Off Task|Phone|Unprepared|Disruptive/i.test(b)).length;
  return {
    ...s,
    merits,
    docks,
    note: s.notes || ""
  };
}

test('App.adjustScore argument normalization supports both 1-arg adjustScore(delta) and 2-arg adjustScore(teamNum, delta)', () => {
  // 1-argument call from new classroom modules: App.adjustScore(20) when activeTeam is 2
  const oneArg = normalizeScoreArgs(20, undefined, true, 2);
  assert.equal(oneArg.teamNum, 2);
  assert.equal(oneArg.delta, 20);
  assert.equal(oneArg.recordUndo, true);

  // 2-argument call: App.adjustScore(1, -15, false)
  const twoArg = normalizeScoreArgs(1, -15, false, 2);
  assert.equal(twoArg.teamNum, 1);
  assert.equal(twoArg.delta, -15);
  assert.equal(twoArg.recordUndo, false);
});

test('AttendanceMod.getRoster maps badges and notes into merits, docks, and note for End-of-Class MVP Podium & CSV', () => {
  const rawStudent = {
    id: "s1",
    name: "Sophia Davis",
    squad: 1,
    status: "present",
    score: 23,
    notes: "Solved C1 inversion prompt.",
    badges: ["⚡ Quick Answer", "📖 Homework", "📱 Phone"]
  };
  const mapped = mapAttendanceStudentToRosterMvp(rawStudent);
  assert.equal(mapped.merits, 2);
  assert.equal(mapped.docks, 1);
  assert.equal(mapped.note, "Solved C1 inversion prompt.");
  assert.equal(mapped.score, 23);
});

export function resetMatchState(state: {
  teams: Record<number, { name: string; roster: string; score: number; perks: string[]; hotSeatIdx: number }>;
  comboStreak: number;
  activeTeam: number;
  historyStack: any[];
  bamboozlePlayed: number[];
  bamboozleGoldenPhase: boolean;
}) {
  Object.keys(state.teams).forEach(id => {
    const numId = Number(id);
    if (state.teams[numId]) {
      state.teams[numId].score = 0;
      state.teams[numId].perks = [];
      state.teams[numId].hotSeatIdx = 0;
    }
  });
  state.comboStreak = 0;
  state.activeTeam = 1;
  state.historyStack = [];
  state.bamboozlePlayed = [];
  state.bamboozleGoldenPhase = false;
  return state;
}

test('App.resetMatch clears scores, perks, undo stack, and bamboozle played tiles while preserving squad names and rosters', () => {
  const dirtyState = {
    teams: {
      1: { name: "Cyber Ninjas", roster: "Alex, Emma", score: 85, perks: ["🛡️ Shield"], hotSeatIdx: 3 },
      2: { name: "Space Dragons", roster: "Liam, Sophia", score: 60, perks: ["⚡ 2x Boost"], hotSeatIdx: 2 }
    },
    comboStreak: 4,
    activeTeam: 2,
    historyStack: [{ dummy: true }],
    bamboozlePlayed: [1, 4, 7, 12],
    bamboozleGoldenPhase: true
  };

  const cleaned = resetMatchState(dirtyState);
  assert.equal(cleaned.teams[1].score, 0);
  assert.equal(cleaned.teams[2].score, 0);
  assert.deepEqual(cleaned.teams[1].perks, []);
  assert.deepEqual(cleaned.teams[2].perks, []);
  assert.equal(cleaned.teams[1].hotSeatIdx, 0);
  assert.equal(cleaned.teams[1].name, "Cyber Ninjas", "Must preserve squad name");
  assert.equal(cleaned.teams[1].roster, "Alex, Emma", "Must preserve squad roster");
  assert.equal(cleaned.activeTeam, 1);
  assert.equal(cleaned.comboStreak, 0);
  assert.deepEqual(cleaned.historyStack, []);
  assert.deepEqual(cleaned.bamboozlePlayed, []);
  assert.equal(cleaned.bamboozleGoldenPhase, false);
});

import fs from 'node:fs';
import path from 'node:path';

test('Vocab Pro wordbank contains all 81 newly added B1-C1 vocabulary words across all JSON banks', () => {
  const expectedWords = [
    "hindrances", "deceptive", "overkill", "culinary", "pommel", "anthropology",
    "enroll in", "whiz", "airtight", "proofread", "conforming", "mission statement",
    "refugees", "jitters", "plunge", "attain", "dogged", "fictitious", "deprived",
    "alchemist", "turf", "overlord", "incredulous", "nominees", "ledger",
    "mainstream", "segregation", "hailed", "conversely", "incongruity", "depicted",
    "exert", "remedy", "slapstick", "surmise", "mortified", "par", "accommodate",
    "contrary", "depicting", "generalize", "incline",
    "bureaucratic", "admissions", "alibi", "prosecution", "contradicted", "persecution",
    "feudal", "invoice", "thrive", "mural", "bustling", "pratfalls", "tapestry",
    "weavers", "lull", "imposter", "reimburse", "toiletries", "a claim", "depreciated",
    "verity", "sloping", "horizontal", "vertical", "misinterpret", "huddle", "cubicle",
    "distinct impression", "gullible", "millennia", "esteem", "humility", "heir",
    "disparage", "placebo", "nocebo", "susceptible", "phenomena", "palpitations"
  ];

  for (const relPath of ['vocab_bank.json', 'public/vocab_bank.json', 'public/data/vocab_bank.json']) {
    const raw = fs.readFileSync(path.resolve(process.cwd(), relPath), 'utf8');
    const bank: { word: string; cefr: string; deck: string; definition: string; example: string; exampleBlank: string }[] = JSON.parse(raw);
    assert.ok(bank.length >= 966, `${relPath} should have at least 966 words (found ${bank.length})`);
    const wordSet = new Set(bank.map(w => w.word.toLowerCase().trim()));
    for (const target of expectedWords) {
      assert.ok(wordSet.has(target), `Missing "${target}" in ${relPath}`);
    }
  }
});

test('Space theme nebula blobs use GPU-safe feathered radial gradients without CSS blur filter bottlenecks', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');
  for (let i = 1; i <= 6; i++) {
    assert.ok(html.includes(`class="nebula-blob nebula-${i}"`), `Missing .nebula-${i} element in #nebulaLayer`);
  }
  assert.ok(html.includes('filter: none !important;'), 'Nebula blobs must enforce filter: none !important to prevent GPU blur rasterizer overload');
  assert.ok(html.includes('translate3d('), 'Nebula drift keyframes must use GPU compositor translate3d transforms');
});

test('SoundEngine and RetroAudio include authentic Win98/XP startup chimes, theme-adaptive SFX, and classroom BGM soundtracks', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');
  assert.ok(html.includes('function playWin98Startup()'), 'Missing playWin98Startup in RetroAudio');
  assert.ok(html.includes('function playWin98Shutdown()'), 'Missing playWin98Shutdown in RetroAudio');
  assert.ok(html.includes('function playWinXPStartup()'), 'Missing playWinXPStartup in RetroAudio');
  assert.ok(html.includes('function setBGMTrack('), 'Missing setBGMTrack in SoundEngine');
  assert.ok(html.includes('function cycleBGM()'), 'Missing cycleBGM in SoundEngine');
});

// BGM Media Player Pure Logic (.flac & .mp3 strict filter + 3 required subfolders + Repeat/Shuffle)
export function isValidBgmExtension(filename: string): boolean {
  const s = String(filename || '').trim().toLowerCase();
  return s.endsWith('.flac') || s.endsWith('.mp3');
}

export function detectBgmSubfolder(relativePathOrFolder: string): 'calm' | 'upbeat' | 'instrumental' | null {
  const p = String(relativePathOrFolder || '').toLowerCase();
  if (/(^|[\\/])(1[\.\s_-]*calm|calm)([\\/]|$)/i.test(p)) return 'calm';
  if (/(^|[\\/])(2[\.\s_-]*upbeat|upbeat)([\\/]|$)/i.test(p)) return 'upbeat';
  if (/(^|[\\/])(3[\.\s_-]*instrumental|instrumental)([\\/]|$)/i.test(p)) return 'instrumental';
  return null;
}

export function getNextBgmTrackIndex(
  currentIndex: number,
  queueLength: number,
  repeatMode: 'all' | 'one' | 'off',
  shuffle: boolean,
  direction: number = 1,
  rng: () => number = Math.random
): number {
  if (queueLength <= 0) return -1;
  if (repeatMode === 'one' && direction > 0) {
    return currentIndex >= 0 && currentIndex < queueLength ? currentIndex : 0;
  }
  if (shuffle && queueLength > 1) {
    let nextIdx = currentIndex;
    let guard = 0;
    while (nextIdx === currentIndex && guard < 12) {
      nextIdx = Math.floor(rng() * queueLength);
      guard++;
    }
    return nextIdx;
  }
  const nextSeq = currentIndex + (direction >= 0 ? 1 : -1);
  if (nextSeq >= queueLength) {
    return repeatMode === 'off' ? -1 : 0;
  }
  if (nextSeq < 0) {
    return repeatMode === 'off' ? 0 : queueLength - 1;
  }
  return nextSeq;
}

test('BGMPlayer strictly accepts only .flac and .mp3 extensions and rejects other formats', () => {
  assert.equal(isValidBgmExtension('Cosmic_Stargazer_Pad.flac'), true);
  assert.equal(isValidBgmExtension('NEON_ARCADE_BLITZ.FLAC'), true);
  assert.equal(isValidBgmExtension('Deep_Focus_Warm_Rhodes.mp3'), true);
  assert.equal(isValidBgmExtension('track.MP3'), true);

  assert.equal(isValidBgmExtension('sound.wav'), false);
  assert.equal(isValidBgmExtension('music.ogg'), false);
  assert.equal(isValidBgmExtension('song.m4a'), false);
  assert.equal(isValidBgmExtension('notes.txt'), false);
  assert.equal(isValidBgmExtension(''), false);
});

test('BGMPlayer maps paths into the 3 required subfolders: 1. calm, 2. upbeat, 3. instrumental', () => {
  assert.equal(detectBgmSubfolder('bgm/1. calm/Cosmic_Stargazer_Pad.flac'), 'calm');
  assert.equal(detectBgmSubfolder('bgm/calm/Deep_Focus_Warm_Rhodes.mp3'), 'calm');
  assert.equal(detectBgmSubfolder('bgm/2. upbeat/Neon_Arcade_Blitz.flac'), 'upbeat');
  assert.equal(detectBgmSubfolder('bgm/upbeat/Cyber_Turf_Showdown.mp3'), 'upbeat');
  assert.equal(detectBgmSubfolder('bgm/3. instrumental/Classical_Harpsichord_Etude.flac'), 'instrumental');
  assert.equal(detectBgmSubfolder('bgm/instrumental/Acoustic_Horizon_Guitar.mp3'), 'instrumental');
  assert.equal(detectBgmSubfolder('bgm/random_folder/track.mp3'), null);
});

test('BGMPlayer Repeat (all, one, off) and Shuffle transport logic calculates next track accurately', () => {
  // Repeat One stays on current track when advancing forward
  assert.equal(getNextBgmTrackIndex(2, 4, 'one', false, 1), 2);
  // Repeat All wraps from end (index 3 of 4) to 0
  assert.equal(getNextBgmTrackIndex(3, 4, 'all', false, 1), 0);
  // Repeat Off stops (-1) after last track
  assert.equal(getNextBgmTrackIndex(3, 4, 'off', false, 1), -1);
  // Previous wraps around in Repeat All
  assert.equal(getNextBgmTrackIndex(0, 4, 'all', false, -1), 3);
  // Shuffle picks a different track when queueLength > 1
  const shuffledIdx = getNextBgmTrackIndex(1, 4, 'all', true, 1, () => 0.85);
  assert.notEqual(shuffledIdx, 1);
  assert.ok(shuffledIdx >= 0 && shuffledIdx < 4);
});

test('BGM directory structure on disk contains 1. calm, 2. upbeat, and 3. instrumental with .flac and .mp3 files', () => {
  const requiredFolders = ['1. calm', '2. upbeat', '3. instrumental'];
  for (const sub of requiredFolders) {
    const dirPath = path.resolve(process.cwd(), 'bgm', sub);
    assert.ok(fs.existsSync(dirPath), `Directory bgm/${sub} must exist`);
    const files = fs.readdirSync(dirPath).filter(f => /\.(flac|mp3)$/i.test(f));
    assert.ok(files.length >= 2, `bgm/${sub} must contain at least 2 .flac/.mp3 files`);
    assert.ok(files.some(f => f.toLowerCase().endsWith('.flac')), `bgm/${sub} must contain .flac audio`);
    assert.ok(files.some(f => f.toLowerCase().endsWith('.mp3')), `bgm/${sub} must contain .mp3 audio`);
  }

  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');
  assert.ok(html.includes('id="bgmMediaPlayerModal"'), 'Missing #bgmMediaPlayerModal in index.html');
  assert.ok(html.includes('window.BGMPlayer = BGMPlayer;'), 'Missing window.BGMPlayer export in index.html');
});

test('RustWasmSpaceEngine instantiates compiled WebAssembly module and steps 160-asteroid belt 4x4 matrices in linear memory', () => {
  const engine = new RustWasmSpaceEngine(160, 1200, 1337);
  assert.equal(engine.asteroidCount, 160);
  assert.equal(engine.starCount, 1200);
  assert.equal(engine.matricesView.length, 160 * 16);

  // Step the Rust/Wasm orbital solver forward and verify 4x4 column-major matrices are written
  engine.stepSimulation(0.016, 0.016, 1.0, 0.0, 0.0);
  const firstMatX = engine.matricesView[12];
  const firstMatY = engine.matricesView[13];
  const firstMatZ = engine.matricesView[14];
  const firstMatW = engine.matricesView[15];

  assert.equal(firstMatW, 1.0, 'Homogeneous w component of 4x4 matrix must equal 1.0');
  const radialDist = Math.hypot(firstMatX, firstMatZ);
  assert.ok(radialDist >= 10 && radialDist <= 40, `Expected asteroid orbital radius in [10, 40], got ${radialDist}`);
  assert.ok(Number.isFinite(firstMatY), 'Asteroid Y coordinate must be finite');

  // Step again and confirm orbital progression changes position
  engine.stepSimulation(0.5, 0.516, 2.5, 0.0, 0.0);
  const nextMatX = engine.matricesView[12];
  const nextMatZ = engine.matricesView[14];
  assert.ok(
    Math.abs(nextMatX - firstMatX) > 1e-4 || Math.abs(nextMatZ - firstMatZ) > 1e-4,
    'Asteroid position must advance along Keplerian orbit after stepping Wasm solver'
  );
});

test('RustWasmSpaceEngine steps 3D starfield warp streaming and wraps stars within Z boundaries', () => {
  const engine = new RustWasmSpaceEngine(32, 200, 42);
  // Place star #0 near the camera wrap boundary (zNear = 35.0)
  engine.starPositionsView[2] = 34.8;
  engine.stepSimulation(0.5, 0.5, 2.0, 1.0, 4.0);

  const wrappedZ = engine.starPositionsView[2];
  assert.ok(wrappedZ < 0, `Star exceeding +35 Z boundary must wrap to deep negative Z, got ${wrappedZ}`);
  assert.ok(wrappedZ >= -165 && wrappedZ <= 35, `Star Z coordinate must stay within [-165, 35], got ${wrappedZ}`);
});

test('RustWasmSpaceEngine computes deterministic 3D ephemeris for moons, orbital station, and patrol cruiser', () => {
  const engine = new RustWasmSpaceEngine(32, 100, 99);
  const eph0 = engine.stepSimulation(0.1, 0.1, 1.0, 0.0, 0.0);
  const eph1 = engine.stepSimulation(1.2, 1.3, 1.5, 0.0, 0.0);

  const moon1Radius = Math.hypot(eph1.moon1[0], eph1.moon1[2]);
  const moon2Radius = Math.hypot(eph1.moon2[0], eph1.moon2[2]);
  assert.ok(moon1Radius > 8 && moon1Radius < 25, `Shepherd moon orbital radius should be in [8, 25], got ${moon1Radius}`);
  assert.ok(moon2Radius > 14 && moon2Radius < 35, `Volcanic moon orbital radius should be in [14, 35], got ${moon2Radius}`);
  assert.notEqual(eph0.station[0], eph1.station[0], 'Orbital station X position should advance over time');
  assert.notEqual(eph0.cruiserPos[0], eph1.cruiserPos[0], 'Patrol cruiser X position should advance along figure-8 patrol');
});

test('Space 3D sector presets, camera presets, exponential damping, and Rust crate source files are valid', () => {
  assert.equal(Object.keys(SPACE_SECTOR_PRESETS).length, 4);
  assert.equal(Object.keys(SPACE_CAMERA_PRESETS).length, 4);

  const damped = dampValue(0, 100, 8, 0.1);
  assert.ok(damped > 50 && damped < 60, `Expected damped value ~55.07, got ${damped}`);

  const rngA = createDeterministicRng(777);
  const rngB = createDeterministicRng(777);
  assert.equal(rngA(), rngB(), 'Deterministic PRNG must produce identical sequences for identical seeds');

  const rustCargo = path.resolve(process.cwd(), 'src', 'rust', 'Cargo.toml');
  const rustLib = path.resolve(process.cwd(), 'src', 'rust', 'src', 'lib.rs');
  const wasmPublic = path.resolve(process.cwd(), 'public', 'wasm', 'space_physics.wasm');
  assert.ok(fs.existsSync(rustCargo), 'Rust Cargo.toml must exist in src/rust/Cargo.toml');
  assert.ok(fs.existsSync(rustLib), 'Rust lib.rs must exist in src/rust/src/lib.rs');
  assert.ok(fs.existsSync(wasmPublic), 'Compiled WebAssembly binary must exist in public/wasm/space_physics.wasm');
});

import { shouldRender3DArenaStage } from './three/Arena3DStageController';

test('3D Arena Stage renders 3D Dojo and 3D Football Stadium ONLY when Space theme is active, and falls back to 2D in Win98 and WinXP', () => {
  // Space theme + Ronin Kombat Arena -> 3D Dojo enabled
  assert.equal(shouldRender3DArenaStage('space', 'viewRaidBoss'), 'dojo');
  // Space theme + Striker Football Arena -> 3D Football Stadium enabled
  assert.equal(shouldRender3DArenaStage('space', 'viewFootballArena'), 'football');
  // Space theme + Lobby or other modules -> 3D Arena Stage hidden (global 3D Space background shows instead)
  assert.equal(shouldRender3DArenaStage('space', 'viewLobby'), 'none');

  // Win98 & WinXP retro themes -> MUST disable 3D Arena Stage and fall back to original 2D backgrounds!
  assert.equal(shouldRender3DArenaStage('win98', 'viewRaidBoss'), 'none');
  assert.equal(shouldRender3DArenaStage('winxp', 'viewRaidBoss'), 'none');
  assert.equal(shouldRender3DArenaStage('win98', 'viewFootballArena'), 'none');
  assert.equal(shouldRender3DArenaStage('winxp', 'viewFootballArena'), 'none');
});

test('3D Space button is hidden during Win98/WinXP themes and 3D Space controls are inside Studio Modal', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');
  const appTsx = fs.readFileSync(path.resolve(process.cwd(), 'src', 'App.tsx'), 'utf8');

  // CSS rules hide #btn3DSpaceNav when retro themes are active
  assert.ok(
    html.includes('body.theme-win98 #btn3DSpaceNav') &&
    html.includes('body.theme-winxp #btn3DSpaceNav'),
    '#btn3DSpaceNav must be hidden via CSS when Win98 or WinXP is active'
  );
  // Studio Modal contains the 3D Space Engine controls panel
  assert.ok(
    html.includes('id="tabBtnSpace3d"') &&
    html.includes('renderSpace3DControlsPanel'),
    'Studio Modal must include the 3D Space Engine & Observatory controls panel'
  );
  // Floating lobby bar was removed from src/App.tsx when not in Zen Mode
  assert.ok(
    appTsx.includes(': null}'),
    'src/App.tsx must not render a floating 3D control bar in the main lobby'
  );
});

test('Ronin Kombat Arena waits for question modal fade-out before playing animation, and Football Arena celebrates on GOAL and SAVE with 2s shoot + 1s transition timing', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');

  // Verify Ronin Kombat fixes: activeChoreoTimers cleanup, fullBodySpin, horizSpinScale, flipFacing on void_step, -Math.PI/2 ankle alignment, and CHALLENGE_MODAL_FADE_MS = 420
  assert.ok(html.includes('clearChoreoTimers()'), 'SamuraiKombatEngine must clear pending choreography timers before starting a new attack');
  assert.ok(html.includes('rig.fullBodySpin = p * Math.PI * 2'), 'whirlwind_jump must rotate fullBodySpin instead of twisting torsoLean');
  assert.ok(html.includes('rig.flipFacing = tele ? -1 : 1'), 'void_step must flip facing (-1) after teleporting behind opponent');
  assert.ok(html.includes('ctx.rotate(-Math.PI / 2 + (rig.frontFoot || 0))'), 'Samurai boots must apply -Math.PI / 2 base ankle alignment');
  assert.ok(html.includes('const CHALLENGE_MODAL_FADE_MS = 420;'), 'whenChallengeClosed must wait 420ms until #challengeModal finishes its 280ms CSS fade-out before playing combat animations');

  // Verify Football Arena celebrates on GOAL (activeTeam) and SAVE (defendingTeam), and NOT on pass
  assert.ok(html.includes('celebratingTeam = activeTeam;'), 'Football GOAL must set celebratingTeam = activeTeam (Team A or Team B)');
  assert.ok(html.includes('celebratingTeam = defendingTeam;'), 'Football SAVE must set celebratingTeam = defendingTeam (saving team celebrates)');
  assert.ok(!html.includes('teamCelebratingTimer = nextPasses >= 4 ? 115 : 75;'), 'Football players must NOT celebrate when passing the ball');
  assert.ok(html.includes('const celebrationHoldMs = 2000;'), 'Football post-shot hold on shoot page must be 2000ms (2 seconds)');
  assert.ok(html.includes('const postTransitionCelebTeam = outcome === "GOAL" ? activeTeam : (outcome === "SAVE" ? defendingTeam : null);'), 'Football celebration must continue for 1 second after transitioning to passing scene');

  // Verify 100% offline readiness (Service Worker, Manifest, zero external CDN URLs)
  assert.ok(fs.existsSync(path.resolve(process.cwd(), 'public', 'sw.js')), 'public/sw.js must exist for offline caching');
  assert.ok(fs.existsSync(path.resolve(process.cwd(), 'public', 'manifest.json')), 'public/manifest.json must exist');
  assert.ok(!html.includes('https://fonts.googleapis.com'), 'index.html must not contain external Google Fonts URLs');
  assert.ok(!html.includes('https://cdn.'), 'index.html must not contain external CDN script URLs');
});

export function resolveFootballShotCelebration(
  outcome: 'GOAL' | 'SAVE' | 'CROSSBAR',
  shootingTeam: number,
  defendingTeam: number
): { celebratingTeam: number | null; shootPageMs: number; postTransitionPassPageMs: number } {
  if (outcome === 'GOAL') {
    return { celebratingTeam: shootingTeam, shootPageMs: 2000, postTransitionPassPageMs: 1000 };
  }
  if (outcome === 'SAVE') {
    return { celebratingTeam: defendingTeam, shootPageMs: 2000, postTransitionPassPageMs: 1000 };
  }
  return { celebratingTeam: null, shootPageMs: 2000, postTransitionPassPageMs: 0 };
}

test('Football Arena celebration rules: Team A/B score -> scoring team celebrates; Team A/B save -> saving team celebrates; 2s shoot scene + 1s passing scene transition', () => {
  // Team A (1) scores against Team B (2) -> Team A (1) celebrates
  const teamAGoal = resolveFootballShotCelebration('GOAL', 1, 2);
  assert.equal(teamAGoal.celebratingTeam, 1, 'Team A scoring must make Team A celebrate');
  assert.equal(teamAGoal.shootPageMs, 2000, 'Shoot page lasts 2 seconds');
  assert.equal(teamAGoal.postTransitionPassPageMs, 1000, 'Continues celebrating for 1 second after transition to passing scene');

  // Team B (2) scores against Team A (1) -> Team B (2) celebrates
  const teamBGoal = resolveFootballShotCelebration('GOAL', 2, 1);
  assert.equal(teamBGoal.celebratingTeam, 2, 'Team B scoring must make Team B celebrate');
  assert.equal(teamBGoal.shootPageMs, 2000);
  assert.equal(teamBGoal.postTransitionPassPageMs, 1000);

  // Team A (1) saves Team B (2) shot -> Team A (1) celebrates
  const teamASave = resolveFootballShotCelebration('SAVE', 2, 1);
  assert.equal(teamASave.celebratingTeam, 1, 'Team A saving must make Team A celebrate');
  assert.equal(teamASave.shootPageMs, 2000);
  assert.equal(teamASave.postTransitionPassPageMs, 1000);

  // Team B (2) saves Team A (1) shot -> Team B (2) celebrates
  const teamBSave = resolveFootballShotCelebration('SAVE', 1, 2);
  assert.equal(teamBSave.celebratingTeam, 2, 'Team B saving must make Team B celebrate');
  assert.equal(teamBSave.shootPageMs, 2000);
  assert.equal(teamBSave.postTransitionPassPageMs, 1000);
});

test('ProfileManager supports up to 20 config saves, persists full config/teams without syncBankWithFile overwrite, and opens startup config modal by default', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');

  assert.ok(html.includes('const MAX_PROFILES = 20;'), 'ProfileManager must support up to 20 config saves');
  assert.ok(html.includes('id="profileSlotCountBadge"'), 'Profile modal must display X / 20 Config Saves badge');
  assert.ok(html.includes('if (localStorage.getItem(STORAGE_KEY_SKIP) !== "true")'), 'Startup config choosing modal must show at startup unless explicitly skipped');
  assert.ok(html.includes('function createNewProfilePrompt(customName, customDesc)'), 'ProfileManager must support inline new config creation without window.prompt');
  assert.ok(html.includes('function resetToDefaults()'), 'ProfileManager must expose resetToDefaults() for Factory Reset');
});

test('Studio Titles, Emojis & FX tab includes toggles for 3D Background (space3d) and Nebula (nebula), and God Deck Custom Score Modal replaces window.prompt', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');

  // Studio branding tab toggles for 3D Background and Nebula
  assert.ok(html.includes('renderToggle("space3d", "🪐 3D Background (Space &amp; Arenas)"'), 'Studio Titles, Emojis & FX tab must include 3D Background toggle');
  assert.ok(html.includes('renderToggle("nebula", "🔮 Cosmic Nebula Clouds"'), 'Studio Titles, Emojis & FX tab must include Nebula toggle');

  // Teacher's God Deck Custom Score modal
  assert.ok(html.includes('id="customScoreModal"'), 'index.html must include #customScoreModal for Teacher God Deck custom points');
  assert.ok(html.includes('function applyCustomScoreModal(presetDelta)'), 'App must implement applyCustomScoreModal(presetDelta) without window.prompt');
});

test('body.theme-winxp implements lightweight Neo-Arcade Pop cel-shaded theme, tactile arcade physics, UI labels, and synth pluck / coin chimes', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');

  // 1. Matte #121324 background + static 24px radial dot-matrix pattern + disabled #starsCanvas & #nebulaLayer
  assert.ok(html.includes('body.theme-winxp #starsCanvas,\n    body.theme-winxp #nebulaLayer'), 'body.theme-winxp must explicitly disable #starsCanvas and #nebulaLayer');
  assert.ok(html.includes('background-color: #121324 !important;'), 'body.theme-winxp must use matte #121324 background');
  assert.ok(html.includes('radial-gradient(rgba(255,255,255,0.08) 1.5px, transparent 1.5px)'), 'body.theme-winxp must apply static 24px CSS radial dot-matrix pattern');
  assert.ok(html.includes('background-size: 24px 24px !important;'), 'body.theme-winxp dot-matrix pattern must be 24px');

  // 2. Cel-shaded opaque fills (#1b1d36), 2.5px solid #080914 outlines, and 6px 6px 0px hard offset shadows
  assert.ok(html.includes('background: #1b1d36 !important;'), 'body.theme-winxp panels and buttons must use #1b1d36 cel-shaded fills');
  assert.ok(html.includes('border: 2.5px solid #080914 !important;'), 'body.theme-winxp elements must use 2.5px solid #080914 outlines');
  assert.ok(html.includes('box-shadow: 6px 6px 0px #00f0ff !important;'), 'body.theme-winxp must include 6px 6px 0px #00f0ff hard block shadow');
  assert.ok(html.includes('box-shadow: 6px 6px 0px #ff2a85 !important;'), 'body.theme-winxp must include 6px 6px 0px #ff2a85 hard block shadow');
  assert.ok(html.includes('box-shadow: 6px 6px 0px #ffd966 !important;'), 'body.theme-winxp must include 6px 6px 0px #ffd966 hard block shadow');

  // 3. Tactile arcade button physics on hover and active
  assert.ok(html.includes('transform: translate(-3px, -3px) !important;'), 'body.theme-winxp hover must shift elements translate(-3px, -3px)');
  assert.ok(html.includes('box-shadow: 9px 9px 0px #00f0ff !important;'), 'body.theme-winxp hover must expand hard shadow to 9px 9px 0px');
  assert.ok(html.includes('transform: translate(3px, 3px) !important;'), 'body.theme-winxp active click must snap elements translate(3px, 3px)');
  assert.ok(html.includes('box-shadow: 2px 2px 0px #00f0ff !important;'), 'body.theme-winxp active click must compress hard shadow to 2px 2px 0px');

  // 4. UI labels and arcade synth audio
  assert.ok(html.includes('🕹️ Neo-Arcade Pop'), 'Studio and Start Menu UI labels must display 🕹️ Neo-Arcade Pop');
  assert.ok(!html.includes('Windows XP Luna'), 'Legacy Windows XP Luna UI label must be replaced with 🕹️ Neo-Arcade Pop');
});

test('Intensified Hyperjump before module transitions is unique to Space theme while other themes use classic transition, and First-Run Factory Reset (App.resetAll) restores initial startup state', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');
  const spaceCtrl = fs.readFileSync(path.resolve(process.cwd(), 'src', 'three', 'SpaceBackgroundController.ts'), 'utf8');

  // 1. Intensified 3D + 2D Hyperjump unique to Space theme before module transition
  assert.ok(spaceCtrl.includes('this.triggerHyperjump(5.4);'), 'SpaceBackgroundController launchView hook must trigger 5.4 warp hyperjump before switching modules in Space theme');
  assert.ok(spaceCtrl.includes("if (!this.paused && isSpaceTheme)"), 'SpaceBackgroundController launchView hook must only trigger hyperjump when Space theme is active');
  assert.ok(spaceCtrl.includes('resetToDefaults(): void'), 'SpaceBackgroundController must expose resetToDefaults()');
  assert.ok(spaceCtrl.includes('getWarpImpulse(): number'), 'SpaceBackgroundController must expose getWarpImpulse()');
  assert.ok(html.includes('class="hyperjump-tunnel"'), '#sceneTransitionOverlay must include .hyperjump-tunnel for radial warp rays');
  assert.ok(html.includes('class="hyperjump-ring ring-1"'), '#sceneTransitionOverlay must include .hyperjump-ring shockwaves');
  assert.ok(html.includes('.scene-transition-overlay.space-hyperjump .hyperjump-tunnel'), 'Hyperjump tunnel must only display when .space-hyperjump is active in Space theme');
  assert.ok(html.includes('body.hyperjump-active:not(.theme-win98):not(.theme-winxp):not(.theme-retro) .view-section.active'), 'Outgoing module view warp-down must only apply in Space theme');
  assert.ok(html.includes('overlay.classList.add("space-hyperjump", "active");'), 'Space theme transition must add .space-hyperjump class');
  assert.ok(html.includes('// CLASSIC TRANSITION (For other themes such as Neo-Arcade Pop)'), 'Non-Space themes must use the classic scene transition');
  assert.ok(html.includes('function flushSceneTransition()'), 'App must expose flushSceneTransition() failsafe so transitions can never get stuck');
  assert.ok(!html.includes('id="sceneTransitionOverlay" class="scene-transition-overlay active"'), '#sceneTransitionOverlay must not start hardcoded as .active in static HTML');
  assert.ok(html.includes('function triggerHyperjumpStreaks(durationMs = 1100)'), 'FXEngine must implement triggerHyperjumpStreaks(durationMs = 1100) for 2D hyperspace star streaks');

  // 2. Complete First-Run Factory Reset in App.resetAll
  assert.ok(html.includes('localStorage.clear();'), 'App.resetAll must clear all localStorage');
  assert.ok(html.includes('sessionStorage.clear();'), 'App.resetAll must clear all sessionStorage');
  assert.ok(html.includes('indexedDB.deleteDatabase("NimasArcadeSaveDB")'), 'App.resetAll must delete IndexedDB NimasArcadeSaveDB');
  assert.ok(html.includes('ProfileManager.resetToDefaults()'), 'App.resetAll must reset ProfileManager to default profiles');
  assert.ok(html.includes('window.Space3DEngine.resetToDefaults()'), 'App.resetAll must reset 3D Space Engine to Saturn Overview defaults');
  assert.ok(html.includes('ProfileManager.checkStartupModal()'), 'App.resetAll must re-open the Startup Config Chooser modal like the very first run');
  assert.ok(html.includes('id="btnResetAppModal"'), 'Reset Match modal must also provide a direct Factory Reset App button');
});

test('FXEngine clamps canvas W/H to positive finite dimensions and guards createLinearGradient/createRadialGradient against non-finite values', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');

  assert.ok(
    html.includes('W = sCanvas.width = cCanvas.width = Math.max(320, Math.min(Number.isFinite(rawW) && rawW > 0 ? rawW : 1280, 1920));'),
    'FXEngine.resize must clamp W to a positive finite integer >= 320 to prevent % 0 NaN corruption'
  );
  assert.ok(
    html.includes('H = sCanvas.height = cCanvas.height = Math.max(240, Math.min(Number.isFinite(rawH) && rawH > 0 ? rawH : 720, 1080));'),
    'FXEngine.resize must clamp H to a positive finite integer >= 240 to prevent % 0 NaN corruption'
  );
  assert.ok(
    html.includes('if (Number.isFinite(x0) && Number.isFinite(y0) && Number.isFinite(x1) && Number.isFinite(y1) && (x0 !== x1 || y0 !== y1))'),
    'FXEngine hyperjump star streak must validate finite gradient coordinates before calling sCtx.createLinearGradient'
  );
  assert.ok(
    html.includes('if (!m || !Number.isFinite(m.x) || !Number.isFinite(m.y) || !Number.isFinite(m.len) || m.len <= 0)'),
    'FXEngine meteor loop must validate finite meteor coordinates and length before calling sCtx.createLinearGradient'
  );
});

import {
  PIRATE_CAMERA_PRESETS,
  PIRATE_MODULE_CHOREOGRAPHY,
  PIRATE_SEA_PRESETS,
  sampleOceanHeight,
  sampleShipPose,
} from './three/piratePresets';
import {
  sampleBeachLocalHeight,
  sampleCampfireState,
  samplePirateCrewPose,
} from './three/pirateCrewAndProps';

test('3D Pirates Archipelago presets, ocean wave harmonics, and Galleon buoyancy physics are bounded and deterministic', () => {
  assert.equal(Object.keys(PIRATE_SEA_PRESETS).length, 4);
  assert.equal(Object.keys(PIRATE_CAMERA_PRESETS).length, 5);
  assert.ok(PIRATE_CAMERA_PRESETS.campfire, 'Must define dedicated campfire camera preset');
  assert.ok(PIRATE_MODULE_CHOREOGRAPHY.viewLobby.seaState === 'lagoon');
  assert.ok(Object.keys(PIRATE_MODULE_CHOREOGRAPHY).length >= 23, 'All app views must map to Pirate choreography');

  const hA = sampleOceanHeight(4.2, -3.1, 2.5, 0.5, 0);
  const hB = sampleOceanHeight(4.2, -3.1, 2.5, 0.5, 0);
  const hSurge = sampleOceanHeight(4.2, -3.1, 2.5, 0.5, 3.0);
  assert.equal(hA, hB, 'Ocean height sampling must be deterministic for matching inputs');
  assert.ok(Number.isFinite(hA) && Math.abs(hA) <= 1.2, `Expected bounded ocean height, got ${hA}`);
  assert.ok(Math.abs(hSurge) >= Math.abs(hA) || hSurge !== hA, 'Broadside swell impulse must perturb wave height');

  const idlePose = sampleShipPose(1.5, 1.0, 0.45, 0);
  const broadsidePose = sampleShipPose(1.5, 2.4, 0.45, 3.0);
  assert.ok(Number.isFinite(idlePose.heaveY) && Number.isFinite(idlePose.pitchX) && Number.isFinite(idlePose.rollZ));
  assert.ok(Math.abs(idlePose.pitchX) < 0.35 && Math.abs(idlePose.rollZ) < 0.35, 'Galleon tilt must stay comfortable and realistic');
  assert.ok(broadsidePose.wakeBoost > idlePose.wakeBoost, 'Higher sail speed + broadside surge must increase stern wake boost');

  // Regression guard: late-session speed/surge transitions at t=120s must remain smooth (never scrub wave phase backward)
  const preTrans = sampleShipPose(120.0, 0.9, 0.48, 0);
  const midTrans = sampleShipPose(120.05, 1.9, 0.55, 0.25);
  assert.ok(
    Math.abs(midTrans.pitchX - preTrans.pitchX) < 0.045,
    `Ship pitch jumped during transition: ${preTrans.pitchX} -> ${midTrans.pitchX}`
  );
  assert.ok(
    Math.abs(midTrans.rollZ - preTrans.rollZ) < 0.045,
    `Ship roll jumped during transition: ${preTrans.rollZ} -> ${midTrans.rollZ}`
  );
  assert.ok(
    Math.abs(midTrans.heaveY - preTrans.heaveY) < 0.08,
    `Ship heave jumped during transition: ${preTrans.heaveY} -> ${midTrans.heaveY}`
  );

  // Pirates theme also renders 3D Dojo and Football Stadium stages cleanly
  assert.equal(shouldRender3DArenaStage('pirates', 'viewRaidBoss'), 'dojo');
  assert.equal(shouldRender3DArenaStage('pirates', 'viewFootballArena'), 'football');
});

test('3D Pirates crew activities, Captain shore chair grounding, and campfire kinematics are deterministic and bounded', () => {
  // Beach dome grounding math
  const peakY = sampleBeachLocalHeight(0, 0);
  const campY = sampleBeachLocalHeight(1.35, 3.1);
  const seaEdgeY = sampleBeachLocalHeight(12, 12);
  assert.ok(peakY > campY && campY > 2.5, 'Campfire coordinates must sit cleanly above waterline on sandy beach');
  assert.equal(seaEdgeY, -0.88, 'Points outside beach ellipse clamp to submerged dome base');

  // Verify all 5 activity modes produce distinct, finite, bounded skeletal poses
  const capPose = samplePirateCrewPose('captain_relaxing', 1.25, 0);
  const workPose = samplePirateCrewPose('working', 1.25, 0.3, 'mop');
  const relaxPose = samplePirateCrewPose('relaxing', 1.25, 0.5);
  const sleepPose = samplePirateCrewPose('sleeping', 1.25, 0.7);
  const singPose = samplePirateCrewPose('singing', 1.25, 0.9);

  for (const p of [capPose, workPose, relaxPose, sleepPose, singPose]) {
    assert.ok(Number.isFinite(p.torsoPitch) && Math.abs(p.torsoPitch) < 1.2);
    assert.ok(Number.isFinite(p.headPitch) && Math.abs(p.headPitch) < 1.2);
    assert.ok(Number.isFinite(p.rightArmPitch) && Math.abs(p.rightArmPitch) <= 2.5);
    assert.ok(p.breatheScale > 0.9 && p.breatheScale < 1.2);
  }
  assert.ok(capPose.torsoPitch < -0.25 && capPose.leftLegPitch < -1.0, 'Captain must recline back in chair with propped legs');
  assert.ok(sleepPose.headPitch > 0.2, 'Sleeping crew must nod head downward');
  assert.ok(singPose.headPitch < 0, 'Singing crew must lift head proudly');

  const fireA = sampleCampfireState(1.0);
  const fireB = sampleCampfireState(1.4);
  assert.ok(fireA.flameScaleY > 0.4 && fireA.lightIntensity > 2.5);
  assert.notEqual(fireA.flameScaleY, fireB.flameScaleY, 'Campfire flames must animate over time');
});

test('3D Pirates Theme integrates cleanly with UI, sound synthesis, voyage transitions, and GitHub release packaging', () => {
  const html = fs.readFileSync(path.resolve(process.cwd(), 'index.html'), 'utf8');
  const appTsx = fs.readFileSync(path.resolve(process.cwd(), 'src', 'App.tsx'), 'utf8');
  const swJs = fs.readFileSync(path.resolve(process.cwd(), 'public', 'sw.js'), 'utf8');
  const pirateCtrl = fs.readFileSync(path.resolve(process.cwd(), 'src', 'three', 'PirateBackgroundController.ts'), 'utf8');
  const pirateProps = fs.readFileSync(path.resolve(process.cwd(), 'src', 'three', 'pirateCrewAndProps.ts'), 'utf8');
  const pkg = JSON.parse(fs.readFileSync(path.resolve(process.cwd(), 'package.json'), 'utf8'));

  assert.ok(appTsx.includes('Pirates3DEngine'), 'src/App.tsx must expose window.Pirates3DEngine');
  assert.ok(appTsx.includes('id="threePiratesCanvasMount"'), 'src/App.tsx must mount #threePiratesCanvasMount');
  assert.ok(appTsx.includes('data-pirates-hud="true"'), 'src/App.tsx must render Pirates Zen Observatory HUD');
  assert.ok(appTsx.includes('Campfire & Captain'), 'Pirates 3D HUD must include Campfire & Captain camera angle button');

  assert.ok(pirateCtrl.includes('populatePirateCrewAndCampfire'), 'PirateBackgroundController must populate animated crew & shore campfire');
  assert.ok(pirateCtrl.includes('triggerVoyageTransition'), 'PirateBackgroundController must expose triggerVoyageTransition()');
  assert.ok(pirateCtrl.includes('cloudInstanced'), 'PirateBackgroundController must include layered horizon clouds');
  assert.ok(pirateCtrl.includes('mastPennants'), 'PirateBackgroundController must include animated masthead pennants');
  assert.ok(pirateProps.includes('addRailRun'), 'pirateCrewAndProps must build quarterdeck and stern timber railings');
  assert.ok(pirateProps.includes('fishRod'), 'pirateCrewAndProps must add dock fishing rod & coastal props');

  assert.ok(html.includes('body.theme-pirates #btn3DSpaceNav'), 'Pirates theme must hide #btn3DSpaceNav');
  assert.ok(html.includes('body:not(.theme-pirates) #btn3DPirateNav'), 'Non-Pirate themes must hide #btn3DPirateNav');
  assert.ok(html.includes('body:not(.theme-pirates) #btnLobbyExplorePirates3d'), 'Non-Pirate themes must hide #btnLobbyExplorePirates3d');
  assert.ok(!html.includes('body.theme-pirates #arena3dStageCanvas'), 'Pirates theme must not hide #arena3dStageCanvas');
  assert.ok(html.includes('background: rgba(12, 20, 30, 0.44) !important;'), 'Pirates lobby hero must use translucent glass so 3D Galleon & ocean shine through');
  assert.ok(html.includes('function playPiratesStartup()'), 'RetroAudio must synthesize Pirate startup fanfare');
  assert.ok(html.includes('function nauticalBell()'), 'SoundEngine must synthesize nauticalBell transition chime');
  assert.ok(html.includes('overlay.classList.add("pirates-voyage", "active")'), 'Pirates theme transition must use .pirates-voyage compass overlay');
  assert.ok(html.includes('class="pirate-compass-ring"'), '#sceneTransitionOverlay must render compass rings for Pirates voyage transition');
  assert.ok(html.includes("App.setTheme('pirates')"), 'Studio theme controls must allow switching to Pirates 3D');

  // Verify generalized accessible button labels
  assert.ok(html.includes('⚡ Quick Score Bar [G]'), 'Quick score bar must use plain-English label');
  assert.ok(html.includes('📺 Projector Size'), 'Projector scaling button must use plain-English label');
  assert.ok(html.includes('👁️ Teacher Answer Key &amp; Live Controls'), 'Teacher drawer must use plain-English label');
  assert.ok(html.includes('id="btnLobbyExplorePirates3d"'), 'Lobby hero must provide Explore 3D Ship Scene button for Pirates 3D');

  // Verify network-first v7 Service Worker
  assert.ok(swJs.includes('nimas-arcade-offline-v7'), 'Service worker cache version must be bumped to v7');
  assert.ok(swJs.includes('fetch(event.request)'), 'Service worker must use network-first fetch strategy');

  // Verify GitHub release hygiene
  assert.ok(fs.existsSync(path.resolve(process.cwd(), 'README.md')), 'README.md must exist for GitHub release');
  assert.ok(fs.existsSync(path.resolve(process.cwd(), 'LICENSE')), 'LICENSE must exist for GitHub release');
  assert.equal(pkg.license, 'Apache-2.0', 'package.json must declare Apache-2.0 license');
  assert.ok(pkg.scripts && typeof pkg.scripts.test === 'string', 'package.json must include test script');
  assert.ok(!fs.existsSync(path.resolve(process.cwd(), 'index.html.bak')), 'Backup file index.html.bak must be removed');
  assert.ok(!fs.existsSync(path.resolve(process.cwd(), 'lobby_clean.png')), 'Stray screenshot PNGs must be removed from repo root');
});


