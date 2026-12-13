/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

export type PirateSeaStateId = 'lagoon' | 'sunset' | 'tempest' | 'moonlight';
export type PirateCameraPresetId = 'horizon' | 'deck' | 'cove' | 'campfire' | 'aerial';

export interface PirateSeaPreset {
  id: PirateSeaStateId;
  badge: string;
  name: string;
  subtitle: string;
  skyTopHex: number;
  skyHorizonHex: number;
  fogHex: number;
  fogDensity: number;
  sunColorHex: number;
  sunIntensity: number;
  sunPos: [number, number, number];
  hemiSkyHex: number;
  hemiGroundHex: number;
  hemiIntensity: number;
  waterDeepHex: number;
  waterShallowHex: number;
  waterFoamHex: number;
  waveAmplitude: number;
  waveSpeed: number;
  windStrength: number;
  lanternColorHex: number;
  lanternIntensity: number;
  beaconIntensity: number;
}

export interface PirateCameraPose {
  id: PirateCameraPresetId;
  posX: number;
  posY: number;
  posZ: number;
  lookX: number;
  lookY: number;
  lookZ: number;
  fov: number;
}

export const PIRATE_SEA_PRESETS: Record<PirateSeaStateId, PirateSeaPreset> = {
  lagoon: {
    id: 'lagoon',
    badge: '3D PIRATES ARCHIPELAGO · SECTOR I',
    name: 'Tortuga Emerald Lagoon',
    subtitle: 'Sunny turquoise waves, palm island, lighthouse, and sailing pirate ship',
    skyTopHex: 0x166ab8,
    skyHorizonHex: 0x76d6eb,
    fogHex: 0x4fb8cf,
    fogDensity: 0.0068,
    sunColorHex: 0xfff0cc,
    sunIntensity: 2.35,
    sunPos: [26, 28, -22],
    hemiSkyHex: 0x7dd3fc,
    hemiGroundHex: 0x0d4f5c,
    hemiIntensity: 1.05,
    waterDeepHex: 0x06384d,
    waterShallowHex: 0x0e8b8c,
    waterFoamHex: 0xe6fbff,
    waveAmplitude: 0.42,
    waveSpeed: 1.05,
    windStrength: 1.0,
    lanternColorHex: 0xffb347,
    lanternIntensity: 3.4,
    beaconIntensity: 1.8,
  },
  sunset: {
    id: 'sunset',
    badge: '3D PIRATES ARCHIPELAGO · SECTOR II',
    name: 'Gold Coast Crimson Sunset',
    subtitle: 'Molten amber horizon, copper swells & illuminated quarterdeck lanterns',
    skyTopHex: 0x261242,
    skyHorizonHex: 0xe8733a,
    fogHex: 0x8f3f33,
    fogDensity: 0.0078,
    sunColorHex: 0xff9b42,
    sunIntensity: 2.5,
    sunPos: [-18, 9, -42],
    hemiSkyHex: 0xfdba74,
    hemiGroundHex: 0x29182e,
    hemiIntensity: 0.95,
    waterDeepHex: 0x161a36,
    waterShallowHex: 0x454f6b,
    waterFoamHex: 0xffdfba,
    waveAmplitude: 0.56,
    waveSpeed: 1.2,
    windStrength: 1.22,
    lanternColorHex: 0xffcc55,
    lanternIntensity: 4.8,
    beaconIntensity: 2.8,
  },
  tempest: {
    id: 'tempest',
    badge: '3D PIRATES ARCHIPELAGO · SECTOR III',
    name: 'Kraken Maw Tempest',
    subtitle: 'Rolling midnight storm surges, roaring winds & piercing beacon sweeps',
    skyTopHex: 0x08111e,
    skyHorizonHex: 0x1e3548,
    fogHex: 0x132433,
    fogDensity: 0.0125,
    sunColorHex: 0x93c5fd,
    sunIntensity: 1.35,
    sunPos: [14, 22, -26],
    hemiSkyHex: 0x64748b,
    hemiGroundHex: 0x0a1724,
    hemiIntensity: 0.88,
    waterDeepHex: 0x061523,
    waterShallowHex: 0x0f3b4d,
    waterFoamHex: 0xcbe7f5,
    waveAmplitude: 0.92,
    waveSpeed: 1.68,
    windStrength: 1.65,
    lanternColorHex: 0xff9f2e,
    lanternIntensity: 6.2,
    beaconIntensity: 4.2,
  },
  moonlight: {
    id: 'moonlight',
    badge: '3D PIRATES ARCHIPELAGO · SECTOR IV',
    name: 'Dead Man’s Moonlight Bay',
    subtitle: 'Silver lunar reflections, ghostly sea mist & glowing golden treasure cove',
    skyTopHex: 0x050b1c,
    skyHorizonHex: 0x163154,
    fogHex: 0x0f243f,
    fogDensity: 0.0105,
    sunColorHex: 0xc7e2ff,
    sunIntensity: 1.75,
    sunPos: [18, 26, -34],
    hemiSkyHex: 0x93c5fd,
    hemiGroundHex: 0x09192b,
    hemiIntensity: 0.92,
    waterDeepHex: 0x041226,
    waterShallowHex: 0x0d3e5e,
    waterFoamHex: 0xdbeafe,
    waveAmplitude: 0.34,
    waveSpeed: 0.88,
    windStrength: 0.85,
    lanternColorHex: 0xffb84d,
    lanternIntensity: 5.5,
    beaconIntensity: 3.6,
  },
};

export const PIRATE_CAMERA_PRESETS: Record<PirateCameraPresetId, PirateCameraPose> = {
  horizon: {
    id: 'horizon',
    posX: 11.2,
    posY: 6.8,
    posZ: 24.5,
    lookX: -1.0,
    lookY: 2.5,
    lookZ: -2.4,
    fov: 46,
  },
  deck: {
    id: 'deck',
    posX: -4.2,
    posY: 6.8,
    posZ: -7.4,
    lookX: -0.2,
    lookY: 2.7,
    lookZ: -1.2,
    fov: 46,
  },
  cove: {
    id: 'cove',
    posX: -6.8,
    posY: 6.1,
    posZ: 9.6,
    lookX: -14.2,
    lookY: 2.2,
    lookZ: -6.2,
    fov: 46,
  },
  campfire: {
    id: 'campfire',
    posX: -11.6,
    posY: 4.35,
    posZ: -1.4,
    lookX: -15.4,
    lookY: 2.45,
    lookZ: -6.4,
    fov: 42,
  },
  aerial: {
    id: 'aerial',
    posX: 14.0,
    posY: 16.5,
    posZ: 26.0,
    lookX: -1.5,
    lookY: 1.5,
    lookZ: -4.0,
    fov: 42,
  },
};

export interface PirateModuleChoreography {
  seaState: PirateSeaStateId;
  camera: PirateCameraPresetId;
  sailSpeed: number;
}

export const PIRATE_MODULE_CHOREOGRAPHY: Record<string, PirateModuleChoreography> = {
  viewLobby: { seaState: 'lagoon', camera: 'horizon', sailSpeed: 1.0 },
  viewRaidBoss: { seaState: 'tempest', camera: 'deck', sailSpeed: 1.45 },
  viewTitanRaid: { seaState: 'tempest', camera: 'aerial', sailSpeed: 1.6 },
  viewTurfWar: { seaState: 'sunset', camera: 'aerial', sailSpeed: 1.3 },
  viewBamboozle: { seaState: 'sunset', camera: 'horizon', sailSpeed: 1.15 },
  viewWheelAndDice: { seaState: 'sunset', camera: 'cove', sailSpeed: 1.1 },
  viewVocabPro: { seaState: 'lagoon', camera: 'campfire', sailSpeed: 0.9 },
  viewMysteryBoxCAE: { seaState: 'moonlight', camera: 'cove', sailSpeed: 0.95 },
  viewSyntaxAlchemist: { seaState: 'sunset', camera: 'campfire', sailSpeed: 1.0 },
  viewHighRoller: { seaState: 'sunset', camera: 'cove', sailSpeed: 1.2 },
  viewFootballArena: { seaState: 'lagoon', camera: 'deck', sailSpeed: 1.3 },
  viewMeteorDefense: { seaState: 'tempest', camera: 'deck', sailSpeed: 1.5 },
  viewTicTacToe: { seaState: 'lagoon', camera: 'deck', sailSpeed: 1.1 },
  viewPythonAcademy: { seaState: 'moonlight', camera: 'horizon', sailSpeed: 1.0 },
  viewCyberCodebreaker: { seaState: 'moonlight', camera: 'aerial', sailSpeed: 1.1 },
  viewPiqTime: { seaState: 'lagoon', camera: 'campfire', sailSpeed: 0.95 },
  viewPhantomDojo: { seaState: 'moonlight', camera: 'deck', sailSpeed: 1.25 },
  viewCyberAlibi: { seaState: 'moonlight', camera: 'campfire', sailSpeed: 0.85 },
  viewPhoneticRadar: { seaState: 'lagoon', camera: 'cove', sailSpeed: 1.0 },
  viewAttendance: { seaState: 'lagoon', camera: 'campfire', sailSpeed: 0.85 },
  viewWhiteboard: { seaState: 'lagoon', camera: 'horizon', sailSpeed: 0.9 },
  viewPollDebate: { seaState: 'sunset', camera: 'campfire', sailSpeed: 0.95 },
  viewWordRelay: { seaState: 'sunset', camera: 'deck', sailSpeed: 1.2 },
};

/**
 * Computes water surface displacement height matching the Three.js ocean vertex shader harmonics.
 */
export function sampleOceanHeight(
  x: number,
  z: number,
  time: number,
  amplitude: number,
  swellImpulse = 0
): number {
  const amp = Math.max(0.05, amplitude) + Math.min(0.65, Math.max(0, swellImpulse) * 0.14);
  const w1 = Math.sin(x * 0.16 + time * 1.45) * 0.48;
  const w2 = Math.cos(z * 0.14 - time * 1.15) * 0.34;
  const w3 = Math.sin((x * 0.11 + z * 0.13) + time * 1.9) * 0.18;
  return (w1 + w2 + w3) * amp;
}

export interface PirateShipPose {
  heaveY: number;
  pitchX: number;
  rollZ: number;
  yawSwayY: number;
  wakeBoost: number;
}

/**
 * Computes buoyant pitch, roll, heave, and wake surge for the composite Galleon hull.
 * Important: evaluates ocean height at monotonic `time` (never `time * sailSpeed`)
 * so changing sailSpeed or firing voyage transitions never scrubs wave phase backward.
 */
export function sampleShipPose(
  time: number,
  sailSpeed: number,
  amplitude: number,
  swellImpulse = 0
): PirateShipPose {
  const spd = Math.max(0.15, Math.min(3.5, sailSpeed));
  const safeAmp = Math.max(0.05, Math.min(1.25, amplitude));
  const calmSwell = Math.min(1.6, Math.max(0, swellImpulse));
  const waveCenter = sampleOceanHeight(0, 0, time, safeAmp, calmSwell * 0.45);
  const waveFore = sampleOceanHeight(0, -4.5, time, safeAmp, calmSwell * 0.45);
  const waveAft = sampleOceanHeight(0, 4.5, time, safeAmp, calmSwell * 0.45);
  const wavePort = sampleOceanHeight(-2.4, 0, time, safeAmp, calmSwell * 0.45);
  const waveStbd = sampleOceanHeight(2.4, 0, time, safeAmp, calmSwell * 0.45);

  const pitchFromWaves = Math.atan2(waveFore - waveAft, 9.0) * 0.62;
  const rollFromWaves = Math.atan2(wavePort - waveStbd, 4.8) * 0.44;
  // Smooth planing trim when sailing faster, plus slow broadside heel (never high-frequency jitter)
  const bowTrim = -Math.min(0.028, Math.max(0, spd - 0.8) * 0.011);
  const broadsideHeel = Math.sin(time * 2.1) * Math.min(0.045, calmSwell * 0.022);

  return {
    heaveY: waveCenter * 0.78 + 0.14,
    pitchX: pitchFromWaves + Math.sin(time * 0.78) * 0.018 + bowTrim,
    rollZ: rollFromWaves + Math.cos(time * 0.64) * 0.032 + broadsideHeel,
    yawSwayY: Math.sin(time * 0.36) * 0.032,
    wakeBoost: 1 + spd * 0.35 + calmSwell * 0.35,
  };
}
