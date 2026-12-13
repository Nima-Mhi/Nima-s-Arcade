/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { createDeterministicRng, dampValue } from '../wasm/spacePhysicsEngine';
import {
  PIRATE_CAMERA_PRESETS,
  PIRATE_MODULE_CHOREOGRAPHY,
  PIRATE_SEA_PRESETS,
  PirateCameraPresetId,
  PirateSeaStateId,
  sampleOceanHeight,
  sampleShipPose,
} from './piratePresets';
import {
  PirateRigSystem,
  populatePirateCrewAndCampfire,
  sampleBeachLocalHeight,
  updatePirateCrewAndCampfire,
} from './pirateCrewAndProps';

export interface Pirate3DStateSnapshot {
  seaState: PirateSeaStateId;
  cameraPreset: PirateCameraPresetId;
  sailSpeed: number;
  zenMode: boolean;
  dockCollapsed: boolean;
  isPaused: boolean;
  broadsideCount: number;
}

export type Pirate3DStateListener = (state: Pirate3DStateSnapshot) => void;

function detectSoftwareWebGL(): boolean {
  try {
    const probeCanvas = document.createElement('canvas');
    const gl = probeCanvas.getContext('webgl2') || probeCanvas.getContext('webgl');
    if (!gl) return true;
    const dbg = gl.getExtension('WEBGL_debug_renderer_info');
    const param = dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER;
    const gpu = String(gl.getParameter(param) || '');
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return /SwiftShader|llvmpipe|softpipe|Software|Basic Render|WARP/i.test(gpu);
  } catch {
    return true;
  }
}

function createOakWoodTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d')!;
  const rng = createDeterministicRng(411);

  ctx.fillStyle = '#6c3e20';
  ctx.fillRect(0, 0, 512, 512);

  const plankHeight = 64;
  for (let row = 0; row < 8; row++) {
    const y = row * plankHeight;
    const toneShift = (rng() - 0.5) * 18;
    const r = Math.min(255, Math.max(40, Math.round(112 + toneShift)));
    const g = Math.min(255, Math.max(25, Math.round(64 + toneShift * 0.6)));
    const b = Math.min(255, Math.max(15, Math.round(34 + toneShift * 0.3)));
    ctx.fillStyle = `rgb(${r},${g},${b})`;
    ctx.fillRect(0, y + 2, 512, plankHeight - 4);

    // Fine grain streaks
    for (let s = 0; s < 26; s++) {
      const sy = y + 4 + rng() * (plankHeight - 8);
      ctx.strokeStyle = rng() > 0.5 ? 'rgba(38, 18, 8, 0.28)' : 'rgba(175, 118, 66, 0.16)';
      ctx.lineWidth = 1 + rng() * 1.6;
      ctx.beginPath();
      ctx.moveTo(0, sy);
      ctx.bezierCurveTo(170, sy + (rng() - 0.5) * 6, 340, sy + (rng() - 0.5) * 6, 512, sy);
      ctx.stroke();
    }

    // Plank seam
    ctx.fillStyle = '#2a1409';
    ctx.fillRect(0, y, 512, 3);
    const joinX = Math.floor(((row * 173 + 90) % 420) + 45);
    ctx.fillRect(joinX, y, 3, plankHeight);

    // Brass / iron nail pegs
    ctx.fillStyle = '#221107';
    ctx.beginPath();
    ctx.arc(joinX - 10, y + 14, 2.6, 0, Math.PI * 2);
    ctx.arc(joinX - 10, y + plankHeight - 14, 2.6, 0, Math.PI * 2);
    ctx.arc(joinX + 12, y + 14, 2.6, 0, Math.PI * 2);
    ctx.arc(joinX + 12, y + plankHeight - 14, 2.6, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  return tex;
}

function createPirateSailTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d')!;
  const rng = createDeterministicRng(829);

  // Warm parchment-linen sail cloth base
  const grad = ctx.createLinearGradient(0, 0, 0, 512);
  grad.addColorStop(0, '#f4ead2');
  grad.addColorStop(0.5, '#e8dac0');
  grad.addColorStop(1, '#d3c19e');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 512, 512);

  // Vertical canvas stitching strips
  for (let x = 64; x < 512; x += 64) {
    ctx.strokeStyle = 'rgba(120, 95, 65, 0.22)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 512);
    ctx.stroke();
  }
  // Subtle cloth weave noise
  for (let i = 0; i < 650; i++) {
    ctx.fillStyle = rng() > 0.5 ? 'rgba(255,255,255,0.08)' : 'rgba(95,70,45,0.06)';
    ctx.fillRect(rng() * 512, rng() * 512, 10 + rng() * 20, 2);
  }

  // Bold weathered Pirate crest in center of canvas
  ctx.save();
  ctx.translate(256, 250);
  // Crossed cutlass / bones behind skull
  ctx.strokeStyle = '#1b1a1f';
  ctx.lineWidth = 22;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(-115, -75);
  ctx.lineTo(115, 75);
  ctx.moveTo(115, -75);
  ctx.lineTo(-115, 75);
  ctx.stroke();

  // Skull cranium
  ctx.fillStyle = '#1b1a1f';
  ctx.beginPath();
  ctx.arc(0, -18, 62, 0, Math.PI * 2);
  ctx.fill();
  // Jaw
  ctx.fillRect(-34, 20, 68, 42);
  // Cheek notches / teeth cutouts
  ctx.fillStyle = '#e8dac0';
  ctx.beginPath();
  ctx.arc(-22, -14, 15, 0, Math.PI * 2);
  ctx.arc(22, -14, 15, 0, Math.PI * 2);
  ctx.fill();
  // Nose triangle
  ctx.beginPath();
  ctx.moveTo(0, 2);
  ctx.lineTo(-9, 18);
  ctx.lineTo(9, 18);
  ctx.closePath();
  ctx.fill();
  // Teeth bars
  for (let tx = -22; tx <= 22; tx += 14) {
    ctx.fillRect(tx - 3, 40, 6, 16);
  }
  ctx.restore();

  // Dark rope border hem
  ctx.strokeStyle = 'rgba(70, 48, 28, 0.55)';
  ctx.lineWidth = 10;
  ctx.strokeRect(5, 5, 502, 502);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createBeachTerrainTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d')!;
  const rng = createDeterministicRng(993);

  ctx.fillStyle = '#d9b578';
  ctx.fillRect(0, 0, 512, 512);

  for (let i = 0; i < 420; i++) {
    const x = rng() * 512;
    const y = rng() * 512;
    const r = 12 + rng() * 34;
    ctx.fillStyle = rng() > 0.48 ? 'rgba(235, 208, 150, 0.16)' : 'rgba(155, 118, 70, 0.14)';
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  for (let i = 0; i < 1800; i++) {
    ctx.fillStyle = rng() > 0.5 ? 'rgba(255, 245, 220, 0.2)' : 'rgba(110, 82, 46, 0.18)';
    ctx.fillRect(rng() * 512, rng() * 512, 2.5, 2.5);
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(3, 3);
  return tex;
}

/**
 * Generates a wind-billowed square sail geometry curved forward along -Z.
 */
function createBillowingSailGeometry(width: number, height: number, curveDepth: number): THREE.BufferGeometry {
  const geom = new THREE.PlaneGeometry(width, height, 10, 8);
  const pos = geom.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const nx = x / (width * 0.5);
    const ny = y / (height * 0.5);
    const belly = (1 - nx * nx * 0.65) * (1 - ny * ny * 0.72) * curveDepth;
    // Slight taper near yard top
    pos.setZ(i, -belly);
  }
  geom.computeVertexNormals();
  return geom;
}

export class PirateBackgroundController {
  private container: HTMLElement;
  private renderer: THREE.WebGLRenderer;
  private scene: THREE.Scene;
  private camera: THREE.PerspectiveCamera;
  private pmrem: THREE.PMREMGenerator | null = null;
  private envRT: THREE.WebGLRenderTarget | null = null;
  private isSoftwareGl: boolean;

  private sunLight: THREE.DirectionalLight;
  private hemiLight: THREE.HemisphereLight;
  private shipLanternLightA!: THREE.PointLight;
  private shipLanternLightB!: THREE.PointLight;
  private lighthouseSpotLight!: THREE.PointLight;

  private skyDomeUniforms: {
    uTopColor: { value: THREE.Color };
    uHorizonColor: { value: THREE.Color };
  };
  private sunOrbMesh!: THREE.Mesh;
  private sunOrbMat!: THREE.MeshBasicMaterial;

  private oceanUniforms: {
    uTime: { value: number };
    uAmp: { value: number };
  };
  private oceanMat!: THREE.MeshStandardMaterial;

  private galleonRoot!: THREE.Group;
  private coveGroup!: THREE.Group;
  private pirateRig: PirateRigSystem | null = null;
  private wakeRibbons: THREE.Mesh[] = [];
  private cannonFlashes: THREE.Mesh[] = [];
  private jollyRogerFlag!: THREE.Mesh;
  private mastPennants: THREE.Mesh[] = [];
  private cloudInstanced: THREE.InstancedMesh | null = null;
  private cloudCount = 12;

  private lighthouseHeadGroup!: THREE.Group;
  private lighthouseBeamCone!: THREE.Mesh;

  private buoys: { group: THREE.Group; baseX: number; baseZ: number; phase: number }[] = [];
  private seagullsMesh!: THREE.InstancedMesh;
  private seagullCount = 14;
  private dummyObj = new THREE.Object3D();
  private _colorTarget = new THREE.Color();

  private currentSeaState: PirateSeaStateId = 'lagoon';
  private currentCameraPreset: PirateCameraPresetId = 'horizon';
  private sailSpeed = 1.0;
  private smoothedSailSpeed = 1.0;
  private shipHeaveY = 0.25;
  private shipPitchX = 0;
  private shipRollZ = 0;
  private shipYawY = -Math.PI * 0.68;
  private zenMode = false;
  private dockCollapsed = false;
  private paused = true;
  private disposed = false;

  private elapsedTime = 0;
  private lastTimestamp = 0;
  private frameId = 0;
  private broadsideImpulse = 0;
  private broadsideFlashTimer = 0;
  private broadsideCount = 0;
  private voyageSurge = 0;

  // Camera smooth spring state & drag orbit
  private camPosX = PIRATE_CAMERA_PRESETS.horizon.posX;
  private camPosY = PIRATE_CAMERA_PRESETS.horizon.posY;
  private camPosZ = PIRATE_CAMERA_PRESETS.horizon.posZ;
  private camLookX = PIRATE_CAMERA_PRESETS.horizon.lookX;
  private camLookY = PIRATE_CAMERA_PRESETS.horizon.lookY;
  private camLookZ = PIRATE_CAMERA_PRESETS.horizon.lookZ;
  private camFov = PIRATE_CAMERA_PRESETS.horizon.fov;
  private dragAzimuth = 0;
  private dragElevation = 0;
  private dragDistanceOffset = 0;
  private isDragging = false;
  private lastPointerX = 0;
  private lastPointerY = 0;

  private oakTex: THREE.CanvasTexture;
  private sailTex: THREE.CanvasTexture;
  private sandTex: THREE.CanvasTexture;

  private listeners = new Set<Pirate3DStateListener>();

  constructor(container: HTMLElement) {
    this.container = container;

    this.isSoftwareGl = detectSoftwareWebGL();

    this.renderer = new THREE.WebGLRenderer({
      antialias: !this.isSoftwareGl,
      powerPreference: this.isSoftwareGl ? 'low-power' : 'high-performance',
      alpha: false,
      failIfMajorPerformanceCaveat: false,
    });
    this.renderer.setPixelRatio(this.isSoftwareGl ? 0.75 : Math.min(window.devicePixelRatio || 1, 2.0));
    this.renderer.setSize(window.innerWidth || 1280, window.innerHeight || 720);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.08;
    this.renderer.shadowMap.enabled = !this.isSoftwareGl;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    const canvas = this.renderer.domElement;
    canvas.id = 'threePiratesBgCanvas';
    canvas.setAttribute('data-testid', 'three-pirates-bg-canvas');
    canvas.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;z-index:1;display:block;pointer-events:none;';
    this.container.appendChild(canvas);

    this.scene = new THREE.Scene();
    const initPreset = PIRATE_SEA_PRESETS[this.currentSeaState];
    this.scene.background = new THREE.Color(initPreset.fogHex);
    this.scene.fog = new THREE.FogExp2(initPreset.fogHex, initPreset.fogDensity);

    this.camera = new THREE.PerspectiveCamera(
      this.camFov,
      (window.innerWidth || 1280) / Math.max(1, window.innerHeight || 720),
      0.2,
      260
    );
    this.camera.position.set(this.camPosX, this.camPosY, this.camPosZ);
    this.camera.lookAt(this.camLookX, this.camLookY, this.camLookZ);

    try {
      this.pmrem = new THREE.PMREMGenerator(this.renderer);
      this.envRT = this.pmrem.fromScene(new RoomEnvironment(), 0.04);
      this.scene.environment = this.envRT.texture;
      this.scene.environmentIntensity = 0.65;
    } catch {
      this.scene.environment = null;
    }

    // 3-Texture Budget (Oak timber, Jolly Roger parchment sail, Beach terrain)
    this.oakTex = createOakWoodTexture();
    this.sailTex = createPirateSailTexture();
    this.sandTex = createBeachTerrainTexture();
    const maxAniso = Math.min(8, this.renderer.capabilities.getMaxAnisotropy());
    this.oakTex.anisotropy = maxAniso;
    this.sailTex.anisotropy = maxAniso;
    this.sandTex.anisotropy = maxAniso;

    // Sky Dome + Solar/Lunar Disc
    this.skyDomeUniforms = {
      uTopColor: { value: new THREE.Color(initPreset.skyTopHex) },
      uHorizonColor: { value: new THREE.Color(initPreset.skyHorizonHex) },
    };
    this.buildSkyAndSun(initPreset);

    // Lighting Rig
    this.hemiLight = new THREE.HemisphereLight(
      initPreset.hemiSkyHex,
      initPreset.hemiGroundHex,
      initPreset.hemiIntensity
    );
    this.scene.add(this.hemiLight);

    this.sunLight = new THREE.DirectionalLight(initPreset.sunColorHex, initPreset.sunIntensity);
    this.sunLight.position.set(...initPreset.sunPos);
    this.sunLight.castShadow = !this.isSoftwareGl;
    if (this.sunLight.castShadow) {
      this.sunLight.shadow.mapSize.set(1024, 1024);
      this.sunLight.shadow.camera.near = 2;
      this.sunLight.shadow.camera.far = 90;
      this.sunLight.shadow.camera.left = -28;
      this.sunLight.shadow.camera.right = 28;
      this.sunLight.shadow.camera.top = 24;
      this.sunLight.shadow.camera.bottom = -18;
      this.sunLight.shadow.bias = -0.0005;
    }
    this.scene.add(this.sunLight);

    // Ocean Surface Uniforms & Shader Plane
    this.oceanUniforms = {
      uTime: { value: 0 },
      uAmp: { value: initPreset.waveAmplitude },
    };
    this.buildOceanSurface(initPreset);

    // Hero Pirate Galleon
    this.buildPirateGalleonGroup(initPreset);

    // Archipelago Islands & Floating Buoys
    this.buildTreasureCoveIsland();
    this.pirateRig = populatePirateCrewAndCampfire({
      galleonRoot: this.galleonRoot,
      coveGroup: this.coveGroup,
      oakTex: this.oakTex,
      isSoftwareGl: this.isSoftwareGl,
    });
    this.buildLighthouseIslet(initPreset);
    this.buildHarborPropsAndRocks();
    this.buildSeagullFlock();

    this.attachEvents();
    this.syncWithArcadeTheme();
  }

  private buildSkyAndSun(preset: typeof PIRATE_SEA_PRESETS.lagoon): void {
    const skyGeo = new THREE.SphereGeometry(155, 32, 20);
    const skyMat = new THREE.ShaderMaterial({
      side: THREE.BackSide,
      depthWrite: false,
      fog: false,
      uniforms: this.skyDomeUniforms,
      vertexShader: `
        varying vec3 vWorldPos;
        void main() {
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vWorldPos = wp.xyz;
          gl_Position = projectionMatrix * viewMatrix * wp;
        }
      `,
      fragmentShader: `
        uniform vec3 uTopColor;
        uniform vec3 uHorizonColor;
        varying vec3 vWorldPos;
        void main() {
          float h = clamp(normalize(vWorldPos).y * 1.45, 0.0, 1.0);
          vec3 col = mix(uHorizonColor, uTopColor, pow(h, 0.72));
          gl_FragColor = vec4(col, 1.0);
          #include <colorspace_fragment>
        }
      `,
    });
    const skyDome = new THREE.Mesh(skyGeo, skyMat);
    skyDome.renderOrder = -10;
    this.scene.add(skyDome);

    this.sunOrbMat = new THREE.MeshBasicMaterial({
      color: preset.sunColorHex,
      fog: false,
    });
    this.sunOrbMesh = new THREE.Mesh(new THREE.SphereGeometry(3.4, 24, 18), this.sunOrbMat);
    this.sunOrbMesh.position.set(preset.sunPos[0] * 2.2, preset.sunPos[1] * 1.45, preset.sunPos[2] * 2.3);
    this.scene.add(this.sunOrbMesh);

    // Distant Layered Cumulus Horizon Clouds
    const cloudMat = new THREE.MeshBasicMaterial({
      color: 0xf8fafc,
      transparent: true,
      opacity: 0.74,
    });
    this.cloudInstanced = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(3.6, 1), cloudMat, this.cloudCount);
    const rng = createDeterministicRng(733);
    for (let i = 0; i < this.cloudCount; i++) {
      const ang = -Math.PI * 0.92 + (i / (this.cloudCount - 1)) * Math.PI * 0.84;
      const dist = 76 + (i % 3) * 14;
      this.dummyObj.position.set(
        Math.cos(ang) * dist,
        17 + (i % 4) * 3.8 + rng() * 2.5,
        Math.sin(ang) * dist - 14
      );
      this.dummyObj.rotation.set(0, rng() * Math.PI, 0);
      this.dummyObj.scale.set(2.4 + rng() * 1.4, 0.72 + rng() * 0.35, 1.15 + rng() * 0.5);
      this.dummyObj.updateMatrix();
      this.cloudInstanced.setMatrixAt(i, this.dummyObj.matrix);
    }
    this.cloudInstanced.instanceMatrix.needsUpdate = true;
    this.cloudInstanced.computeBoundingSphere();
    this.scene.add(this.cloudInstanced);
  }

  private buildOceanSurface(preset: typeof PIRATE_SEA_PRESETS.lagoon): void {
    const segs = this.isSoftwareGl ? 40 : 72;
    const oceanGeo = new THREE.PlaneGeometry(230, 230, segs, segs);
    oceanGeo.rotateX(-Math.PI / 2);

    this.oceanMat = new THREE.MeshStandardMaterial({
      color: preset.waterShallowHex,
      emissive: preset.waterDeepHex,
      emissiveIntensity: 0.42,
      roughness: 0.16,
      metalness: 0.24,
      flatShading: false,
    });

    const uRef = this.oceanUniforms;
    this.oceanMat.onBeforeCompile = shader => {
      shader.uniforms.uTime = uRef.uTime;
      shader.uniforms.uAmp = uRef.uAmp;
      shader.vertexShader =
        `
        uniform float uTime;
        uniform float uAmp;
        float oceanWave(vec2 xz, float t, float amp) {
          float w1 = sin(xz.x * 0.16 + t * 1.45) * 0.48;
          float w2 = cos(xz.y * 0.14 - t * 1.15) * 0.34;
          float w3 = sin((xz.x * 0.11 + xz.y * 0.13) + t * 1.9) * 0.18;
          return (w1 + w2 + w3) * amp;
        }
      ` + shader.vertexShader;

      shader.vertexShader = shader.vertexShader.replace(
        '#include <beginnormal_vertex>',
        `
        #include <beginnormal_vertex>
        float eps = 0.45;
        float hC = oceanWave(position.xz, uTime, uAmp);
        float hR = oceanWave(position.xz + vec2(eps, 0.0), uTime, uAmp);
        float hF = oceanWave(position.xz + vec2(0.0, eps), uTime, uAmp);
        objectNormal = normalize(vec3(hC - hR, eps, hC - hF));
        `
      );

      shader.vertexShader = shader.vertexShader.replace(
        '#include <begin_vertex>',
        `
        #include <begin_vertex>
        transformed.y += oceanWave(position.xz, uTime, uAmp);
        `
      );
    };

    const oceanMesh = new THREE.Mesh(oceanGeo, this.oceanMat);
    oceanMesh.receiveShadow = !this.isSoftwareGl;
    oceanMesh.position.y = 0;
    this.scene.add(oceanMesh);
  }

  private buildPirateGalleonGroup(preset: typeof PIRATE_SEA_PRESETS.lagoon): void {
    this.galleonRoot = new THREE.Group();
    this.galleonRoot.position.set(-0.6, 0.25, -1.2);
    this.galleonRoot.rotation.y = -Math.PI * 0.68;

    const hullWoodMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      map: this.oakTex,
      roughness: 0.78,
      metalness: 0.08,
    });
    const darkKeelMat = new THREE.MeshStandardMaterial({
      color: 0x2b170c,
      roughness: 0.85,
      metalness: 0.06,
    });
    const brassMat = new THREE.MeshStandardMaterial({
      color: 0xf4c44e,
      roughness: 0.24,
      metalness: 0.86,
    });
    const cannonIronMat = new THREE.MeshStandardMaterial({
      color: 0x2b313a,
      roughness: 0.36,
      metalness: 0.78,
    });
    const crimsonTrimMat = new THREE.MeshStandardMaterial({
      color: 0x8f1d24,
      roughness: 0.56,
      metalness: 0.12,
    });
    const sailMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      map: this.sailTex,
      roughness: 0.88,
      metalness: 0.02,
      side: THREE.DoubleSide,
    });
    const creamSailMat = new THREE.MeshStandardMaterial({
      color: 0xf2e7cd,
      roughness: 0.9,
      metalness: 0.02,
      side: THREE.DoubleSide,
    });
    const lanternGlowMat = new THREE.MeshBasicMaterial({ color: 0xffd275 });

    // 1. Extruded Carved Galleon Hull Profile
    const hullShape = new THREE.Shape();
    hullShape.moveTo(0, -5.8); // sharp bow point in 2D shape -> rotated to Z
    hullShape.quadraticCurveTo(2.15, -3.2, 2.25, 0.4);
    hullShape.quadraticCurveTo(2.1, 3.8, 1.55, 5.2);
    hullShape.lineTo(-1.55, 5.2);
    hullShape.quadraticCurveTo(-2.1, 3.8, -2.25, 0.4);
    hullShape.quadraticCurveTo(-2.15, -3.2, 0, -5.8);

    const hullGeo = new THREE.ExtrudeGeometry(hullShape, {
      depth: 2.35,
      bevelEnabled: true,
      bevelThickness: 0.38,
      bevelSize: 0.32,
      bevelSegments: 3,
      curveSegments: 16,
    });
    hullGeo.rotateX(Math.PI / 2);
    const hullMesh = new THREE.Mesh(hullGeo, hullWoodMat);
    hullMesh.position.y = 1.65;
    hullMesh.castShadow = !this.isSoftwareGl;
    hullMesh.receiveShadow = !this.isSoftwareGl;
    this.galleonRoot.add(hullMesh);

    // Keel & crimson gunwale trim stripe
    const keel = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.95, 10.6), darkKeelMat);
    keel.position.set(0, -0.75, 0);
    this.galleonRoot.add(keel);

    const railTrim = new THREE.Mesh(new THREE.BoxGeometry(4.48, 0.24, 8.6), crimsonTrimMat);
    railTrim.position.set(0, 1.72, 0.55);
    this.galleonRoot.add(railTrim);

    // 2. Deck Plank Floor & Quarterdeck Stern Castle
    const mainDeck = new THREE.Mesh(new THREE.BoxGeometry(3.75, 0.2, 8.2), hullWoodMat);
    mainDeck.position.set(0, 1.62, 0.4);
    mainDeck.receiveShadow = !this.isSoftwareGl;
    this.galleonRoot.add(mainDeck);

    const quarterDeck = new THREE.Mesh(new THREE.BoxGeometry(3.45, 1.25, 3.3), hullWoodMat);
    quarterDeck.position.set(0, 2.25, 3.45);
    quarterDeck.castShadow = !this.isSoftwareGl;
    this.galleonRoot.add(quarterDeck);

    const sternRoof = new THREE.Mesh(new THREE.BoxGeometry(3.65, 0.22, 3.5), crimsonTrimMat);
    sternRoof.position.set(0, 2.95, 3.45);
    this.galleonRoot.add(sternRoof);

    // Glowing Stern Cabin Gallery Windows
    for (const wx of [-0.92, 0, 0.92]) {
      const winFrame = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.62, 0.14), brassMat);
      winFrame.position.set(wx, 2.38, 5.12);
      const winGlass = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.48), lanternGlowMat);
      winGlass.position.set(wx, 2.38, 5.21);
      this.galleonRoot.add(winFrame, winGlass);
    }

    // Helm Ship's Wheel & Brass Binnacle
    const wheelRim = new THREE.Mesh(new THREE.TorusGeometry(0.46, 0.06, 8, 20), brassMat);
    wheelRim.position.set(0, 3.55, 2.55);
    const wheelPedestal = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, 0.72, 8), darkKeelMat);
    wheelPedestal.position.set(0, 3.25, 2.68);
    this.galleonRoot.add(wheelRim, wheelPedestal);

    // Foredeck & Bowsprit Spar with Golden Prow Figurehead
    const foreDeck = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.55, 2.4), hullWoodMat);
    foreDeck.position.set(0, 1.92, -3.35);
    this.galleonRoot.add(foreDeck);

    const bowsprit = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.17, 4.8, 10), darkKeelMat);
    bowsprit.rotation.x = Math.PI * 0.36;
    bowsprit.position.set(0, 2.85, -6.5);
    this.galleonRoot.add(bowsprit);

    const figurehead = new THREE.Mesh(new THREE.OctahedronGeometry(0.36, 1), brassMat);
    figurehead.scale.set(0.75, 1.35, 1.2);
    figurehead.position.set(0, 1.88, -5.68);
    this.galleonRoot.add(figurehead);

    // 3. Masts, Yards, Crow's Nests & Billowing Sails
    const mastConfigs = [
      { z: 0.0, height: 8.6, radius: 0.19, sailW: 5.2, sailH: 3.6, topSailW: 3.7, topSailH: 2.3, hasEmblem: true },
      { z: -2.9, height: 7.2, radius: 0.16, sailW: 4.1, sailH: 2.9, topSailW: 2.9, topSailH: 1.9, hasEmblem: false },
      { z: 3.4, height: 5.9, radius: 0.14, sailW: 3.1, sailH: 2.3, topSailW: 0, topSailH: 0, hasEmblem: false },
    ];

    mastConfigs.forEach((m, idx) => {
      const mastMesh = new THREE.Mesh(
        new THREE.CylinderGeometry(m.radius * 0.65, m.radius, m.height, 10),
        darkKeelMat
      );
      const baseY = idx === 2 ? 2.9 : 1.6;
      mastMesh.position.set(0, baseY + m.height * 0.5, m.z);
      mastMesh.castShadow = !this.isSoftwareGl;
      this.galleonRoot.add(mastMesh);

      // Lower Yard & Main Square Sail
      const lowerYardY = baseY + m.height * 0.56;
      const lowerYard = new THREE.Mesh(
        new THREE.CylinderGeometry(0.07, 0.07, m.sailW + 0.7, 8),
        darkKeelMat
      );
      lowerYard.rotation.z = Math.PI / 2;
      lowerYard.position.set(0, lowerYardY, m.z - 0.16);
      this.galleonRoot.add(lowerYard);

      const mainSail = new THREE.Mesh(
        createBillowingSailGeometry(m.sailW, m.sailH, 0.85),
        m.hasEmblem ? sailMat : creamSailMat
      );
      mainSail.position.set(0, lowerYardY - m.sailH * 0.48, m.z - 0.25);
      mainSail.castShadow = !this.isSoftwareGl;
      this.galleonRoot.add(mainSail);

      // Crow's Nest + Upper Sail
      if (m.topSailW > 0) {
        const nestY = baseY + m.height * 0.68;
        const nest = new THREE.Mesh(new THREE.CylinderGeometry(0.48, 0.34, 0.44, 10), hullWoodMat);
        nest.position.set(0, nestY, m.z);
        this.galleonRoot.add(nest);

        const topYardY = baseY + m.height * 0.89;
        const topYard = new THREE.Mesh(
          new THREE.CylinderGeometry(0.055, 0.055, m.topSailW + 0.5, 8),
          darkKeelMat
        );
        topYard.rotation.z = Math.PI / 2;
        topYard.position.set(0, topYardY, m.z - 0.14);
        this.galleonRoot.add(topYard);

        const topSail = new THREE.Mesh(
          createBillowingSailGeometry(m.topSailW, m.topSailH, 0.58),
          creamSailMat
        );
        topSail.position.set(0, topYardY - m.topSailH * 0.48, m.z - 0.2);
        this.galleonRoot.add(topSail);
      }
    });

    // Forward Triangular Jib Sail along bowsprit stay
    const jibGeo = new THREE.BufferGeometry();
    const jibVerts = new Float32Array([
      0, 7.6, -2.9,
      0.32, 3.2, -7.8,
      0, 3.5, -3.1,
    ]);
    jibGeo.setAttribute('position', new THREE.BufferAttribute(jibVerts, 3));
    jibGeo.computeVertexNormals();
    this.galleonRoot.add(new THREE.Mesh(jibGeo, creamSailMat));

    // Jolly Roger Flag at Mainmast Peak with white skull emblem
    const flagMat = new THREE.MeshStandardMaterial({
      color: 0x111216,
      roughness: 0.78,
      side: THREE.DoubleSide,
    });
    const whiteFlagMarkMat = new THREE.MeshBasicMaterial({ color: 0xf8fafc, side: THREE.DoubleSide });
    this.jollyRogerFlag = new THREE.Mesh(new THREE.PlaneGeometry(1.65, 0.96, 6, 2), flagMat);
    this.jollyRogerFlag.position.set(0, 10.1, 0.85);
    this.jollyRogerFlag.rotation.y = Math.PI / 2;
    const flagSkull = new THREE.Mesh(new THREE.CircleGeometry(0.19, 10), whiteFlagMarkMat);
    flagSkull.position.set(0, 0.08, 0.015);
    const flagSkullBack = flagSkull.clone();
    flagSkullBack.position.z = -0.015;
    flagSkullBack.rotation.y = Math.PI;
    const boneA = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.08), whiteFlagMarkMat);
    boneA.position.set(0, -0.1, 0.015);
    boneA.rotation.z = 0.45;
    const boneB = boneA.clone();
    boneB.rotation.z = -0.45;
    this.jollyRogerFlag.add(flagSkull, flagSkullBack, boneA, boneB);
    this.galleonRoot.add(this.jollyRogerFlag);

    // Foremast & Mizzen Red-Gold Swallowtail Pennants
    const pennantMat = new THREE.MeshStandardMaterial({
      color: 0xb91c1c,
      roughness: 0.72,
      side: THREE.DoubleSide,
    });
    for (const [py, pz, pw] of [
      [8.85, -2.9, 1.15],
      [8.82, 3.4, 0.95],
    ]) {
      const pennant = new THREE.Mesh(new THREE.ConeGeometry(0.19, pw, 3), pennantMat);
      pennant.rotation.x = Math.PI / 2;
      pennant.position.set(0, py, pz + pw * 0.45);
      this.galleonRoot.add(pennant);
      this.mastPennants.push(pennant);
    }

    // 4. Broadside Cannons + Wooden Gun Carriages + Muzzle Flash Meshes
    const flashMat = new THREE.MeshBasicMaterial({
      color: 0xffb347,
      transparent: true,
      opacity: 0,
      depthWrite: false,
    });
    for (const side of [-1, 1]) {
      for (const cz of [-1.2, 0.2, 1.6]) {
        const cannon = new THREE.Mesh(
          new THREE.CylinderGeometry(0.11, 0.16, 0.88, 10),
          cannonIronMat
        );
        cannon.rotation.z = side * (Math.PI / 2);
        cannon.position.set(side * 2.18, 1.38, cz);
        this.galleonRoot.add(cannon);

        // Oak Gun Carriage on deck behind cannon
        const carriage = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.22, 0.36), hullWoodMat);
        carriage.position.set(side * 1.62, 1.72, cz);
        this.galleonRoot.add(carriage);

        const flash = new THREE.Mesh(new THREE.SphereGeometry(0.55, 10, 8), flashMat);
        flash.scale.set(1.5, 0.9, 0.9);
        flash.position.set(side * 2.85, 1.38, cz);
        this.galleonRoot.add(flash);
        this.cannonFlashes.push(flash);
      }
    }

    // Dual Warm Deck Lanterns (PointLights)
    const lanternHousingA = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.42, 0.28), lanternGlowMat);
    lanternHousingA.position.set(0, 3.45, 5.15);
    this.galleonRoot.add(lanternHousingA);

    this.shipLanternLightA = new THREE.PointLight(preset.lanternColorHex, preset.lanternIntensity, 16, 1.6);
    this.shipLanternLightA.position.set(0, 3.55, 5.5);
    this.galleonRoot.add(this.shipLanternLightA);

    const lanternHousingB = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.34, 0.24), lanternGlowMat);
    lanternHousingB.position.set(0, 2.95, -4.6);
    this.galleonRoot.add(lanternHousingB);

    this.shipLanternLightB = new THREE.PointLight(preset.lanternColorHex, preset.lanternIntensity * 0.75, 14, 1.6);
    this.shipLanternLightB.position.set(0, 3.1, -4.85);
    this.galleonRoot.add(this.shipLanternLightB);

    // 5. Sea-Foam Wake Ribbons behind stern & bow spray
    const wakeMat = new THREE.MeshBasicMaterial({
      color: preset.waterFoamHex,
      transparent: true,
      opacity: 0.46,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
    for (let w = 0; w < 3; w++) {
      const wakeMesh = new THREE.Mesh(
        new THREE.RingGeometry(1.1 + w * 0.65, 1.48 + w * 0.78, 22, 1, Math.PI * 0.15, Math.PI * 0.7),
        wakeMat.clone()
      );
      wakeMesh.rotation.x = -Math.PI / 2;
      wakeMesh.position.set(0, 0.08, 5.6 + w * 1.45);
      this.galleonRoot.add(wakeMesh);
      this.wakeRibbons.push(wakeMesh);
    }

    this.scene.add(this.galleonRoot);
  }

  private buildTreasureCoveIsland(): void {
    const cove = new THREE.Group();
    cove.position.set(-16.2, -0.35, -9.2);
    this.coveGroup = cove;

    const sandMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      map: this.sandTex,
      roughness: 0.92,
      metalness: 0.02,
    });
    const cliffMat = new THREE.MeshStandardMaterial({
      color: 0x4b4744,
      roughness: 0.88,
      metalness: 0.06,
      flatShading: true,
    });
    const palmTrunkMat = new THREE.MeshStandardMaterial({
      color: 0x6f4a28,
      roughness: 0.86,
    });
    const frondMat = new THREE.MeshStandardMaterial({
      color: 0x257c42,
      roughness: 0.66,
      side: THREE.DoubleSide,
    });
    const goldMat = new THREE.MeshStandardMaterial({
      color: 0xffcf40,
      roughness: 0.2,
      metalness: 0.9,
    });
    const chestWoodMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      map: this.oakTex,
      roughness: 0.74,
    });

    // Grounded Sloped Beach Dome extending safely below wave troughs
    const beachGeo = new THREE.SphereGeometry(7.2, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.62);
    const beachMesh = new THREE.Mesh(beachGeo, sandMat);
    beachMesh.scale.set(1.48, 0.58, 1.24);
    beachMesh.position.y = -0.88;
    beachMesh.receiveShadow = !this.isSoftwareGl;
    beachMesh.castShadow = !this.isSoftwareGl;
    cove.add(beachMesh);

    // Rocky Volcanic Outcrop
    const cliff = new THREE.Mesh(new THREE.DodecahedronGeometry(3.4, 1), cliffMat);
    cliff.scale.set(1.2, 1.45, 0.95);
    cliff.position.set(-2.4, 2.4, -1.6);
    cliff.castShadow = !this.isSoftwareGl;
    cove.add(cliff);

    const cliffB = new THREE.Mesh(new THREE.DodecahedronGeometry(2.1, 1), cliffMat);
    cliffB.scale.set(1.3, 0.9, 1.1);
    cliffB.position.set(-4.6, 1.3, 0.8);
    cove.add(cliffB);

    // Timber Dock Pier & Pilings extending from sandy shore out into turquoise lagoon (clear of Galleon hull)
    for (const px of [8.2, 9.7, 11.2]) {
      for (const pz of [2.65, 3.95]) {
        const piling = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.16, 2.9, 8), chestWoodMat);
        piling.position.set(px, 0.2, pz);
        cove.add(piling);
      }
    }
    const jetty = new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.18, 1.65), chestWoodMat);
    jetty.position.set(9.6, 1.38, 3.3);
    jetty.castShadow = !this.isSoftwareGl;
    cove.add(jetty);

    // Two Banded Treasure Chests (one ajar with glowing jewels & gold) + Piles of Gold Doubloons
    const gemRubyMat = new THREE.MeshStandardMaterial({ color: 0xef4444, roughness: 0.18, metalness: 0.2 });
    const gemEmeraldMat = new THREE.MeshStandardMaterial({ color: 0x10b981, roughness: 0.18, metalness: 0.2 });
    for (const [idx, [cx, cz, ry]] of [
      [3.55, 1.15, 0.35],
      [2.85, 3.45, -0.45],
    ].entries()) {
      const cy = sampleBeachLocalHeight(cx, cz) + 0.22;
      const chest = new THREE.Group();
      chest.position.set(cx, cy, cz);
      chest.rotation.y = ry;
      const base = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.52, 0.64), chestWoodMat);
      const lidPivot = new THREE.Group();
      lidPivot.position.set(0, 0.26, -0.32);
      if (idx === 0) lidPivot.rotation.x = -0.68; // Primary chest cracked open revealing gold & gems
      const lid = new THREE.Mesh(
        new THREE.CylinderGeometry(0.32, 0.32, 0.95, 10, 1, false, 0, Math.PI),
        chestWoodMat
      );
      lid.rotation.z = Math.PI / 2;
      lid.position.set(0, 0, 0.32);
      const trimBand = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.12, 0.68), goldMat);
      lidPivot.add(lid);
      chest.add(base, lidPivot, trimBand);

      if (idx === 0) {
        const lootPile = new THREE.Mesh(new THREE.SphereGeometry(0.28, 8, 6), goldMat);
        lootPile.scale.set(1.3, 0.45, 0.9);
        lootPile.position.set(0, 0.26, 0.02);
        const ruby = new THREE.Mesh(new THREE.OctahedronGeometry(0.11, 0), gemRubyMat);
        ruby.position.set(-0.18, 0.38, 0.08);
        const emerald = new THREE.Mesh(new THREE.OctahedronGeometry(0.1, 0), gemEmeraldMat);
        emerald.position.set(0.19, 0.37, 0.06);
        chest.add(lootPile, ruby, emerald);
      }
      cove.add(chest);
    }
    // Gold coin mounds beside chests
    for (let i = 0; i < 6; i++) {
      const coinX = 2.95 + i * 0.24;
      const coinZ = 2.65 + (i % 3) * 0.22;
      const coinY = sampleBeachLocalHeight(coinX, coinZ) + 0.04;
      const coin = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.25, 0.14, 10), goldMat);
      coin.position.set(coinX, coinY, coinZ);
      cove.add(coin);
    }

    // Driftwood "X Marks the Spot" Treasure Signpost & Tide-line Shoreline Stones
    const signX = 4.35;
    const signZ = 0.45;
    const signY = sampleBeachLocalHeight(signX, signZ);
    const signGrp = new THREE.Group();
    signGrp.position.set(signX, signY - 0.05, signZ);
    signGrp.rotation.y = -0.35;
    const signPost = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.35, 7), palmTrunkMat);
    signPost.position.y = 0.66;
    const signBoard = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.26, 0.07), chestWoodMat);
    signBoard.position.set(0.08, 1.15, 0.04);
    signBoard.rotation.z = -0.14;
    const xBarA = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.05, 0.09), gemRubyMat);
    xBarA.position.set(0.08, 1.15, 0.045);
    xBarA.rotation.z = 0.65;
    const xBarB = xBarA.clone();
    xBarB.rotation.z = -0.65;
    signGrp.add(signPost, signBoard, xBarA, xBarB);
    cove.add(signGrp);

    // Tropical Ground Fern Clusters & Tide-Pool Shoreline Rocks on Island
    for (const [fx, fz] of [
      [-1.1, -0.45],
      [-2.3, 1.2],
      [1.8, -1.5],
      [-0.4, -2.1],
      [3.6, -0.8],
    ]) {
      const fy = sampleBeachLocalHeight(fx, fz);
      const bush = new THREE.Group();
      bush.position.set(fx, fy - 0.04, fz);
      for (let b = 0; b < 5; b++) {
        const blade = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.65, 5), frondMat);
        const ang = (b / 5) * Math.PI * 2;
        blade.rotation.z = -0.78;
        blade.rotation.y = ang;
        blade.position.set(Math.cos(ang) * 0.22, 0.24, Math.sin(ang) * 0.22);
        bush.add(blade);
      }
      cove.add(bush);
    }

    for (const [rx, rz, rs] of [
      [-7.2, 2.5, 0.65],
      [-4.2, 6.1, 0.58],
      [6.4, -3.8, 0.72],
      [7.8, -0.6, 0.55],
    ]) {
      const ry = sampleBeachLocalHeight(rx, rz);
      const stone = new THREE.Mesh(new THREE.DodecahedronGeometry(rs, 0), cliffMat);
      stone.scale.set(1.25, 0.62, 1.0);
      stone.position.set(rx, ry, rz);
      cove.add(stone);
    }

    // 4 Curved Tropical Palm Trees grounded on beach dome height
    const palmSpecs = [
      { x: 0.4, z: -0.6, leanX: 1.4, leanZ: 1.1, h: 4.8 },
      { x: -1.65, z: 1.85, leanX: -0.9, leanZ: 1.4, h: 4.1 },
      { x: 2.6, z: -1.8, leanX: 1.3, leanZ: -0.8, h: 4.4 },
      { x: -3.2, z: -2.5, leanX: -0.9, leanZ: 1.3, h: 3.9 },
    ];
    palmSpecs.forEach(p => {
      const py = sampleBeachLocalHeight(p.x, p.z);
      const curve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(p.x, py - 0.35, p.z),
        new THREE.Vector3(p.x + p.leanX * 0.35, py + p.h * 0.45, p.z + p.leanZ * 0.35),
        new THREE.Vector3(p.x + p.leanX, py + p.h, p.z + p.leanZ),
      ]);
      const trunk = new THREE.Mesh(new THREE.TubeGeometry(curve, 10, 0.18, 7, false), palmTrunkMat);
      trunk.castShadow = !this.isSoftwareGl;
      cove.add(trunk);

      const crown = new THREE.Group();
      crown.position.set(p.x + p.leanX, py + p.h, p.z + p.leanZ);
      for (let c = 0; c < 3; c++) {
        const coconut = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), palmTrunkMat);
        const ca = (c / 3) * Math.PI * 2;
        coconut.position.set(Math.cos(ca) * 0.2, -0.14, Math.sin(ca) * 0.2);
        crown.add(coconut);
      }
      for (let f = 0; f < 7; f++) {
        const frondPivot = new THREE.Group();
        frondPivot.rotation.y = (f / 7) * Math.PI * 2 + 0.15;
        const frond = new THREE.Mesh(new THREE.ConeGeometry(0.42, 2.5, 5), frondMat);
        frond.scale.set(0.9, 1.0, 0.16);
        frond.rotation.z = -Math.PI * 0.56;
        frond.position.set(1.05, -0.12, 0);
        frondPivot.add(frond);
        crown.add(frondPivot);
      }
      cove.add(crown);
    });

    this.scene.add(cove);
  }

  private buildLighthouseIslet(preset: typeof PIRATE_SEA_PRESETS.lagoon): void {
    const islet = new THREE.Group();
    islet.position.set(16.2, -0.4, -10.8);

    const rockMat = new THREE.MeshStandardMaterial({
      color: 0x3b3e46,
      roughness: 0.9,
      flatShading: true,
    });
    const masonryMat = new THREE.MeshStandardMaterial({
      color: 0xebe6dc,
      roughness: 0.72,
    });
    const crimsonBandMat = new THREE.MeshStandardMaterial({
      color: 0x99262b,
      roughness: 0.64,
    });
    const ironMat = new THREE.MeshStandardMaterial({
      color: 0x1c2026,
      roughness: 0.4,
      metalness: 0.78,
    });

    // Basalt islet base sunk below waterline
    const baseRock = new THREE.Mesh(new THREE.DodecahedronGeometry(4.2, 1), rockMat);
    baseRock.scale.set(1.35, 0.65, 1.2);
    baseRock.position.y = -0.1;
    baseRock.receiveShadow = !this.isSoftwareGl;
    islet.add(baseRock);

    // Tapered Stone Lighthouse Tower with Striped Rings
    const lowerTower = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.55, 3.8, 12), masonryMat);
    lowerTower.position.y = 2.6;
    lowerTower.castShadow = !this.isSoftwareGl;
    islet.add(lowerTower);

    const midBand = new THREE.Mesh(new THREE.CylinderGeometry(0.98, 1.15, 2.2, 12), crimsonBandMat);
    midBand.position.y = 5.6;
    islet.add(midBand);

    const upperTower = new THREE.Mesh(new THREE.CylinderGeometry(0.84, 0.98, 2.0, 12), masonryMat);
    upperTower.position.y = 7.7;
    islet.add(upperTower);

    // Iron Gallery Balcony & Cupola
    const balcony = new THREE.Mesh(new THREE.CylinderGeometry(1.18, 1.05, 0.35, 12), ironMat);
    balcony.position.y = 8.85;
    islet.add(balcony);

    this.lighthouseHeadGroup = new THREE.Group();
    this.lighthouseHeadGroup.position.y = 9.5;

    const beaconOrb = new THREE.Mesh(
      new THREE.CylinderGeometry(0.55, 0.55, 0.95, 12),
      new THREE.MeshBasicMaterial({ color: 0xffe49c })
    );
    const roofCap = new THREE.Mesh(new THREE.ConeGeometry(0.95, 0.95, 12), ironMat);
    roofCap.position.y = 0.85;
    this.lighthouseHeadGroup.add(beaconOrb, roofCap);

    // Sweeping Volumetric Searchlight Beam Cone
    const beamGeo = new THREE.ConeGeometry(3.6, 26, 16, 1, true);
    beamGeo.translate(0, -13, 0);
    beamGeo.rotateX(Math.PI / 2);
    const beamMat = new THREE.MeshBasicMaterial({
      color: 0xffdf85,
      transparent: true,
      opacity: 0.16,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
    this.lighthouseBeamCone = new THREE.Mesh(beamGeo, beamMat);
    this.lighthouseHeadGroup.add(this.lighthouseBeamCone);

    this.lighthouseSpotLight = new THREE.PointLight(0xffd87a, preset.beaconIntensity, 28, 1.4);
    this.lighthouseSpotLight.position.set(0, 0.1, 1.2);
    this.lighthouseHeadGroup.add(this.lighthouseSpotLight);

    islet.add(this.lighthouseHeadGroup);

    // Lighthouse Keeper's Whitewashed Stone Cottage + Glowing Amber Window
    const hutBody = new THREE.Mesh(new THREE.BoxGeometry(2.1, 1.45, 1.8), masonryMat);
    hutBody.position.set(-2.05, 1.45, 0.9);
    hutBody.rotation.y = 0.35;
    const hutRoof = new THREE.Mesh(new THREE.ConeGeometry(1.65, 1.05, 4), crimsonBandMat);
    hutRoof.position.set(-2.05, 2.68, 0.9);
    hutRoof.rotation.y = Math.PI / 4 + 0.35;
    const hutWin = new THREE.Mesh(
      new THREE.PlaneGeometry(0.45, 0.45),
      new THREE.MeshBasicMaterial({ color: 0xffd275 })
    );
    hutWin.position.set(-1.3, 1.55, 1.62);
    hutWin.rotation.y = 0.35;
    islet.add(hutBody, hutRoof, hutWin);

    this.scene.add(islet);
  }

  private buildHarborPropsAndRocks(): void {
    const woodMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      map: this.oakTex,
      roughness: 0.78,
    });
    const ironBandMat = new THREE.MeshStandardMaterial({
      color: 0x292d34,
      roughness: 0.42,
      metalness: 0.75,
    });

    // Floating Oak Barrel Buoys + Wooden Rowboat
    const buoyCoords = [
      { x: -6.2, z: 3.4, phase: 0.4, isBoat: false },
      { x: 6.8, z: 2.2, phase: 2.1, isBoat: false },
      { x: -7.5, z: -2.6, phase: 1.3, isBoat: true },
    ];
    buoyCoords.forEach(cfg => {
      const grp = new THREE.Group();
      if (cfg.isBoat) {
        const boatHull = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.45, 2.35), woodMat);
        const seat = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.1, 0.32), woodMat);
        seat.position.y = 0.24;
        grp.add(boatHull, seat);
      } else {
        const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.85, 10), woodMat);
        const bandA = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.09, 10), ironBandMat);
        bandA.position.y = 0.22;
        const bandB = bandA.clone();
        bandB.position.y = -0.22;
        grp.add(barrel, bandA, bandB);
      }
      grp.position.set(cfg.x, 0, cfg.z);
      this.scene.add(grp);
      this.buoys.push({ group: grp, baseX: cfg.x, baseZ: cfg.z, phase: cfg.phase });
    });

    // Instanced Basalt Sea Rocks & Coral Reef Outcrops (14 instances with +/-15% scale & color variation)
    const rockCount = 14;
    const rockInst = new THREE.InstancedMesh(
      new THREE.DodecahedronGeometry(1.15, 0),
      new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, flatShading: true }),
      rockCount
    );
    const rng = createDeterministicRng(519);
    const colorScratch = new THREE.Color();
    const rockPositions: [number, number][] = [
      [-19, -2], [-21, -12], [-9, -15], [-18, 6], [9.5, -14],
      [21, -5], [22, 4], [12, -17], [-4, -18], [3, -16],
      [-11, 7], [13.5, 6.5], [-23, -8], [24, -13],
    ];
    for (let i = 0; i < rockCount; i++) {
      const [rx, rz] = rockPositions[i];
      const scaleVar = 0.85 + rng() * 0.9;
      this.dummyObj.position.set(rx, -0.25, rz);
      this.dummyObj.rotation.set(rng() * 0.5, rng() * Math.PI * 2, rng() * 0.5);
      this.dummyObj.scale.set(scaleVar * 1.25, scaleVar * 0.72, scaleVar * 1.05);
      this.dummyObj.updateMatrix();
      rockInst.setMatrixAt(i, this.dummyObj.matrix);

      colorScratch.setHSL(0.58 + rng() * 0.06, 0.08, 0.24 + rng() * 0.14);
      rockInst.setColorAt(i, colorScratch);
    }
    rockInst.instanceMatrix.needsUpdate = true;
    if (rockInst.instanceColor) rockInst.instanceColor.needsUpdate = true;
    this.scene.add(rockInst);
  }

  private buildSeagullFlock(): void {
    // Low-poly angled gull wing pair geometry
    const wingGeo = new THREE.BufferGeometry();
    const verts = new Float32Array([
      0, 0.08, 0,
      -0.65, 0.22, -0.18,
      -0.25, 0, 0.22,

      0, 0.08, 0,
      0.25, 0, 0.22,
      0.65, 0.22, -0.18,
    ]);
    wingGeo.setAttribute('position', new THREE.BufferAttribute(verts, 3));
    wingGeo.computeVertexNormals();

    this.seagullsMesh = new THREE.InstancedMesh(
      wingGeo,
      new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.65, side: THREE.DoubleSide }),
      this.seagullCount
    );
    this.scene.add(this.seagullsMesh);
  }

  private attachEvents(): void {
    const onResize = () => {
      if (this.disposed) return;
      const w = window.innerWidth || 1280;
      const h = Math.max(1, window.innerHeight || 720);
      this.camera.aspect = w / h;
      this.camera.updateProjectionMatrix();
      this.renderer.setSize(w, h);
      this.renderImmediate();
    };
    window.addEventListener('resize', onResize);

    const canvas = this.renderer.domElement;
    const onPointerDown = (e: PointerEvent) => {
      if (!this.zenMode || this.paused) return;
      this.isDragging = true;
      this.lastPointerX = e.clientX;
      this.lastPointerY = e.clientY;
      canvas.style.cursor = 'grabbing';
    };
    const onPointerMove = (e: PointerEvent) => {
      if (!this.isDragging || !this.zenMode || this.paused) return;
      const dx = e.clientX - this.lastPointerX;
      const dy = e.clientY - this.lastPointerY;
      this.lastPointerX = e.clientX;
      this.lastPointerY = e.clientY;
      this.dragAzimuth = Math.max(-1.35, Math.min(1.35, this.dragAzimuth - dx * 0.0055));
      this.dragElevation = Math.max(-0.28, Math.min(0.65, this.dragElevation + dy * 0.0045));
    };
    const onPointerUp = () => {
      if (!this.isDragging) return;
      this.isDragging = false;
      canvas.style.cursor = this.zenMode ? 'grab' : 'default';
    };
    const onWheel = (e: WheelEvent) => {
      if (!this.zenMode || this.paused) return;
      this.dragDistanceOffset = Math.max(-6.5, Math.min(12.0, this.dragDistanceOffset + e.deltaY * 0.012));
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (!this.zenMode) return;
      if (e.key === 'Escape') {
        this.setZenMode(false);
      } else if (e.key === 'h' || e.key === 'H') {
        this.toggleDockCollapsed();
      }
    };

    const onContextLost = (e: Event) => {
      e.preventDefault();
      cancelAnimationFrame(this.frameId);
      clearTimeout(this.frameId);
    };
    const onContextRestored = () => {
      if (!this.disposed && !this.paused) {
        onResize();
        this.startLoop();
      }
    };

    canvas.addEventListener('pointerdown', onPointerDown);
    canvas.addEventListener('webglcontextlost', onContextLost);
    canvas.addEventListener('webglcontextrestored', onContextRestored);
    window.addEventListener('pointermove', onPointerMove);
    window.addEventListener('pointerup', onPointerUp);
    canvas.addEventListener('wheel', onWheel, { passive: true });
    window.addEventListener('keydown', onKeyDown);

    (this as any)._cleanupEvents = () => {
      window.removeEventListener('resize', onResize);
      canvas.removeEventListener('pointerdown', onPointerDown);
      canvas.removeEventListener('webglcontextlost', onContextLost);
      canvas.removeEventListener('webglcontextrestored', onContextRestored);
      window.removeEventListener('pointermove', onPointerMove);
      window.removeEventListener('pointerup', onPointerUp);
      canvas.removeEventListener('wheel', onWheel);
      window.removeEventListener('keydown', onKeyDown);
    };
  }

  public syncNow = (): void => {
    const winApp = (window as any).App;
    let cfgTheme = String(winApp?.state?.config?.theme || '').toLowerCase();
    if (!cfgTheme) {
      try {
        const raw = localStorage.getItem('nexus_classroom_arcade_v4_state');
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed?.config?.theme) cfgTheme = String(parsed.config.theme).toLowerCase();
        }
      } catch {
        // ignore storage read error
      }
    }
    const dataTheme = String(document.body.getAttribute('data-theme') || '').toLowerCase();
    const isPiratesTheme =
      document.body.classList.contains('theme-pirates') ||
      dataTheme === 'pirates' ||
      cfgTheme === 'pirates';

    const space3dDisabled = winApp?.state?.config?.fx?.space3d === false;
    const shouldPause = !isPiratesTheme || space3dDisabled;

    const btnPirate = document.getElementById('btn3DPirateNav');
    if (btnPirate) {
      btnPirate.style.display = shouldPause ? 'none' : '';
      if (shouldPause) {
        btnPirate.setAttribute('aria-hidden', 'true');
      } else {
        btnPirate.removeAttribute('aria-hidden');
      }
    }

    if (shouldPause && this.zenMode) {
      this.zenMode = false;
      document.body.classList.remove('pirates-3d-zen-mode');
      if (this.renderer?.domElement) {
        this.renderer.domElement.style.pointerEvents = 'none';
        this.renderer.domElement.style.cursor = 'default';
      }
    }

    if (this.container) {
      this.container.style.display = shouldPause ? 'none' : 'block';
    }
    if (this.renderer?.domElement) {
      this.renderer.domElement.style.display = shouldPause ? 'none' : 'block';
    }
    if (shouldPause) {
      cancelAnimationFrame(this.frameId);
      clearTimeout(this.frameId);
    }

    if (shouldPause !== this.paused) {
      this.setPaused(shouldPause);
    }
  };

  public syncWithArcadeTheme(): void {
    this.syncNow();

    if (typeof MutationObserver !== 'undefined') {
      const obs = new MutationObserver(() => this.syncNow());
      obs.observe(document.body, {
        attributes: true,
        attributeFilter: ['class', 'data-theme'],
      });
    }

    const attachHooks = () => {
      const winApp = (window as any).App;
      if (!winApp || winApp.__threePiratesHooked) return;
      winApp.__threePiratesHooked = true;

      for (const fnName of ['applyConfigToDOM', 'setTheme', 'cycleTheme']) {
        if (typeof winApp[fnName] === 'function') {
          const orig = winApp[fnName].bind(winApp);
          winApp[fnName] = (...args: any[]) => {
            const res = orig(...args);
            this.syncNow();
            return res;
          };
        }
      }

      if (typeof winApp.adjustScore === 'function') {
        const origScore = winApp.adjustScore.bind(winApp);
        winApp.adjustScore = (...args: any[]) => {
          const res = origScore(...args);
          if (!this.paused) {
            this.triggerBroadside(1.1);
          }
          return res;
        };
      }

      if (typeof winApp.burstConfetti === 'function') {
        const origConf = winApp.burstConfetti.bind(winApp);
        winApp.burstConfetti = (...args: any[]) => {
          const res = origConf(...args);
          if (!this.paused) {
            this.triggerBroadside(2.2);
          }
          return res;
        };
      }

      if (typeof winApp.launchView === 'function') {
        const origLaunch = winApp.launchView.bind(winApp);
        winApp.launchView = (viewId: string, ...rest: any[]) => {
          const isPirateActive =
            document.body.classList.contains('theme-pirates') ||
            winApp?.state?.config?.theme === 'pirates';
          if (!this.paused && isPirateActive) {
            const choreo = PIRATE_MODULE_CHOREOGRAPHY[viewId];
            if (choreo) {
              if (choreo.seaState && choreo.seaState !== this.currentSeaState) {
                this.setSeaState(choreo.seaState, false, true);
              }
              if (choreo.camera) {
                this.setCameraPreset(choreo.camera, false, true);
              }
              if (typeof choreo.sailSpeed === 'number') {
                this.setSailSpeed(choreo.sailSpeed, true);
              }
              this.triggerVoyageTransition(1.65);
            }
          }
          const res = origLaunch(viewId, ...rest);
          this.syncNow();
          return res;
        };
      }
    };

    attachHooks();
    window.setTimeout(attachHooks, 500);
  }

  public setPaused(pause: boolean): void {
    this.paused = pause;
    if (this.container) {
      this.container.style.display = pause ? 'none' : 'block';
    }
    if (this.renderer?.domElement) {
      this.renderer.domElement.style.display = pause ? 'none' : 'block';
    }
    if (pause && this.zenMode) {
      this.setZenMode(false);
    }
    if (!pause) {
      const w = window.innerWidth || 1280;
      const h = Math.max(1, window.innerHeight || 720);
      this.camera.aspect = w / h;
      this.camera.updateProjectionMatrix();
      this.renderer.setSize(w, h);
      this.lastTimestamp = performance.now();
      this.renderImmediate();
      this.startLoop();
    } else {
      cancelAnimationFrame(this.frameId);
      clearTimeout(this.frameId);
    }
    this.notifyListeners();
  }

  public setSeaState(seaId: PirateSeaStateId, immediate = false, skipRender = false): void {
    const preset = PIRATE_SEA_PRESETS[seaId];
    if (!preset) return;
    this.currentSeaState = seaId;

    if (immediate) {
      this.scene.background = new THREE.Color(preset.fogHex);
      this.scene.fog = new THREE.FogExp2(preset.fogHex, preset.fogDensity);
      this.skyDomeUniforms.uTopColor.value.setHex(preset.skyTopHex);
      this.skyDomeUniforms.uHorizonColor.value.setHex(preset.skyHorizonHex);
      this.sunOrbMat.color.setHex(preset.sunColorHex);
      this.sunOrbMesh.position.set(preset.sunPos[0] * 2.2, preset.sunPos[1] * 1.45, preset.sunPos[2] * 2.3);
      this.sunLight.color.setHex(preset.sunColorHex);
      this.sunLight.intensity = preset.sunIntensity;
      this.sunLight.position.set(...preset.sunPos);
      this.hemiLight.color.setHex(preset.hemiSkyHex);
      this.hemiLight.groundColor.setHex(preset.hemiGroundHex);
      this.hemiLight.intensity = preset.hemiIntensity;
      this.oceanMat.color.setHex(preset.waterShallowHex);
      this.oceanMat.emissive.setHex(preset.waterDeepHex);
      this.oceanUniforms.uAmp.value = preset.waveAmplitude;
    }

    this.shipLanternLightA.color.setHex(preset.lanternColorHex);
    this.shipLanternLightA.intensity = preset.lanternIntensity;
    this.shipLanternLightB.color.setHex(preset.lanternColorHex);
    this.shipLanternLightB.intensity = preset.lanternIntensity * 0.75;
    this.lighthouseSpotLight.intensity = preset.beaconIntensity;

    if (!skipRender) this.renderImmediate();
    this.notifyListeners();
  }

  public setCameraPreset(presetId: PirateCameraPresetId, immediate = false, skipRender = false): void {
    const pose = PIRATE_CAMERA_PRESETS[presetId];
    if (!pose) return;
    this.currentCameraPreset = presetId;
    if (immediate) {
      this.dragAzimuth = 0;
      this.dragElevation = 0;
      this.dragDistanceOffset = 0;
      this.camPosX = pose.posX;
      this.camPosY = pose.posY;
      this.camPosZ = pose.posZ;
      this.camLookX = pose.lookX;
      this.camLookY = pose.lookY;
      this.camLookZ = pose.lookZ;
      this.camFov = pose.fov;
      this.camera.fov = pose.fov;
      this.camera.updateProjectionMatrix();
    }
    if (!skipRender) this.renderImmediate();
    this.notifyListeners();
  }

  public setSailSpeed(speed: number, skipRender = false): void {
    this.sailSpeed = Math.max(0.2, Math.min(3.5, speed));
    if (!skipRender) this.renderImmediate();
    this.notifyListeners();
  }

  public triggerVoyageTransition(strength = 1.8): void {
    // Purely smooth camera & wind breeze surge—never shake or jolt the ship hull
    this.voyageSurge = Math.min(2.4, Math.max(this.voyageSurge, strength));
    this.renderImmediate();
  }

  public triggerBroadside(strength = 2.8): void {
    this.broadsideImpulse = Math.min(4.5, Math.max(this.broadsideImpulse, strength));
    this.broadsideFlashTimer = 0.28;
    this.broadsideCount += 1;
    this.renderImmediate();
    this.notifyListeners();
  }

  public setZenMode(enabled: boolean): void {
    const isPirateActive =
      document.body.classList.contains('theme-pirates') ||
      (window as any).App?.state?.config?.theme === 'pirates';

    if (enabled && (this.paused || !isPirateActive)) {
      this.zenMode = false;
      document.body.classList.remove('pirates-3d-zen-mode');
      if (this.renderer?.domElement) {
        this.renderer.domElement.style.pointerEvents = 'none';
        this.renderer.domElement.style.cursor = 'default';
      }
      this.notifyListeners();
      return;
    }

    this.zenMode = enabled;
    document.body.classList.toggle('pirates-3d-zen-mode', enabled);
    if (this.renderer?.domElement) {
      this.renderer.domElement.style.pointerEvents = enabled ? 'auto' : 'none';
      this.renderer.domElement.style.cursor = enabled ? 'grab' : 'default';
    }
    this.renderImmediate();
    this.notifyListeners();
  }

  public toggleZenMode(): void {
    this.setZenMode(!this.zenMode);
  }

  public toggleDockCollapsed(): void {
    this.dockCollapsed = !this.dockCollapsed;
    this.notifyListeners();
  }

  public resetToDefaults(): void {
    this.broadsideImpulse = 0;
    this.broadsideFlashTimer = 0;
    this.voyageSurge = 0;
    this.sailSpeed = 1.0;
    this.dragAzimuth = 0;
    this.dragElevation = 0;
    this.dragDistanceOffset = 0;
    if (this.zenMode) this.setZenMode(false);
    this.setSeaState('lagoon', true);
    this.setCameraPreset('horizon', true);
    this.syncNow();
  }

  public getState(): Pirate3DStateSnapshot {
    return {
      seaState: this.currentSeaState,
      cameraPreset: this.currentCameraPreset,
      sailSpeed: this.sailSpeed,
      zenMode: this.zenMode,
      dockCollapsed: this.dockCollapsed,
      isPaused: this.paused,
      broadsideCount: this.broadsideCount,
    };
  }

  public subscribe(listener: Pirate3DStateListener): () => void {
    this.listeners.add(listener);
    listener(this.getState());
    return () => this.listeners.delete(listener);
  }

  private notifyListeners(): void {
    const snap = this.getState();
    this.listeners.forEach(fn => fn(snap));
  }

  private updateSimulation(dt: number): void {
    const safeDt = Math.min(0.1, Math.max(0.001, dt));
    const preset = PIRATE_SEA_PRESETS[this.currentSeaState];
    this.voyageSurge = dampValue(this.voyageSurge, 0, 2.6, safeDt);
    this.smoothedSailSpeed = dampValue(this.smoothedSailSpeed, this.sailSpeed, 3.0, safeDt);
    const effectiveSpeed = preset.waveSpeed * (0.72 + this.smoothedSailSpeed * 0.28 + this.voyageSurge * 0.16);

    this.elapsedTime += safeDt * effectiveSpeed;
    this.broadsideImpulse = dampValue(this.broadsideImpulse, 0, 2.2, safeDt);
    this.broadsideFlashTimer = Math.max(0, this.broadsideFlashTimer - safeDt);

    // Smoothly interpolate Sky, Fog, Sun & Ocean colors between sea presets
    const atmoLerp = 1 - Math.exp(-3.4 * safeDt);
    this._colorTarget.setHex(preset.fogHex);
    if (this.scene.background instanceof THREE.Color) {
      this.scene.background.lerp(this._colorTarget, atmoLerp);
    }
    if (this.scene.fog instanceof THREE.FogExp2) {
      this.scene.fog.color.lerp(this._colorTarget, atmoLerp);
      this.scene.fog.density = dampValue(this.scene.fog.density, preset.fogDensity, 3.4, safeDt);
    }
    this._colorTarget.setHex(preset.skyTopHex);
    this.skyDomeUniforms.uTopColor.value.lerp(this._colorTarget, atmoLerp);
    this._colorTarget.setHex(preset.skyHorizonHex);
    this.skyDomeUniforms.uHorizonColor.value.lerp(this._colorTarget, atmoLerp);

    this._colorTarget.setHex(preset.sunColorHex);
    this.sunOrbMat.color.lerp(this._colorTarget, atmoLerp);
    this.sunLight.color.lerp(this._colorTarget, atmoLerp);
    this.sunLight.intensity = dampValue(this.sunLight.intensity, preset.sunIntensity, 3.4, safeDt);
    this.sunLight.position.x = dampValue(this.sunLight.position.x, preset.sunPos[0], 3.2, safeDt);
    this.sunLight.position.y = dampValue(this.sunLight.position.y, preset.sunPos[1], 3.2, safeDt);
    this.sunLight.position.z = dampValue(this.sunLight.position.z, preset.sunPos[2], 3.2, safeDt);
    this.sunOrbMesh.position.set(
      this.sunLight.position.x * 2.2,
      this.sunLight.position.y * 1.45,
      this.sunLight.position.z * 2.3
    );

    this._colorTarget.setHex(preset.hemiSkyHex);
    this.hemiLight.color.lerp(this._colorTarget, atmoLerp);
    this._colorTarget.setHex(preset.hemiGroundHex);
    this.hemiLight.groundColor.lerp(this._colorTarget, atmoLerp);
    this.hemiLight.intensity = dampValue(this.hemiLight.intensity, preset.hemiIntensity, 3.4, safeDt);

    this._colorTarget.setHex(preset.waterShallowHex);
    this.oceanMat.color.lerp(this._colorTarget, atmoLerp);
    this._colorTarget.setHex(preset.waterDeepHex);
    this.oceanMat.emissive.lerp(this._colorTarget, atmoLerp);

    // Update GPU Wave Shader
    this.oceanUniforms.uTime.value = this.elapsedTime;
    this.oceanUniforms.uAmp.value = dampValue(
      this.oceanUniforms.uAmp.value,
      preset.waveAmplitude + Math.min(0.35, this.broadsideImpulse * 0.08),
      3.8,
      safeDt
    );

    // Update Galleon buoyancy smoothly with exponential damping (no snap/wobble on sea/transition shifts)
    const shipPose = sampleShipPose(
      this.elapsedTime,
      this.smoothedSailSpeed,
      this.oceanUniforms.uAmp.value,
      this.broadsideImpulse
    );
    this.shipHeaveY = dampValue(this.shipHeaveY, shipPose.heaveY, 4.2, safeDt);
    this.shipPitchX = dampValue(this.shipPitchX, shipPose.pitchX, 4.2, safeDt);
    this.shipRollZ = dampValue(this.shipRollZ, shipPose.rollZ, 4.2, safeDt);
    this.shipYawY = dampValue(this.shipYawY, -Math.PI * 0.68 + shipPose.yawSwayY, 4.2, safeDt);

    this.galleonRoot.position.y = this.shipHeaveY;
    this.galleonRoot.rotation.x = this.shipPitchX;
    this.galleonRoot.rotation.z = this.shipRollZ;
    this.galleonRoot.rotation.y = this.shipYawY;

    // Jolly Roger flag & masthead pennants flutter
    const flagFlutter = Math.sin(this.elapsedTime * 5.0 * (preset.windStrength + this.voyageSurge * 0.25)) * 0.16;
    this.jollyRogerFlag.rotation.y = Math.PI / 2 + flagFlutter;
    for (let i = 0; i < this.mastPennants.length; i++) {
      this.mastPennants[i].rotation.z = Math.sin(this.elapsedTime * 5.8 + i * 1.4) * 0.18;
    }

    // Stern sea-foam wake ribbons
    for (let i = 0; i < this.wakeRibbons.length; i++) {
      const m = this.wakeRibbons[i];
      const mat = m.material as THREE.MeshBasicMaterial;
      const wavePhase = (this.elapsedTime * (0.85 + this.sailSpeed * 0.45) + i * 0.33) % 1;
      const sc = 0.72 + wavePhase * 0.65 * Math.min(1.8, shipPose.wakeBoost * 0.68);
      m.scale.set(sc, sc, 1);
      mat.opacity = Math.max(0.04, (1 - wavePhase) * 0.48);
    }

    // Broadside cannon flash decay
    const flashOpacity = this.broadsideFlashTimer > 0 ? Math.min(0.95, this.broadsideFlashTimer / 0.22) : 0;
    for (let i = 0; i < this.cannonFlashes.length; i++) {
      const mat = this.cannonFlashes[i].material as THREE.MeshBasicMaterial;
      mat.opacity = flashOpacity;
      this.cannonFlashes[i].visible = flashOpacity > 0.02;
    }

    // Lantern flicker
    const flicker = 1 + Math.sin(this.elapsedTime * 7.5) * 0.08 + Math.cos(this.elapsedTime * 11.3) * 0.05;
    this.shipLanternLightA.intensity = preset.lanternIntensity * flicker;
    this.shipLanternLightB.intensity = preset.lanternIntensity * 0.75 * flicker;

    // Lighthouse sweep rotation
    this.lighthouseHeadGroup.rotation.y = this.elapsedTime * 0.85;

    // Update Crew Skeletal Animations + Captain on Chair + Campfire Flames & Sparks
    if (this.pirateRig) {
      updatePirateCrewAndCampfire(this.pirateRig, this.elapsedTime, preset.windStrength);
    }

    // Floating buoys & dinghy riding waves
    for (let i = 0; i < this.buoys.length; i++) {
      const b = this.buoys[i];
      const h = sampleOceanHeight(
        b.baseX,
        b.baseZ,
        this.elapsedTime,
        preset.waveAmplitude,
        this.broadsideImpulse
      );
      b.group.position.y = h + 0.05;
      b.group.rotation.x = Math.sin(this.elapsedTime * 1.8 + b.phase) * 0.14;
      b.group.rotation.z = Math.cos(this.elapsedTime * 1.6 + b.phase) * 0.16;
    }

    // Wheeling seagulls flock
    for (let i = 0; i < this.seagullCount; i++) {
      const angle = this.elapsedTime * (0.34 + (i % 3) * 0.08) + i * 0.92;
      const radius = 10 + (i % 4) * 3.8;
      const gx = -2.0 + Math.cos(angle) * radius;
      const gz = -4.0 + Math.sin(angle) * (radius * 0.72);
      const gy = 9.5 + Math.sin(angle * 2.1 + i) * 1.4 + (i % 3) * 1.1;
      const flap = Math.sin(this.elapsedTime * 7.5 + i * 1.4) * 0.25;
      this.dummyObj.position.set(gx, gy, gz);
      this.dummyObj.rotation.set(flap * 0.2, -angle + Math.PI / 2, flap * 0.4);
      this.dummyObj.scale.setScalar(0.85 + (i % 3) * 0.14);
      this.dummyObj.updateMatrix();
      this.seagullsMesh.setMatrixAt(i, this.dummyObj.matrix);
    }
    this.seagullsMesh.instanceMatrix.needsUpdate = true;

    // Relax manual orbit slightly when switching away from manual Zen mode
    if (!this.zenMode) {
      this.dragAzimuth = dampValue(this.dragAzimuth, 0, 4.5, safeDt);
      this.dragElevation = dampValue(this.dragElevation, 0, 4.5, safeDt);
      this.dragDistanceOffset = dampValue(this.dragDistanceOffset, 0, 4.5, safeDt);
    }

    // Smoothly damp camera toward preset + orbit drag offsets + voyage FOV breeze
    const targetPose = PIRATE_CAMERA_PRESETS[this.currentCameraPreset];
    const idleSwayX = this.zenMode ? 0 : Math.sin(this.elapsedTime * 0.22) * 0.9;
    const idleSwayY = this.zenMode ? 0 : Math.cos(this.elapsedTime * 0.18) * 0.35;

    const dx = targetPose.posX - targetPose.lookX;
    const dz = targetPose.posZ - targetPose.lookZ;
    const baseDist = Math.max(5, Math.hypot(dx, dz) + this.dragDistanceOffset);
    const baseYaw = Math.atan2(dx, dz) + this.dragAzimuth;

    const desiredPosX = targetPose.lookX + Math.sin(baseYaw) * baseDist + idleSwayX;
    const desiredPosZ = targetPose.lookZ + Math.cos(baseYaw) * baseDist;
    const desiredPosY = Math.max(2.2, targetPose.posY + this.dragElevation * 12 + idleSwayY);

    const camRate = this.voyageSurge > 0.05 ? 4.4 : 5.5;
    this.camPosX = dampValue(this.camPosX, desiredPosX, camRate, safeDt);
    this.camPosY = dampValue(this.camPosY, desiredPosY, camRate, safeDt);
    this.camPosZ = dampValue(this.camPosZ, desiredPosZ, camRate, safeDt);
    this.camLookX = dampValue(this.camLookX, targetPose.lookX, 6.0, safeDt);
    this.camLookY = dampValue(this.camLookY, targetPose.lookY, 6.0, safeDt);
    this.camLookZ = dampValue(this.camLookZ, targetPose.lookZ, 6.0, safeDt);

    const desiredFov = targetPose.fov + Math.min(6, this.voyageSurge * 2.5);
    if (Math.abs(desiredFov - this.camFov) > 0.05) {
      this.camFov = dampValue(this.camFov, desiredFov, 5.0, safeDt);
      this.camera.fov = this.camFov;
      this.camera.updateProjectionMatrix();
    }

    this.camera.position.set(this.camPosX, this.camPosY, this.camPosZ);
    this.camera.lookAt(this.camLookX, this.camLookY, this.camLookZ);
  }

  private renderImmediate(): void {
    if (this.disposed || this.paused) return;
    this.updateSimulation(0.016);
    this.renderer.render(this.scene, this.camera);
  }

  private afterDraw(cb: () => void): void {
    const gl = this.renderer.getContext() as WebGL2RenderingContext;
    if (!gl || typeof gl.fenceSync !== 'function') {
      this.frameId = window.setTimeout(cb, 120);
      return;
    }
    const sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    gl.flush();
    let polls = 0;
    const poll = () => {
      if (this.disposed || this.paused) {
        if (sync) gl.deleteSync(sync);
        return;
      }
      polls++;
      const state = sync && gl.getSyncParameter(sync, gl.SYNC_STATUS);
      if (state === gl.UNSIGNALED && polls < 8) {
        this.frameId = window.setTimeout(poll, 8);
      } else {
        if (sync) gl.deleteSync(sync);
        this.frameId = window.setTimeout(cb, 120);
      }
    };
    this.frameId = window.setTimeout(poll, 8);
  }

  private startLoop(): void {
    cancelAnimationFrame(this.frameId);
    clearTimeout(this.frameId);
    if (this.disposed || this.paused) return;

    const tick = () => {
      if (this.disposed || this.paused) return;
      const now = performance.now();
      const dt = this.lastTimestamp ? (now - this.lastTimestamp) / 1000 : 0.016;
      this.lastTimestamp = now;

      this.updateSimulation(dt);
      this.renderer.render(this.scene, this.camera);

      if (this.isSoftwareGl) {
        this.afterDraw(tick);
      } else {
        this.frameId = requestAnimationFrame(tick);
      }
    };

    if (this.isSoftwareGl) {
      this.afterDraw(tick);
    } else {
      this.frameId = requestAnimationFrame(tick);
    }
  }

  public dispose(): void {
    this.disposed = true;
    cancelAnimationFrame(this.frameId);
    clearTimeout(this.frameId);
    if ((this as any)._cleanupEvents) (this as any)._cleanupEvents();

    if (this.pirateRig) {
      this.pirateRig.dispose();
      this.pirateRig = null;
    }

    this.scene.traverse(obj => {
      if ((obj as THREE.Mesh).geometry) {
        (obj as THREE.Mesh).geometry.dispose();
      }
      const mat = (obj as THREE.Mesh).material;
      if (Array.isArray(mat)) mat.forEach(m => m.dispose());
      else if (mat) mat.dispose();
    });
    this.oakTex.dispose();
    this.sailTex.dispose();
    this.sandTex.dispose();
    if (this.envRT) this.envRT.dispose();
    if (this.pmrem) this.pmrem.dispose();
    this.renderer.dispose();
    if (this.renderer.domElement.parentNode) {
      this.renderer.domElement.parentNode.removeChild(this.renderer.domElement);
    }
  }
}
