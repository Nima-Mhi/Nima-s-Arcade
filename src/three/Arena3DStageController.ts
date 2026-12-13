import * as THREE from 'three';

export type ArenaStageMode = 'none' | 'dojo' | 'football';

export interface DojoCombatState {
  eclipseFrames: number;
  cameraShake: number;
  p1X: number;
  p2X: number;
  p1Pose: string;
  p2Pose: string;
}

export interface FootballStageState {
  crowdExcitement: number;
  celebratingTimer: number;
  celebratingTeam: number | null;
  activeJerseyHex: string;
  keeperJerseyHex: string;
  ballX: number;
  ballY: number;
  fireballActive: boolean;
}

export function shouldRender3DArenaStage(
  theme: string,
  activeViewId: string
): ArenaStageMode {
  const cleanTheme = String(theme || 'space').toLowerCase();
  if (cleanTheme === 'win98' || cleanTheme === 'winxp' || cleanTheme === 'retro') {
    return 'none';
  }
  if (activeViewId === 'viewRaidBoss') return 'dojo';
  if (activeViewId === 'viewFootballArena') return 'football';
  return 'none';
}

export class Arena3DStageController {
  private canvas: HTMLCanvasElement | null = null;
  private renderer: THREE.WebGLRenderer | null = null;
  private isSoftwareGl = false;
  private rafId = 0;
  private lastFrameMs = 0;
  private lastSoftwareDrawMs = 0;
  private elapsed = 0;

  private activeMode: ArenaStageMode = 'none';
  private isRetroTheme = false;

  // Dojo 3D Scene & Objects
  private dojoScene!: THREE.Scene;
  private dojoCamera!: THREE.PerspectiveCamera;
  private dojoMoonMesh!: THREE.Mesh;
  private dojoMoonHalo!: THREE.Mesh;
  private dojoBrazierLeftLight!: THREE.PointLight;
  private dojoBrazierRightLight!: THREE.PointLight;
  private dojoEmberPoints!: THREE.Points;
  private dojoSakuraPoints!: THREE.Points;
  private dojoShockwaveRing!: THREE.Mesh;
  private dojoState: DojoCombatState = {
    eclipseFrames: 0,
    cameraShake: 0,
    p1X: 275,
    p2X: 925,
    p1Pose: 'idle',
    p2Pose: 'idle',
  };
  private dojoPulse = 0;

  // Football 3D Scene & Objects
  private fbScene!: THREE.Scene;
  private fbCamera!: THREE.PerspectiveCamera;
  private fbCrowdInstanced!: THREE.InstancedMesh;
  private fbCrowdCount = 120;
  private fbLaserGroup!: THREE.Group;
  private fbFloodLights: THREE.PointLight[] = [];
  private fbState: FootballStageState = {
    crowdExcitement: 0,
    celebratingTimer: 0,
    celebratingTeam: null,
    activeJerseyHex: '#ff2a85',
    keeperJerseyHex: '#00f0ff',
    ballX: 0.5,
    ballY: 0.78,
    fireballActive: false,
  };

  private dummyObj = new THREE.Object3D();
  private colorScratch = new THREE.Color();

  public init(): void {
    if (this.renderer) return;

    this.canvas = document.getElementById('arena3dStageCanvas') as HTMLCanvasElement | null;
    if (!this.canvas) {
      this.canvas = document.createElement('canvas');
      this.canvas.id = 'arena3dStageCanvas';
      this.canvas.style.cssText =
        'position:absolute;inset:0;width:100%;height:100%;z-index:0;pointer-events:none;display:none;';
      document.body.appendChild(this.canvas);
    }

    try {
      this.renderer = new THREE.WebGLRenderer({
        canvas: this.canvas,
        antialias: false,
        alpha: false,
        powerPreference: 'high-performance',
        failIfMajorPerformanceCaveat: false,
      });
    } catch {
      return;
    }

    const gl = this.renderer.getContext();
    const debugInfo = gl.getExtension('WEBGL_debug_renderer_info');
    const rendererStr = debugInfo ? String(gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL)) : '';
    this.isSoftwareGl = /SwiftShader|Software|llvmpipe/i.test(rendererStr);

    this.renderer.setPixelRatio(this.isSoftwareGl ? 0.65 : Math.min(window.devicePixelRatio || 1, 1.5));
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.15;

    this.buildDojo3DScene();
    this.buildFootball3DScene();

    this.exposeGlobalBridge();
    this.syncNow();
    window.addEventListener('resize', this.handleResize);
  }

  private buildDojo3DScene(): void {
    this.dojoScene = new THREE.Scene();
    this.dojoScene.background = new THREE.Color(0x110208);
    this.dojoScene.fog = new THREE.FogExp2(0x18030c, 0.018);

    this.dojoCamera = new THREE.PerspectiveCamera(44, 1200 / 450, 0.5, 200);
    this.dojoCamera.position.set(0, 4.4, 21.5);
    this.dojoCamera.lookAt(0, 3.0, 0);

    const hemi = new THREE.HemisphereLight(0xff9eb5, 0x240610, 1.1);
    this.dojoScene.add(hemi);

    const dirLight = new THREE.DirectionalLight(0xffd966, 2.0);
    dirLight.position.set(8, 18, 12);
    this.dojoScene.add(dirLight);

    // 1. 3D Wooden / Cyber Tatami Temple Floor Deck (aligned with GROUND_Y = 355)
    const floorGeo = new THREE.PlaneGeometry(56, 36, 24, 12);
    const floorMat = new THREE.MeshStandardMaterial({
      color: 0x260812,
      roughness: 0.42,
      metalness: 0.35,
    });
    const floorMesh = new THREE.Mesh(floorGeo, floorMat);
    floorMesh.rotation.x = -Math.PI / 2;
    floorMesh.position.set(0, 0, -2);
    this.dojoScene.add(floorMesh);

    // Glowing Golden Tatami Grid Seams on 3D Floor
    const gridHelper = new THREE.GridHelper(48, 24, 0xffae00, 0x7a1c30);
    gridHelper.position.set(0, 0.03, -2);
    this.dojoScene.add(gridHelper);

    // Raised Temple Courtyard Dais Border
    const curbGeo = new THREE.BoxGeometry(46, 0.45, 0.9);
    const curbMat = new THREE.MeshStandardMaterial({
      color: 0x3b0b18,
      roughness: 0.5,
      metalness: 0.4,
      emissive: 0x330510,
    });
    const curbMesh = new THREE.Mesh(curbGeo, curbMat);
    curbMesh.position.set(0, 0.22, -8.2);
    this.dojoScene.add(curbMesh);

    // 2. Grand 3D Feudal Torii Gate in Center Background
    const toriiGroup = new THREE.Group();
    toriiGroup.position.set(0, 0, -10.5);
    const vermilionMat = new THREE.MeshStandardMaterial({
      color: 0x9e1128,
      roughness: 0.38,
      metalness: 0.25,
      emissive: 0x2b030a,
    });
    const goldMat = new THREE.MeshStandardMaterial({
      color: 0xffd966,
      roughness: 0.25,
      metalness: 0.85,
      emissive: 0x664400,
    });
    const darkBaseMat = new THREE.MeshStandardMaterial({
      color: 0x16070c,
      roughness: 0.7,
      metalness: 0.3,
    });

    const pillarGeo = new THREE.CylinderGeometry(0.42, 0.5, 8.2, 16);
    const baseGeo = new THREE.CylinderGeometry(0.68, 0.75, 0.9, 16);
    [-4.2, 4.2].forEach((px) => {
      const pillar = new THREE.Mesh(pillarGeo, vermilionMat);
      pillar.position.set(px, 4.1, 0);
      toriiGroup.add(pillar);

      const base = new THREE.Mesh(baseGeo, darkBaseMat);
      base.position.set(px, 0.45, 0);
      toriiGroup.add(base);

      const goldRing = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.35, 16), goldMat);
      goldRing.position.set(px, 6.2, 0);
      toriiGroup.add(goldRing);
    });

    // Top Kasagi Lintel Beam + Curved Ends
    const topBeam = new THREE.Mesh(new THREE.BoxGeometry(11.6, 0.65, 0.85), vermilionMat);
    topBeam.position.set(0, 8.1, 0);
    toriiGroup.add(topBeam);

    const topCap = new THREE.Mesh(new THREE.BoxGeometry(12.2, 0.28, 1.05), darkBaseMat);
    topCap.position.set(0, 8.5, 0);
    toriiGroup.add(topCap);

    // Lower Nuki Crossbeam
    const lowerBeam = new THREE.Mesh(new THREE.BoxGeometry(9.8, 0.45, 0.55), vermilionMat);
    lowerBeam.position.set(0, 6.4, 0);
    toriiGroup.add(lowerBeam);

    // Center Golden額束 (Gakuzuka Tablet)
    const tablet = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.4, 0.65), goldMat);
    tablet.position.set(0, 7.25, 0);
    toriiGroup.add(tablet);

    this.dojoScene.add(toriiGroup);

    // 3. Twin 3D Pagoda Temple Silhouettes Flanking Left & Right
    [-14.5, 14.5].forEach((tx, idx) => {
      const pagoda = new THREE.Group();
      pagoda.position.set(tx, 0, -14.0);
      for (let tier = 0; tier < 3; tier++) {
        const w = 3.8 - tier * 0.7;
        const y = 1.4 + tier * 2.5;
        const body = new THREE.Mesh(
          new THREE.BoxGeometry(w, 2.0, w),
          new THREE.MeshStandardMaterial({
            color: 0x1c060d,
            roughness: 0.6,
            emissive: 0x380c18,
          })
        );
        body.position.set(0, y, 0);
        pagoda.add(body);

        // Glowing Shoji Window Core
        const win = new THREE.Mesh(
          new THREE.BoxGeometry(w * 0.6, 0.9, w + 0.08),
          new THREE.MeshBasicMaterial({ color: idx === 0 ? 0xff477e : 0x00f0ff })
        );
        win.position.set(0, y, 0);
        pagoda.add(win);

        // Pagoda Eave Roof
        const roof = new THREE.Mesh(
          new THREE.ConeGeometry(w * 0.95, 1.1, 4),
          vermilionMat
        );
        roof.rotation.y = Math.PI / 4;
        roof.position.set(0, y + 1.35, 0);
        pagoda.add(roof);
      }
      this.dojoScene.add(pagoda);
    });

    // 4. Distant 3D Japanese Alps Low-Poly Mountain Range
    const mountainMat = new THREE.MeshStandardMaterial({
      color: 0x140309,
      roughness: 0.85,
      metalness: 0.15,
      flatShading: true,
    });
    const peaks = [
      { x: -18, z: -26, r: 9, h: 13 },
      { x: -7, z: -28, r: 11, h: 15.5 },
      { x: 6, z: -27, r: 10, h: 14 },
      { x: 18, z: -25, r: 9.5, h: 13.5 },
    ];
    peaks.forEach((pk) => {
      const m = new THREE.Mesh(new THREE.ConeGeometry(pk.r, pk.h, 6), mountainMat);
      m.position.set(pk.x, pk.h * 0.42, pk.z);
      this.dojoScene.add(m);
    });

    // 5. Giant 3D Blood-Harvest / Amaterasu Eclipse Moon
    this.dojoMoonMesh = new THREE.Mesh(
      new THREE.SphereGeometry(5.6, 28, 28),
      new THREE.MeshBasicMaterial({ color: 0xffe4a0 })
    );
    this.dojoMoonMesh.position.set(0, 8.8, -24);
    this.dojoScene.add(this.dojoMoonMesh);

    this.dojoMoonHalo = new THREE.Mesh(
      new THREE.RingGeometry(5.7, 7.6, 36),
      new THREE.MeshBasicMaterial({
        color: 0xff5522,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.55,
      })
    );
    this.dojoMoonHalo.position.set(0, 8.8, -23.8);
    this.dojoScene.add(this.dojoMoonHalo);

    // 6. Flickering 3D Iron Fire Braziers + Point Lights
    [-9.2, 9.2].forEach((bx, i) => {
      const brazierGroup = new THREE.Group();
      brazierGroup.position.set(bx, 0, -5.5);

      const stand = new THREE.Mesh(
        new THREE.CylinderGeometry(0.35, 0.55, 2.4, 12),
        darkBaseMat
      );
      stand.position.set(0, 1.2, 0);
      brazierGroup.add(stand);

      const bowl = new THREE.Mesh(
        new THREE.CylinderGeometry(0.95, 0.45, 0.55, 14),
        goldMat
      );
      bowl.position.set(0, 2.5, 0);
      brazierGroup.add(bowl);

      const flameCore = new THREE.Mesh(
        new THREE.OctahedronGeometry(0.62, 1),
        new THREE.MeshBasicMaterial({ color: 0xffaa22 })
      );
      flameCore.position.set(0, 3.05, 0);
      brazierGroup.add(flameCore);

      this.dojoScene.add(brazierGroup);

      const pLight = new THREE.PointLight(0xff6b1a, 3.5, 22, 1.4);
      pLight.position.set(bx, 3.6, -4.8);
      this.dojoScene.add(pLight);
      if (i === 0) this.dojoBrazierLeftLight = pLight;
      else this.dojoBrazierRightLight = pLight;
    });

    // 7. 3D Shockwave Ring on Floor for Heavy Cleaves
    this.dojoShockwaveRing = new THREE.Mesh(
      new THREE.RingGeometry(0.8, 1.4, 32),
      new THREE.MeshBasicMaterial({
        color: 0xffd966,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.0,
      })
    );
    this.dojoShockwaveRing.rotation.x = -Math.PI / 2;
    this.dojoShockwaveRing.position.set(0, 0.08, -2);
    this.dojoScene.add(this.dojoShockwaveRing);

    // 8. 3D Volumetric Floating Embers & Sakura Petals
    const emberCount = 90;
    const emberPos = new Float32Array(emberCount * 3);
    for (let i = 0; i < emberCount; i++) {
      emberPos[i * 3] = (Math.random() - 0.5) * 34;
      emberPos[i * 3 + 1] = Math.random() * 14;
      emberPos[i * 3 + 2] = -16 + Math.random() * 20;
    }
    const emberGeo = new THREE.BufferGeometry();
    emberGeo.setAttribute('position', new THREE.BufferAttribute(emberPos, 3));
    this.dojoEmberPoints = new THREE.Points(
      emberGeo,
      new THREE.PointsMaterial({
        color: 0xff9933,
        size: 0.22,
        transparent: true,
        opacity: 0.85,
      })
    );
    this.dojoScene.add(this.dojoEmberPoints);

    const sakuraCount = 65;
    const sakuraPos = new Float32Array(sakuraCount * 3);
    for (let i = 0; i < sakuraCount; i++) {
      sakuraPos[i * 3] = (Math.random() - 0.5) * 32;
      sakuraPos[i * 3 + 1] = Math.random() * 14;
      sakuraPos[i * 3 + 2] = -12 + Math.random() * 18;
    }
    const sakuraGeo = new THREE.BufferGeometry();
    sakuraGeo.setAttribute('position', new THREE.BufferAttribute(sakuraPos, 3));
    this.dojoSakuraPoints = new THREE.Points(
      sakuraGeo,
      new THREE.PointsMaterial({
        color: 0xff85b3,
        size: 0.26,
        transparent: true,
        opacity: 0.8,
      })
    );
    this.dojoScene.add(this.dojoSakuraPoints);
  }

  private buildFootball3DScene(): void {
    this.fbScene = new THREE.Scene();
    this.fbScene.background = new THREE.Color(0x030718);
    this.fbScene.fog = new THREE.FogExp2(0x040b24, 0.012);

    // Aligned so the horizon & stadium bowl sit at the top 38% of the canvas and the 3D turf fills the lower 62%
    this.fbCamera = new THREE.PerspectiveCamera(45, 1280 / 680, 0.5, 240);
    this.fbCamera.position.set(0, 10.5, 25.5);
    this.fbCamera.lookAt(0, 2.2, -6.0);

    const hemi = new THREE.HemisphereLight(0x8be9fd, 0x052e1c, 1.25);
    this.fbScene.add(hemi);

    const sun = new THREE.DirectionalLight(0xffffff, 1.9);
    sun.position.set(12, 28, 16);
    this.fbScene.add(sun);

    // 1. 3D Emerald Stadium Pitch with Mowed Stripes
    const pitchGroup = new THREE.Group();
    const stripeCount = 10;
    const stripeDepth = 2.8;
    for (let i = 0; i < stripeCount; i++) {
      const isLight = i % 2 === 0;
      const stripeGeo = new THREE.PlaneGeometry(38, stripeDepth);
      const stripeMat = new THREE.MeshStandardMaterial({
        color: isLight ? 0x0a5c36 : 0x063f26,
        roughness: 0.65,
        metalness: 0.1,
      });
      const stripe = new THREE.Mesh(stripeGeo, stripeMat);
      stripe.rotation.x = -Math.PI / 2;
      stripe.position.set(0, 0, -14 + i * stripeDepth);
      pitchGroup.add(stripe);
    }
    this.fbScene.add(pitchGroup);

    // Glowing Cyan/Neon Pitch Perimeter & Penalty Area Lines in 3D
    const lineMat = new THREE.MeshBasicMaterial({
      color: 0x00f0ff,
      transparent: true,
      opacity: 0.32,
    });
    const backLine = new THREE.Mesh(new THREE.BoxGeometry(30, 0.06, 0.18), lineMat);
    backLine.position.set(0, 0.04, -10.5);
    this.fbScene.add(backLine);

    // 2. Curved 3D Galactic Stadium Bowl & Tiered Grandstands
    const bowlMat = new THREE.MeshStandardMaterial({
      color: 0x0b1536,
      roughness: 0.5,
      metalness: 0.55,
      emissive: 0x050b1f,
    });
    for (let tier = 0; tier < 3; tier++) {
      const radius = 25 + tier * 2.6;
      const height = 2.2;
      const y = 1.1 + tier * 2.1;
      const standGeo = new THREE.CylinderGeometry(
        radius + 1.4,
        radius,
        height,
        36,
        1,
        true,
        Math.PI * 0.65,
        Math.PI * 0.7
      );
      const stand = new THREE.Mesh(standGeo, bowlMat);
      stand.position.set(0, y, -2);
      this.fbScene.add(stand);

      // Neon LED Ribbon Board between stadium tiers
      const ribbonGeo = new THREE.CylinderGeometry(
        radius + 0.05,
        radius + 0.05,
        0.28,
        36,
        1,
        true,
        Math.PI * 0.66,
        Math.PI * 0.68
      );
      const ribbonMat = new THREE.MeshBasicMaterial({
        color: tier === 1 ? 0xff2a85 : 0x00f0ff,
        side: THREE.DoubleSide,
      });
      const ribbon = new THREE.Mesh(ribbonGeo, ribbonMat);
      ribbon.position.set(0, y + 0.85, -2);
      this.fbScene.add(ribbon);
    }

    // 3. Instanced 3D Stadium Crowd Fans (120 Cheering Light Capsules)
    const fanGeo = new THREE.BoxGeometry(0.48, 0.85, 0.48);
    const fanMat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.3,
      metalness: 0.2,
      emissive: 0x222222,
    });
    this.fbCrowdInstanced = new THREE.InstancedMesh(fanGeo, fanMat, this.fbCrowdCount);
    this.fbScene.add(this.fbCrowdInstanced);

    // 4. Four Towering 3D Floodlight Pylons + Volumetric Stadium Beams
    const pylonX = [-21, -11, 11, 21];
    pylonX.forEach((px, idx) => {
      const pz = -16 - (idx === 1 || idx === 2 ? 3 : 0);
      const tower = new THREE.Group();
      tower.position.set(px, 0, pz);

      const mast = new THREE.Mesh(
        new THREE.CylinderGeometry(0.28, 0.55, 14.5, 10),
        new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.8, roughness: 0.3 })
      );
      mast.position.set(0, 7.25, 0);
      tower.add(mast);

      const head = new THREE.Mesh(
        new THREE.BoxGeometry(3.2, 1.4, 0.6),
        new THREE.MeshBasicMaterial({ color: 0xfffbeb })
      );
      head.position.set(0, 14.6, 0.4);
      head.rotation.x = 0.25;
      tower.add(head);

      const fLight = new THREE.PointLight(idx % 2 === 0 ? 0x00f0ff : 0xffd966, 2.5, 45, 1.2);
      fLight.position.set(px, 14.2, pz + 2);
      this.fbScene.add(fLight);
      this.fbFloodLights.push(fLight);

      this.fbScene.add(tower);
    });

    // 5. Celebratory 3D Goal Laser Beams
    this.fbLaserGroup = new THREE.Group();
    const laserGeo = new THREE.CylinderGeometry(0.08, 0.45, 32, 8);
    for (let i = 0; i < 6; i++) {
      const lMat = new THREE.MeshBasicMaterial({
        color: i % 2 === 0 ? 0x4cff4c : 0xffd966,
        transparent: true,
        opacity: 0.45,
      });
      const beam = new THREE.Mesh(laserGeo, lMat);
      beam.position.set((i - 2.5) * 6.5, 12, -15);
      this.fbLaserGroup.add(beam);
    }
    this.fbLaserGroup.visible = false;
    this.fbScene.add(this.fbLaserGroup);
  }

  private handleResize = (): void => {
    this.syncCanvasDimensions();
  };

  private syncCanvasDimensions(): void {
    if (!this.canvas || !this.renderer) return;
    const parent = this.canvas.parentElement;
    if (!parent) return;
    const rect = parent.getBoundingClientRect();
    const w = Math.max(320, Math.floor(rect.width || 1200));
    const h = Math.max(240, Math.floor(rect.height || 450));
    this.renderer.setSize(w, h, false);
    if (this.activeMode === 'dojo') {
      this.dojoCamera.aspect = w / h;
      this.dojoCamera.updateProjectionMatrix();
    } else if (this.activeMode === 'football') {
      this.fbCamera.aspect = w / h;
      this.fbCamera.updateProjectionMatrix();
    }
  }

  public syncNow(): void {
    const body = document.body;
    if (!body) return;
    const isWin98 = body.classList.contains('theme-win98');
    const isWinXp = body.classList.contains('theme-winxp');
    const dataTheme = String(body.getAttribute('data-theme') || '').toLowerCase();
    const winApp = (window as any).App;
    const cfgTheme = String(winApp?.state?.config?.theme || '').toLowerCase();
    const space3dDisabled = winApp?.state?.config?.fx?.space3d === false;
    const isRetro =
      body.classList.contains('theme-retro') ||
      isWin98 ||
      isWinXp ||
      (dataTheme !== '' && dataTheme !== 'space' && dataTheme !== 'cosmos' && dataTheme !== 'pirates') ||
      (cfgTheme !== '' && cfgTheme !== 'space' && cfgTheme !== 'cosmos' && cfgTheme !== 'pirates') ||
      space3dDisabled;
    this.isRetroTheme = isRetro;

    let activeViewId = 'viewLobby';
    const activeSec = document.querySelector('.view-section.active');
    if (activeSec && activeSec.id) {
      activeViewId = activeSec.id;
    }

    const activeTheme = isRetro ? (isWin98 ? 'win98' : 'winxp') : (body.classList.contains('theme-pirates') || dataTheme === 'pirates' || cfgTheme === 'pirates') ? 'pirates' : 'space';
    const targetMode = shouldRender3DArenaStage(activeTheme, activeViewId);

    if (targetMode === 'none' || !this.canvas) {
      this.activeMode = 'none';
      if (this.canvas) {
        this.canvas.style.display = 'none';
      }
      this.stopLoop();
      return;
    }

    this.activeMode = targetMode;
    const targetParent =
      targetMode === 'dojo'
        ? document.getElementById('bossArenaBox')
        : document.getElementById('fbStadiumViewport');

    if (!targetParent) {
      this.activeMode = 'none';
      this.canvas.style.display = 'none';
      this.stopLoop();
      return;
    }

    if (this.canvas.parentElement !== targetParent) {
      targetParent.style.position = 'relative';
      targetParent.insertBefore(this.canvas, targetParent.firstChild);
    }

    if (targetMode === 'dojo') {
      this.canvas.style.height = '450px';
      const fg = document.getElementById('samuraiKombatCanvas');
      if (fg) {
        fg.style.position = 'relative';
        fg.style.zIndex = '1';
        fg.style.background = 'transparent';
      }
    } else if (targetMode === 'football') {
      this.canvas.style.height = '100%';
      const fg = document.getElementById('fbPitchCanvas');
      if (fg) {
        fg.style.position = 'relative';
        fg.style.zIndex = '1';
        fg.style.background = 'transparent';
      }
    }

    this.canvas.style.display = 'block';
    this.syncCanvasDimensions();
    this.startLoop();
  }

  private startLoop(): void {
    if (this.rafId !== 0) return;
    this.lastFrameMs = performance.now();
    this.rafId = requestAnimationFrame(this.tick);
  }

  private stopLoop(): void {
    if (this.rafId !== 0) {
      cancelAnimationFrame(this.rafId);
      this.rafId = 0;
    }
  }

  private tick = (nowMs: number): void => {
    if (this.activeMode === 'none' || this.isRetroTheme || document.hidden) {
      this.rafId = 0;
      return;
    }

    const dt = Math.min(0.05, Math.max(0.001, (nowMs - this.lastFrameMs) / 1000));
    this.lastFrameMs = nowMs;
    this.elapsed += dt;

    if (this.isSoftwareGl && nowMs - this.lastSoftwareDrawMs < 48) {
      this.rafId = requestAnimationFrame(this.tick);
      return;
    }
    this.lastSoftwareDrawMs = nowMs;

    if (this.renderer) {
      if (this.activeMode === 'dojo') {
        this.updateDojoScene(dt);
        this.renderer.render(this.dojoScene, this.dojoCamera);
      } else if (this.activeMode === 'football') {
        this.updateFootballScene(dt);
        this.renderer.render(this.fbScene, this.fbCamera);
      }
    }

    this.rafId = requestAnimationFrame(this.tick);
  };

  private updateDojoScene(dt: number): void {
    const t = this.elapsed;
    const isEclipse = this.dojoState.eclipseFrames > 0;

    // Sky & Moon Eclipse Transition
    const bgHex = isEclipse ? 0x060003 : 0x130309;
    (this.dojoScene.background as THREE.Color).setHex(bgHex);
    (this.dojoMoonMesh.material as THREE.MeshBasicMaterial).color.setHex(
      isEclipse ? 0x1c0008 : 0xffe4a0
    );
    (this.dojoMoonHalo.material as THREE.MeshBasicMaterial).color.setHex(
      isEclipse ? 0xff0044 : 0xff5522
    );
    this.dojoMoonHalo.scale.setScalar(1 + Math.sin(t * 4) * 0.05);

    // Flickering Brazier Lights
    if (this.dojoBrazierLeftLight && this.dojoBrazierRightLight) {
      this.dojoBrazierLeftLight.intensity = 3.2 + Math.sin(t * 14) * 0.8 + this.dojoPulse * 2.5;
      this.dojoBrazierRightLight.intensity = 3.2 + Math.cos(t * 13) * 0.8 + this.dojoPulse * 2.5;
    }

    // Shockwave Ring Decay
    if (this.dojoPulse > 0.01) {
      this.dojoPulse = Math.max(0, this.dojoPulse - dt * 2.2);
      const scale = 1 + (1 - this.dojoPulse) * 14;
      this.dojoShockwaveRing.scale.setScalar(scale);
      (this.dojoShockwaveRing.material as THREE.MeshBasicMaterial).opacity = this.dojoPulse * 0.65;
    } else {
      (this.dojoShockwaveRing.material as THREE.MeshBasicMaterial).opacity = 0;
    }

    // Floating 3D Embers & Sakura Petals
    const ePos = this.dojoEmberPoints.geometry.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < ePos.count; i++) {
      let y = ePos.getY(i) + dt * 1.8;
      if (y > 14) y = 0.2;
      ePos.setY(i, y);
    }
    ePos.needsUpdate = true;
    this.dojoSakuraPoints.rotation.y = Math.sin(t * 0.3) * 0.15;

    // Subtle 3D Camera Tracking & Combat Shake
    const midX = ((this.dojoState.p1X + this.dojoState.p2X) * 0.5 - 600) / 600;
    const shake = this.dojoState.cameraShake * 0.018;
    const sx = shake > 0 ? (Math.random() - 0.5) * shake : 0;
    const sy = shake > 0 ? (Math.random() - 0.5) * shake : 0;
    this.dojoCamera.position.x = midX * 1.6 + Math.sin(t * 0.6) * 0.35 + sx;
    this.dojoCamera.position.y = 4.4 + Math.cos(t * 0.5) * 0.15 + sy;
    this.dojoCamera.lookAt(midX * 0.8, 2.9, -4);
  }

  private updateFootballScene(_dt: number): void {
    const t = this.elapsed;
    const isCelebrating = this.fbState.celebratingTimer > 0;
    const excitement = isCelebrating ? 1.0 : Math.min(1, this.fbState.crowdExcitement / 100);

    // Update 120 3D Crowd Fans around the stadium bowl
    const c1 = new THREE.Color(this.fbState.activeJerseyHex || '#ff2a85');
    const c2 = new THREE.Color(this.fbState.keeperJerseyHex || '#00f0ff');

    for (let i = 0; i < this.fbCrowdCount; i++) {
      const tier = i % 3;
      const radius = 24.5 + tier * 2.5;
      const frac = i / this.fbCrowdCount;
      const angle = Math.PI * 0.68 + frac * Math.PI * 0.64;
      const bounce = Math.abs(Math.sin(t * (isCelebrating ? 9.5 : 3.2) + i * 0.5)) * (isCelebrating ? 1.15 : 0.22 + excitement * 0.6);

      this.dummyObj.position.set(
        Math.sin(angle) * radius,
        1.6 + tier * 2.1 + bounce,
        -2 + Math.cos(angle) * radius
      );
      this.dummyObj.rotation.y = angle;
      this.dummyObj.scale.set(1, isCelebrating ? 1.35 : 1.0, 1);
      this.dummyObj.updateMatrix();
      this.fbCrowdInstanced.setMatrixAt(i, this.dummyObj.matrix);

      this.colorScratch.copy(i % 2 === 0 ? c1 : c2);
      this.fbCrowdInstanced.setColorAt(i, this.colorScratch);
    }
    this.fbCrowdInstanced.instanceMatrix.needsUpdate = true;
    if (this.fbCrowdInstanced.instanceColor) {
      this.fbCrowdInstanced.instanceColor.needsUpdate = true;
    }

    // Celebratory Stadium Lasers
    this.fbLaserGroup.visible = isCelebrating;
    if (isCelebrating) {
      this.fbLaserGroup.children.forEach((beam, idx) => {
        beam.rotation.z = Math.sin(t * 4.5 + idx) * 0.45;
      });
    }

    // Dynamic 3D Camera Sway Following Ball X
    const ballOffset = (this.fbState.ballX - 0.5) * 2.2;
    this.fbCamera.position.x = ballOffset + Math.sin(t * 0.5) * 0.3;
    this.fbCamera.position.y = 10.5 + (isCelebrating ? Math.sin(t * 6) * 0.25 : 0);
    this.fbCamera.lookAt(ballOffset * 0.4, 2.2, -6.0);
  }

  public updateDojoState(partial: Partial<DojoCombatState>): void {
    Object.assign(this.dojoState, partial);
    if ((partial.cameraShake && partial.cameraShake >= 10) || partial.eclipseFrames) {
      this.dojoPulse = 1.0;
    }
  }

  public updateFootballState(partial: Partial<FootballStageState>): void {
    Object.assign(this.fbState, partial);
  }

  public isDojo3DActive(): boolean {
    if (this.isRetroTheme) return false;
    if (this.activeMode !== 'dojo') this.syncNow();
    return !this.isRetroTheme && this.activeMode === 'dojo' && !!this.renderer;
  }

  public isFootball3DActive(): boolean {
    if (this.isRetroTheme) return false;
    if (this.activeMode !== 'football') this.syncNow();
    return !this.isRetroTheme && this.activeMode === 'football' && !!this.renderer;
  }

  private exposeGlobalBridge(): void {
    (window as unknown as Record<string, unknown>).Arena3DStage = {
      syncNow: () => this.syncNow(),
      isDojo3DActive: () => this.isDojo3DActive(),
      isFootball3DActive: () => this.isFootball3DActive(),
      updateDojoState: (s: Partial<DojoCombatState>) => this.updateDojoState(s),
      updateFootballState: (s: Partial<FootballStageState>) => this.updateFootballState(s),
      getActiveMode: () => this.activeMode,
    };
  }
}

let singletonArenaStage: Arena3DStageController | null = null;

export function initArena3DStage(): Arena3DStageController {
  if (!singletonArenaStage) {
    singletonArenaStage = new Arena3DStageController();
    singletonArenaStage.init();
  }
  return singletonArenaStage;
}
