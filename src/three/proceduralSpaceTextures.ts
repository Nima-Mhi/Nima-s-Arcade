import * as THREE from 'three';

export interface PlanetTextureBundle {
  colorMap: THREE.CanvasTexture;
  bumpMap: THREE.CanvasTexture;
}

/**
 * Generates banded gas giant albedo + bump textures in 2D canvas.
 * Enforces SRGBColorSpace on colorMap, NoColorSpace on bumpMap, and max anisotropy.
 */
export function createGasGiantTextures(
  primaryHex: string,
  secondaryHex: string,
  bandHex: string,
  maxAnisotropy: number
): PlanetTextureBundle {
  const colorCanvas = document.createElement('canvas');
  colorCanvas.width = 512;
  colorCanvas.height = 256;
  const ctx = colorCanvas.getContext('2d')!;

  const grad = ctx.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0.0, primaryHex);
  grad.addColorStop(0.18, secondaryHex);
  grad.addColorStop(0.32, bandHex);
  grad.addColorStop(0.48, primaryHex);
  grad.addColorStop(0.55, bandHex);
  grad.addColorStop(0.72, secondaryHex);
  grad.addColorStop(0.88, bandHex);
  grad.addColorStop(1.0, primaryHex);
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 512, 256);

  // Zonal atmospheric turbulence bands
  for (let y = 6; y < 250; y += 4) {
    const waveAmp = 2 + (y % 7);
    ctx.fillStyle = y % 8 === 0 ? 'rgba(255,255,255,0.12)' : 'rgba(0,0,0,0.16)';
    ctx.beginPath();
    for (let x = 0; x <= 512; x += 16) {
      const dy = Math.sin((x / 512) * Math.PI * 4 + y * 0.25) * waveAmp;
      if (x === 0) ctx.moveTo(x, y + dy);
      else ctx.lineTo(x, y + dy);
    }
    ctx.lineTo(512, y + 3);
    ctx.lineTo(0, y + 3);
    ctx.closePath();
    ctx.fill();
  }

  // Great anticyclonic storm eye
  const eyeGrad = ctx.createRadialGradient(340, 152, 4, 340, 152, 34);
  eyeGrad.addColorStop(0, '#ffffff');
  eyeGrad.addColorStop(0.35, bandHex);
  eyeGrad.addColorStop(0.75, secondaryHex);
  eyeGrad.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = eyeGrad;
  ctx.beginPath();
  ctx.ellipse(340, 152, 36, 20, 0.12, 0, Math.PI * 2);
  ctx.fill();

  const colorMap = new THREE.CanvasTexture(colorCanvas);
  colorMap.colorSpace = THREE.SRGBColorSpace;
  colorMap.wrapS = THREE.RepeatWrapping;
  colorMap.wrapT = THREE.ClampToEdgeWrapping;
  colorMap.anisotropy = maxAnisotropy;

  // Grayscale bump map for atmospheric cloud relief
  const bumpCanvas = document.createElement('canvas');
  bumpCanvas.width = 256;
  bumpCanvas.height = 128;
  const bctx = bumpCanvas.getContext('2d')!;
  bctx.fillStyle = '#808080';
  bctx.fillRect(0, 0, 256, 128);
  for (let y = 0; y < 128; y += 2) {
    const v = Math.floor(110 + Math.sin(y * 0.45) * 35 + Math.cos(y * 1.1) * 20);
    bctx.fillStyle = `rgb(${v},${v},${v})`;
    bctx.fillRect(0, y, 256, 2);
  }
  const bumpMap = new THREE.CanvasTexture(bumpCanvas);
  bumpMap.colorSpace = THREE.NoColorSpace;
  bumpMap.wrapS = THREE.RepeatWrapping;
  bumpMap.wrapT = THREE.ClampToEdgeWrapping;
  bumpMap.anisotropy = maxAnisotropy;

  return { colorMap, bumpMap };
}

/**
 * Generates a concentric planetary ring texture for UV-mapped RingGeometry.
 */
export function createPlanetaryRingTexture(
  primaryHex: string,
  secondaryHex: string,
  maxAnisotropy: number
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d')!;
  const cx = 256;
  const cy = 256;

  ctx.clearRect(0, 0, 512, 512);
  const grad = ctx.createRadialGradient(cx, cy, 95, cx, cy, 252);
  grad.addColorStop(0.0, 'rgba(0,0,0,0)');
  grad.addColorStop(0.08, primaryHex);
  grad.addColorStop(0.24, secondaryHex);
  grad.addColorStop(0.41, 'rgba(255,255,255,0.85)');
  // Cassini division gap
  grad.addColorStop(0.52, 'rgba(0,0,0,0.06)');
  grad.addColorStop(0.57, 'rgba(0,0,0,0.06)');
  grad.addColorStop(0.64, primaryHex);
  grad.addColorStop(0.84, secondaryHex);
  grad.addColorStop(0.95, primaryHex);
  grad.addColorStop(1.0, 'rgba(0,0,0,0)');

  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 512, 512);

  // Fine concentric ice ringlets
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.22)';
  ctx.lineWidth = 1.2;
  for (let r = 108; r < 246; r += 6) {
    if (r > 172 && r < 185) continue; // preserve Cassini gap
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = maxAnisotropy;
  return tex;
}

/**
 * Generates photovoltaic solar panel grid texture for the Orbital Command Station.
 */
export function createSolarArrayTexture(maxAnisotropy: number): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext('2d')!;

  ctx.fillStyle = '#0a1938';
  ctx.fillRect(0, 0, 256, 256);

  // Deep sapphire solar cells
  ctx.fillStyle = '#12357a';
  for (let y = 4; y < 256; y += 32) {
    for (let x = 4; x < 256; x += 64) {
      ctx.fillRect(x, y, 56, 24);
    }
  }

  // Golden conductor busbars
  ctx.strokeStyle = '#ffd966';
  ctx.lineWidth = 2;
  for (let x = 0; x <= 256; x += 64) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 256);
    ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(0, 240, 255, 0.45)';
  ctx.lineWidth = 1;
  for (let y = 0; y <= 256; y += 32) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(256, y);
    ctx.stroke();
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = maxAnisotropy;
  return tex;
}

/**
 * Generates glowing viewport windows & titanium panel seams for the station habitation ring.
 */
export function createStationHullTexture(maxAnisotropy: number): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 128;
  const ctx = canvas.getContext('2d')!;

  ctx.fillStyle = '#25314d';
  ctx.fillRect(0, 0, 512, 128);

  // Structural plating seams
  ctx.strokeStyle = '#101729';
  ctx.lineWidth = 3;
  for (let x = 0; x < 512; x += 32) {
    ctx.strokeRect(x, 4, 30, 120);
  }

  // Illuminated observation windows
  for (let x = 8; x < 504; x += 16) {
    const isGold = x % 48 === 0;
    ctx.fillStyle = isGold ? '#ffd966' : '#00f0ff';
    ctx.fillRect(x, 54, 8, 6);
    ctx.fillRect(x, 68, 8, 6);
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = maxAnisotropy;
  return tex;
}

/**
 * Generates crisp star-glint sprite texture for 3D volumetric starfield points.
 */
export function createStarSpriteTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 64;
  canvas.height = 64;
  const ctx = canvas.getContext('2d')!;

  const grad = ctx.createRadialGradient(32, 32, 1, 32, 32, 30);
  grad.addColorStop(0.0, 'rgba(255,255,255,1.0)');
  grad.addColorStop(0.25, 'rgba(220,245,255,0.85)');
  grad.addColorStop(0.6, 'rgba(120,210,255,0.22)');
  grad.addColorStop(1.0, 'rgba(0,0,0,0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 64, 64);

  // Diffraction spikes
  ctx.fillStyle = 'rgba(255,255,255,0.75)';
  ctx.fillRect(30, 6, 4, 52);
  ctx.fillRect(6, 30, 52, 4);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/**
 * Generates soft volumetric nebula cloud texture for deep-space 3D parallax planes.
 */
export function createNebulaCloudTexture(
  r: number,
  g: number,
  b: number
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext('2d')!;

  ctx.clearRect(0, 0, 256, 256);
  const lobes = [
    { x: 128, y: 128, rad: 118, alpha: 0.42 },
    { x: 96, y: 112, rad: 82, alpha: 0.32 },
    { x: 162, y: 142, rad: 88, alpha: 0.28 },
    { x: 138, y: 92, rad: 74, alpha: 0.25 },
  ];

  for (const lobe of lobes) {
    const grad = ctx.createRadialGradient(lobe.x, lobe.y, 6, lobe.x, lobe.y, lobe.rad);
    grad.addColorStop(0.0, `rgba(${r}, ${g}, ${b}, ${lobe.alpha})`);
    grad.addColorStop(0.45, `rgba(${r}, ${g}, ${b}, ${(lobe.alpha * 0.45).toFixed(3)})`);
    grad.addColorStop(0.8, `rgba(${r}, ${g}, ${b}, ${(lobe.alpha * 0.12).toFixed(3)})`);
    grad.addColorStop(1.0, 'rgba(0,0,0,0)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 256, 256);
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
