import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';

const SAMPLE_RATE = 44100;
const DURATION_SEC = 16; // 16-second seamless musical loop per track

function writeWavBuffer(left, right) {
  const numSamples = left.length;
  const numChannels = 2;
  const bytesPerSample = 2;
  const dataSize = numSamples * numChannels * bytesPerSample;
  const buf = Buffer.alloc(44 + dataSize);

  buf.write('RIFF', 0);
  buf.writeUInt32LE(36 + dataSize, 4);
  buf.write('WAVE', 8);
  buf.write('fmt ', 12);
  buf.writeUInt32LE(16, 16);
  buf.writeUInt16LE(1, 20); // PCM
  buf.writeUInt16LE(numChannels, 22);
  buf.writeUInt32LE(SAMPLE_RATE, 24);
  buf.writeUInt32LE(SAMPLE_RATE * numChannels * bytesPerSample, 28);
  buf.writeUInt16LE(numChannels * bytesPerSample, 32);
  buf.writeUInt16LE(16, 34);
  buf.write('data', 36);
  buf.writeUInt32LE(dataSize, 40);

  let offset = 44;
  for (let i = 0; i < numSamples; i++) {
    const l = Math.max(-1, Math.min(1, left[i]));
    const r = Math.max(-1, Math.min(1, right[i]));
    buf.writeInt16LE(Math.round(l * 32767), offset);
    buf.writeInt16LE(Math.round(r * 32767), offset + 2);
    offset += 4;
  }
  return buf;
}

// Helper oscillator voices
function softPad(freq, t, detune = 0) {
  const f = freq * Math.pow(2, detune / 1200);
  return 0.6 * Math.sin(2 * Math.PI * f * t) +
         0.25 * Math.sin(2 * Math.PI * f * 2 * t) +
         0.15 * Math.sin(2 * Math.PI * f * 0.5 * t);
}

function warmBell(freq, localT) {
  if (localT < 0) return 0;
  const env = Math.min(1, localT / 0.015) * Math.exp(-localT * 2.2);
  return env * (
    0.7 * Math.sin(2 * Math.PI * freq * localT) +
    0.22 * Math.sin(2 * Math.PI * freq * 2 * localT) +
    0.08 * Math.sin(2 * Math.PI * freq * 3 * localT)
  );
}

function pluckLead(freq, localT, decay = 4.0) {
  if (localT < 0) return 0;
  const env = Math.min(1, localT / 0.008) * Math.exp(-localT * decay);
  return env * (
    0.55 * Math.sin(2 * Math.PI * freq * localT) +
    0.30 * Math.sin(2 * Math.PI * freq * 2 * localT) +
    0.15 * Math.sin(2 * Math.PI * freq * 3 * localT)
  );
}

function synthTrack(spec) {
  const totalSamples = SAMPLE_RATE * DURATION_SEC;
  const left = new Float32Array(totalSamples);
  const right = new Float32Array(totalSamples);
  const barDur = DURATION_SEC / 4; // 4 bars across 16s (4s per bar)
  const stepDur = barDur / 8;     // 8 steps per bar (0.5s or scaled by tempo)

  for (let i = 0; i < totalSamples; i++) {
    const t = i / SAMPLE_RATE;
    const barIdx = Math.floor(t / barDur) % spec.bars.length;
    const bar = spec.bars[barIdx];
    const barLocalT = t - Math.floor(t / barDur) * barDur;
    const barEnv = Math.min(1, barLocalT / 0.12) * Math.min(1, (barDur - barLocalT) / 0.12);

    let sigL = 0;
    let sigR = 0;

    // 1. Warm Stereo Pad
    for (let c = 0; c < bar.chord.length; c++) {
      const cf = bar.chord[c];
      sigL += softPad(cf, t, -4 + c) * spec.padGain * barEnv;
      sigR += softPad(cf, t, 4 - c) * spec.padGain * barEnv;
    }

    // 2. Bassline
    if (spec.style === 'upbeat') {
      const beatDur = barDur / 8;
      const beatIdx = Math.floor(barLocalT / beatDur);
      const beatLocalT = barLocalT - beatIdx * beatDur;
      const bf = (beatIdx % 2 === 0) ? bar.bass : bar.bass * 2;
      const bEnv = Math.min(1, beatLocalT / 0.008) * Math.exp(-beatLocalT * 6.5);
      const bVal = bEnv * (0.65 * Math.sin(2 * Math.PI * bf * t) + 0.35 * Math.tanh(2.2 * Math.sin(2 * Math.PI * bf * t))) * spec.bassGain;
      sigL += bVal;
      sigR += bVal;

      // Soft kick & hi-hat pulse for upbeat tracks
      const kickEnv = Math.exp(-beatLocalT * 18);
      const kickFreq = 52 + 95 * Math.exp(-beatLocalT * 28);
      if (beatIdx % 2 === 0) {
        const k = Math.sin(2 * Math.PI * kickFreq * beatLocalT) * kickEnv * 0.16;
        sigL += k;
        sigR += k;
      }
    } else {
      const bVal = Math.sin(2 * Math.PI * bar.bass * t) * spec.bassGain * barEnv;
      sigL += bVal;
      sigR += bVal;
    }

    // 3. Arpeggio / Melody Notes
    const notesPerBar = bar.arp.length;
    const noteDur = barDur / notesPerBar;
    const noteIdx = Math.floor(barLocalT / noteDur);
    const noteLocalT = barLocalT - noteIdx * noteDur;
    const nf = bar.arp[noteIdx % notesPerBar];
    if (nf > 0) {
      const voice = spec.style === 'calm'
        ? warmBell(nf, noteLocalT)
        : pluckLead(nf, noteLocalT, spec.style === 'upbeat' ? 5.5 : 3.4);
      const pan = (noteIdx % 2 === 0) ? 0.18 : -0.18;
      sigL += voice * spec.leadGain * (1 + pan);
      sigR += voice * spec.leadGain * (1 - pan);
    }

    // Global fade-in / fade-out for clickless loop
    const loopEnv = Math.min(1, t / 0.15) * Math.min(1, (DURATION_SEC - t) / 0.25);
    left[i] = Math.tanh(sigL * loopEnv * 0.85);
    right[i] = Math.tanh(sigR * loopEnv * 0.85);
  }
  return writeWavBuffer(left, right);
}

const TRACK_SPECS = [
  // ================= 1. CALM =================
  {
    folder: 'calm',
    numberedFolder: '1. calm',
    filename: 'Cosmic_Stargazer_Pad.flac',
    format: 'flac',
    style: 'calm',
    padGain: 0.11, bassGain: 0.16, leadGain: 0.18,
    bars: [
      { bass: 130.81, chord: [261.63, 329.63, 392.00, 493.88], arp: [523.25, 659.25, 783.99, 987.77] },
      { bass: 110.00, chord: [220.00, 261.63, 329.63, 392.00], arp: [440.00, 523.25, 659.25, 783.99] },
      { bass: 87.31,  chord: [174.61, 220.00, 261.63, 329.63], arp: [349.23, 440.00, 523.25, 659.25] },
      { bass: 98.00,  chord: [196.00, 246.94, 293.66, 392.00], arp: [392.00, 493.88, 587.33, 783.99] }
    ]
  },
  {
    folder: 'calm',
    numberedFolder: '1. calm',
    filename: 'Nebula_Dreamscape_Chords.flac',
    format: 'flac',
    style: 'calm',
    padGain: 0.12, bassGain: 0.15, leadGain: 0.16,
    bars: [
      { bass: 146.83, chord: [293.66, 369.99, 440.00, 554.37], arp: [587.33, 739.99, 880.00, 739.99] },
      { bass: 123.47, chord: [246.94, 293.66, 369.99, 440.00], arp: [493.88, 587.33, 739.99, 587.33] },
      { bass: 98.00,  chord: [196.00, 246.94, 293.66, 369.99], arp: [392.00, 493.88, 587.33, 739.99] },
      { bass: 110.00, chord: [220.00, 277.18, 329.63, 440.00], arp: [440.00, 554.37, 659.25, 880.00] }
    ]
  },
  {
    folder: 'calm',
    numberedFolder: '1. calm',
    filename: 'Deep_Focus_Warm_Rhodes.mp3',
    format: 'mp3',
    style: 'calm',
    padGain: 0.11, bassGain: 0.16, leadGain: 0.19,
    bars: [
      { bass: 116.54, chord: [233.08, 293.66, 349.23, 440.00], arp: [466.16, 587.33, 698.46, 880.00, 698.46, 587.33] },
      { bass: 98.00,  chord: [196.00, 233.08, 293.66, 349.23], arp: [392.00, 466.16, 587.33, 698.46, 587.33, 466.16] },
      { bass: 77.78,  chord: [155.56, 196.00, 233.08, 293.66], arp: [311.13, 392.00, 466.16, 587.33, 466.16, 392.00] },
      { bass: 87.31,  chord: [174.61, 220.00, 261.63, 349.23], arp: [349.23, 440.00, 523.25, 698.46, 523.25, 440.00] }
    ]
  },
  {
    folder: 'calm',
    numberedFolder: '1. calm',
    filename: 'Quiet_Reading_Sanctuary.mp3',
    format: 'mp3',
    style: 'calm',
    padGain: 0.11, bassGain: 0.15, leadGain: 0.17,
    bars: [
      { bass: 164.81, chord: [329.63, 415.30, 493.88, 622.25], arp: [659.25, 493.88, 415.30, 329.63] },
      { bass: 138.59, chord: [277.18, 329.63, 415.30, 493.88], arp: [554.37, 493.88, 415.30, 329.63] },
      { bass: 110.00, chord: [220.00, 277.18, 329.63, 415.30], arp: [440.00, 554.37, 659.25, 554.37] },
      { bass: 123.47, chord: [246.94, 311.13, 369.99, 493.88], arp: [493.88, 622.25, 739.99, 659.25] }
    ]
  },

  // ================= 2. UPBEAT =================
  {
    folder: 'upbeat',
    numberedFolder: '2. upbeat',
    filename: 'Neon_Arcade_Blitz.flac',
    format: 'flac',
    style: 'upbeat',
    padGain: 0.08, bassGain: 0.20, leadGain: 0.22,
    bars: [
      { bass: 110.00, chord: [220.00, 261.63, 329.63], arp: [440.00, 523.25, 659.25, 880.00, 659.25, 523.25, 659.25, 880.00] },
      { bass: 87.31,  chord: [174.61, 220.00, 261.63], arp: [349.23, 440.00, 523.25, 698.46, 523.25, 440.00, 523.25, 698.46] },
      { bass: 130.81, chord: [261.63, 329.63, 392.00], arp: [523.25, 659.25, 783.99, 1046.50, 783.99, 659.25, 783.99, 1046.50] },
      { bass: 98.00,  chord: [196.00, 246.94, 293.66], arp: [392.00, 493.88, 587.33, 783.99, 587.33, 493.88, 587.33, 783.99] }
    ]
  },
  {
    folder: 'upbeat',
    numberedFolder: '2. upbeat',
    filename: 'Starlight_Sprint_Drive.flac',
    format: 'flac',
    style: 'upbeat',
    padGain: 0.08, bassGain: 0.19, leadGain: 0.23,
    bars: [
      { bass: 130.81, chord: [261.63, 311.13, 392.00], arp: [523.25, 622.25, 783.99, 932.33, 1046.50, 932.33, 783.99, 622.25] },
      { bass: 103.83, chord: [207.65, 261.63, 311.13], arp: [415.30, 523.25, 622.25, 830.61, 622.25, 523.25, 622.25, 830.61] },
      { bass: 116.54, chord: [233.08, 293.66, 349.23], arp: [466.16, 587.33, 698.46, 932.33, 698.46, 587.33, 698.46, 932.33] },
      { bass: 98.00,  chord: [196.00, 246.94, 293.66], arp: [392.00, 493.88, 587.33, 783.99, 880.00, 783.99, 587.33, 493.88] }
    ]
  },
  {
    folder: 'upbeat',
    numberedFolder: '2. upbeat',
    filename: 'Cyber_Turf_Showdown.mp3',
    format: 'mp3',
    style: 'upbeat',
    padGain: 0.08, bassGain: 0.20, leadGain: 0.22,
    bars: [
      { bass: 146.83, chord: [293.66, 349.23, 440.00], arp: [587.33, 698.46, 880.00, 1174.66, 880.00, 698.46, 587.33, 440.00] },
      { bass: 116.54, chord: [233.08, 293.66, 349.23], arp: [466.16, 587.33, 698.46, 932.33, 698.46, 587.33, 466.16, 349.23] },
      { bass: 130.81, chord: [261.63, 329.63, 392.00], arp: [523.25, 659.25, 783.99, 1046.50, 783.99, 659.25, 523.25, 392.00] },
      { bass: 110.00, chord: [220.00, 277.18, 329.63], arp: [440.00, 554.37, 659.25, 880.00, 659.25, 554.37, 440.00, 329.63] }
    ]
  },
  {
    folder: 'upbeat',
    numberedFolder: '2. upbeat',
    filename: 'Victory_Rush_Chiptune.mp3',
    format: 'mp3',
    style: 'upbeat',
    padGain: 0.07, bassGain: 0.19, leadGain: 0.24,
    bars: [
      { bass: 130.81, chord: [261.63, 329.63, 392.00], arp: [523.25, 659.25, 783.99, 659.25, 1046.50, 783.99, 659.25, 523.25] },
      { bass: 146.83, chord: [293.66, 369.99, 440.00], arp: [587.33, 739.99, 880.00, 739.99, 1174.66, 880.00, 739.99, 587.33] },
      { bass: 164.81, chord: [329.63, 392.00, 493.88], arp: [659.25, 783.99, 987.77, 783.99, 1318.51, 987.77, 783.99, 659.25] },
      { bass: 130.81, chord: [261.63, 329.63, 392.00], arp: [1046.50, 987.77, 783.99, 659.25, 523.25, 659.25, 783.99, 1046.50] }
    ]
  },

  // ================= 3. INSTRUMENTAL =================
  {
    folder: 'instrumental',
    numberedFolder: '3. instrumental',
    filename: 'Classical_Harpsichord_Etude.flac',
    format: 'flac',
    style: 'instrumental',
    padGain: 0.07, bassGain: 0.16, leadGain: 0.22,
    bars: [
      { bass: 130.81, chord: [261.63, 329.63, 392.00], arp: [261.63, 329.63, 392.00, 523.25, 659.25, 523.25, 392.00, 329.63] },
      { bass: 146.83, chord: [293.66, 349.23, 440.00], arp: [293.66, 349.23, 440.00, 587.33, 698.46, 587.33, 440.00, 349.23] },
      { bass: 98.00,  chord: [196.00, 246.94, 293.66], arp: [246.94, 293.66, 392.00, 493.88, 587.33, 493.88, 392.00, 293.66] },
      { bass: 130.81, chord: [261.63, 329.63, 392.00], arp: [261.63, 392.00, 523.25, 659.25, 783.99, 659.25, 523.25, 392.00] }
    ]
  },
  {
    folder: 'instrumental',
    numberedFolder: '3. instrumental',
    filename: 'Velvet_Jazz_Lounge_Trio.flac',
    format: 'flac',
    style: 'instrumental',
    padGain: 0.10, bassGain: 0.17, leadGain: 0.20,
    bars: [
      { bass: 146.83, chord: [293.66, 349.23, 440.00, 523.25], arp: [440.00, 523.25, 587.33, 659.25, 587.33, 523.25] },
      { bass: 98.00,  chord: [196.00, 246.94, 349.23, 415.30], arp: [392.00, 493.88, 587.33, 698.46, 587.33, 493.88] },
      { bass: 130.81, chord: [261.63, 329.63, 392.00, 493.88], arp: [392.00, 493.88, 523.25, 659.25, 587.33, 493.88] },
      { bass: 110.00, chord: [220.00, 277.18, 329.63, 392.00], arp: [329.63, 440.00, 493.88, 554.37, 493.88, 440.00] }
    ]
  },
  {
    folder: 'instrumental',
    numberedFolder: '3. instrumental',
    filename: 'Win98_Utopia_FM_Suite.mp3',
    format: 'mp3',
    style: 'instrumental',
    padGain: 0.09, bassGain: 0.17, leadGain: 0.21,
    bars: [
      { bass: 155.56, chord: [311.13, 392.00, 466.16, 587.33], arp: [622.25, 783.99, 932.33, 783.99, 698.46, 622.25, 466.16, 587.33] },
      { bass: 116.54, chord: [233.08, 293.66, 349.23, 466.16], arp: [466.16, 587.33, 698.46, 587.33, 523.25, 466.16, 392.00, 466.16] },
      { bass: 103.83, chord: [207.65, 261.63, 311.13, 392.00], arp: [415.30, 523.25, 622.25, 783.99, 698.46, 622.25, 523.25, 415.30] },
      { bass: 116.54, chord: [233.08, 293.66, 349.23, 440.00], arp: [466.16, 587.33, 698.46, 880.00, 783.99, 698.46, 587.33, 466.16] }
    ]
  },
  {
    folder: 'instrumental',
    numberedFolder: '3. instrumental',
    filename: 'Acoustic_Horizon_Guitar.mp3',
    format: 'mp3',
    style: 'instrumental',
    padGain: 0.08, bassGain: 0.16, leadGain: 0.22,
    bars: [
      { bass: 98.00,  chord: [196.00, 246.94, 293.66, 392.00], arp: [196.00, 293.66, 392.00, 493.88, 587.33, 493.88, 392.00, 293.66] },
      { bass: 146.83, chord: [293.66, 369.99, 440.00, 587.33], arp: [293.66, 369.99, 440.00, 587.33, 739.99, 587.33, 440.00, 369.99] },
      { bass: 164.81, chord: [246.94, 329.63, 392.00, 493.88], arp: [246.94, 329.63, 392.00, 493.88, 659.25, 493.88, 392.00, 329.63] },
      { bass: 130.81, chord: [261.63, 329.63, 392.00, 523.25], arp: [261.63, 329.63, 392.00, 523.25, 659.25, 523.25, 392.00, 329.63] }
    ]
  }
];

const rootDir = process.cwd();
const tmpWav = path.join(rootDir, '.tmp_bgm_synth.wav');

const manifest = {
  rootFolder: 'bgm',
  acceptedExtensions: ['.flac', '.mp3'],
  subfolders: {
    calm: [],
    upbeat: [],
    instrumental: []
  }
};

for (const spec of TRACK_SPECS) {
  const wavBuf = synthTrack(spec);
  fs.writeFileSync(tmpWav, wavBuf);

  // Create in both /bgm/<folder>, /bgm/<numberedFolder>, /public/bgm/<folder>, /public/bgm/<numberedFolder>
  const targetDirs = [
    path.join(rootDir, 'bgm', spec.folder),
    path.join(rootDir, 'bgm', spec.numberedFolder),
    path.join(rootDir, 'public', 'bgm', spec.folder),
    path.join(rootDir, 'public', 'bgm', spec.numberedFolder)
  ];

  for (const d of targetDirs) {
    fs.mkdirSync(d, { recursive: true });
  }

  const primaryOut = path.join(rootDir, 'bgm', spec.folder, spec.filename);
  if (spec.format === 'flac') {
    execFileSync('ffmpeg', ['-y', '-i', tmpWav, '-c:a', 'flac', '-compression_level', '8', primaryOut], { stdio: 'ignore' });
  } else {
    execFileSync('ffmpeg', ['-y', '-i', tmpWav, '-c:a', 'libmp3lame', '-b:a', '128k', primaryOut], { stdio: 'ignore' });
  }

  // Copy to the other target dirs
  for (const d of targetDirs.slice(1)) {
    fs.copyFileSync(primaryOut, path.join(d, spec.filename));
  }

  const stat = fs.statSync(primaryOut);
  manifest.subfolders[spec.folder].push({
    id: `${spec.folder}_${spec.filename.replace(/[^a-zA-Z0-9]/g, '_').toLowerCase()}`,
    title: spec.filename.replace(/\.(flac|mp3)$/i, '').replace(/_/g, ' '),
    filename: spec.filename,
    subfolder: spec.folder,
    subfolderLabel: spec.numberedFolder,
    ext: `.${spec.format}`,
    format: spec.format.toUpperCase(),
    url: `/bgm/${spec.folder}/${encodeURIComponent(spec.filename)}`,
    duration: DURATION_SEC,
    sizeBytes: stat.size
  });
}

if (fs.existsSync(tmpWav)) fs.unlinkSync(tmpWav);

fs.writeFileSync(path.join(rootDir, 'bgm_manifest.json'), JSON.stringify(manifest, null, 2));
fs.writeFileSync(path.join(rootDir, 'public', 'bgm_manifest.json'), JSON.stringify(manifest, null, 2));
fs.writeFileSync(path.join(rootDir, 'public', 'data', 'bgm_manifest.json'), JSON.stringify(manifest, null, 2));
console.log('Generated 12 BGM tracks (.flac and .mp3) across 3 subfolders:', manifest.subfolders.calm.length, manifest.subfolders.upbeat.length, manifest.subfolders.instrumental.length);
