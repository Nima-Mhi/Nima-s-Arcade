# Nima's Arcade · Master Classroom Suite

An offline-ready, customizable classroom arcade platform featuring **22+ interactive ESL, Vocabulary & Python games**, real-time **Three.js + Rust/Wasm 3D worlds**, a **Universal Live Studio**, **Student Attendance & Squad Tracking**, and a **Zero-NPM single-file Windows `.exe` builder**.

---

## Visual Themes (4 Complete Worlds)

| Theme | Engine & Visual Style | Interactive Observatory |
| --- | --- | --- |
| **Deep Space** | Rust/WebAssembly orbital ephemeris + Three.js planetary sectors, rings, asteroid belt, and 3D Dojo / Football arenas | `🔭 3D Space` Observatory with Saturnian, Binary Pulsar, Carina Nebula & Command Dock sectors |
| **🏴‍☠️ Pirates 3D** | Real-time Three.js Pirate Galleon riding GPU wave swells, Treasure Cove palm beach, sweeping Lighthouse beacon, floating buoys & wheeling seagulls | `🏴‍☠️ 3D Galleon` Observatory with Emerald Lagoon, Crimson Sunset, Kraken Tempest & Moonlight Bay sea states + broadside cannon surges |
| **🖥️ Windows 98 Classic** | Nostalgic teal desktop wallpaper, beveled 3D windows, cascading Start Menu, desktop icons, taskbar & retro Web Audio chimes | Pure 2D lightweight retro desktop |
| **🕹️ Neo-Arcade Pop** | Matte `#121324` dot-matrix backdrop, cel-shaded `#1b1d36` panels, hard block shadows & arcade coin-chime synth | Pure 2D zero-GPU-load tactile mode |

---

## Classroom Game Modules & Tools

- **Action & Team Arenas**: *Bamboooooozle (5–40 Tiles)*, *Ronin Kombat Arena*, *Titan Raid · Chronos-X*, *Cyber Turf War*, *Wheel of Fortune & 3D Dice*, *Mystery Box [CAE]*, *Striker Football Arena*, *Galactic Meteor Defense*, *Galactic Tic-Tac-Toe*, *High Roller Vault*, *Phantom Dojo*, *The Detective (Alibi)*, and *Word Chain & Scramble Relay*.
- **ESL & Coding Suite**: *Vocab Pro · Mastery Suite (SRS)*, *Syntax Alchemist*, *PIQ Time Interview*, *Phonetic Radar*, *Cyber Codebreaker*, and *Python Space Academy (60 Questions + Offline IDE)*.
- **Teacher Command Deck**: *Smartboard Whiteboard*, *Debate / Poll / Exit Ticket*, *Attendance & Behavior Hub*, *Classroom Toolkit* (Countdown Timer, Noise Meter, Equity Student Picker, Group Maker, Traffic Light), *God Deck [G]*, *Game-Only Focus Mode [F]*, *10-Foot Smartboard UI*, and *Classroom BGM Media Player* (`.flac` / `.mp3`).
- **Master Oral Mode**: Hide on-screen prompts in any question game so teachers can run verbal questioning while keeping instant 2+ squad grading.

---

## Quick Start (Node.js / Vite Development)

### Prerequisites
- **Node.js 18+** (or Bun)

### Commands

```bash
# Install dependencies
npm install

# Start development server on http://localhost:3000
npm run dev

# Run unit & integration test suite
npm test

# Type-check and build production bundle into dist/
npm run lint
npm run build
```

> **Note**: When modifying Three.js or React sources under `src/`, run `npm run build` and sync the compiled bundle (`dist/assets/index-*.js` and `.css`) to `public/js/space3d-bundle.js` and `public/js/space3d-bundle.css` so the standalone Windows `.exe` launcher picks up the latest 3D worlds.

---

## Zero-NPM Self-Contained Windows `.exe`

No Node.js or npm installation is required on classroom PCs. On Windows:

1. Double-click **`Create_NimasArcade_EXE.bat`**.
2. Windows' built-in .NET C# compiler (`csc.exe`) packages all HTML, Three.js bundles, Rust/Wasm physics, offline Skulpt Python runtime, fonts, JSON banks, and BGM tracks into a single portable **`NimasArcade.exe`**.
3. Copy `NimasArcade.exe` anywhere (Desktop, USB drive) and run it directly — includes native file save/load APIs (`SaveManager`) that persist classroom profiles and configs directly into your assigned folder (`NimasArcadeSaveFiles/` or any selected directory).

See [`README_WINDOWS_EXE.txt`](./README_WINDOWS_EXE.txt) for additional Windows notes.

---

## Repository Structure

```text
├── index.html                  # Core classroom suite, theme styles, audio synth & game modules
├── src/
│   ├── App.tsx                 # React mount for 3D Space & 3D Pirates WebGL observatories
│   ├── three/
│   │   ├── PirateBackgroundController.ts  # Three.js Pirate Galleon & archipelago engine
│   │   ├── piratePresets.ts               # Deterministic sea states, cameras & ocean wave math
│   │   ├── SpaceBackgroundController.ts   # Three.js Deep Space & hyperjump controller
│   │   └── Arena3DStageController.ts      # 3D Ronin Dojo & Football Stadium controller
│   ├── wasm/spacePhysicsEngine.ts         # Rust/Wasm physics bridge & deterministic ephemeris
│   └── arcade-engine.test.ts              # Unit & architectural regression test suite
├── public/                     # Offline assets, compiled 3D bundle, fonts, JSON banks & BGM
├── Create_NimasArcade_EXE.bat  # Zero-NPM Windows single-file .exe builder
├── NimasArcadeLauncher.cs      # Native C# self-extracting HTTP server & save-folder host
└── LICENSE                     # Apache-2.0 License
```

---

## License

Licensed under the [Apache License 2.0](./LICENSE).
