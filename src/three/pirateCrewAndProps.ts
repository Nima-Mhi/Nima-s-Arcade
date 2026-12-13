/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import * as THREE from 'three';

export type PirateActivity =
  | 'working'
  | 'relaxing'
  | 'sleeping'
  | 'singing'
  | 'captain_relaxing';

export type PirateWorkVariant = 'wheel' | 'spyglass' | 'mop' | 'haul' | 'chest';

export interface PirateCrewPose {
  bobY: number;
  torsoPitch: number;
  torsoRoll: number;
  torsoYaw: number;
  headPitch: number;
  headYaw: number;
  headRoll: number;
  leftArmPitch: number;
  leftArmRoll: number;
  rightArmPitch: number;
  rightArmRoll: number;
  leftLegPitch: number;
  rightLegPitch: number;
  propSwing: number;
  breatheScale: number;
}

export interface CampfireVisualState {
  flameScaleY: number;
  innerScaleY: number;
  swayX: number;
  swayZ: number;
  lightIntensity: number;
}

/**
 * Exact beach dome surface height inside Treasure Cove local coordinates.
 * Matches SphereGeometry(7.2) scaled (1.48, 0.58, 1.24) at local y = -0.88.
 */
export function sampleBeachLocalHeight(lx: number, lz: number): number {
  const rx = 7.2 * 1.48;
  const rz = 7.2 * 1.24;
  const ry = 7.2 * 0.58;
  const r2 = (lx * lx) / (rx * rx) + (lz * lz) / (rz * rz);
  if (r2 >= 1) return -0.88;
  return -0.88 + ry * Math.sqrt(Math.max(0, 1 - r2));
}

/**
 * Computes bounded skeletal joint angles for each pirate crew activity.
 */
export function samplePirateCrewPose(
  activity: PirateActivity,
  time: number,
  phase = 0,
  workVariant: PirateWorkVariant = 'mop'
): PirateCrewPose {
  const t = time + phase;

  if (activity === 'captain_relaxing') {
    const sipWave = Math.max(0, Math.sin(t * 0.72));
    const sipLift = Math.pow(sipWave, 5); // calm occasional sip raise
    return {
      bobY: Math.sin(t * 1.4) * 0.012,
      torsoPitch: -0.34 + Math.sin(t * 0.9) * 0.025, // reclined comfortably in wooden chair
      torsoRoll: Math.sin(t * 0.65) * 0.025,
      torsoYaw: Math.sin(t * 0.45) * 0.06,
      headPitch: 0.08 + Math.sin(t * 1.1) * 0.045 - sipLift * 0.14,
      headYaw: Math.sin(t * 0.52) * 0.18,
      headRoll: Math.sin(t * 0.85) * 0.04,
      leftArmPitch: -0.78 + Math.sin(t * 0.9) * 0.04, // resting along armrest
      leftArmRoll: 0.16,
      rightArmPitch: -0.86 - sipLift * 0.62, // raises mug toward mouth calmly
      rightArmRoll: -0.14 - sipLift * 0.12,
      leftLegPitch: -1.18 + Math.sin(t * 1.6) * 0.04, // legs outstretched toward footrest
      rightLegPitch: -1.24 - Math.sin(t * 1.6) * 0.04,
      propSwing: Math.sin(t * 1.2) * 0.04,
      breatheScale: 1 + Math.sin(t * 1.6) * 0.035,
    };
  }

  if (activity === 'sleeping') {
    const breath = Math.sin(t * 1.35);
    return {
      bobY: breath * 0.01,
      torsoPitch: -0.16 + breath * 0.03, // slumped resting against crate/palm
      torsoRoll: Math.sin(t * 0.55) * 0.03,
      torsoYaw: 0,
      headPitch: 0.34 + Math.sin(t * 1.35 + 0.4) * 0.09, // head nodding peacefully
      headYaw: Math.sin(t * 0.4) * 0.08,
      headRoll: 0.14 + Math.sin(t * 0.68) * 0.06,
      leftArmPitch: -0.68 + breath * 0.025,
      leftArmRoll: -0.24,
      rightArmPitch: -0.66 + breath * 0.025,
      rightArmRoll: 0.24,
      leftLegPitch: -1.32, // seated legs outstretched
      rightLegPitch: -1.28,
      propSwing: 0,
      breatheScale: 1 + breath * 0.055,
    };
  }

  if (activity === 'singing') {
    const beat = t * 3.8;
    const cheer = Math.max(0, Math.sin(t * 1.25));
    const sway = Math.sin(beat * 0.5);
    return {
      bobY: Math.abs(Math.sin(beat)) * 0.045,
      torsoPitch: -0.06 + Math.sin(beat) * 0.05,
      torsoRoll: sway * 0.14,
      torsoYaw: sway * 0.18,
      headPitch: -0.18 + Math.sin(beat * 1.5) * 0.09, // chin up belting sea shanty
      headYaw: Math.sin(beat * 0.5) * 0.22,
      headRoll: sway * 0.12,
      leftArmPitch: -1.15 - Math.sin(beat) * 0.28, // accordion / swaying arm
      leftArmRoll: 0.22 + sway * 0.12,
      rightArmPitch: -1.42 - cheer * 0.52 + Math.cos(beat) * 0.24, // mug raised on chorus
      rightArmRoll: -0.2 - sway * 0.14,
      leftLegPitch: Math.sin(beat * 0.5) * 0.1,
      rightLegPitch: -Math.sin(beat * 0.5) * 0.1,
      propSwing: Math.sin(beat * 2.0) * 0.18,
      breatheScale: 1 + Math.abs(Math.sin(beat)) * 0.045,
    };
  }

  if (activity === 'relaxing') {
    const breeze = t * 1.8;
    return {
      bobY: Math.sin(breeze) * 0.015,
      torsoPitch: -0.22 + Math.sin(breeze * 0.6) * 0.04,
      torsoRoll: Math.sin(breeze * 0.5) * 0.04,
      torsoYaw: Math.sin(breeze * 0.45) * 0.12,
      headPitch: Math.sin(breeze * 0.8) * 0.06,
      headYaw: Math.sin(breeze * 0.55) * 0.24, // looking out over water & ship
      headRoll: Math.sin(breeze * 0.7) * 0.05,
      leftArmPitch: 0.22, // braced back gently on pier planks
      leftArmRoll: 0.24,
      rightArmPitch: -0.64 + Math.sin(breeze * 0.9) * 0.12, // relaxed arm / mug
      rightArmRoll: -0.18,
      leftLegPitch: -1.45 + Math.sin(breeze * 1.5) * 0.18, // dangling feet kicking casually over dock
      rightLegPitch: -1.45 - Math.sin(breeze * 1.5) * 0.18,
      propSwing: Math.sin(breeze) * 0.08,
      breatheScale: 1 + Math.sin(breeze) * 0.028,
    };
  }

  // activity === 'working'
  if (workVariant === 'wheel') {
    const turn = Math.sin(t * 1.9);
    return {
      bobY: Math.abs(Math.sin(t * 2.4)) * 0.015,
      torsoPitch: 0.12 + Math.sin(t * 1.9) * 0.04,
      torsoRoll: turn * 0.08,
      torsoYaw: turn * 0.12,
      headPitch: -0.05,
      headYaw: Math.sin(t * 0.85) * 0.22,
      headRoll: 0,
      leftArmPitch: -1.25 + turn * 0.26,
      leftArmRoll: 0.16,
      rightArmPitch: -1.25 - turn * 0.26,
      rightArmRoll: -0.16,
      leftLegPitch: 0.12,
      rightLegPitch: -0.12,
      propSwing: turn * 0.65,
      breatheScale: 1 + Math.sin(t * 2.2) * 0.025,
    };
  }

  if (workVariant === 'spyglass') {
    const scan = Math.sin(t * 0.95);
    return {
      bobY: Math.sin(t * 1.6) * 0.015,
      torsoPitch: 0.06,
      torsoRoll: scan * 0.05,
      torsoYaw: scan * 0.42, // sweeping crow's nest lookout
      headPitch: -0.08 + Math.sin(t * 1.4) * 0.04,
      headYaw: scan * 0.25,
      headRoll: 0,
      leftArmPitch: -0.45,
      leftArmRoll: 0.22,
      rightArmPitch: -1.68 + Math.sin(t * 1.4) * 0.06, // spyglass raised to eye
      rightArmRoll: -0.18,
      leftLegPitch: 0.05,
      rightLegPitch: -0.05,
      propSwing: scan * 0.15,
      breatheScale: 1 + Math.sin(t * 2.0) * 0.025,
    };
  }

  if (workVariant === 'haul') {
    const heave = Math.sin(t * 3.1);
    return {
      bobY: Math.abs(heave) * 0.03,
      torsoPitch: -0.14 + heave * 0.22, // leaning back into rope heave-ho
      torsoRoll: Math.cos(t * 1.55) * 0.06,
      torsoYaw: heave * 0.08,
      headPitch: -0.16 + heave * 0.12,
      headYaw: 0.06,
      headRoll: 0,
      leftArmPitch: -1.65 + heave * 0.45,
      leftArmRoll: 0.12,
      rightArmPitch: -1.35 - heave * 0.45,
      rightArmRoll: -0.12,
      leftLegPitch: 0.24 - heave * 0.12,
      rightLegPitch: -0.22 + heave * 0.12,
      propSwing: heave * 0.22,
      breatheScale: 1 + Math.abs(heave) * 0.035,
    };
  }

  // 'mop' or 'chest' swabbing/loading work cycle
  const scrub = Math.sin(t * 3.2);
  return {
    bobY: Math.abs(scrub) * 0.028,
    torsoPitch: 0.24 + Math.sin(t * 6.4) * 0.06,
    torsoRoll: scrub * 0.12,
    torsoYaw: scrub * 0.28,
    headPitch: 0.2 + Math.sin(t * 3.2) * 0.06,
    headYaw: scrub * 0.16,
    headRoll: 0,
    leftArmPitch: -0.95 + scrub * 0.34,
    leftArmRoll: 0.14,
    rightArmPitch: -1.12 - scrub * 0.34,
    rightArmRoll: -0.14,
    leftLegPitch: scrub * 0.18,
    rightLegPitch: -scrub * 0.18,
    propSwing: scrub * 0.42,
    breatheScale: 1 + Math.abs(scrub) * 0.03,
  };
}

/**
 * Computes multi-harmonic campfire flicker & flame sway.
 */
export function sampleCampfireState(time: number): CampfireVisualState {
  const f1 = Math.sin(time * 9.5);
  const f2 = Math.cos(time * 14.2);
  const f3 = Math.sin(time * 21.7);
  const pulse = 0.5 + 0.25 * f1 + 0.15 * f2 + 0.1 * f3;
  return {
    flameScaleY: 0.85 + pulse * 0.42,
    innerScaleY: 0.78 + pulse * 0.48,
    swayX: Math.sin(time * 6.3) * 0.08,
    swayZ: Math.cos(time * 7.1) * 0.08,
    lightIntensity: 4.2 + pulse * 1.9,
  };
}

function createParticleGlyphTexture(glyph: string, fill: string, glow: string): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 64;
  canvas.height = 64;
  const ctx = canvas.getContext('2d')!;
  ctx.clearRect(0, 0, 64, 64);

  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = 'bold 42px system-ui, sans-serif';
  ctx.shadowColor = glow;
  ctx.shadowBlur = 10;
  ctx.lineWidth = 5;
  ctx.strokeStyle = 'rgba(12, 18, 28, 0.85)';
  ctx.strokeText(glyph, 32, 34);
  ctx.fillStyle = fill;
  ctx.fillText(glyph, 32, 34);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createEmberSparkTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 32;
  canvas.height = 32;
  const ctx = canvas.getContext('2d')!;
  const grad = ctx.createRadialGradient(16, 16, 1, 16, 16, 15);
  grad.addColorStop(0, 'rgba(255, 250, 210, 1)');
  grad.addColorStop(0.45, 'rgba(255, 145, 35, 0.85)');
  grad.addColorStop(1, 'rgba(255, 65, 0, 0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 32, 32);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export interface AnimatedPirateActor {
  root: THREE.Group;
  bodyGroup: THREE.Group;
  torsoPivot: THREE.Group;
  headPivot: THREE.Group;
  leftArmPivot: THREE.Group;
  rightArmPivot: THREE.Group;
  leftLegPivot: THREE.Group;
  rightLegPivot: THREE.Group;
  propPivot?: THREE.Group;
  floatingSprites: { sprite: THREE.Sprite; offsetPhase: number }[];
  activity: PirateActivity;
  workVariant: PirateWorkVariant;
  phase: number;
  baseY: number;
}

export interface PirateCrewSpec {
  id: string;
  location: 'ship' | 'shore';
  activity: PirateActivity;
  workVariant?: PirateWorkVariant;
  x: number;
  y: number;
  z: number;
  rotY: number;
  phase: number;
  shirtHex: number;
  vestHex: number;
  bandanaHex: number;
  skinHex: number;
  hatStyle: 'tricorne' | 'bandana' | 'beanie';
  prop: 'none' | 'mop' | 'spyglass' | 'mug' | 'concertina' | 'rope' | 'coinbag';
  hasBeard?: boolean;
  pegLeg?: boolean;
  scale?: number;
}

export interface CampfireRig {
  group: THREE.Group;
  outerFlame: THREE.Mesh;
  sideFlameL: THREE.Mesh;
  sideFlameR: THREE.Mesh;
  innerFlame: THREE.Mesh;
  campfireLight: THREE.PointLight;
  sparks: { mesh: THREE.Sprite; radius: number; speed: number; phase: number }[];
}

export interface PirateRigSystem {
  actors: AnimatedPirateActor[];
  campfire: CampfireRig;
  wheelGroup: THREE.Group | null;
  dispose: () => void;
}

/**
 * Shared reusable material/geometry factory for crisp performance across GPU and SwiftShader.
 */
export function populatePirateCrewAndCampfire(options: {
  galleonRoot: THREE.Group;
  coveGroup: THREE.Group;
  oakTex: THREE.CanvasTexture;
  isSoftwareGl: boolean;
  wheelMeshToSpin?: THREE.Object3D;
}): PirateRigSystem {
  const { galleonRoot, coveGroup, oakTex, isSoftwareGl } = options;

  const disposableGeos: THREE.BufferGeometry[] = [];
  const disposableMats: THREE.Material[] = [];
  const disposableTexs: THREE.Texture[] = [];

  const trackGeo = <T extends THREE.BufferGeometry>(g: T): T => {
    disposableGeos.push(g);
    return g;
  };
  const trackMat = <T extends THREE.Material>(m: T): T => {
    disposableMats.push(m);
    return m;
  };

  // Shared wood, metal, leather & cloth materials
  const oakMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0xffffff, map: oakTex, roughness: 0.76, metalness: 0.06 })
  );
  const darkWoodMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0x3b2212, roughness: 0.84, metalness: 0.04 })
  );
  const warmTimberMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0x8d5730, roughness: 0.72, metalness: 0.05 })
  );
  const leatherMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0x241710, roughness: 0.68, metalness: 0.12 })
  );
  const pantsMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0x262f3d, roughness: 0.86, metalness: 0.04 })
  );
  const brassMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0xf4c44e, roughness: 0.24, metalness: 0.86 })
  );
  const ironMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0x282d35, roughness: 0.4, metalness: 0.78 })
  );
  const ropeMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0xb79969, roughness: 0.92, metalness: 0.02 })
  );
  const stoneMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0x5c5852, roughness: 0.92, flatShading: true })
  );
  const coalMat = trackMat(
    new THREE.MeshStandardMaterial({
      color: 0x2b1208,
      emissive: 0xff4500,
      emissiveIntensity: 1.45,
      roughness: 0.85,
    })
  );
  const captainCoatMat = trackMat(
    new THREE.MeshStandardMaterial({ color: 0x991b22, roughness: 0.62, metalness: 0.1 })
  );

  // Particle glyph textures
  const noteTex = createParticleGlyphTexture('♪', '#fde047', 'rgba(245, 158, 11, 0.9)');
  const sleepTex = createParticleGlyphTexture('Z', '#bae6fd', 'rgba(56, 189, 248, 0.85)');
  const sparkTex = createEmberSparkTexture();
  disposableTexs.push(noteTex, sleepTex, sparkTex);

  const noteSpriteMat = trackMat(
    new THREE.SpriteMaterial({ map: noteTex, transparent: true, opacity: 0.9, depthWrite: false })
  );
  const sleepSpriteMat = trackMat(
    new THREE.SpriteMaterial({ map: sleepTex, transparent: true, opacity: 0.88, depthWrite: false })
  );
  const sparkSpriteMat = trackMat(
    new THREE.SpriteMaterial({
      map: sparkTex,
      transparent: true,
      opacity: 0.92,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    })
  );

  // Shared body part geometries (all bottom-pivot / joint-pivot oriented)
  const headGeo = trackGeo(new THREE.SphereGeometry(0.19, 12, 10));
  const torsoGeo = trackGeo(new THREE.CylinderGeometry(0.18, 0.16, 0.44, 10));
  const beltGeo = trackGeo(new THREE.CylinderGeometry(0.175, 0.175, 0.08, 10));
  const armGeo = trackGeo(new THREE.CylinderGeometry(0.055, 0.048, 0.36, 8));
  const handGeo = trackGeo(new THREE.SphereGeometry(0.055, 8, 6));
  const legGeo = trackGeo(new THREE.CylinderGeometry(0.068, 0.056, 0.4, 8));
  const bootGeo = trackGeo(new THREE.BoxGeometry(0.11, 0.1, 0.17));
  const brimGeo = trackGeo(new THREE.CylinderGeometry(0.32, 0.34, 0.05, 6));
  const crownGeo = trackGeo(new THREE.CylinderGeometry(0.16, 0.2, 0.16, 8));

  // ------------------------------------------------------------------
  // 1. GALLEON DECK & RIGGING DETAILS (Inside galleonRoot)
  // ------------------------------------------------------------------
  const detailGroup = new THREE.Group();

  // Taut Mast Stays & Shrouds (from masts down to gunwale sides & bowsprit)
  const addRopeSegment = (p1: THREE.Vector3, p2: THREE.Vector3, radius = 0.022, mat = ropeMat) => {
    const dir = new THREE.Vector3().subVectors(p2, p1);
    const len = dir.length();
    if (len < 0.05) return;
    const cyl = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(radius, radius, len, 6)), mat);
    cyl.position.addVectors(p1, p2).multiplyScalar(0.5);
    cyl.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
    detailGroup.add(cyl);
  };

  // Shrouds + Horizontal Rope Ratlines on Mainmast (z=0), Foremast (z=-2.9), Mizzen (z=3.4)
  for (const side of [-1, 1]) {
    const mainTop = new THREE.Vector3(0, 7.2, 0);
    const mainF = new THREE.Vector3(side * 1.95, 1.8, -0.42);
    const mainA = new THREE.Vector3(side * 1.95, 1.8, 0.42);
    addRopeSegment(mainTop, mainF);
    addRopeSegment(mainTop, mainA);
    // Ratline rungs between mainmast shrouds
    for (let rung = 1; rung <= 6; rung++) {
      const f = rung / 7.5;
      const pF = new THREE.Vector3().lerpVectors(mainF, mainTop, f);
      const pA = new THREE.Vector3().lerpVectors(mainA, mainTop, f);
      addRopeSegment(pF, pA, 0.013, ropeMat);
    }

    const foreTop = new THREE.Vector3(0, 6.2, -2.9);
    const foreF = new THREE.Vector3(side * 1.65, 1.85, -3.22);
    const foreA = new THREE.Vector3(side * 1.65, 1.85, -2.52);
    addRopeSegment(foreTop, foreF);
    addRopeSegment(foreTop, foreA);
    for (let rung = 1; rung <= 5; rung++) {
      const f = rung / 6.5;
      const pF = new THREE.Vector3().lerpVectors(foreF, foreTop, f);
      const pA = new THREE.Vector3().lerpVectors(foreA, foreTop, f);
      addRopeSegment(pF, pA, 0.012, ropeMat);
    }

    addRopeSegment(new THREE.Vector3(0, 6.8, 3.4), new THREE.Vector3(side * 1.65, 3.05, 3.6));
  }
  // Forestay from Foremast to Bowsprit tip + Topmast stays
  addRopeSegment(new THREE.Vector3(0, 7.6, -2.9), new THREE.Vector3(0, 3.6, -7.8));
  addRopeSegment(new THREE.Vector3(0, 9.6, 0), new THREE.Vector3(0, 7.6, -2.9));
  addRopeSegment(new THREE.Vector3(0, 8.6, 3.4), new THREE.Vector3(0, 9.6, 0));

  // Hanging Bow Anchor on Starboard Bow (+X)
  const anchorGroup = new THREE.Group();
  anchorGroup.position.set(1.92, 1.38, -3.6);
  anchorGroup.rotation.z = 0.14;
  const shank = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.04, 0.04, 0.95, 8)), ironMat);
  const stock = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.1, 0.1, 0.66)), darkWoodMat);
  stock.position.y = 0.35;
  const fluke = new THREE.Mesh(trackGeo(new THREE.TorusGeometry(0.28, 0.045, 6, 12, Math.PI)), ironMat);
  fluke.position.y = -0.35;
  fluke.rotation.z = Math.PI;
  anchorGroup.add(shank, stock, fluke);
  detailGroup.add(anchorGroup);

  // Wooden Capstan & Coiled Rope on Main Deck (center-forward)
  const capstan = new THREE.Group();
  capstan.position.set(0, 1.72, -1.35);
  const capDrum = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.24, 0.32, 0.62, 10)), oakMat);
  capDrum.position.y = 0.31;
  const capTop = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.35, 0.35, 0.12, 10)), brassMat);
  capTop.position.y = 0.64;
  const barA = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.03, 0.03, 1.28, 6)), darkWoodMat);
  barA.rotation.z = Math.PI / 2;
  barA.position.y = 0.56;
  const barB = barA.clone();
  barB.rotation.y = Math.PI / 2;
  capstan.add(capDrum, capTop, barA, barB);
  detailGroup.add(capstan);

  // Brass Ship's Bell on Quarterdeck Belfry
  const belfry = new THREE.Group();
  belfry.position.set(-1.05, 3.06, 2.25);
  const postL = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.04, 0.05, 0.85, 6)), darkWoodMat);
  postL.position.set(-0.22, 0.42, 0);
  const postR = postL.clone();
  postR.position.x = 0.22;
  const cross = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.56, 0.08, 0.1)), darkWoodMat);
  cross.position.y = 0.84;
  const bell = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.06, 0.15, 0.24, 10)), brassMat);
  bell.position.y = 0.66;
  belfry.add(postL, postR, cross, bell);
  detailGroup.add(belfry);

  // Stacked Deck Cargo Crates, Rum Barrels & Pyramid Cannonballs
  const createDeckCrate = (x: number, y: number, z: number, s = 0.52) => {
    const crate = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(s, s * 0.88, s)), oakMat);
    crate.position.set(x, y + s * 0.44, z);
    crate.castShadow = !isSoftwareGl;
    detailGroup.add(crate);
  };
  createDeckCrate(1.25, 1.72, 1.2, 0.58);
  createDeckCrate(1.32, 2.22, 1.15, 0.42);
  createDeckCrate(-1.32, 1.72, 1.1, 0.52);

  // Cannonball pyramid next to starboard mid-deck cannon
  const ballGeo = trackGeo(new THREE.SphereGeometry(0.085, 8, 6));
  const ballPositions: [number, number, number][] = [
    [1.45, 1.8, -0.2], [1.62, 1.8, -0.2], [1.53, 1.8, -0.35], [1.53, 1.94, -0.25],
    [-1.45, 1.8, 0.2], [-1.62, 1.8, 0.2], [-1.53, 1.8, 0.35], [-1.53, 1.94, 0.25],
  ];
  ballPositions.forEach(([bx, by, bz]) => {
    const b = new THREE.Mesh(ballGeo, ironMat);
    b.position.set(bx, by, bz);
    detailGroup.add(b);
  });

  // Ship's Wheel Spokes inside helm rim (quarterdeck)
  const wheelSpokesGroup = new THREE.Group();
  wheelSpokesGroup.position.set(0, 3.55, 2.55);
  for (let s = 0; s < 4; s++) {
    const spoke = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.028, 0.028, 1.06, 6)), warmTimberMat);
    spoke.rotation.z = (s * Math.PI) / 4;
    wheelSpokesGroup.add(spoke);
  }
  detailGroup.add(wheelSpokesGroup);

  // Brass Ship's Binnacle & Compass Hood right in front of the Ship's Wheel
  const binnacle = new THREE.Group();
  binnacle.position.set(0, 3.06, 2.18);
  const binStand = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.11, 0.14, 0.62, 8)), darkWoodMat);
  binStand.position.y = 0.31;
  const binHood = new THREE.Mesh(trackGeo(new THREE.SphereGeometry(0.14, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.6)), brassMat);
  binHood.position.y = 0.64;
  const binDial = new THREE.Mesh(
    trackGeo(new THREE.CircleGeometry(0.09, 10)),
    trackMat(new THREE.MeshBasicMaterial({ color: 0xfef08a }))
  );
  binDial.rotation.x = -Math.PI / 2.6;
  binDial.position.set(0, 0.66, 0.06);
  binnacle.add(binStand, binHood, binDial);
  detailGroup.add(binnacle);

  // Quarterdeck & Main Gunwale Turned Timber Railings (leaves center boarding stair open)
  const addRailRun = (x1: number, z1: number, x2: number, z2: number, yBase: number, posts: number) => {
    const p1 = new THREE.Vector3(x1, yBase + 0.36, z1);
    const p2 = new THREE.Vector3(x2, yBase + 0.36, z2);
    addRopeSegment(p1, p2, 0.032, warmTimberMat);
    for (let i = 0; i <= posts; i++) {
      const f = i / Math.max(1, posts);
      const post = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.025, 0.03, 0.36, 6)), darkWoodMat);
      post.position.set(x1 + (x2 - x1) * f, yBase + 0.18, z1 + (z2 - z1) * f);
      detailGroup.add(post);
    }
  };
  addRailRun(-1.62, 1.85, -0.45, 1.85, 3.06, 2);
  addRailRun(0.45, 1.85, 1.62, 1.85, 3.06, 2);
  addRailRun(-1.62, 1.85, -1.62, 4.95, 3.06, 4);
  addRailRun(1.62, 1.85, 1.62, 4.95, 3.06, 4);
  addRailRun(-1.62, 4.95, 1.62, 4.95, 3.06, 4);

  // Coiled Deck Hawsers (Rope Coils) & Rum Barrel beside Capstan
  const ropeCoilGeo = trackGeo(new THREE.TorusGeometry(0.18, 0.045, 6, 14));
  for (const [rx, ry, rz] of [
    [-0.58, 1.76, -1.2],
    [-0.58, 1.82, -1.2],
    [0.72, 3.1, 2.28],
    [1.1, 1.76, -2.05],
  ]) {
    const coil = new THREE.Mesh(ropeCoilGeo, ropeMat);
    coil.rotation.x = Math.PI / 2;
    coil.position.set(rx, ry, rz);
    detailGroup.add(coil);
  }

  // Lashed Ship's Jolly Boat / Spare Skiff on Fore-Port Deck Chocks
  const deckSkiff = new THREE.Group();
  deckSkiff.position.set(-0.98, 1.76, -2.25);
  deckSkiff.rotation.y = 0.08;
  const skiffHull = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.68, 0.24, 1.55)), warmTimberMat);
  skiffHull.position.y = 0.12;
  const skiffSeatA = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.64, 0.05, 0.16)), darkWoodMat);
  skiffSeatA.position.set(0, 0.24, -0.25);
  const skiffSeatB = skiffSeatA.clone();
  skiffSeatB.position.z = 0.25;
  deckSkiff.add(skiffHull, skiffSeatA, skiffSeatB);
  detailGroup.add(deckSkiff);

  galleonRoot.add(detailGroup);

  // ------------------------------------------------------------------
  // 2. TREASURE COVE SHORE CAMPFIRE & CAPTAIN'S WOODEN CHAIR VIGNETTE
  // ------------------------------------------------------------------
  const campX = 1.35;
  const campZ = 3.1;
  const campY = sampleBeachLocalHeight(campX, campZ);

  const campfireGroup = new THREE.Group();
  campfireGroup.position.set(campX, campY, campZ);

  // Ring of 9 river stones firmly bedded on the sandy cove
  const ringStoneGeo = trackGeo(new THREE.DodecahedronGeometry(0.22, 0));
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2;
    const st = new THREE.Mesh(ringStoneGeo, stoneMat);
    st.position.set(Math.cos(a) * 0.62, 0.06, Math.sin(a) * 0.62);
    st.scale.set(1.15, 0.68, 0.95);
    st.rotation.y = a;
    campfireGroup.add(st);
  }

  // Glowing coal bed + 4 crossed firewood logs
  const coalBed = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.46, 0.52, 0.1, 10)), coalMat);
  coalBed.position.y = 0.05;
  campfireGroup.add(coalBed);

  const logGeo = trackGeo(new THREE.CylinderGeometry(0.075, 0.085, 0.92, 7));
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI + 0.3;
    const log = new THREE.Mesh(logGeo, darkWoodMat);
    log.position.set(Math.cos(a) * 0.14, 0.16, Math.sin(a) * 0.14);
    log.rotation.z = Math.PI * 0.39;
    log.rotation.y = a;
    campfireGroup.add(log);
  }

  // Multi-tongue flame cones (outer bright amber-orange + tilted licks + inner white-gold core)
  const outerFlameMat = trackMat(
    new THREE.MeshBasicMaterial({ color: 0xff6b1a, transparent: true, opacity: 0.9 })
  );
  const outerFlameGeo = trackGeo(new THREE.ConeGeometry(0.28, 0.78, 8));
  outerFlameGeo.translate(0, 0.36, 0);
  const outerFlame = new THREE.Mesh(outerFlameGeo, outerFlameMat);
  outerFlame.position.y = 0.12;
  campfireGroup.add(outerFlame);

  const sideFlameGeo = trackGeo(new THREE.ConeGeometry(0.18, 0.56, 7));
  sideFlameGeo.translate(0, 0.26, 0);
  const sideFlameL = new THREE.Mesh(sideFlameGeo, outerFlameMat);
  sideFlameL.position.set(-0.14, 0.14, 0.06);
  sideFlameL.rotation.z = 0.24;
  sideFlameL.rotation.x = 0.1;
  campfireGroup.add(sideFlameL);

  const sideFlameR = new THREE.Mesh(sideFlameGeo, outerFlameMat);
  sideFlameR.position.set(0.15, 0.14, -0.05);
  sideFlameR.rotation.z = -0.22;
  sideFlameR.rotation.x = -0.1;
  campfireGroup.add(sideFlameR);

  const innerFlameMat = trackMat(
    new THREE.MeshBasicMaterial({ color: 0xffe46b, transparent: true, opacity: 0.96 })
  );
  const innerFlameGeo = trackGeo(new THREE.ConeGeometry(0.16, 0.56, 8));
  innerFlameGeo.translate(0, 0.26, 0);
  const innerFlame = new THREE.Mesh(innerFlameGeo, innerFlameMat);
  innerFlame.position.y = 0.16;
  campfireGroup.add(innerFlame);

  // Warm flickering campfire PointLight (fits inside <= 4 PointLights budget)
  const campfireLight = new THREE.PointLight(0xff8c38, 4.6, 15, 1.5);
  campfireLight.position.set(0, 0.9, 0);
  campfireGroup.add(campfireLight);

  // Rising glowing ember sparks (8 additive sprites)
  const sparks: CampfireRig['sparks'] = [];
  for (let i = 0; i < 8; i++) {
    const sp = new THREE.Sprite(sparkSpriteMat);
    sp.scale.setScalar(0.18 + (i % 3) * 0.05);
    campfireGroup.add(sp);
    sparks.push({
      mesh: sp,
      radius: 0.12 + (i % 4) * 0.07,
      speed: 0.65 + (i % 3) * 0.25,
      phase: i * 0.37,
    });
  }

  // High Camp Tripod & Hanging Iron Kettle suspended cleanly above flames
  const potSupport = new THREE.Group();
  potSupport.position.set(0, 0, 0);
  for (const ang of [0.35, 2.45, 4.55]) {
    const leg = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.028, 0.036, 1.62, 6)), darkWoodMat);
    leg.position.set(Math.cos(ang) * 0.36, 0.72, Math.sin(ang) * 0.36);
    leg.rotation.z = Math.cos(ang) * 0.38;
    leg.rotation.x = -Math.sin(ang) * 0.38;
    potSupport.add(leg);
  }
  const hookChain = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.015, 0.015, 0.36, 5)), ironMat);
  hookChain.position.set(0, 1.24, 0);
  const kettle = new THREE.Mesh(trackGeo(new THREE.SphereGeometry(0.145, 10, 8)), ironMat);
  kettle.scale.set(1.08, 0.88, 1.08);
  kettle.position.set(0, 1.02, 0);
  potSupport.add(hookChain, kettle);
  campfireGroup.add(potSupport);

  coveGroup.add(campfireGroup);

  // ------------------------------------------------------------------
  // 3. CAPTAIN'S COMPOSITE SLATTED WOODEN CHAIR + SIDE BARREL TABLE ON SHORE
  // ------------------------------------------------------------------
  const capX = -0.15;
  const capZ = 2.05;
  const capY = sampleBeachLocalHeight(capX, capZ);

  const chairGroup = new THREE.Group();
  chairGroup.position.set(capX, capY - 0.04, capZ);
  chairGroup.rotation.y = 0.62; // facing toward the campfire (+X/+Z) and Harbor/Galleon

  // Chair Legs (front & back), seat frame, 4 slatted seat planks, angled slatted backrest, curved armrests
  for (const sx of [-0.36, 0.36]) {
    const frontLeg = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.08, 0.44, 0.09)), darkWoodMat);
    frontLeg.position.set(sx, 0.22, 0.26);
    const backLeg = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.08, 0.4, 0.09)), darkWoodMat);
    backLeg.position.set(sx, 0.18, -0.26);
    const sideRail = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.07, 0.08, 0.62)), oakMat);
    sideRail.position.set(sx, 0.36, 0);
    const armPost = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.07, 0.28, 0.08)), darkWoodMat);
    armPost.position.set(sx, 0.52, 0.22);
    const armrest = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.14, 0.06, 0.72)), warmTimberMat);
    armrest.position.set(sx * 1.04, 0.66, -0.02);
    chairGroup.add(frontLeg, backLeg, sideRail, armPost, armrest);
  }
  // Seat slats
  for (let s = 0; s < 4; s++) {
    const slat = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.68, 0.055, 0.11)), warmTimberMat);
    slat.position.set(0, 0.4 - s * 0.015, 0.24 - s * 0.15);
    slat.rotation.x = -0.08;
    chairGroup.add(slat);
  }
  // Reclined backrest slats
  const backrestGroup = new THREE.Group();
  backrestGroup.position.set(0, 0.4, -0.26);
  backrestGroup.rotation.x = -0.34;
  for (const bx of [-0.22, 0, 0.22]) {
    const backSlat = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.15, 0.86, 0.055)), warmTimberMat);
    backSlat.position.set(bx, 0.43, 0);
    backrestGroup.add(backSlat);
  }
  const topCrest = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.76, 0.12, 0.07)), oakMat);
  topCrest.position.set(0, 0.84, 0.01);
  backrestGroup.add(topCrest);
  chairGroup.add(backrestGroup);

  // Wooden Footstool Crate in front of Captain's chair for propped boots
  const footStool = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.56, 0.26, 0.36)), oakMat);
  footStool.position.set(0, 0.13, 0.68);
  chairGroup.add(footStool);

  coveGroup.add(chairGroup);

  // Side Rum Barrel Table next to Captain with Brass Lantern & Rum Bottle
  const sideBarrelX = -0.95;
  const sideBarrelZ = 2.6;
  const sideBarrelY = sampleBeachLocalHeight(sideBarrelX, sideBarrelZ);
  const sideTable = new THREE.Group();
  sideTable.position.set(sideBarrelX, sideBarrelY - 0.04, sideBarrelZ);
  const sbBody = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.32, 0.3, 0.68, 10)), oakMat);
  sbBody.position.y = 0.34;
  const sbRing = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.33, 0.33, 0.07, 10)), ironMat);
  sbRing.position.y = 0.56;
  const lanternBody = new THREE.Mesh(
    trackGeo(new THREE.CylinderGeometry(0.11, 0.12, 0.24, 8)),
    trackMat(new THREE.MeshBasicMaterial({ color: 0xffd275 }))
  );
  lanternBody.position.set(0.06, 0.8, 0.05);
  const lanternCap = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.15, 0.1, 8)), brassMat);
  lanternCap.position.set(0.06, 0.95, 0.05);
  const spyglassProp = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.035, 0.05, 0.38, 8)), brassMat);
  spyglassProp.rotation.z = Math.PI / 2;
  spyglassProp.rotation.y = 0.5;
  spyglassProp.position.set(-0.1, 0.72, -0.06);
  sideTable.add(sbBody, sbRing, lanternBody, lanternCap, spyglassProp);
  coveGroup.add(sideTable);

  // Wooden Pier Lantern Post near Dock Start
  const postX = 7.65;
  const postZ = 2.62;
  const postY = 1.46;
  const pierPost = new THREE.Group();
  pierPost.position.set(postX, postY, postZ);
  const postPole = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.08, 0.1, 2.1, 8)), darkWoodMat);
  postPole.position.y = 1.05;
  const postArm = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.55, 0.08, 0.08)), darkWoodMat);
  postArm.position.set(0.24, 1.98, 0);
  const postLantern = new THREE.Mesh(
    trackGeo(new THREE.BoxGeometry(0.2, 0.26, 0.2)),
    trackMat(new THREE.MeshBasicMaterial({ color: 0xffd87a }))
  );
  postLantern.position.set(0.46, 1.78, 0);
  pierPost.add(postPole, postArm, postLantern);
  coveGroup.add(pierPost);

  // Shore Driftwood Log Bench & Rum Keg Stack beside the Campfire Circle
  const benchX = 2.55;
  const benchZ = 4.15;
  const benchY = sampleBeachLocalHeight(benchX, benchZ);
  const campBench = new THREE.Group();
  campBench.position.set(benchX, benchY - 0.03, benchZ);
  campBench.rotation.y = -0.65;
  const logSeat = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.18, 0.2, 1.45, 9)), oakMat);
  logSeat.rotation.z = Math.PI / 2;
  logSeat.position.y = 0.24;
  const logLegL = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.1, 0.12, 0.28, 7)), darkWoodMat);
  logLegL.position.set(-0.48, 0.12, 0);
  const logLegR = logLegL.clone();
  logLegR.position.x = 0.48;
  campBench.add(logSeat, logLegL, logLegR);
  coveGroup.add(campBench);

  const kegX = 0.55;
  const kegZ = 4.25;
  const kegY = sampleBeachLocalHeight(kegX, kegZ);
  const rumKeg = new THREE.Group();
  rumKeg.position.set(kegX, kegY - 0.03, kegZ);
  const kegBody = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.26, 0.24, 0.54, 10)), oakMat);
  kegBody.position.y = 0.27;
  const kegBand = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.27, 0.27, 0.06, 10)), ironMat);
  kegBand.position.y = 0.42;
  const cupBrass = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.065, 0.05, 0.12, 8)), brassMat);
  cupBrass.position.set(0.05, 0.6, -0.04);
  rumKeg.add(kegBody, kegBand, cupBrass);
  coveGroup.add(rumKeg);

  // Mooring Bollards + Coiled Mooring Rope + Fishing Rod on the Outer Wooden Jetty
  for (const bx of [8.25, 11.4]) {
    const bollard = new THREE.Group();
    bollard.position.set(bx, 1.47, 2.65);
    const bPost = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.09, 0.11, 0.42, 8)), darkWoodMat);
    bPost.position.y = 0.21;
    const bRope = new THREE.Mesh(trackGeo(new THREE.TorusGeometry(0.14, 0.032, 6, 12)), ropeMat);
    bRope.rotation.x = Math.PI / 2;
    bRope.position.y = 0.06;
    bollard.add(bPost, bRope);
    coveGroup.add(bollard);
  }
  const fishRod = new THREE.Group();
  fishRod.position.set(9.85, 1.54, 3.92);
  const rodShaft = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.014, 0.028, 1.9, 6)), warmTimberMat);
  rodShaft.rotation.x = Math.PI * 0.34;
  rodShaft.rotation.z = -0.18;
  rodShaft.position.set(0.15, 0.32, 0.68);
  const fishLine = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.005, 0.005, 1.25, 4)), ropeMat);
  fishLine.position.set(0.32, -0.02, 1.45);
  const bobber = new THREE.Mesh(
    trackGeo(new THREE.SphereGeometry(0.05, 7, 6)),
    trackMat(new THREE.MeshBasicMaterial({ color: 0xef4444 }))
  );
  bobber.position.set(0.32, -0.62, 1.45);
  fishRod.add(rodShaft, fishLine, bobber);
  coveGroup.add(fishRod);

  // ------------------------------------------------------------------
  // 4. COMPOSITE ARTICULATED CAPTAIN + 9 CREW CHARACTERS (10 TOTAL)
  // ------------------------------------------------------------------
  const buildPirateActor = (spec: PirateCrewSpec): AnimatedPirateActor => {
    const root = new THREE.Group();
    root.name = spec.id;
    root.position.set(spec.x, spec.y, spec.z);
    root.rotation.y = spec.rotY;
    const sc = spec.scale ?? 1.0;
    root.scale.setScalar(sc);

    const skinMat = trackMat(new THREE.MeshStandardMaterial({ color: spec.skinHex, roughness: 0.72 }));
    const shirtMat = trackMat(new THREE.MeshStandardMaterial({ color: spec.shirtHex, roughness: 0.84 }));
    const vestMat = trackMat(new THREE.MeshStandardMaterial({ color: spec.vestHex, roughness: 0.64 }));
    const bandanaMat = trackMat(new THREE.MeshStandardMaterial({ color: spec.bandanaHex, roughness: 0.76 }));

    const bodyGroup = new THREE.Group();
    root.add(bodyGroup);

    // Hip / Waist origin at y = 0.46 for standing, y = 0.34 in chair, y = 0.22 seated on sand/deck/pier
    const isSeated = spec.activity === 'captain_relaxing' || spec.activity === 'sleeping' || spec.activity === 'relaxing';
    const hipY = spec.activity === 'captain_relaxing' ? 0.34 : isSeated ? 0.22 : 0.46;

    const torsoPivot = new THREE.Group();
    torsoPivot.position.set(0, hipY, 0);
    bodyGroup.add(torsoPivot);

    // Torso shirt + vest coat + belt + gold buckle
    const torsoMesh = new THREE.Mesh(torsoGeo, spec.activity === 'captain_relaxing' ? captainCoatMat : shirtMat);
    torsoMesh.position.y = 0.22;
    torsoMesh.castShadow = !isSoftwareGl;
    torsoPivot.add(torsoMesh);

    const vestMesh = new THREE.Mesh(
      trackGeo(new THREE.CylinderGeometry(0.195, 0.175, 0.28, 10, 1, false, -Math.PI * 0.75, Math.PI * 1.5)),
      spec.activity === 'captain_relaxing' ? captainCoatMat : vestMat
    );
    vestMesh.position.y = 0.23;
    vestMesh.rotation.y = Math.PI;
    torsoPivot.add(vestMesh);

    const beltMesh = new THREE.Mesh(beltGeo, leatherMat);
    beltMesh.position.y = 0.06;
    const buckle = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.08, 0.07, 0.04)), brassMat);
    buckle.position.set(0, 0.06, 0.175);
    torsoPivot.add(beltMesh, buckle);

    // Head Pivot
    const headPivot = new THREE.Group();
    headPivot.position.set(0, 0.48, 0);
    torsoPivot.add(headPivot);

    const headMesh = new THREE.Mesh(headGeo, skinMat);
    headMesh.position.y = 0.16;
    headMesh.castShadow = !isSoftwareGl;
    headPivot.add(headMesh);

    // Eyes
    const eyeGeo = trackGeo(new THREE.SphereGeometry(0.025, 6, 6));
    const eyeMat = ironMat;
    const eyeL = new THREE.Mesh(eyeGeo, eyeMat);
    eyeL.position.set(-0.065, 0.18, 0.165);
    const eyeR = new THREE.Mesh(eyeGeo, eyeMat);
    eyeR.position.set(0.065, 0.18, 0.165);
    headPivot.add(eyeL, eyeR);

    // Optional Captain/Crew Beard + Mustache (positioned along lower jaw)
    if (spec.hasBeard) {
      const mustache = new THREE.Mesh(
        trackGeo(new THREE.BoxGeometry(0.15, 0.036, 0.045)),
        darkWoodMat
      );
      mustache.position.set(0, 0.095, 0.175);
      const beard = new THREE.Mesh(
        trackGeo(new THREE.ConeGeometry(0.115, 0.17, 8)),
        darkWoodMat
      );
      beard.rotation.x = Math.PI;
      beard.scale.set(1.12, 0.85, 0.65);
      beard.position.set(0, 0.0, 0.13);
      headPivot.add(mustache, beard);
    }

    // Hat Styles (Captain Tricorne with gold trim & plume vs Bandana vs Knit Beanie)
    if (spec.hatStyle === 'tricorne') {
      const hatGroup = new THREE.Group();
      hatGroup.position.set(0, 0.31, 0);
      const brim = new THREE.Mesh(brimGeo, leatherMat);
      const crown = new THREE.Mesh(crownGeo, leatherMat);
      crown.position.y = 0.08;
      const goldBand = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.175, 0.185, 0.04, 8)), brassMat);
      goldBand.position.y = 0.04;
      const plume = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.05, 0.26, 6)), captainCoatMat);
      plume.rotation.z = 0.65;
      plume.rotation.x = -0.3;
      plume.position.set(-0.18, 0.16, -0.04);
      hatGroup.add(brim, crown, goldBand, plume);
      headPivot.add(hatGroup);
    } else if (spec.hatStyle === 'bandana') {
      const cap = new THREE.Mesh(trackGeo(new THREE.SphereGeometry(0.205, 10, 8, 0, Math.PI * 2, 0, Math.PI * 0.56)), bandanaMat);
      cap.position.y = 0.17;
      const knot = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.06, 0.18, 6)), bandanaMat);
      knot.rotation.x = -1.2;
      knot.position.set(0.05, 0.2, -0.2);
      headPivot.add(cap, knot);
    } else {
      const beanie = new THREE.Mesh(trackGeo(new THREE.ConeGeometry(0.19, 0.24, 10)), bandanaMat);
      beanie.position.set(0, 0.34, -0.02);
      beanie.rotation.x = -0.22;
      headPivot.add(beanie);
    }

    // Left & Right Arms + Held Props
    const leftArmPivot = new THREE.Group();
    leftArmPivot.position.set(-0.23, 0.38, 0);
    torsoPivot.add(leftArmPivot);
    const lArmMesh = new THREE.Mesh(armGeo, spec.activity === 'captain_relaxing' ? captainCoatMat : shirtMat);
    lArmMesh.position.y = -0.17;
    const lHand = new THREE.Mesh(handGeo, skinMat);
    lHand.position.y = -0.36;
    leftArmPivot.add(lArmMesh, lHand);

    const rightArmPivot = new THREE.Group();
    rightArmPivot.position.set(0.23, 0.38, 0);
    torsoPivot.add(rightArmPivot);
    const rArmMesh = new THREE.Mesh(armGeo, spec.activity === 'captain_relaxing' ? captainCoatMat : shirtMat);
    rArmMesh.position.y = -0.17;
    const rHand = new THREE.Mesh(handGeo, skinMat);
    rHand.position.y = -0.36;
    rightArmPivot.add(rArmMesh, rHand);

    let propPivot: THREE.Group | undefined;
    if (spec.prop === 'mug') {
      propPivot = new THREE.Group();
      propPivot.position.set(0, -0.36, 0.08);
      const mug = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.065, 0.058, 0.14, 8)), warmTimberMat);
      const rim = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.068, 0.068, 0.025, 8)), brassMat);
      rim.position.y = 0.05;
      propPivot.add(mug, rim);
      rightArmPivot.add(propPivot);
    } else if (spec.prop === 'spyglass') {
      propPivot = new THREE.Group();
      propPivot.position.set(-0.04, -0.36, 0.12);
      const tube = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.032, 0.048, 0.42, 8)), brassMat);
      tube.rotation.x = Math.PI / 2;
      propPivot.add(tube);
      rightArmPivot.add(propPivot);
    } else if (spec.prop === 'mop') {
      propPivot = new THREE.Group();
      propPivot.position.set(0, -0.34, 0.12);
      const handle = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.024, 0.024, 1.18, 6)), darkWoodMat);
      handle.rotation.x = Math.PI * 0.3;
      handle.position.set(0, -0.18, 0.18);
      const mopHead = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.32, 0.09, 0.14)), ropeMat);
      mopHead.position.set(0, -0.58, 0.5);
      propPivot.add(handle, mopHead);
      rightArmPivot.add(propPivot);
    } else if (spec.prop === 'concertina') {
      propPivot = new THREE.Group();
      propPivot.position.set(0, 0.18, 0.24);
      const body = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.28, 0.2, 0.16)), warmTimberMat);
      const bellows = new THREE.Mesh(trackGeo(new THREE.BoxGeometry(0.18, 0.17, 0.14)), brassMat);
      propPivot.add(body, bellows);
      torsoPivot.add(propPivot);
    } else if (spec.prop === 'rope') {
      propPivot = new THREE.Group();
      propPivot.position.set(0, -0.34, 0.1);
      const ropePiece = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.025, 0.025, 2.6, 6)), ropeMat);
      ropePiece.position.y = 0.7;
      propPivot.add(ropePiece);
      rightArmPivot.add(propPivot);
    } else if (spec.prop === 'coinbag') {
      propPivot = new THREE.Group();
      propPivot.position.set(0, -0.38, 0.06);
      const bag = new THREE.Mesh(trackGeo(new THREE.SphereGeometry(0.11, 8, 6)), ropeMat);
      bag.scale.set(1, 1.25, 1);
      propPivot.add(bag);
      rightArmPivot.add(propPivot);
    }

    // Left & Right Legs + Boots / Peg Leg
    const leftLegPivot = new THREE.Group();
    leftLegPivot.position.set(-0.095, hipY, 0);
    bodyGroup.add(leftLegPivot);
    const lLegMesh = new THREE.Mesh(legGeo, pantsMat);
    lLegMesh.position.y = -0.2;
    const lBoot = new THREE.Mesh(bootGeo, leatherMat);
    lBoot.position.set(0, -0.4, 0.03);
    leftLegPivot.add(lLegMesh, lBoot);

    const rightLegPivot = new THREE.Group();
    rightLegPivot.position.set(0.095, hipY, 0);
    bodyGroup.add(rightLegPivot);
    if (spec.pegLeg) {
      const thigh = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.065, 0.055, 0.22, 8)), pantsMat);
      thigh.position.y = -0.11;
      const peg = new THREE.Mesh(trackGeo(new THREE.CylinderGeometry(0.028, 0.016, 0.24, 6)), warmTimberMat);
      peg.position.y = -0.33;
      rightLegPivot.add(thigh, peg);
    } else {
      const rLegMesh = new THREE.Mesh(legGeo, pantsMat);
      rLegMesh.position.y = -0.2;
      const rBoot = new THREE.Mesh(bootGeo, leatherMat);
      rBoot.position.set(0, -0.4, 0.03);
      rightLegPivot.add(rLegMesh, rBoot);
    }

    // Visual floating particles for singing ('♪') and sleeping ('Z')
    const floatingSprites: AnimatedPirateActor['floatingSprites'] = [];
    if (spec.activity === 'singing' || spec.activity === 'sleeping') {
      const mat = spec.activity === 'singing' ? noteSpriteMat : sleepSpriteMat;
      for (let i = 0; i < 2; i++) {
        const sprite = new THREE.Sprite(mat);
        sprite.scale.setScalar(0.32);
        sprite.position.set((i === 0 ? -0.16 : 0.18), 1.38 + i * 0.26, 0.08);
        root.add(sprite);
        floatingSprites.push({ sprite, offsetPhase: i * 0.5 + spec.phase * 0.2 });
      }
    }

    if (spec.location === 'ship') {
      galleonRoot.add(root);
    } else {
      coveGroup.add(root);
    }

    return {
      root,
      bodyGroup,
      torsoPivot,
      headPivot,
      leftArmPivot,
      rightArmPivot,
      leftLegPivot,
      rightLegPivot,
      propPivot,
      floatingSprites,
      activity: spec.activity,
      workVariant: spec.workVariant || 'mop',
      phase: spec.phase,
      baseY: spec.y,
    };
  };

  // Crew Manifest (Captain on Shore + 9 Animated Crew across Ship & Shore)
  const crewManifest: PirateCrewSpec[] = [
    // --- SHORE CAPTAIN & CREW ---
    {
      id: 'captain_shore_chair',
      location: 'shore',
      activity: 'captain_relaxing',
      x: capX,
      y: capY + 0.09,
      z: capZ + 0.02,
      rotY: 0.62,
      phase: 0.0,
      shirtHex: 0xfdf6e3,
      vestHex: 0x991b22,
      bandanaHex: 0xf0c44d,
      skinHex: 0xe2ae87,
      hatStyle: 'tricorne',
      prop: 'mug',
      hasBeard: true,
      scale: 1.08,
    },
    {
      id: 'crew_shore_singer',
      location: 'shore',
      activity: 'singing',
      x: 2.35,
      y: sampleBeachLocalHeight(2.35, 2.05) - 0.02,
      z: 2.05,
      rotY: -0.78,
      phase: 0.4,
      shirtHex: 0xf8fafc,
      vestHex: 0x0f766e,
      bandanaHex: 0xdc2626,
      skinHex: 0xd99b72,
      hatStyle: 'bandana',
      prop: 'concertina',
      hasBeard: true,
      scale: 0.98,
    },
    {
      id: 'crew_shore_sleeper',
      location: 'shore',
      activity: 'sleeping',
      x: -1.3,
      y: sampleBeachLocalHeight(-1.3, 1.55) - 0.06,
      z: 1.55,
      rotY: 0.42,
      phase: 1.1,
      shirtHex: 0xe2e8f0,
      vestHex: 0x3f2c1f,
      bandanaHex: 0x0284c7,
      skinHex: 0xe5b28c,
      hatStyle: 'beanie',
      prop: 'none',
      scale: 0.96,
    },
    {
      id: 'crew_pier_relaxer',
      location: 'shore',
      activity: 'relaxing',
      x: 9.35,
      y: 1.47,
      z: 3.95,
      rotY: 0.1,
      phase: 2.1,
      shirtHex: 0xfef3c7,
      vestHex: 0x7c2d12,
      bandanaHex: 0xf59e0b,
      skinHex: 0xc6885b,
      hatStyle: 'bandana',
      prop: 'mug',
      scale: 0.96,
    },
    {
      id: 'crew_shore_chest_worker',
      location: 'shore',
      activity: 'working',
      workVariant: 'chest',
      x: 3.45,
      y: sampleBeachLocalHeight(3.45, 1.9) - 0.02,
      z: 1.9,
      rotY: -1.1,
      phase: 0.9,
      shirtHex: 0xf1f5f9,
      vestHex: 0x475569,
      bandanaHex: 0xb91c1c,
      skinHex: 0xdfa77c,
      hatStyle: 'bandana',
      prop: 'coinbag',
      scale: 0.97,
    },
    // --- GALLEON SHIP CREW ---
    {
      id: 'crew_ship_helmsman',
      location: 'ship',
      activity: 'working',
      workVariant: 'wheel',
      x: 0.0,
      y: 3.06,
      z: 3.22,
      rotY: Math.PI, // facing forward toward helm wheel & bow (-Z)
      phase: 0.2,
      shirtHex: 0xfef3c7,
      vestHex: 0x1e3a5f,
      bandanaHex: 0x991b22,
      skinHex: 0xdca478,
      hatStyle: 'tricorne',
      prop: 'none',
      hasBeard: true,
      scale: 1.0,
    },
    {
      id: 'crew_ship_lookout',
      location: 'ship',
      activity: 'working',
      workVariant: 'spyglass',
      x: 0.0,
      y: 7.36,
      z: 0.1,
      rotY: Math.PI,
      phase: 1.4,
      shirtHex: 0xf8fafc,
      vestHex: 0x0d9488,
      bandanaHex: 0xfbbf24,
      skinHex: 0xe6b58f,
      hatStyle: 'beanie',
      prop: 'spyglass',
      scale: 0.94,
    },
    {
      id: 'crew_ship_swabber',
      location: 'ship',
      activity: 'working',
      workVariant: 'mop',
      x: -0.82,
      y: 1.72,
      z: -0.75,
      rotY: 2.35,
      phase: 0.7,
      shirtHex: 0xe2e8f0,
      vestHex: 0x78350f,
      bandanaHex: 0x0ea5e9,
      skinHex: 0xc98b60,
      hatStyle: 'bandana',
      prop: 'mop',
      pegLeg: true,
      scale: 0.96,
    },
    {
      id: 'crew_ship_hauler',
      location: 'ship',
      activity: 'working',
      workVariant: 'haul',
      x: 0.92,
      y: 1.72,
      z: -1.55,
      rotY: -2.2,
      phase: 1.8,
      shirtHex: 0xfef2f2,
      vestHex: 0x334155,
      bandanaHex: 0xdc2626,
      skinHex: 0xe1ab82,
      hatStyle: 'bandana',
      prop: 'rope',
      hasBeard: true,
      scale: 0.98,
    },
    {
      id: 'crew_ship_singer',
      location: 'ship',
      activity: 'singing',
      x: 0.95,
      y: 3.06,
      z: 3.72,
      rotY: 2.65,
      phase: 2.5,
      shirtHex: 0xfdf6e3,
      vestHex: 0xb45309,
      bandanaHex: 0x10b981,
      skinHex: 0xd5976b,
      hatStyle: 'bandana',
      prop: 'mug',
      scale: 0.97,
    },
    {
      id: 'crew_ship_sleeper',
      location: 'ship',
      activity: 'sleeping',
      x: 1.02,
      y: 1.72,
      z: 0.85,
      rotY: -1.35,
      phase: 3.1,
      shirtHex: 0xf1f5f9,
      vestHex: 0x57331a,
      bandanaHex: 0xf59e0b,
      skinHex: 0xe4b28a,
      hatStyle: 'beanie',
      prop: 'none',
      scale: 0.95,
    },
  ];

  const actors = crewManifest.map(buildPirateActor);

  return {
    actors,
    campfire: {
      group: campfireGroup,
      outerFlame,
      sideFlameL,
      sideFlameR,
      innerFlame,
      campfireLight,
      sparks,
    },
    wheelGroup: wheelSpokesGroup,
    dispose: () => {
      disposableGeos.forEach(g => g.dispose());
      disposableMats.forEach(m => m.dispose());
      disposableTexs.forEach(t => t.dispose());
    },
  };
}

/**
 * Updates skeletal joint angles, campfire flame flicker/sparks, and sleep/music badges each frame.
 */
export function updatePirateCrewAndCampfire(
  rig: PirateRigSystem,
  elapsedTime: number,
  windStrength: number
): void {
  // 1. Update Campfire flames, warm light & rising embers
  const fire = sampleCampfireState(elapsedTime);
  rig.campfire.outerFlame.scale.set(1 + fire.swayX * 0.5, fire.flameScaleY, 1 + fire.swayZ * 0.5);
  rig.campfire.outerFlame.rotation.set(fire.swayZ, elapsedTime * 2.2, fire.swayX);
  rig.campfire.sideFlameL.scale.set(1, fire.flameScaleY * 0.92, 1);
  rig.campfire.sideFlameL.rotation.z = 0.24 + fire.swayX * 1.1;
  rig.campfire.sideFlameR.scale.set(1, fire.innerScaleY * 0.95, 1);
  rig.campfire.sideFlameR.rotation.z = -0.22 - fire.swayZ * 1.1;
  rig.campfire.innerFlame.scale.set(1, fire.innerScaleY, 1);
  rig.campfire.campfireLight.intensity = fire.lightIntensity;

  for (let i = 0; i < rig.campfire.sparks.length; i++) {
    const sp = rig.campfire.sparks[i];
    const cycle = (elapsedTime * sp.speed + sp.phase) % 1;
    const angle = elapsedTime * 2.4 + sp.phase * 6.28;
    const spread = sp.radius * (1 + cycle * 1.6);
    sp.mesh.position.set(
      Math.cos(angle) * spread + Math.sin(elapsedTime * 2 + i) * 0.08 * windStrength,
      0.26 + cycle * 1.45,
      Math.sin(angle) * spread
    );
    const mat = sp.mesh.material as THREE.SpriteMaterial;
    mat.opacity = Math.max(0.05, Math.sin(cycle * Math.PI) * 0.92);
  }

  // 2. Spin Ship Wheel Spokes softly with Helmsman steering
  if (rig.wheelGroup) {
    rig.wheelGroup.rotation.z = Math.sin(elapsedTime * 1.9 + 0.2) * 0.55;
  }

  // 3. Animate all 11 Pirate Characters (Captain + Ship/Shore Crew)
  for (let i = 0; i < rig.actors.length; i++) {
    const actor = rig.actors[i];
    const pose = samplePirateCrewPose(actor.activity, elapsedTime, actor.phase, actor.workVariant);

    actor.bodyGroup.position.y = pose.bobY;
    actor.torsoPivot.rotation.set(pose.torsoPitch, pose.torsoYaw, pose.torsoRoll);
    actor.torsoPivot.scale.set(pose.breatheScale, 1, pose.breatheScale);
    actor.headPivot.rotation.set(pose.headPitch, pose.headYaw, pose.headRoll);
    actor.leftArmPivot.rotation.set(pose.leftArmPitch, 0, pose.leftArmRoll);
    actor.rightArmPivot.rotation.set(pose.rightArmPitch, 0, pose.rightArmRoll);
    actor.leftLegPivot.rotation.x = pose.leftLegPitch;
    actor.rightLegPivot.rotation.x = pose.rightLegPitch;

    if (actor.propPivot) {
      actor.propPivot.rotation.z = pose.propSwing * 0.5;
    }

    for (let j = 0; j < actor.floatingSprites.length; j++) {
      const f = actor.floatingSprites[j];
      const cyc = (elapsedTime * (actor.activity === 'singing' ? 0.72 : 0.42) + f.offsetPhase) % 1;
      const sway = Math.sin(elapsedTime * 3.0 + j * 2.1) * 0.14;
      f.sprite.position.set(sway + (j === 0 ? -0.14 : 0.16), 1.32 + cyc * 0.68, 0.08);
      const sScale = 0.26 + Math.sin(cyc * Math.PI) * 0.12;
      f.sprite.scale.setScalar(sScale);
    }
  }
}
