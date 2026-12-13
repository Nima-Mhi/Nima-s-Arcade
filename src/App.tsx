/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { useEffect, useRef, useState } from 'react';
import { SpaceBackgroundController } from './three/SpaceBackgroundController';
import { PirateBackgroundController, Pirate3DStateSnapshot } from './three/PirateBackgroundController';
import {
  PIRATE_SEA_PRESETS,
  PirateCameraPresetId,
  PirateSeaStateId,
} from './three/piratePresets';
import {
  SPACE_SECTOR_PRESETS,
  SpaceCameraPresetId,
  SpaceSectorId,
} from './wasm/spacePhysicsEngine';

export default function App() {
  const canvasMountRef = useRef<HTMLDivElement | null>(null);
  const controllerRef = useRef<SpaceBackgroundController | null>(null);
  const pirateMountRef = useRef<HTMLDivElement | null>(null);
  const pirateControllerRef = useRef<PirateBackgroundController | null>(null);

  const [hudState, setHudState] = useState<{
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
  }>({
    sector: 'saturn',
    cameraPreset: 'overview',
    orbitalSpeed: 1.0,
    ringExpansion: 0.0,
    zenMode: false,
    dockCollapsed: false,
    isPaused: false,
    wasmActive: true,
    asteroidCount: 160,
    starCount: 1200,
  });

  const [pirateHudState, setPirateHudState] = useState<Pirate3DStateSnapshot>({
    seaState: 'lagoon',
    cameraPreset: 'horizon',
    sailSpeed: 1.0,
    zenMode: false,
    dockCollapsed: false,
    isPaused: true,
    broadsideCount: 0,
  });

  useEffect(() => {
    if (!canvasMountRef.current || !pirateMountRef.current) return;

    const ctrl = new SpaceBackgroundController(canvasMountRef.current);
    controllerRef.current = ctrl;
    (window as any).Space3DEngine = ctrl;

    const pirateCtrl = new PirateBackgroundController(pirateMountRef.current);
    pirateControllerRef.current = pirateCtrl;
    (window as any).Pirates3DEngine = pirateCtrl;

    const unsubscribeSpace = ctrl.subscribe(nextState => {
      setHudState({ ...nextState });
    });
    const unsubscribePirates = pirateCtrl.subscribe(nextState => {
      setPirateHudState({ ...nextState });
    });

    // Support URL parameters ?zen3d=1 / ?zenpirates=1 for direct 3D Observatory inspection
    try {
      const params = new URLSearchParams(window.location.search);
      if (params.get('zen3d') === '1') {
        ctrl.setZenMode(true);
      } else if (params.get('zenpirates') === '1') {
        pirateCtrl.setZenMode(true);
      }
    } catch {
      // ignore URL parse issues
    }

    return () => {
      unsubscribeSpace();
      unsubscribePirates();
      ctrl.dispose();
      pirateCtrl.dispose();
      controllerRef.current = null;
      pirateControllerRef.current = null;
    };
  }, []);

  const ctrl = controllerRef.current;
  const pirateCtrl = pirateControllerRef.current;
  const activeSectorMeta = SPACE_SECTOR_PRESETS[hudState.sector];
  const activeSeaMeta = PIRATE_SEA_PRESETS[pirateHudState.seaState];

  return (
    <>
      {/* Isolated Space WebGL Canvas Mount Container (hidden whenever paused or in Win98/WinXP/Pirates themes) */}
      <div
        ref={canvasMountRef}
        id="threeSpaceCanvasMount"
        aria-hidden="true"
        style={{
          position: 'fixed',
          inset: 0,
          zIndex: 1,
          pointerEvents: 'none',
          display: hudState.isPaused ? 'none' : 'block',
        }}
      />

      {/* Isolated Pirates 3D High-Seas Archipelago WebGL Canvas Mount Container */}
      <div
        ref={pirateMountRef}
        id="threePiratesCanvasMount"
        aria-hidden="true"
        style={{
          position: 'fixed',
          inset: 0,
          zIndex: 1,
          pointerEvents: 'none',
          display: pirateHudState.isPaused ? 'none' : 'block',
        }}
      />

      {/* Active Space Theme HUD Overlays (Hidden automatically in Win98 / WinXP / Pirates themes) */}
      {!hudState.isPaused && (
        <div
          data-space-hud="true"
          style={{
            position: 'fixed',
            inset: 0,
            zIndex: hudState.zenMode ? 2500 : 40,
            pointerEvents: 'none',
          }}
        >
          {/* Minimal Top-Left Spec Badge when in 3D Observatory Zen Mode */}
          {hudState.zenMode && (
            <div
              style={{
                position: 'fixed',
                top: '18px',
                left: '22px',
                right: '22px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start',
                gap: '16px',
                pointerEvents: 'none',
              }}
            >
              <div
                style={{
                  background: 'rgba(8, 12, 28, 0.92)',
                  border: '1.5px solid rgba(0, 240, 255, 0.45)',
                  borderRadius: '16px',
                  padding: '12px 18px',
                  maxWidth: '520px',
                  pointerEvents: 'auto',
                  boxShadow: '0 16px 40px rgba(0, 0, 0, 0.75)',
                }}
              >
                <div
                  style={{
                    fontSize: '0.72rem',
                    fontWeight: 800,
                    color: '#00f0ff',
                    letterSpacing: '0.08em',
                  }}
                >
                  {activeSectorMeta.badge}
                </div>
                <div
                  style={{
                    fontSize: '1.15rem',
                    fontWeight: 900,
                    color: '#eef5ff',
                    marginTop: '2px',
                  }}
                >
                  {activeSectorMeta.name}
                </div>
                <div
                  style={{
                    fontSize: '0.76rem',
                    color: '#8a93b8',
                    marginTop: '3px',
                  }}
                >
                  {activeSectorMeta.subtitle} · Drag anywhere to orbit camera
                </div>
              </div>

              <button
                type="button"
                aria-label="Back to Games"
                onClick={() => ctrl?.setZenMode(false)}
                style={{
                  pointerEvents: 'auto',
                  padding: '10px 18px',
                  borderRadius: '14px',
                  border: '1.5px solid #ffd966',
                  background: 'rgba(12, 16, 38, 0.94)',
                  color: '#ffd966',
                  fontWeight: 800,
                  fontSize: '0.84rem',
                  cursor: 'pointer',
                  whiteSpace: 'nowrap',
                  boxShadow: '0 12px 30px rgba(0, 0, 0, 0.7)',
                }}
              >
                ✕ Back to Games [Esc]
              </button>
            </div>
          )}

          {/* Unified Collapsible Bottom Control Dock (Zero Viewport Occlusion) */}
          {hudState.zenMode ? (
            <div
              style={{
                position: 'fixed',
                bottom: '20px',
                left: '50%',
                transform: 'translateX(-50%)',
                width: 'min(940px, 94vw)',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                pointerEvents: 'none',
              }}
            >
              {/* Collapse / Expand Toggle Tab */}
              <button
                type="button"
                aria-label={hudState.dockCollapsed ? 'Show 3D Controls' : 'Hide 3D Controls'}
                onClick={() => ctrl?.toggleDockCollapsed()}
                style={{
                  pointerEvents: 'auto',
                  padding: '5px 16px',
                  borderRadius: '12px 12px 0 0',
                  border: '1.5px solid rgba(0, 240, 255, 0.4)',
                  borderBottom: 'none',
                  background: 'rgba(10, 14, 34, 0.95)',
                  color: '#00f0ff',
                  fontSize: '0.75rem',
                  fontWeight: 800,
                  cursor: 'pointer',
                  whiteSpace: 'nowrap',
                }}
              >
                {hudState.dockCollapsed ? '▴ Show 3D Controls [H]' : '▾ Hide Panel [H]'}
              </button>

              {!hudState.dockCollapsed && (
                <div
                  role="region"
                  aria-label="3D Space Observatory Controls"
                  style={{
                    pointerEvents: 'auto',
                    width: '100%',
                    background: 'rgba(8, 12, 30, 0.95)',
                    border: '1.5px solid rgba(0, 240, 255, 0.42)',
                    borderRadius: '18px',
                    padding: '14px 18px',
                    boxShadow: '0 24px 60px rgba(0, 0, 0, 0.85)',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '12px',
                  }}
                >
                  {/* Row 1: Sector Presets & Camera Angles */}
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '10px',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                      <span
                        style={{
                          fontSize: '0.72rem',
                          fontWeight: 800,
                          color: '#8a93b8',
                          marginRight: '4px',
                        }}
                      >
                        Environment:
                      </span>
                      {(
                        [
                          { id: 'saturn', label: '🪐 Saturn' },
                          { id: 'pulsar', label: '☀️ Binary Sun' },
                          { id: 'nebula', label: '🌸 Pink Nebula' },
                          { id: 'station', label: '🛸 Space Station' },
                        ] as { id: SpaceSectorId; label: string }[]
                      ).map(item => {
                        const active = hudState.sector === item.id;
                        return (
                          <button
                            key={item.id}
                            type="button"
                            onClick={() => ctrl?.setSector(item.id)}
                            style={{
                              padding: '6px 12px',
                              borderRadius: '10px',
                              border: active
                                ? '1.5px solid #00f0ff'
                                : '1px solid rgba(255,255,255,0.14)',
                              background: active
                                ? 'rgba(0, 240, 255, 0.2)'
                                : 'rgba(255, 255, 255, 0.05)',
                              color: active ? '#ffffff' : '#cbd5e1',
                              fontSize: '0.78rem',
                              fontWeight: 700,
                              cursor: 'pointer',
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {item.label}
                          </button>
                        );
                      })}
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                      <span
                        style={{
                          fontSize: '0.72rem',
                          fontWeight: 800,
                          color: '#8a93b8',
                          marginRight: '4px',
                        }}
                      >
                        Camera Angle:
                      </span>
                      {(
                        [
                          { id: 'overview', label: 'Wide View' },
                          { id: 'planet', label: 'Planet Close-Up' },
                          { id: 'station', label: 'Space Station' },
                          { id: 'belt', label: 'Asteroid Belt' },
                        ] as { id: SpaceCameraPresetId; label: string }[]
                      ).map(cam => {
                        const active = hudState.cameraPreset === cam.id;
                        return (
                          <button
                            key={cam.id}
                            type="button"
                            onClick={() => ctrl?.setCameraPreset(cam.id)}
                            style={{
                              padding: '6px 11px',
                              borderRadius: '10px',
                              border: active
                                ? '1.5px solid #ffd966'
                                : '1px solid rgba(255,255,255,0.14)',
                              background: active
                                ? 'rgba(255, 217, 102, 0.2)'
                                : 'rgba(255, 255, 255, 0.05)',
                              color: active ? '#ffd966' : '#cbd5e1',
                              fontSize: '0.76rem',
                              fontWeight: 700,
                              cursor: 'pointer',
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {cam.label}
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  {/* Row 2: Rust/Wasm Orbital Speed, Ring Expansion Slider & Hyperjump Action */}
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '14px',
                      paddingTop: '8px',
                      borderTop: '1px solid rgba(255,255,255,0.08)',
                    }}
                  >
                    <label
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        fontSize: '0.76rem',
                        fontWeight: 700,
                        color: '#eef5ff',
                      }}
                    >
                      <span>Orbital Speed ({hudState.orbitalSpeed.toFixed(1)}x)</span>
                      <input
                        type="range"
                        aria-label="Orbital Speed"
                        min="0.2"
                        max="3.5"
                        step="0.1"
                        value={hudState.orbitalSpeed}
                        onChange={e => ctrl?.setOrbitalSpeed(parseFloat(e.target.value))}
                        style={{ width: '110px', accentColor: '#00f0ff' }}
                      />
                    </label>

                    <label
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        fontSize: '0.76rem',
                        fontWeight: 700,
                        color: '#eef5ff',
                      }}
                    >
                      <span>Ring &amp; Belt Expansion ({Math.round(hudState.ringExpansion * 100)}%)</span>
                      <input
                        type="range"
                        aria-label="Ring Expansion"
                        min="0"
                        max="1"
                        step="0.05"
                        value={hudState.ringExpansion}
                        onChange={e => ctrl?.setRingExpansion(parseFloat(e.target.value))}
                        style={{ width: '110px', accentColor: '#ffd966' }}
                      />
                    </label>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <button
                        type="button"
                        onClick={() => ctrl?.triggerHyperjump(5.4)}
                        style={{
                          padding: '7px 14px',
                          borderRadius: '10px',
                          border: '1.5px solid #ff2a85',
                          background: 'rgba(255, 42, 133, 0.22)',
                          color: '#ffffff',
                          fontSize: '0.78rem',
                          fontWeight: 800,
                          cursor: 'pointer',
                          whiteSpace: 'nowrap',
                        }}
                      >
                        🚀 Speed Boost (Warp)
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ) : null}
        </div>
      )}

      {/* Active 3D Pirates Galleon Observatory HUD (Visible only in Pirates theme) */}
      {!pirateHudState.isPaused && (
        <div
          data-pirates-hud="true"
          style={{
            position: 'fixed',
            inset: 0,
            zIndex: pirateHudState.zenMode ? 2500 : 40,
            pointerEvents: 'none',
          }}
        >
          {pirateHudState.zenMode && (
            <div
              style={{
                position: 'fixed',
                top: '18px',
                left: '22px',
                right: '22px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start',
                gap: '16px',
                pointerEvents: 'none',
              }}
            >
              <div
                style={{
                  background: 'rgba(22, 14, 10, 0.94)',
                  border: '1.5px solid rgba(240, 196, 77, 0.58)',
                  borderRadius: '16px',
                  padding: '12px 18px',
                  maxWidth: '540px',
                  pointerEvents: 'auto',
                  boxShadow: '0 16px 40px rgba(0, 0, 0, 0.78)',
                }}
              >
                <div
                  style={{
                    fontSize: '0.72rem',
                    fontWeight: 800,
                    color: '#f0c44d',
                    letterSpacing: '0.08em',
                  }}
                >
                  {activeSeaMeta.badge}
                </div>
                <div
                  style={{
                    fontSize: '1.15rem',
                    fontWeight: 900,
                    color: '#fdf6e3',
                    marginTop: '2px',
                  }}
                >
                  🏴‍☠️ {activeSeaMeta.name}
                </div>
                <div
                  style={{
                    fontSize: '0.76rem',
                    color: '#d6c3a5',
                    marginTop: '3px',
                  }}
                >
                  {activeSeaMeta.subtitle} · Drag anywhere to orbit camera
                </div>
              </div>

              <button
                type="button"
                aria-label="Back to Games"
                onClick={() => pirateCtrl?.setZenMode(false)}
                style={{
                  pointerEvents: 'auto',
                  padding: '10px 18px',
                  borderRadius: '14px',
                  border: '1.5px solid #f0c44d',
                  background: 'rgba(24, 16, 11, 0.94)',
                  color: '#f0c44d',
                  fontWeight: 800,
                  fontSize: '0.84rem',
                  cursor: 'pointer',
                  whiteSpace: 'nowrap',
                  boxShadow: '0 12px 30px rgba(0, 0, 0, 0.7)',
                }}
              >
                ✕ Back to Games [Esc]
              </button>
            </div>
          )}

          {pirateHudState.zenMode ? (
            <div
              style={{
                position: 'fixed',
                bottom: '20px',
                left: '50%',
                transform: 'translateX(-50%)',
                width: 'min(940px, 94vw)',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                pointerEvents: 'none',
              }}
            >
              <button
                type="button"
                aria-label={pirateHudState.dockCollapsed ? 'Show 3D Galleon Controls' : 'Hide 3D Galleon Controls'}
                onClick={() => pirateCtrl?.toggleDockCollapsed()}
                style={{
                  pointerEvents: 'auto',
                  padding: '5px 16px',
                  borderRadius: '12px 12px 0 0',
                  border: '1.5px solid rgba(240, 196, 77, 0.5)',
                  borderBottom: 'none',
                  background: 'rgba(24, 15, 10, 0.95)',
                  color: '#f0c44d',
                  fontSize: '0.75rem',
                  fontWeight: 800,
                  cursor: 'pointer',
                  whiteSpace: 'nowrap',
                }}
              >
                {pirateHudState.dockCollapsed ? '▴ Show 3D Controls [H]' : '▾ Hide Panel [H]'}
              </button>

              {!pirateHudState.dockCollapsed && (
                <div
                  role="region"
                  aria-label="3D Pirate Galleon Observatory Controls"
                  style={{
                    pointerEvents: 'auto',
                    width: '100%',
                    background: 'rgba(22, 14, 10, 0.95)',
                    border: '1.5px solid rgba(240, 196, 77, 0.52)',
                    borderRadius: '18px',
                    padding: '14px 18px',
                    boxShadow: '0 24px 60px rgba(0, 0, 0, 0.85)',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '12px',
                  }}
                >
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '10px',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                      <span
                        style={{
                          fontSize: '0.72rem',
                          fontWeight: 800,
                          color: '#d6c3a5',
                          marginRight: '4px',
                        }}
                      >
                        Ocean Weather:
                      </span>
                      {(
                        [
                          { id: 'lagoon', label: '🏝️ Sunny Lagoon' },
                          { id: 'sunset', label: '🌅 Golden Sunset' },
                          { id: 'tempest', label: '⛈️ Stormy Sea' },
                          { id: 'moonlight', label: '🌙 Moonlit Night' },
                        ] as { id: PirateSeaStateId; label: string }[]
                      ).map(item => {
                        const active = pirateHudState.seaState === item.id;
                        return (
                          <button
                            key={item.id}
                            type="button"
                            onClick={() => pirateCtrl?.setSeaState(item.id)}
                            style={{
                              padding: '6px 12px',
                              borderRadius: '10px',
                              border: active
                                ? '1.5px solid #2dd4bf'
                                : '1px solid rgba(255,255,255,0.16)',
                              background: active
                                ? 'rgba(45, 212, 191, 0.22)'
                                : 'rgba(255, 255, 255, 0.05)',
                              color: active ? '#fdf6e3' : '#d6c3a5',
                              fontSize: '0.78rem',
                              fontWeight: 700,
                              cursor: 'pointer',
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {item.label}
                          </button>
                        );
                      })}
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                      <span
                        style={{
                          fontSize: '0.72rem',
                          fontWeight: 800,
                          color: '#d6c3a5',
                          marginRight: '4px',
                        }}
                      >
                        Camera Angle:
                      </span>
                      {(
                        [
                          { id: 'horizon', label: 'Wide Harbor' },
                          { id: 'deck', label: 'Ship Deck' },
                          { id: 'cove', label: 'Treasure Island' },
                          { id: 'campfire', label: 'Campfire & Captain' },
                          { id: 'aerial', label: "Bird's-Eye View" },
                        ] as { id: PirateCameraPresetId; label: string }[]
                      ).map(cam => {
                        const active = pirateHudState.cameraPreset === cam.id;
                        return (
                          <button
                            key={cam.id}
                            type="button"
                            onClick={() => pirateCtrl?.setCameraPreset(cam.id)}
                            style={{
                              padding: '6px 11px',
                              borderRadius: '10px',
                              border: active
                                ? '1.5px solid #f0c44d'
                                : '1px solid rgba(255,255,255,0.16)',
                              background: active
                                ? 'rgba(240, 196, 77, 0.22)'
                                : 'rgba(255, 255, 255, 0.05)',
                              color: active ? '#f0c44d' : '#d6c3a5',
                              fontSize: '0.76rem',
                              fontWeight: 700,
                              cursor: 'pointer',
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {cam.label}
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: '14px',
                      paddingTop: '8px',
                      borderTop: '1px solid rgba(240, 196, 77, 0.16)',
                    }}
                  >
                    <label
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        fontSize: '0.76rem',
                        fontWeight: 700,
                        color: '#fdf6e3',
                      }}
                    >
                      <span>Wave &amp; Ship Speed ({pirateHudState.sailSpeed.toFixed(1)}x)</span>
                      <input
                        type="range"
                        aria-label="Sail Speed"
                        min="0.2"
                        max="3.5"
                        step="0.1"
                        value={pirateHudState.sailSpeed}
                        onChange={e => pirateCtrl?.setSailSpeed(parseFloat(e.target.value))}
                        style={{ width: '120px', accentColor: '#2dd4bf' }}
                      />
                    </label>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <button
                        type="button"
                        onClick={() => pirateCtrl?.triggerBroadside(3.2)}
                        style={{
                          padding: '7px 14px',
                          borderRadius: '10px',
                          border: '1.5px solid #f0c44d',
                          background: 'rgba(185, 28, 28, 0.85)',
                          color: '#fdf6e3',
                          fontSize: '0.78rem',
                          fontWeight: 800,
                          cursor: 'pointer',
                          whiteSpace: 'nowrap',
                        }}
                      >
                        💣 Fire Cannon Salute
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ) : null}
        </div>
      )}
    </>
  );
}
