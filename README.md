# Nima's Arcade

**A game-based classroom teaching app for ESL and Python.** Nima's Arcade brings language practice, beginner-friendly Python activities, classroom games, and teacher tools together in one app. It is designed for interactive lessons, team challenges, and everyday classroom use.

The project includes a Windows `.exe` release, four visual themes, a built-in Python code runner, and a collection of classroom activities and teaching tools.

## What you can do with it

### ESL and English learning

- Practise vocabulary, grammar, sentence structure, and language use with a bundled 966-entry vocabulary bank.
- Work with vocabulary challenges, syntax activities, phonetics, and interview-style speaking prompts.
- Turn review and recall into individual or team-based classroom games.

### Python learning

- Use **Python Space Academy** for a 60-question Python quiz.
- Write and run Python code in the built-in code lab.
- Explore coding puzzles and Python-focused challenges such as Cyber Codebreaker.
- Use the bundled local Python runtime for the coding activities.

### Classroom and teacher tools

- Track attendance, student notes, points, badges, and teams or squads.
- Use the interactive Smartboard Whiteboard, including multiple boards and PNG export.
- Run debates, live polls, and 3-2-1 exit tickets.
- Open classroom tools such as a countdown timer, noise meter, random student picker, group maker, traffic light, and soundboard.
- Use Oral Mode to run question activities verbally while managing classroom scoring.
- Edit and manage question banks and classroom content through the in-app Studio.
- Play classroom background music from the bundled audio library.

The activity library also includes team games and themed challenges such as Bamboozle, Ronin Kombat Arena, Titan Raid, Cyber Turf War, and Galactic Meteor Defense.

## Four visual themes

Choose the look that suits your lesson, your classroom, or your computer.

| Theme | What to expect | Performance note |
| --- | --- | --- |
| **Pirates** | A nautical world with a 3D pirate ship and ocean-inspired environments. | Includes 3D visuals. |
| **Space** | A detailed space environment with 3D scenes and observatory-style controls. | **The most demanding theme.** |
| **Win98** | A nostalgic Windows 98-inspired desktop and classic interface. | **The lightest theme** and the best choice when you want to minimize graphics demands. |
| **Neo Arcade** | A bold, retro arcade look with neon-inspired styling. | A lighter 2D-style alternative to the 3D themes. |

You can switch themes from the app's theme settings or cycle through them in the interface.

## Windows release

The Windows desktop version is distributed as a standalone **`NimasArcade.exe`** through the repository's **GitHub Releases** section. Download the executable from Releases rather than looking for it in the source-code files.

1. Open the repository's **Releases** page on GitHub.
2. Download the latest `NimasArcade.exe` release asset.
3. Run the file on a supported Windows computer.

The launcher serves the app locally and opens it in an app-style browser window. Microsoft Edge or Google Chrome is recommended. The packaged release is intended for classroom use without requiring a separate Node.js or npm installation.

The executable is a separate Release asset, not part of the source-code ZIP. Check the Releases section for the current Windows build.

## Minimum system requirements

These are the stated minimum requirements for the Windows release:

| Component | Minimum |
| --- | --- |
| Operating system | Windows 10 or Windows 11 |
| Memory | 4 GB RAM |
| CPU | Quad-core processor |
| Graphics | Intel Iris Xe (10th generation) or better |

**Performance tip:** Space is the most graphics-intensive theme. Win98 is the lightest option and is a good starting point on lower-powered computers.

## Run from source

To work on the source project, install Node.js and npm, then run these commands from the repository folder:

```bash
# Install project dependencies
npm install

# Start the development server
npm run dev
```

The development server is configured to run at `http://localhost:3000`.

Available project checks and build commands:

```bash
# Run the test suite
npm test

# Run the TypeScript check
npm run lint

# Create a production build
npm run build
```

The Windows `.exe` is a separate packaged release. Running the development server is not required for people who download and use the Windows release.

## How the project came together

Nima's Arcade was developed in stages. Its backbone was written in separate Python segments, then the parts were unified and polished with **Google AI Studio**. The repository includes the classroom app, its TypeScript/React visual layer, bundled learning datasets and assets, local Python runtime files, and the Windows launcher source.

## Repository layout

```text
.
├── index.html                 # Main classroom app
├── Nima_s_arcade_V3-4.html    # Additional app build
├── NimasArcadeLauncher.cs     # Windows launcher source
├── src/
│   ├── App.tsx                # React layer for the 3D themes
│   ├── three/                 # Space, Pirates, and arena 3D controllers
│   ├── wasm/                  # Space physics WebAssembly integration
│   └── rust/                  # Rust source for the physics component
├── public/
│   ├── data/                  # Learning and game datasets
│   ├── js/                    # Bundled runtime and 3D assets
│   ├── wasm/                  # WebAssembly assets
│   ├── fonts/                 # Local fonts
│   └── bgm/                   # Classroom background music
├── js/                        # Local Skulpt Python runtime
├── scripts/                   # Python build, maintenance, and test utilities
├── package.json               # Development scripts and dependencies
└── LICENSE                    # Apache License 2.0
```

## Using Nima's Arcade in your classroom?

I'd love to see how it fits into your lessons! Feel free to share a photo of your screen, smartboard, or classroom setup in action—or just send over your feedback, feature ideas, and bug reports.

> **Privacy note:** If you share a photo, please make sure no students are identifiable unless you have explicit permission to share them.

**Contact:** [contact.nimamhi@gmail.com](mailto:contact.nimamhi@gmail.com)

## License

This project is distributed under the [Apache License 2.0](./LICENSE).
