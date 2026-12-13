import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import {
  RustWasmSpaceEngine,
  SPACE_CAMERA_PRESETS,
  SPACE_SECTOR_PRESETS,
  SpaceCameraPresetId,
  SpaceSectorId,
  createDeterministicRng,
  dampValue,
} from '../wasm/spacePhysicsEngine';
import {
  createOrbitalStationGroup,
  createPatrolCruiserGroup,
  createRingedPlanetSystem,
  OrbitalStationRig,
  PlanetSystemRig,
} from './proceduralSpaceModels';
import {
  createNebulaCloudTexture,
  createStarSpriteTexture,
} from './proceduralSpaceTextures';
import { initArena3DStage } from './Arena3DStageController';

// Pre-allocated scratch math objects outside the render loop (Zero GC in tick)
const _lookTarget = new THREE.Vector3();
const _cruiserLook = new THREE.Vector3();
const _colorScratch = new THREE.Color();

export const MODULE_3D_CHOREOGRAPHY: Record<
  string,
  { preset: SpaceCameraPresetId; sector?: SpaceSectorId; speed?: number }
> = {
  viewLobby: { preset: 'overview', sector: 'saturn', speed: 1.0 },
  viewBamboozle: { preset: 'belt', sector: 'saturn', speed: 1.35 },
  viewRaidBoss: { preset: 'planet', sector: 'pulsar', speed: 1.65 },
  viewTitanRaid: { preset: 'station', sector: 'pulsar', speed: 1.75 },
  viewWheelAndDice: { preset: 'planet', sector: 'nebula', speed: 1.4 },
  viewVocabPro: { preset: 'overview', sector: 'nebula', speed: 1.15 },
  viewMysteryBoxCAE: { preset: 'station', sector: 'station', speed: 1.3 },
  viewSyntaxAlchemist: { preset: 'station', sector: 'pulsar', speed: 1.25 },
  viewSpeedTrivia: { preset: 'belt', sector: 'pulsar', speed: 1.85 },
  viewWordleQuest: { preset: 'planet', sector: 'saturn', speed: 1.1 },
  viewHangmanuel: { preset: 'station', sector: 'station', speed: 1.2 },
  viewMemoryMatrix: { preset: 'belt', sector: 'nebula', speed: 1.35 },
  viewStoryWeaver: { preset: 'overview', sector: 'nebula', speed: 1.05 },
  viewIdiomQuest: { preset: 'planet', sector: 'saturn', speed: 1.2 },
  viewPythonAcademy: { preset: 'station', sector: 'station', speed: 1.45 },
  viewCyberCodebreaker: { preset: 'station', sector: 'pulsar', speed: 1.55 },
  viewMeteorDefense: { preset: 'belt', sector: 'pulsar', speed: 1.9 },
  viewPhonicsLab: { preset: 'planet', sector: 'nebula', speed: 1.15 },
  viewTicTacToe: { preset: 'overview', sector: 'saturn', speed: 1.25 },
  viewFootballArena: { preset: 'overview', sector: 'station', speed: 1.5 },
  viewPhantomDojo: { preset: 'planet', sector: 'pulsar', speed: 1.4 },
  viewAttendance: { preset: 'station', sector: 'station', speed: 0.9 },
  viewWhiteboard: { preset: 'overview', sector: 'saturn', speed: 0.85 },
  viewPollDebate: { preset: 'station', sector: 'nebula', speed: 1.15 },
  viewWordRelay: { preset: 'belt', sector: 'saturn', speed: 1.35 },
};

export function detectSoftwareWebGL(): boolean {
  try {
    const probeCanvas = document.createElement('canvas');
    const gl = probeCanvas.getContext('webgl2') || probeCanvas.getContext('webgl');
    if (!gl) return true;
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    const param = ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER;
    const gpu = String(gl.getParameter(param) || '');
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return /SwiftShader|llvmpipe|softpipe|Software|Basic Render/i.test(gpu);
  } catch {
    return true;
  }
}

export interface Space3DStateListener {
  (state: {
    sector: SpaceSectorId;
    cameraPreset: SpaceCameraPresetId;
    orbitalSpeed: number;
    ringExpansion: number;
    zenMode: boolean;
    dockCollapsed: boolean;
    isPaused: boolean;
    wasmActive: boolean;
    asteroidCount: number;
    starCount: number;
  }): void;
}

export class SpaceBackgroundController {
  public readonly wasmEngine: RustWasmSpaceEngine;
  public readonly isSoftwareGl: boolean;
  private container: HTMLElement;
  private renderer!: THREE.WebGLRenderer;
  private scene!: THREE.Scene;
  private camera!: THREE.PerspectiveCamera;
  private planetRig!: PlanetSystemRig;
  private stationRig!: OrbitalStationRig;
  private cruiserGroup!: THREE.Group;
  private asteroidInstancedMesh!: THREE.InstancedMesh;
  private starPoints!: THREE.Points;
  private starMaterial!: THREE.PointsMaterial;
  private starPosAttr!: THREE.BufferAttribute;
  private nebulaPlanes: THREE.Mesh[] = [];
  private sunLight!: THREE.DirectionalLight;
  private hemiLight!: THREE.HemisphereLight;
  private rimLight!: THREE.PointLight;

  private currentSector: SpaceSectorId = 'saturn';
  private currentCameraPreset: SpaceCameraPresetId = 'overview';
  private orbitalSpeed = 1.0;
  private ringExpansion = 0.0;
  private warpImpulse = 0.0;
  private zenMode = false;
  private dockCollapsed = false;
  private paused = false;
  private disposed = false;

  // Damped camera state
  private camPosX = SPACE_CAMERA_PRESETS.overview.posX;
  private camPosY = SPACE_CAMERA_PRESETS.overview.posY;
  private camPosZ = SPACE_CAMERA_PRESETS.overview.posZ;
  private camLookX = SPACE_CAMERA_PRESETS.overview.lookX;
  private camLookY = SPACE_CAMERA_PRESETS.overview.lookY;
  private camLookZ = SPACE_CAMERA_PRESETS.overview.lookZ;
  private camFov = SPACE_CAMERA_PRESETS.overview.fov;

  // Pointer parallax & orbit offsets
  private pointerNormX = 0;
  private pointerNormY = 0;
  private dragAzimuth = 0;
  private dragElevation = 0;
  private isDragging = false;
  private lastPointerX = 0;
  private lastPointerY = 0;

  private frameId = 0;
  private lastTimestamp = performance.now();
  private elapsedSimTime = 0;
  private listeners = new Set<Space3DStateListener>();

  constructor(container: HTMLElement) {
    this.container = container;
    this.isSoftwareGl = detectSoftwareWebGL();
    this.wasmEngine = new RustWasmSpaceEngine(160, 1200, 4202026);

    this.initScene();
    initArena3DStage();
    this.bindEvents();
    this.syncWithArcadeTheme();
    if (!this.paused) {
      this.renderImmediate();
      this.startLoop();
    }
  }

  private initScene(): void {
    const width = window.innerWidth || 1440;
    const height = window.innerHeight || 900;

    this.renderer = new THREE.WebGLRenderer({
      antialias: !this.isSoftwareGl,
      alpha: false,
      powerPreference: 'high-performance',
      failIfMajorPerformanceCaveat: false,
    });
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.15;
    this.renderer.setPixelRatio(this.isSoftwareGl ? 1 : Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setSize(width, height);
    this.renderer.shadowMap.enabled = !this.isSoftwareGl;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    const canvas = this.renderer.domElement;
    canvas.id = 'threeSpaceBgCanvas';
    canvas.setAttribute('data-testid', 'three-space-bg-canvas');
    canvas.style.position = 'fixed';
    canvas.style.inset = '0';
    canvas.style.width = '100vw';
    canvas.style.height = '100vh';
    canvas.style.zIndex = '1';
    canvas.style.pointerEvents = 'none';
    canvas.style.display = 'block';
    this.container.appendChild(canvas);

    const preset = SPACE_SECTOR_PRESETS[this.currentSector];
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(preset.fogColor);
    this.scene.fog = new THREE.FogExp2(preset.fogColor, preset.fogDensity);

    // Studio Environment Reflection (RoomEnvironment + PMREMGenerator)
    try {
      const pmremGenerator = new THREE.PMREMGenerator(this.renderer);
      this.scene.environment = pmremGenerator.fromScene(new RoomEnvironment(), 0.04).texture;
      pmremGenerator.dispose();
    } catch {
      this.scene.environment = null;
    }

    this.camera = new THREE.PerspectiveCamera(this.camFov, width / height, 0.2, 260);
    this.camera.position.set(this.camPosX, this.camPosY, this.camPosZ);
    _lookTarget.set(this.camLookX, this.camLookY, this.camLookZ);
    this.camera.lookAt(_lookTarget);

    // 3-Point Warm/Cool Studio Space Lighting Rig
    this.sunLight = new THREE.DirectionalLight(preset.sunColor, 2.6);
    this.sunLight.position.set(32, 24, 28);
    if (!this.isSoftwareGl) {
      this.sunLight.castShadow = true;
      this.sunLight.shadow.mapSize.width = 1024;
      this.sunLight.shadow.mapSize.height = 1024;
      const d = 28;
      this.sunLight.shadow.camera.left = -d;
      this.sunLight.shadow.camera.right = d;
      this.sunLight.shadow.camera.top = d;
      this.sunLight.shadow.camera.bottom = -d;
      this.sunLight.shadow. bias = -0.0005;
      this.sunLight.shadow.normalBias = 0.02;
    }
    this.scene.add(this.sunLight);

    this.hemiLight = new THREE.HemisphereLight(preset.hemiSkyColor, preset.hemiGroundColor, 1.15);
    this.scene.add(this.hemiLight);

    this.rimLight = new THREE.PointLight(preset.rimLightColor, 2.4, 90, 1.5);
    this.rimLight.position.set(-22, -12, 16);
    this.scene.add(this.rimLight);

    const maxAniso = this.renderer.capabilities.getMaxAnisotropy();

    // 1. Composite 9-Part Ringed Gas Giant Planet System
    this.planetRig = createRingedPlanetSystem(preset, maxAniso);
    this.scene.add(this.planetRig.group);

    // 2. Composite 10-Part Deep-Space Orbital Command Station
    this.stationRig = createOrbitalStationGroup(maxAniso);
    this.stationRig.group.position.set(19.0, 5.5, 8.0);
    this.scene.add(this.stationRig.group);

    // 3. Composite 7-Part Sentinel Patrol Star-Cruiser
    this.cruiserGroup = createPatrolCruiserGroup();
    this.cruiserGroup.position.set(0, -4.2, 23.0);
    this.scene.add(this.cruiserGroup);

    // 4. Rust/Wasm-Driven 160-Asteroid Belt (THREE.InstancedMesh)
    this.buildAsteroidBeltInstancedMesh();

    // 5. Rust/Wasm-Driven 1,200-Star 3D Volumetric Field
    this.buildVolumetricStarfield();

    // 6. Deep-Space 3D Volumetric Nebula Billboards
    this.buildDeepNebulaLayers();

    if (!this.isSoftwareGl) {
      this.renderer.compile(this.scene, this.camera);
    }
  }

  private buildAsteroidBeltInstancedMesh(): void {
    const count = this.wasmEngine.asteroidCount;
    const rockGeo = new THREE.DodecahedronGeometry(0.65, 1);
    // Perturb vertices deterministically for craggy asteroid facets
    const rng = createDeterministicRng(7772026);
    const pos = rockGeo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const vx = pos.getX(i);
      const vy = pos.getY(i);
      const vz = pos.getZ(i);
      const n = 0.84 + Math.sin(vx * 3.7 + vy * 2.3) * 0.14 + (rng() - 0.5) * 0.08;
      pos.setXYZ(i, vx * n, vy * n, vz * n);
    }
    rockGeo.computeVertexNormals();

    const rockMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.78,
      metalness: 0.32,
      flatShading: true,
    });

    this.asteroidInstancedMesh = new THREE.InstancedMesh(rockGeo, rockMat, count);
    // Position the asteroid belt centered on the gas giant's orbital plane
    this.asteroidInstancedMesh.position.copy(this.planetRig.group.position);
    this.asteroidInstancedMesh.rotation.z = 0.16;
    this.asteroidInstancedMesh.rotation.x = 0.12;
    this.asteroidInstancedMesh.frustumCulled = false;

    // Subtle per-instance mineral/metallic tint variations
    const palette = [0x94a3b8, 0xcbd5e1, 0x7dd3fc, 0xfde68a, 0xc4b5fd, 0x64748b];
    for (let i = 0; i < count; i++) {
      _colorScratch.setHex(palette[i % palette.length]);
      this.asteroidInstancedMesh.setColorAt(i, _colorScratch);
    }
    if (this.asteroidInstancedMesh.instanceColor) {
      this.asteroidInstancedMesh.instanceColor.needsUpdate = true;
    }

    // Copy initial matrices from Rust/Wasm linear memory
    (this.asteroidInstancedMesh.instanceMatrix.array as Float32Array).set(
      this.wasmEngine.matricesView
    );
    this.asteroidInstancedMesh.instanceMatrix.needsUpdate = true;
    this.asteroidInstancedMesh.computeBoundingSphere();

    this.scene.add(this.asteroidInstancedMesh);
  }

  private buildVolumetricStarfield(): void {
    const count = this.wasmEngine.starCount;
    const starGeo = new THREE.BufferGeometry();

    // Clone initial positions buffer and keep a live BufferAttribute updated from Wasm
    const posArray = new Float32Array(count * 3);
    posArray.set(this.wasmEngine.starPositionsView);
    this.starPosAttr = new THREE.BufferAttribute(posArray, 3);
    this.starPosAttr.setUsage(THREE.DynamicDrawUsage);
    starGeo.setAttribute('position', this.starPosAttr);

    const colors = new Float32Array(count * 3);
    const spectralPalette = [
      [0.92, 0.96, 1.0],  // O/B Blue-White
      [0.65, 0.92, 1.0],  // Cyan-White
      [1.0, 0.92, 0.75],  // G/K Warm Gold
      [1.0, 0.72, 0.88],  // Rose Nebula Star
      [0.82, 0.76, 1.0],  // Violet Giant
    ];
    for (let i = 0; i < count; i++) {
      const rgb = spectralPalette[i % spectralPalette.length];
      colors[i * 3 + 0] = rgb[0];
      colors[i * 3 + 1] = rgb[1];
      colors[i * 3 + 2] = rgb[2];
    }
    starGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));

    const starSprite = createStarSpriteTexture();
    const starMat = new THREE.PointsMaterial({
      size: 1.35,
      sizeAttenuation: true,
      map: starSprite,
      transparent: true,
      alphaTest: 0.05,
      depthWrite: false,
      vertexColors: true,
      blending: THREE.AdditiveBlending,
    });

    this.starMaterial = starMat;
    this.starPoints = new THREE.Points(starGeo, starMat);
    this.starPoints.frustumCulled = false;
    this.scene.add(this.starPoints);
  }

  private buildDeepNebulaLayers(): void {
    const configs = [
      { r: 142, g: 94, b: 255, x: -28, y: 16, z: -55, scale: 68 },
      { r: 0, g: 240, b: 255, x: 32, y: 12, z: -62, scale: 64 },
      { r: 255, g: 42, b: 133, x: -16, y: -18, z: -48, scale: 58 },
      { r: 255, g: 196, b: 82, x: 24, y: -14, z: -70, scale: 54 },
      { r: 0, g: 235, b: 180, x: 0, y: 20, z: -82, scale: 74 },
    ];

    const planeGeo = new THREE.PlaneGeometry(1, 1);
    for (const cfg of configs) {
      const tex = createNebulaCloudTexture(cfg.r, cfg.g, cfg.b);
      const mat = new THREE.MeshBasicMaterial({
        map: tex,
        transparent: true,
        opacity: 0.55,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
      });
      const mesh = new THREE.Mesh(planeGeo, mat);
      mesh.position.set(cfg.x, cfg.y, cfg.z);
      mesh.scale.set(cfg.scale, cfg.scale * 0.78, 1);
      mesh.renderOrder = 1;
      this.scene.add(mesh);
      this.nebulaPlanes.push(mesh);
    }
  }

  private bindEvents(): void {
    window.addEventListener('resize', this.handleResize);
    window.addEventListener('pointermove', this.handlePointerMove, { passive: true });
    window.addEventListener('pointerdown', this.handlePointerDown, { passive: true });
    window.addEventListener('pointerup', this.handlePointerUp, { passive: true });
    window.addEventListener('blur', this.handleWindowBlur);
    window.addEventListener('keydown', this.handleKeyDown);
  }

  private handleResize = (): void => {
    if (this.disposed) return;
    const w = window.innerWidth || 1440;
    const h = window.innerHeight || 900;
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h);
    this.renderImmediate();
  };

  private handlePointerMove = (e: PointerEvent): void => {
    const w = window.innerWidth || 1440;
    const h = window.innerHeight || 900;
    this.pointerNormX = (e.clientX / w - 0.5) * 2;
    this.pointerNormY = (e.clientY / h - 0.5) * 2;

    if (this.zenMode && this.isDragging) {
      const dx = e.clientX - this.lastPointerX;
      const dy = e.clientY - this.lastPointerY;
      this.lastPointerX = e.clientX;
      this.lastPointerY = e.clientY;
      this.dragAzimuth -= dx * 0.0055;
      this.dragElevation = Math.max(-0.65, Math.min(0.65, this.dragElevation + dy * 0.0045));
    }
  };

  private handlePointerDown = (e: PointerEvent): void => {
    if (!this.zenMode) return;
    const target = e.target as HTMLElement | null;
    if (target && target.closest('[data-space-hud="true"]')) return;
    this.isDragging = true;
    this.lastPointerX = e.clientX;
    this.lastPointerY = e.clientY;
  };

  private handlePointerUp = (): void => {
    this.isDragging = false;
  };

  private handleWindowBlur = (): void => {
    this.isDragging = false;
  };

  private handleKeyDown = (e: KeyboardEvent): void => {
    const tag = (e.target as HTMLElement)?.tagName || '';
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if ((e.key === 'h' || e.key === 'H') && this.zenMode) {
      this.toggleDockCollapsed();
    } else if (e.key === 'Escape' && this.zenMode) {
      this.setZenMode(false);
    }
  };

  /**
   * Synchronizes visibility & pause state with Nima's Arcade theme (Space vs Win98/WinXP)
   * and bridges App.setTheme, App.adjustScore, and App.launchView without altering any of the 22 modules.
   */
  public syncNow = (): void => {
    const winApp = (window as any).App;
    let cfgTheme = String(winApp?.state?.config?.theme || '').toLowerCase();
    let storedSpace3dDisabled = false;
    if (!cfgTheme) {
      try {
        const raw = localStorage.getItem('nexus_classroom_arcade_v4_state');
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed?.config?.theme) {
            cfgTheme = String(parsed.config.theme).toLowerCase();
          }
          if (parsed?.config?.fx?.space3d === false) {
            storedSpace3dDisabled = true;
          }
        }
      } catch {
        // ignore storage parse error
      }
    }
    const dataTheme = String(document.body.getAttribute('data-theme') || '').toLowerCase();
    const isRetro =
      document.body.classList.contains('theme-win98') ||
      document.body.classList.contains('theme-winxp') ||
      document.body.classList.contains('theme-retro') ||
      document.body.classList.contains('theme-pirates') ||
      (dataTheme !== '' && dataTheme !== 'space' && dataTheme !== 'cosmos') ||
      (cfgTheme !== '' && cfgTheme !== 'space' && cfgTheme !== 'cosmos');

    // Immediately hide or show the "🔭 3D Space" button so users can never click it in Win98/WinXP
    const btn3d = document.getElementById('btn3DSpaceNav');
    if (btn3d) {
      btn3d.style.display = isRetro ? 'none' : '';
      if (isRetro) {
        btn3d.setAttribute('aria-hidden', 'true');
      } else {
        btn3d.removeAttribute('aria-hidden');
      }
    }

    // If retro theme became active while Zen Mode was open, immediately exit Zen Mode
    if (isRetro && this.zenMode) {
      this.zenMode = false;
      document.body.classList.remove('space-3d-zen-mode');
      if (this.renderer?.domElement) {
        this.renderer.domElement.style.pointerEvents = 'none';
        this.renderer.domElement.style.cursor = 'default';
      }
    }

    const space3dDisabled = winApp?.state?.config?.fx?.space3d === false || storedSpace3dDisabled;
    const nebulaEnabled = winApp?.state?.config?.fx?.nebula !== false;
    const starfieldEnabled = winApp?.state?.config?.fx?.starfield !== false;

    // Sync 3D nebula cloud planes and 3D starfield visibility with Studio FX toggles
    for (let i = 0; i < this.nebulaPlanes.length; i++) {
      this.nebulaPlanes[i].visible = nebulaEnabled;
    }
    if (this.starPoints) {
      this.starPoints.visible = starfieldEnabled;
    }

    // Hide the "🔭 3D Space" button if retro theme is active OR if 3D Background is toggled off
    if (btn3d) {
      const hideBtn = isRetro || space3dDisabled;
      btn3d.style.display = hideBtn ? 'none' : '';
      if (hideBtn) {
        btn3d.setAttribute('aria-hidden', 'true');
      } else {
        btn3d.removeAttribute('aria-hidden');
      }
    }

    const shouldPause = Boolean(isRetro || space3dDisabled);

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

    // Suppress legacy 2D starfield canvas when 3D Space Canvas is active in Space theme
    const sCanvas = document.getElementById('starsCanvas');
    if (sCanvas && !isRetro && !shouldPause) {
      sCanvas.style.opacity = '0.18';
    } else if (sCanvas) {
      sCanvas.style.opacity = '';
    }

    // Sync the 3D Arena Stage (Ronin Dojo & Galactic Football Stadium) with theme & active module
    (window as any).Arena3DStage?.syncNow?.();
  };

  public syncWithArcadeTheme(): void {
    this.syncNow();

    // Observe body class/attribute mutations so theme switches (space <-> win98 <-> winxp) sync immediately
    if (typeof MutationObserver !== 'undefined') {
      const obs = new MutationObserver(() => this.syncNow());
      obs.observe(document.body, {
        attributes: true,
        attributeFilter: ['class', 'data-theme'],
      });
    }

    const attachAppHooks = () => {
      const winApp = (window as any).App;
      if (!winApp || winApp.__threeSpaceHooked) return;
      winApp.__threeSpaceHooked = true;

      for (const fnName of ['applyConfigToDOM', 'setTheme', 'cycleTheme']) {
        if (typeof winApp[fnName] === 'function') {
          const origFn = winApp[fnName].bind(winApp);
          winApp[fnName] = (...args: any[]) => {
            const res = origFn(...args);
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
            this.triggerHyperjump(0.85);
          }
          return res;
        };
      }

      if (typeof winApp.burstConfetti === 'function') {
        const origConfetti = winApp.burstConfetti.bind(winApp);
        winApp.burstConfetti = (...args: any[]) => {
          const res = origConfetti(...args);
          if (!this.paused) {
            this.triggerHyperjump(1.35);
          }
          return res;
        };
      }

      if (typeof winApp.triggerErrorShake === 'function') {
        const origShake = winApp.triggerErrorShake.bind(winApp);
        winApp.triggerErrorShake = (...args: any[]) => {
          const res = origShake(...args);
          if (!this.paused) {
            this.triggerHyperjump(0.6);
          }
          return res;
        };
      }

      if (typeof winApp.launchView === 'function') {
        const origLaunch = winApp.launchView.bind(winApp);
        winApp.launchView = (viewId: string, ...rest: any[]) => {
          const skipTransition = Boolean(rest[0]);
          const isSpaceTheme =
            !document.body.classList.contains('theme-win98') &&
            !document.body.classList.contains('theme-winxp') &&
            !document.body.classList.contains('theme-retro') &&
            !document.body.classList.contains('theme-pirates') &&
            (winApp?.state?.config?.theme || 'space') === 'space';

          if (!this.paused && isSpaceTheme) {
            // Immediately ignite a high-intensity hyperjump BEFORE the module view switches
            if (!skipTransition) {
              this.triggerHyperjump(5.4);
            }
            const choreo = MODULE_3D_CHOREOGRAPHY[viewId];
            if (choreo) {
              if (choreo.sector && choreo.sector !== this.currentSector) {
                this.setSector(choreo.sector);
              }
              if (choreo.preset) {
                this.setCameraPreset(choreo.preset);
              }
              if (typeof choreo.speed === 'number') {
                this.setOrbitalSpeed(choreo.speed);
              }
              if (!skipTransition) {
                this.triggerHyperjump(5.4);
              }
            }
          }
          const res = origLaunch(viewId, ...rest);
          this.syncNow();
          return res;
        };
      }
    };

    attachAppHooks();
    window.setTimeout(attachAppHooks, 500);
  }

  public setPaused(pause: boolean): void {
    this.paused = pause;
    if (this.container) {
      this.container.style.display = pause ? 'none' : 'block';
    }
    const canvas = this.renderer?.domElement;
    if (canvas) {
      canvas.style.display = pause ? 'none' : 'block';
    }
    if (pause && this.zenMode) {
      this.setZenMode(false);
    }
    if (!pause) {
      this.lastTimestamp = performance.now();
      this.renderImmediate();
      this.startLoop();
    } else {
      cancelAnimationFrame(this.frameId);
      clearTimeout(this.frameId);
    }
    this.notifyListeners();
  }

  private renderImmediate(): void {
    if (this.disposed || this.paused) return;
    this.updateSimulation(0.016);
    this.renderer.render(this.scene, this.camera);
  }

  public setSector(sectorId: SpaceSectorId): void {
    if (!SPACE_SECTOR_PRESETS[sectorId]) return;
    this.currentSector = sectorId;
    const preset = SPACE_SECTOR_PRESETS[sectorId];

    this.scene.background = new THREE.Color(preset.fogColor);
    this.scene.fog = new THREE.FogExp2(preset.fogColor, preset.fogDensity);
    this.sunLight.color.setHex(preset.sunColor);
    this.hemiLight.color.setHex(preset.hemiSkyColor);
    this.hemiLight.groundColor.setHex(preset.hemiGroundColor);
    this.rimLight.color.setHex(preset.rimLightColor);

    const maxAniso = this.renderer.capabilities.getMaxAnisotropy();
    this.planetRig.updateSectorMaterials(preset, maxAniso);
    this.triggerHyperjump(0.9);
    this.renderImmediate();
    this.notifyListeners();
  }

  public setCameraPreset(presetId: SpaceCameraPresetId): void {
    if (!SPACE_CAMERA_PRESETS[presetId]) return;
    this.currentCameraPreset = presetId;
    this.dragAzimuth = 0;
    this.dragElevation = 0;
    const targetPose = SPACE_CAMERA_PRESETS[presetId];
    this.camPosX = targetPose.posX;
    this.camPosY = targetPose.posY;
    this.camPosZ = targetPose.posZ;
    this.camLookX = targetPose.lookX;
    this.camLookY = targetPose.lookY;
    this.camLookZ = targetPose.lookZ;
    this.camFov = targetPose.fov;
    this.camera.fov = this.camFov;
    this.camera.updateProjectionMatrix();
    this.renderImmediate();
    this.notifyListeners();
  }

  public setOrbitalSpeed(speed: number): void {
    this.orbitalSpeed = Math.max(0.1, Math.min(4.0, speed));
    this.renderImmediate();
    this.notifyListeners();
  }

  public setRingExpansion(expansion: number): void {
    this.ringExpansion = Math.max(0.0, Math.min(1.0, expansion));
    this.renderImmediate();
    this.notifyListeners();
  }

  public triggerHyperjump(strength = 3.8): void {
    this.warpImpulse = Math.min(6.5, Math.max(this.warpImpulse, strength));
    this.renderImmediate();
    this.notifyListeners();
  }

  public getWarpImpulse(): number {
    return this.warpImpulse;
  }

  public resetToDefaults(): void {
    this.warpImpulse = 0;
    this.orbitalSpeed = 1.0;
    this.ringExpansion = 0.0;
    this.dragAzimuth = 0;
    this.dragElevation = 0;
    if (this.zenMode) {
      this.setZenMode(false);
    }
    this.setSector('saturn');
    this.setCameraPreset('overview');
    this.warpImpulse = 0;
    this.syncNow();
  }

  public setZenMode(enabled: boolean): void {
    const winApp = (window as any).App;
    const cfgTheme = String(winApp?.state?.config?.theme || '').toLowerCase();
    const isRetro =
      document.body.classList.contains('theme-win98') ||
      document.body.classList.contains('theme-winxp') ||
      document.body.classList.contains('theme-retro') ||
      document.body.classList.contains('theme-pirates') ||
      (cfgTheme !== '' && cfgTheme !== 'space' && cfgTheme !== 'cosmos');

    // Never allow Zen Mode when paused or when a retro theme (Win98/WinXP) is active
    if (enabled && (this.paused || isRetro)) {
      this.zenMode = false;
      document.body.classList.remove('space-3d-zen-mode');
      if (this.renderer?.domElement) {
        this.renderer.domElement.style.pointerEvents = 'none';
        this.renderer.domElement.style.cursor = 'default';
      }
      this.notifyListeners();
      return;
    }

    this.zenMode = enabled;
    document.body.classList.toggle('space-3d-zen-mode', enabled);
    if (this.renderer?.domElement) {
      this.renderer.domElement.style.pointerEvents = enabled ? 'auto' : 'none';
      this.renderer.domElement.style.cursor = enabled ? 'grab' : 'default';
    }
    if (enabled) {
      this.triggerHyperjump(0.7);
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

  public subscribe(listener: Space3DStateListener): () => void {
    this.listeners.add(listener);
    listener(this.getState());
    return () => this.listeners.delete(listener);
  }

  public getState() {
    return {
      sector: this.currentSector,
      cameraPreset: this.currentCameraPreset,
      orbitalSpeed: this.orbitalSpeed,
      ringExpansion: this.ringExpansion,
      zenMode: this.zenMode,
      dockCollapsed: this.dockCollapsed,
      isPaused: this.paused,
      wasmActive: true,
      asteroidCount: this.wasmEngine.asteroidCount,
      starCount: this.wasmEngine.starCount,
    };
  }

  private notifyListeners(): void {
    const snapshot = this.getState();
    this.listeners.forEach(fn => fn(snapshot));
  }

  private afterDraw(cb: () => void): void {
    const gl = this.renderer.getContext() as WebGL2RenderingContext;
    if (!gl || typeof gl.fenceSync !== 'function') {
      this.frameId = window.setTimeout(cb, 80);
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
        this.frameId = window.setTimeout(poll, 5);
      } else {
        if (sync) gl.deleteSync(sync);
        this.frameId = window.setTimeout(cb, 80);
      }
    };
    this.frameId = window.setTimeout(poll, 5);
  }

  private startLoop(): void {
    cancelAnimationFrame(this.frameId);
    clearTimeout(this.frameId);
    if (this.disposed || this.paused) return;

    const tick = () => {
      if (this.disposed || this.paused) return;
      const now = performance.now();
      const rawDt = (now - this.lastTimestamp) * 0.001;
      this.lastTimestamp = now;
      const dt = Math.min(0.05, Math.max(0.001, rawDt));
      this.elapsedSimTime += dt;

      this.updateSimulation(dt);
      this.renderer.render(this.scene, this.camera);

      if (this.isSoftwareGl) {
        this.afterDraw(tick);
      } else {
        this.frameId = requestAnimationFrame(tick);
      }
    };

    this.frameId = requestAnimationFrame(tick);
  }

  private updateSimulation(dt: number): void {
    // Exponentially decay hyperjump warp impulse (1.55 decay sustains visible pre-transition hyperjump)
    this.warpImpulse = dampValue(this.warpImpulse, 0, 1.55, dt);

    // Step Rust/Wasm 3D Orbital & Starfield Physics with amplified warp velocity
    const ephemeris = this.wasmEngine.stepSimulation(
      dt,
      this.elapsedSimTime,
      this.orbitalSpeed,
      this.ringExpansion,
      this.warpImpulse * 3.2
    );

    // Flare 3D starfield sprite size during hyperjump so stars streak & bloom visibly
    if (this.starMaterial) {
      this.starMaterial.size = 1.35 + Math.min(3.4, this.warpImpulse * 0.62);
    }

    // 1. Copy 160 Asteroid 4x4 matrices directly from Wasm linear memory
    (this.asteroidInstancedMesh.instanceMatrix.array as Float32Array).set(
      this.wasmEngine.matricesView
    );
    this.asteroidInstancedMesh.instanceMatrix.needsUpdate = true;

    // 2. Copy 1,200 3D Starfield coordinates from Wasm linear memory
    (this.starPosAttr.array as Float32Array).set(this.wasmEngine.starPositionsView);
    this.starPosAttr.needsUpdate = true;

    // 3. Advance Ringed Gas Giant axial rotation & ring shimmer
    const effSpeed = this.orbitalSpeed + this.warpImpulse * 2.4;
    this.planetRig.planetMesh.rotation.y += dt * 0.14 * effSpeed;
    this.planetRig.innerRingMesh.rotation.z -= dt * 0.08 * effSpeed;
    this.planetRig.outerRingMesh.rotation.z += dt * 0.05 * effSpeed;

    const ringScale = 1.0 + this.ringExpansion * 0.28;
    this.planetRig.innerRingMesh.scale.setScalar(ringScale);
    this.planetRig.outerRingMesh.scale.setScalar(ringScale);

    // 4. Update Moons from Rust/Wasm Ephemeris
    this.planetRig.moonAegisGroup.position.set(
      ephemeris.moon1[0],
      ephemeris.moon1[1],
      ephemeris.moon1[2]
    );
    this.planetRig.moonAegisGroup.rotation.y += dt * 0.6;

    this.planetRig.moonPyrosGroup.position.set(
      ephemeris.moon2[0],
      ephemeris.moon2[1],
      ephemeris.moon2[2]
    );
    this.planetRig.moonPyrosGroup.rotation.y -= dt * 0.45;

    // 5. Update Orbital Command Station from Rust/Wasm Ephemeris
    this.stationRig.group.position.set(
      ephemeris.station[0] * 0.72,
      ephemeris.station[1],
      ephemeris.station[2]
    );
    this.stationRig.habRing.rotation.z += dt * 0.38 * effSpeed;
    this.stationRig.group.rotation.y += dt * 0.09;

    // 6. Update Sentinel Patrol Cruiser position & banking heading from Rust/Wasm Ephemeris
    this.cruiserGroup.position.set(
      ephemeris.cruiserPos[0],
      ephemeris.cruiserPos[1],
      ephemeris.cruiserPos[2]
    );
    _cruiserLook.set(
      ephemeris.cruiserPos[0] + ephemeris.cruiserVel[0],
      ephemeris.cruiserPos[1] + ephemeris.cruiserVel[1],
      ephemeris.cruiserPos[2] + ephemeris.cruiserVel[2]
    );
    this.cruiserGroup.lookAt(_cruiserLook);

    // 7. Gentle 3D Nebula Cloud drift
    for (let i = 0; i < this.nebulaPlanes.length; i++) {
      this.nebulaPlanes[i].rotation.z += dt * 0.015 * (i % 2 === 0 ? 1 : -1);
    }

    // 8. Smooth Exponential Camera Damping + Pointer Parallax + Orbit Drag + Warp FOV Kick
    const targetPose = SPACE_CAMERA_PRESETS[this.currentCameraPreset];
    const parallaxX = this.pointerNormX * 2.2;
    const parallaxY = -this.pointerNormY * 1.4;

    const orbitOffsetX = Math.sin(this.dragAzimuth) * 14.0;
    const orbitOffsetY = this.dragElevation * 10.0;
    const orbitOffsetZ = (Math.cos(this.dragAzimuth) - 1.0) * 14.0;

    this.camPosX = dampValue(
      this.camPosX,
      targetPose.posX + parallaxX + orbitOffsetX,
      4.2,
      dt
    );
    this.camPosY = dampValue(
      this.camPosY,
      targetPose.posY + parallaxY + orbitOffsetY,
      4.2,
      dt
    );
    this.camPosZ = dampValue(
      this.camPosZ,
      targetPose.posZ + orbitOffsetZ - this.warpImpulse * 3.6,
      5.2,
      dt
    );
    this.camLookX = dampValue(this.camLookX, targetPose.lookX, 4.8, dt);
    this.camLookY = dampValue(this.camLookY, targetPose.lookY, 4.8, dt);
    this.camLookZ = dampValue(this.camLookZ, targetPose.lookZ, 4.8, dt);

    const targetFov = Math.min(108, targetPose.fov + this.warpImpulse * 8.2);
    const nextFov = dampValue(this.camFov, targetFov, 6.2, dt);
    if (Math.abs(nextFov - this.camFov) > 0.02) {
      this.camFov = nextFov;
      this.camera.fov = this.camFov;
      this.camera.updateProjectionMatrix();
    }

    this.camera.position.set(this.camPosX, this.camPosY, this.camPosZ);
    _lookTarget.set(this.camLookX, this.camLookY, this.camLookZ);
    this.camera.lookAt(_lookTarget);
  }

  public dispose(): void {
    this.disposed = true;
    cancelAnimationFrame(this.frameId);
    clearTimeout(this.frameId);
    window.removeEventListener('resize', this.handleResize);
    window.removeEventListener('pointermove', this.handlePointerMove);
    window.removeEventListener('pointerdown', this.handlePointerDown);
    window.removeEventListener('pointerup', this.handlePointerUp);
    window.removeEventListener('blur', this.handleWindowBlur);
    window.removeEventListener('keydown', this.handleKeyDown);
    this.renderer?.dispose();
  }
}
