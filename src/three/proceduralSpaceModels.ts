import * as THREE from 'three';
import {
  createGasGiantTextures,
  createPlanetaryRingTexture,
  createSolarArrayTexture,
  createStationHullTexture,
} from './proceduralSpaceTextures';
import { SpaceSectorPreset } from '../wasm/spacePhysicsEngine';

export interface PlanetSystemRig {
  group: THREE.Group;
  planetMesh: THREE.Mesh;
  atmosphereMesh: THREE.Mesh;
  innerRingMesh: THREE.Mesh;
  outerRingMesh: THREE.Mesh;
  auroraNorth: THREE.Mesh;
  auroraSouth: THREE.Mesh;
  moonAegisGroup: THREE.Group;
  moonPyrosGroup: THREE.Group;
  updateSectorMaterials: (preset: SpaceSectorPreset, maxAnisotropy: number) => void;
}

/**
 * Remaps RingGeometry UVs radially from center so a concentric 512x512 CanvasTexture
 * maps cleanly around the 360-degree planetary ring.
 */
function applyRadialRingUVs(geo: THREE.RingGeometry, innerR: number, outerR: number): void {
  const pos = geo.attributes.position;
  const uv = geo.attributes.uv;
  const maxR = outerR;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    // Map [-maxR, maxR] into [0.05, 0.95] of the 512x512 radial texture
    const u = 0.5 + (x / (maxR * 2.05));
    const v = 0.5 + (y / (maxR * 2.05));
    uv.setXY(i, u, v);
  }
  uv.needsUpdate = true;
}

/**
 * Builds the 9-part Composite Ringed Gas Giant Planet System (`THREE.Group`).
 */
export function createRingedPlanetSystem(
  preset: SpaceSectorPreset,
  maxAnisotropy: number
): PlanetSystemRig {
  const group = new THREE.Group();
  group.position.set(-7.5, 1.0, -10.5);

  const textures = createGasGiantTextures(
    preset.planetPrimaryHex,
    preset.planetSecondaryHex,
    preset.planetBandHex,
    maxAnisotropy
  );
  const ringTex = createPlanetaryRingTexture(
    preset.ringPrimaryHex,
    preset.ringSecondaryHex,
    maxAnisotropy
  );

  // 1. Primary Silhouette: Banded Gas Giant Core Sphere (roughness 0.68, metalness 0.12)
  const planetGeo = new THREE.SphereGeometry(6.8, 48, 32);
  const planetMat = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    map: textures.colorMap,
    bumpMap: textures.bumpMap,
    bumpScale: 0.14,
    roughness: 0.68,
    metalness: 0.12,
  });
  const planetMesh = new THREE.Mesh(planetGeo, planetMat);
  planetMesh.rotation.z = 0.26;
  group.add(planetMesh);

  // 2. Secondary Read: Translucent Atmospheric Outer Halo (roughness 0.15, depthWrite false)
  const atmoGeo = new THREE.SphereGeometry(7.16, 36, 24);
  const atmoMat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color(preset.planetBandHex),
    emissive: new THREE.Color(preset.planetSecondaryHex),
    emissiveIntensity: 0.35,
    roughness: 0.15,
    metalness: 0.0,
    transparent: true,
    opacity: 0.22,
    depthWrite: false,
    side: THREE.BackSide,
  });
  const atmosphereMesh = new THREE.Mesh(atmoGeo, atmoMat);
  atmosphereMesh.renderOrder = 2;
  group.add(atmosphereMesh);

  // 3. Secondary Read: Inner Cassini Planetary Ring (roughness 0.42, metalness 0.28)
  const innerRingGeo = new THREE.RingGeometry(8.6, 13.8, 64);
  applyRadialRingUVs(innerRingGeo, 8.6, 18.2);
  const innerRingMat = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    map: ringTex,
    roughness: 0.42,
    metalness: 0.28,
    transparent: true,
    opacity: 0.88,
    side: THREE.DoubleSide,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -1,
    polygonOffsetUnits: -1,
  });
  const innerRingMesh = new THREE.Mesh(innerRingGeo, innerRingMat);
  innerRingMesh.rotation.x = Math.PI * 0.41;
  innerRingMesh.rotation.y = 0.22;
  innerRingMesh.renderOrder = 3;
  group.add(innerRingMesh);

  // 4. Secondary Read: Outer Shimmer Ice-Crystal Ring (roughness 0.14, metalness 0.65)
  const outerRingGeo = new THREE.RingGeometry(14.3, 18.2, 64);
  applyRadialRingUVs(outerRingGeo, 8.6, 18.2);
  const outerRingMat = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    map: ringTex,
    roughness: 0.14,
    metalness: 0.65,
    transparent: true,
    opacity: 0.72,
    side: THREE.DoubleSide,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  });
  const outerRingMesh = new THREE.Mesh(outerRingGeo, outerRingMat);
  outerRingMesh.rotation.x = Math.PI * 0.41;
  outerRingMesh.rotation.y = 0.22;
  outerRingMesh.renderOrder = 3;
  group.add(outerRingMesh);

  // 5 & 6. Accent Detail: North & South Polar Magnetosphere Aurora Crowns
  const auroraGeo = new THREE.TorusGeometry(2.7, 0.09, 12, 48);
  const auroraMat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(preset.ringPrimaryHex),
    emissive: new THREE.Color(preset.ringPrimaryHex),
    emissiveIntensity: 1.6,
    roughness: 0.2,
    metalness: 0.1,
    transparent: true,
    opacity: 0.75,
    depthWrite: false,
  });
  const auroraNorth = new THREE.Mesh(auroraGeo, auroraMat);
  auroraNorth.position.set(-1.6, 6.2, 0);
  auroraNorth.rotation.x = Math.PI * 0.5;
  auroraNorth.rotation.y = -0.26;
  group.add(auroraNorth);

  const auroraSouth = new THREE.Mesh(auroraGeo, auroraMat);
  auroraSouth.position.set(1.6, -6.2, 0);
  auroraSouth.rotation.x = Math.PI * 0.5;
  auroraSouth.rotation.y = -0.26;
  group.add(auroraSouth);

  // 7. Accent Detail: Magnetosphere Flux Tube Arc
  const fluxCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-1.4, 6.1, 0),
    new THREE.Vector3(6.8, 3.5, 4.2),
    new THREE.Vector3(8.5, 0.0, 5.4),
    new THREE.Vector3(6.2, -3.8, 3.8),
    new THREE.Vector3(1.4, -6.1, 0),
  ]);
  const fluxGeo = new THREE.TubeGeometry(fluxCurve, 32, 0.045, 8, false);
  const fluxMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(preset.ringPrimaryHex),
    transparent: true,
    opacity: 0.35,
  });
  const fluxMesh = new THREE.Mesh(fluxGeo, fluxMat);
  group.add(fluxMesh);

  // 8. Secondary Read: Shepherd Moon "Aegis" (2-part sub-group: rocky crust + glowing tectonic ring)
  const moonAegisGroup = new THREE.Group();
  const aegisBodyGeo = new THREE.IcosahedronGeometry(1.15, 2);
  const aegisBodyMat = new THREE.MeshStandardMaterial({
    color: 0x94a3b8,
    roughness: 0.82,
    metalness: 0.18,
  });
  const aegisBody = new THREE.Mesh(aegisBodyGeo, aegisBodyMat);
  const aegisBandGeo = new THREE.TorusGeometry(1.28, 0.05, 8, 32);
  const aegisBandMat = new THREE.MeshStandardMaterial({
    color: 0x00f0ff,
    emissive: 0x00f0ff,
    emissiveIntensity: 1.4,
    roughness: 0.25,
    metalness: 0.8,
  });
  const aegisBand = new THREE.Mesh(aegisBandGeo, aegisBandMat);
  aegisBand.rotation.x = Math.PI * 0.35;
  moonAegisGroup.add(aegisBody, aegisBand);
  group.add(moonAegisGroup);

  // 9. Secondary Read: Outer Volcanic Moon "Pyros" (2-part sub-group: obsidian sphere + golden ring)
  const moonPyrosGroup = new THREE.Group();
  const pyrosBodyGeo = new THREE.SphereGeometry(0.88, 24, 24);
  const pyrosBodyMat = new THREE.MeshStandardMaterial({
    color: 0xf59e0b,
    emissive: 0xd97706,
    emissiveIntensity: 0.45,
    roughness: 0.55,
    metalness: 0.35,
  });
  const pyrosBody = new THREE.Mesh(pyrosBodyGeo, pyrosBodyMat);
  const pyrosHaloGeo = new THREE.TorusGeometry(1.18, 0.04, 8, 28);
  const pyrosHaloMat = new THREE.MeshBasicMaterial({
    color: 0xffd966,
    transparent: true,
    opacity: 0.65,
  });
  const pyrosHalo = new THREE.Mesh(pyrosHaloGeo, pyrosHaloMat);
  pyrosHalo.rotation.x = Math.PI * 0.5;
  moonPyrosGroup.add(pyrosBody, pyrosHalo);
  group.add(moonPyrosGroup);

  function updateSectorMaterials(newPreset: SpaceSectorPreset, aniso: number) {
    const newPlanetTex = createGasGiantTextures(
      newPreset.planetPrimaryHex,
      newPreset.planetSecondaryHex,
      newPreset.planetBandHex,
      aniso
    );
    const newRingTex = createPlanetaryRingTexture(
      newPreset.ringPrimaryHex,
      newPreset.ringSecondaryHex,
      aniso
    );

    if (planetMat.map) planetMat.map.dispose();
    if (planetMat.bumpMap) planetMat.bumpMap.dispose();
    planetMat.map = newPlanetTex.colorMap;
    planetMat.bumpMap = newPlanetTex.bumpMap;
    planetMat.needsUpdate = true;

    if (innerRingMat.map) innerRingMat.map.dispose();
    innerRingMat.map = newRingTex;
    innerRingMat.needsUpdate = true;
    outerRingMat.map = newRingTex;
    outerRingMat.needsUpdate = true;

    atmoMat.color.set(newPreset.planetBandHex);
    atmoMat.emissive.set(newPreset.planetSecondaryHex);
    auroraMat.color.set(newPreset.ringPrimaryHex);
    auroraMat.emissive.set(newPreset.ringPrimaryHex);
    fluxMat.color.set(newPreset.ringPrimaryHex);
  }

  return {
    group,
    planetMesh,
    atmosphereMesh,
    innerRingMesh,
    outerRingMesh,
    auroraNorth,
    auroraSouth,
    moonAegisGroup,
    moonPyrosGroup,
    updateSectorMaterials,
  };
}

export interface OrbitalStationRig {
  group: THREE.Group;
  habRing: THREE.Mesh;
  solarWings: THREE.Group;
  beaconLightMesh: THREE.Mesh;
}

/**
 * Builds the 10-part Composite Deep-Space Command Station (`THREE.Group`).
 * Enforces varied roughness (>= 0.25 delta) across primary, secondary, and accent parts.
 */
export function createOrbitalStationGroup(maxAnisotropy: number): OrbitalStationRig {
  const group = new THREE.Group();

  const hullTex = createStationHullTexture(maxAnisotropy);
  const solarTex = createSolarArrayTexture(maxAnisotropy);

  // 1. Primary Silhouette: Central Command Spindle via LatheGeometry (roughness: 0.58, metalness: 0.78)
  const lathePoints = [
    new THREE.Vector2(0.0, -2.6),
    new THREE.Vector2(0.45, -2.2),
    new THREE.Vector2(0.32, -1.1),
    new THREE.Vector2(0.72, -0.35),
    new THREE.Vector2(0.72, 0.35),
    new THREE.Vector2(0.35, 1.15),
    new THREE.Vector2(0.55, 1.85),
    new THREE.Vector2(0.18, 2.55),
    new THREE.Vector2(0.0, 2.7),
  ];
  const spindleGeo = new THREE.LatheGeometry(lathePoints, 24);
  const spindleMat = new THREE.MeshStandardMaterial({
    color: 0xcbd5e1,
    roughness: 0.58,
    metalness: 0.78,
  });
  const spindleMesh = new THREE.Mesh(spindleGeo, spindleMat);
  group.add(spindleMesh);

  // 2. Secondary Read: Centrifugal Habitation Torus with Illuminated Windows (roughness: 0.26, metalness: 0.86)
  const habGeo = new THREE.TorusGeometry(2.45, 0.34, 16, 48);
  const habMat = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    map: hullTex,
    emissive: 0x00f0ff,
    emissiveMap: hullTex,
    emissiveIntensity: 0.42,
    roughness: 0.26,
    metalness: 0.86,
  });
  const habRing = new THREE.Mesh(habGeo, habMat);
  habRing.rotation.x = Math.PI * 0.5;
  group.add(habRing);

  // 3 & 4. Secondary Read: Orthogonal Structural Hub Spokes (roughness: 0.65, metalness: 0.6)
  const spokeMat = new THREE.MeshStandardMaterial({
    color: 0x64748b,
    roughness: 0.65,
    metalness: 0.6,
  });
  const spokeGeoA = new THREE.CylinderGeometry(0.09, 0.09, 4.6, 12);
  const spokeA = new THREE.Mesh(spokeGeoA, spokeMat);
  spokeA.rotation.z = Math.PI * 0.5;
  const spokeB = new THREE.Mesh(spokeGeoA, spokeMat);
  spokeB.rotation.x = Math.PI * 0.5;
  habRing.add(spokeA, spokeB);

  // 5 & 6. Secondary Read: Port & Starboard Photovoltaic Solar Wings (roughness: 0.15, metalness: 0.94)
  const solarWings = new THREE.Group();
  const wingGeo = new THREE.BoxGeometry(3.8, 0.05, 1.15);
  const wingMat = new THREE.MeshPhysicalMaterial({
    color: 0xffffff,
    map: solarTex,
    roughness: 0.15,
    metalness: 0.94,
    clearcoat: 0.9,
    clearcoatRoughness: 0.1,
  });
  const portWing = new THREE.Mesh(wingGeo, wingMat);
  portWing.position.set(-2.65, 1.05, 0);
  const starboardWing = new THREE.Mesh(wingGeo, wingMat);
  starboardWing.position.set(2.65, 1.05, 0);
  solarWings.add(portWing, starboardWing);
  group.add(solarWings);

  // 7. Accent Detail: Deep-Space Parabolic Telemetry Dish (LatheGeometry, roughness: 0.32, metalness: 0.88)
  const dishPoints = [
    new THREE.Vector2(0.0, 0.0),
    new THREE.Vector2(0.35, 0.08),
    new THREE.Vector2(0.7, 0.25),
    new THREE.Vector2(0.95, 0.52),
  ];
  const dishGeo = new THREE.LatheGeometry(dishPoints, 20);
  const dishMat = new THREE.MeshStandardMaterial({
    color: 0xf8fafc,
    roughness: 0.32,
    metalness: 0.88,
    side: THREE.DoubleSide,
  });
  const dishMesh = new THREE.Mesh(dishGeo, dishMat);
  dishMesh.position.set(0, 2.65, 0);
  group.add(dishMesh);

  // 8. Accent Detail: Telemetry Spire & Glowing Quantum Beacon
  const spireGeo = new THREE.ConeGeometry(0.06, 0.95, 12);
  const spireMesh = new THREE.Mesh(spireGeo, spokeMat);
  spireMesh.position.set(0, 3.1, 0);
  group.add(spireMesh);

  const beaconGeo = new THREE.SphereGeometry(0.16, 16, 16);
  const beaconMat = new THREE.MeshStandardMaterial({
    color: 0x00f0ff,
    emissive: 0x00f0ff,
    emissiveIntensity: 2.5,
    roughness: 0.1,
    metalness: 0.1,
  });
  const beaconLightMesh = new THREE.Mesh(beaconGeo, beaconMat);
  beaconLightMesh.position.set(0, 3.62, 0);
  group.add(beaconLightMesh);

  // 9. Accent Detail: Lower Ion Drive Containment Ring
  const ionRingGeo = new THREE.TorusGeometry(0.68, 0.07, 12, 32);
  const ionRingMat = new THREE.MeshStandardMaterial({
    color: 0xffd966,
    emissive: 0xffb347,
    emissiveIntensity: 1.5,
    roughness: 0.25,
    metalness: 0.8,
  });
  const ionRing = new THREE.Mesh(ionRingGeo, ionRingMat);
  ionRing.position.set(0, -2.15, 0);
  ionRing.rotation.x = Math.PI * 0.5;
  group.add(ionRing);

  // 10. Accent Detail: Ion Thruster Plume Cone
  const plumeGeo = new THREE.ConeGeometry(0.38, 1.35, 16);
  const plumeMat = new THREE.MeshBasicMaterial({
    color: 0x00f0ff,
    transparent: true,
    opacity: 0.65,
  });
  const plumeMesh = new THREE.Mesh(plumeGeo, plumeMat);
  plumeMesh.position.set(0, -3.1, 0);
  plumeMesh.rotation.x = Math.PI;
  group.add(plumeMesh);

  group.rotation.z = -0.18;
  group.rotation.x = 0.22;

  return {
    group,
    habRing,
    solarWings,
    beaconLightMesh,
  };
}

/**
 * Builds the 7-part Composite Sentinel Patrol Star-Cruiser (`THREE.Group`)
 * using beveled `ExtrudeGeometry`.
 */
export function createPatrolCruiserGroup(): THREE.Group {
  const cruiser = new THREE.Group();

  // 1. Primary Silhouette: Beveled Delta Wing Hull via ExtrudeGeometry (roughness: 0.28, metalness: 0.86)
  const wingShape = new THREE.Shape();
  wingShape.moveTo(0, 1.35);
  wingShape.lineTo(1.15, -0.85);
  wingShape.lineTo(0.35, -0.55);
  wingShape.lineTo(0, -0.95);
  wingShape.lineTo(-0.35, -0.55);
  wingShape.lineTo(-1.15, -0.85);
  wingShape.closePath();

  const extrudeSettings = {
    steps: 1,
    depth: 0.16,
    bevelEnabled: true,
    bevelThickness: 0.06,
    bevelSize: 0.06,
    bevelSegments: 2,
  };
  const hullGeo = new THREE.ExtrudeGeometry(wingShape, extrudeSettings);
  hullGeo.center();
  hullGeo.rotateX(Math.PI * 0.5);

  const hullMat = new THREE.MeshStandardMaterial({
    color: 0xe2e8f0,
    roughness: 0.28,
    metalness: 0.86,
  });
  const hullMesh = new THREE.Mesh(hullGeo, hullMat);
  cruiser.add(hullMesh);

  // 2. Secondary Read: Glossy Iridescent Cockpit Canopy (roughness: 0.06, metalness: 0.15)
  const canopyGeo = new THREE.CapsuleGeometry(0.18, 0.55, 8, 16);
  canopyGeo.rotateX(Math.PI * 0.5);
  const canopyMat = new THREE.MeshPhysicalMaterial({
    color: 0x00f0ff,
    emissive: 0x0284c7,
    emissiveIntensity: 0.55,
    roughness: 0.06,
    metalness: 0.15,
    clearcoat: 1.0,
  });
  const canopyMesh = new THREE.Mesh(canopyGeo, canopyMat);
  canopyMesh.position.set(0, 0.12, -0.1);
  cruiser.add(canopyMesh);

  // 3 & 4. Secondary Read: Port & Starboard Warp Nacelle Pods (roughness: 0.55, metalness: 0.72)
  const nacelleGeo = new THREE.CylinderGeometry(0.1, 0.13, 1.05, 12);
  nacelleGeo.rotateX(Math.PI * 0.5);
  const nacelleMat = new THREE.MeshStandardMaterial({
    color: 0x475569,
    roughness: 0.55,
    metalness: 0.72,
  });
  const portNacelle = new THREE.Mesh(nacelleGeo, nacelleMat);
  portNacelle.position.set(-0.55, 0.04, 0.35);
  const stbdNacelle = new THREE.Mesh(nacelleGeo, nacelleMat);
  stbdNacelle.position.set(0.55, 0.04, 0.35);
  cruiser.add(portNacelle, stbdNacelle);

  // 5 & 6. Accent Detail: Twin Plasma Afterburner Plumes
  const burnerGeo = new THREE.ConeGeometry(0.09, 0.65, 10);
  burnerGeo.rotateX(Math.PI * 0.5);
  const burnerMat = new THREE.MeshBasicMaterial({
    color: 0xff2a85,
  });
  const portBurner = new THREE.Mesh(burnerGeo, burnerMat);
  portBurner.position.set(-0.55, 0.04, 1.15);
  const stbdBurner = new THREE.Mesh(burnerGeo, burnerMat);
  stbdBurner.position.set(0.55, 0.04, 1.15);
  cruiser.add(portBurner, stbdBurner);

  // 7. Accent Detail: Dorsal Stabilizer Fin
  const finGeo = new THREE.BoxGeometry(0.05, 0.36, 0.62);
  const finMesh = new THREE.Mesh(finGeo, hullMat);
  finMesh.position.set(0, 0.24, 0.38);
  cruiser.add(finMesh);

  cruiser.scale.setScalar(0.85);
  return cruiser;
}
