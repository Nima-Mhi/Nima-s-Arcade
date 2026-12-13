import { SPACE_PHYSICS_WASM_BYTES } from './spacePhysicsWasmBytes';

export type SpaceSectorId = 'saturn' | 'pulsar' | 'nebula' | 'station';
export type SpaceCameraPresetId = 'overview' | 'planet' | 'station' | 'belt';

export interface SpaceSectorPreset {
  id: SpaceSectorId;
  name: string;
  badge: string;
  subtitle: string;
  fogColor: number;
  fogDensity: number;
  sunColor: number;
  hemiSkyColor: number;
  hemiGroundColor: number;
  rimLightColor: number;
  planetPrimaryHex: string;
  planetSecondaryHex: string;
  planetBandHex: string;
  ringPrimaryHex: string;
  ringSecondaryHex: string;
  asteroidBaseScale: number;
  orbitalSpeedDefault: number;
}

export const SPACE_SECTOR_PRESETS: Record<SpaceSectorId, SpaceSectorPreset> = {
  saturn: {
    id: 'saturn',
    name: 'Saturnian Citadel',
    badge: 'SECTOR 01 · GAS GIANT & ORBITAL RING',
    subtitle: 'Banded Jovian super-planet with Cassini ice rings, shepherd moons, and Keplerian asteroid belt',
    fogColor: 0x040316,
    fogDensity: 0.0045,
    sunColor: 0xffe4b5,
    hemiSkyColor: 0x38bdf8,
    hemiGroundColor: 0x1e1b4b,
    rimLightColor: 0x00f0ff,
    planetPrimaryHex: '#1b2856',
    planetSecondaryHex: '#4f46e5',
    planetBandHex: '#38bdf8',
    ringPrimaryHex: '#00f0ff',
    ringSecondaryHex: '#a855f7',
    asteroidBaseScale: 1.0,
    orbitalSpeedDefault: 1.0,
  },
  pulsar: {
    id: 'pulsar',
    name: 'Binary Pulsar & Dyson Swarm',
    badge: 'SECTOR 02 · RELATIVISTIC MAGNETAR',
    subtitle: 'High-energy golden-cyan pulsar core surrounded by rotating Dyson collector rings and ionized asteroids',
    fogColor: 0x060418,
    fogDensity: 0.0042,
    sunColor: 0xfff3c4,
    hemiSkyColor: 0xfbbf24,
    hemiGroundColor: 0x311042,
    rimLightColor: 0xffd966,
    planetPrimaryHex: '#451a03',
    planetSecondaryHex: '#d97706',
    planetBandHex: '#fde047',
    ringPrimaryHex: '#ffd966',
    ringSecondaryHex: '#00f0ff',
    asteroidBaseScale: 1.15,
    orbitalSpeedDefault: 1.45,
  },
  nebula: {
    id: 'nebula',
    name: 'Carina Supernova Nursery',
    badge: 'SECTOR 03 · DEEP STELLAR NURSERY',
    subtitle: 'Crimson-magenta ionized gas clouds, crystalline protoplanetary disk, and bioluminescent aurorae',
    fogColor: 0x090218,
    fogDensity: 0.0048,
    sunColor: 0xffc2e2,
    hemiSkyColor: 0xff2a85,
    hemiGroundColor: 0x1a0536,
    rimLightColor: 0xff5e9c,
    planetPrimaryHex: '#3b0764',
    planetSecondaryHex: '#be185d',
    planetBandHex: '#f472b6',
    ringPrimaryHex: '#ff2a85',
    ringSecondaryHex: '#00f0ff',
    asteroidBaseScale: 0.95,
    orbitalSpeedDefault: 0.9,
  },
  station: {
    id: 'station',
    name: 'Deep-Space Command Dock',
    badge: 'SECTOR 04 · AEGIS ORBITAL CITADEL',
    subtitle: 'Close-range tactical telemetry view of the centrifugal command station and Sentinel patrol cruiser',
    fogColor: 0x030617,
    fogDensity: 0.0038,
    sunColor: 0xe0f2fe,
    hemiSkyColor: 0x00f0ff,
    hemiGroundColor: 0x0f172a,
    rimLightColor: 0x4cff4c,
    planetPrimaryHex: '#0f172a',
    planetSecondaryHex: '#0284c7',
    planetBandHex: '#2dd4bf',
    ringPrimaryHex: '#4cff4c',
    ringSecondaryHex: '#00f0ff',
    asteroidBaseScale: 0.9,
    orbitalSpeedDefault: 1.1,
  },
};

export interface CameraPose {
  posX: number;
  posY: number;
  posZ: number;
  lookX: number;
  lookY: number;
  lookZ: number;
  fov: number;
}

export const SPACE_CAMERA_PRESETS: Record<SpaceCameraPresetId, CameraPose> = {
  overview: {
    posX: 2.5,
    posY: 11.2,
    posZ: 43.5,
    lookX: 0.8,
    lookY: 1.0,
    lookZ: -5.5,
    fov: 54,
  },
  planet: {
    posX: -8.5,
    posY: 6.2,
    posZ: 24.5,
    lookX: -6.5,
    lookY: 1.2,
    lookZ: -8.0,
    fov: 46,
  },
  station: {
    posX: 11.0,
    posY: 7.2,
    posZ: 20.5,
    lookX: 12.8,
    lookY: 5.2,
    lookZ: 6.8,
    fov: 45,
  },
  belt: {
    posX: 14.0,
    posY: 2.2,
    posZ: 27.0,
    lookX: -5.0,
    lookY: 0.0,
    lookZ: -8.0,
    fov: 58,
  },
};

export interface EphemerisSnapshot {
  moon1: [number, number, number];
  moon2: [number, number, number];
  station: [number, number, number];
  cruiserPos: [number, number, number];
  cruiserVel: [number, number, number];
  effectiveTime: number;
}

export interface RustSpacePhysicsExports {
  memory: WebAssembly.Memory;
  get_ephemeris_offset: () => number;
  get_state_offset: () => number;
  get_matrices_offset: () => number;
  get_starfield_offset: () => number;
  step_asteroid_belt: (
    count: number,
    dt: number,
    time: number,
    speedMult: number,
    expansion: number,
    warpImpulse: number
  ) => number;
  step_starfield_warp: (
    starCount: number,
    dt: number,
    baseSpeed: number,
    warpImpulse: number,
    zNear: number,
    zFar: number
  ) => number;
  compute_ephemeris: (time: number, speedMult: number, expansion: number) => number;
}

/**
 * Deterministic PRNG (Mulberry32) so asteroid belt and starfield layouts
 * are reproducible across sessions and unit tests.
 */
export function createDeterministicRng(seed: number): () => number {
  let a = seed >>> 0;
  return function () {
    let t = (a += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Frame-rate independent exponential damping helper matching Three.js skill guidelines.
 */
export function dampValue(current: number, target: number, lambda: number, dt: number): number {
  const clampedDt = Math.max(0, Math.min(0.1, dt));
  return current + (target - current) * (1 - Math.exp(-lambda * clampedDt));
}

export class RustWasmSpaceEngine {
  public readonly exports: RustSpacePhysicsExports;
  public readonly asteroidCount: number;
  public readonly starCount: number;
  public readonly matricesView: Float32Array;
  public readonly starPositionsView: Float32Array;
  public readonly ephemerisView: Float32Array;

  constructor(asteroidCount = 160, starCount = 1200, seed = 4202026) {
    this.asteroidCount = Math.min(200, Math.max(1, asteroidCount));
    this.starCount = Math.min(1600, Math.max(1, starCount));

    const mod = new WebAssembly.Module(SPACE_PHYSICS_WASM_BYTES);
    const instance = new WebAssembly.Instance(mod, {});
    this.exports = instance.exports as unknown as RustSpacePhysicsExports;

    const buf = this.exports.memory.buffer;
    const matOffset = this.exports.get_matrices_offset();
    const starOffset = this.exports.get_starfield_offset();
    const ephOffset = this.exports.get_ephemeris_offset();

    this.matricesView = new Float32Array(buf, matOffset, this.asteroidCount * 16);
    this.starPositionsView = new Float32Array(buf, starOffset, this.starCount * 3);
    this.ephemerisView = new Float32Array(buf, ephOffset, 16);

    this.initAsteroids(seed);
    this.initStars(seed + 999);
  }

  public initAsteroids(seed = 4202026): void {
    const rng = createDeterministicRng(seed);
    const stateOffset = this.exports.get_state_offset();
    const stateView = new Float32Array(
      this.exports.memory.buffer,
      stateOffset,
      this.asteroidCount * 16
    );

    for (let i = 0; i < this.asteroidCount; i++) {
      const base = i * 16;
      // Semi-major axis between 13.5 and 31.0 units around the gas giant
      const a = 13.5 + rng() * 17.5;
      // Eccentricity 0.01..0.14
      const ecc = 0.01 + rng() * 0.13;
      // Inclination -0.22..0.22 rad
      const inc = (rng() - 0.5) * 0.44;
      // Initial orbital anomaly 0..2PI
      const theta = rng() * Math.PI * 2;
      // Keplerian angular velocity: inner asteroids orbit faster than outer ones
      const omega = (1.65 / Math.pow(a * 0.1, 1.15)) * (0.85 + rng() * 0.3);
      const vPhase = rng() * Math.PI * 2;

      // Non-uniform boulder scale (±15% variation + distinct silhouette proportions)
      const baseScale = 0.22 + rng() * 0.46;
      const sx = baseScale * (0.75 + rng() * 0.5);
      const sy = baseScale * (0.65 + rng() * 0.45);
      const sz = baseScale * (0.75 + rng() * 0.5);

      const rot = rng() * Math.PI * 2;
      const rotSpeed = (rng() - 0.5) * 1.8;

      stateView[base + 0] = a;
      stateView[base + 1] = ecc;
      stateView[base + 2] = inc;
      stateView[base + 3] = theta;
      stateView[base + 4] = omega;
      stateView[base + 5] = vPhase;
      stateView[base + 6] = sx;
      stateView[base + 7] = sy;
      stateView[base + 8] = sz;
      stateView[base + 9] = rot;
      stateView[base + 10] = rotSpeed;
    }

    // Run an initial step with dt=0 so matrices are populated immediately
    this.exports.step_asteroid_belt(this.asteroidCount, 0, 0, 1.0, 0, 0);
  }

  public initStars(seed = 5202026): void {
    const rng = createDeterministicRng(seed);
    for (let i = 0; i < this.starCount; i++) {
      const base = i * 3;
      // Cylindrical/box deep field distribution
      const angle = rng() * Math.PI * 2;
      const radius = 14.0 + Math.pow(rng(), 0.7) * 95.0;
      this.starPositionsView[base + 0] = Math.cos(angle) * radius;
      this.starPositionsView[base + 1] = (rng() - 0.5) * 115.0;
      this.starPositionsView[base + 2] = -165.0 + rng() * 200.0; // -165 to +35
    }
  }

  public stepSimulation(
    dt: number,
    elapsedTime: number,
    speedMult = 1.0,
    expansion = 0.0,
    warpImpulse = 0.0
  ): EphemerisSnapshot {
    this.exports.step_asteroid_belt(
      this.asteroidCount,
      dt,
      elapsedTime,
      speedMult,
      expansion,
      warpImpulse
    );
    this.exports.step_starfield_warp(
      this.starCount,
      dt,
      3.4 * speedMult,
      warpImpulse,
      35.0,
      -165.0
    );
    this.exports.compute_ephemeris(elapsedTime, speedMult, expansion);

    const e = this.ephemerisView;
    return {
      moon1: [e[0], e[1], e[2]],
      moon2: [e[3], e[4], e[5]],
      station: [e[6], e[7], e[8]],
      cruiserPos: [e[9], e[10], e[11]],
      cruiserVel: [e[12], e[13], e[14]],
      effectiveTime: e[15],
    };
  }
}
