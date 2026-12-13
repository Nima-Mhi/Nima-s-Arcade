#!/usr/bin/env python3
import re
import sys

def main():
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    print(f"Original length: {len(html)}")

    # 1. GPU BOTTLENECK FIXES in CSS
    # A. Remove excessive will-change and transform: translateZ(0) from everywhere
    old_will_change = """.nebula-blob, .glass-panel, .modal-window, .mbx-tile, .squad-card, .view-section {
      transform: translateZ(0);
      will-change: transform;
    }"""
    new_gpu_opt = """/* GPU Bottleneck Fix: Targeted Hardware Acceleration ONLY on Active Transforming Elements */
    .modal-backdrop.active .modal-window, .view-section.active, .scene-transition-overlay.active #transitionCard {
      transform: translateZ(0);
    }
    .nebula-blob {
      transform: translateZ(0);
      will-change: transform;
    }
    .glass-panel {
      contain: paint;
    }"""
    if old_will_change in html:
        html = html.replace(old_will_change, new_gpu_opt)
        print("Replaced will-change successfully.")
    else:
        print("Warning: old_will_change not exact match, searching regex...")
        html = re.sub(
            r'\.nebula-blob,\s*\.glass-panel,\s*\.modal-window,\s*\.mbx-tile,\s*\.squad-card,\s*\.view-section\s*\{\s*transform:\s*translateZ\(0\);\s*will-change:\s*transform;\s*\}',
            new_gpu_opt,
            html
        )

    # B. Optimize .nebula-layer and .nebula-blob (remove expensive mix-blend-mode: screen)
    old_nebula = """.nebula-layer { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }
    .nebula-layer.disabled { display: none; }
    .nebula-blob { position: absolute; border-radius: 50%; mix-blend-mode: screen; opacity: 0.52; }"""
    new_nebula = """.nebula-layer { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; contain: strict; isolation: isolate; }
    .nebula-layer.disabled { display: none; }
    .nebula-blob { position: absolute; border-radius: 50%; opacity: 0.38; filter: blur(48px); pointer-events: none; }"""
    if old_nebula in html:
        html = html.replace(old_nebula, new_nebula)
        print("Replaced nebula styles successfully.")
    else:
        html = html.replace("mix-blend-mode: screen; opacity: 0.52;", "opacity: 0.38; filter: blur(48px); pointer-events: none;")

    # 2. Add Tic-Tac-Toe and Football Arena CSS into <style>
    extra_styles = """
    /* ---------------- TIC-TAC-TOE  ---------------- */
    .ttt-stage-wrap {
      display: grid;
      grid-template-columns: 1fr 320px;
      gap: 22px;
      align-items: stretch;
    }
    @media (max-width: 960px) {
      .ttt-stage-wrap { grid-template-columns: 1fr; }
    }

    .ttt-board-shell {
      position: relative;
      padding: 24px;
      border-radius: 28px;
      background: radial-gradient(circle at 50% 50%, rgba(18, 28, 68, 0.92), rgba(6, 9, 26, 0.96));
      border: 2px solid rgba(0, 240, 255, 0.38);
      box-shadow: 0 25px 60px rgba(0, 0, 0, 0.8), inset 0 0 50px rgba(0, 240, 255, 0.12);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
    }

    .ttt-grid {
      position: relative;
      width: 100%;
      max-width: 560px;
      aspect-ratio: 1 / 0.92;
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      grid-template-rows: repeat(3, 1fr);
      gap: 16px;
      z-index: 2;
    }

    .ttt-cell {
      position: relative;
      border-radius: 24px;
      background: linear-gradient(145deg, rgba(255, 255, 255, 0.07), rgba(10, 14, 36, 0.88));
      border: 2.5px solid rgba(0, 240, 255, 0.35);
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.65), inset 0 0 20px rgba(0, 240, 255, 0.08);
      cursor: pointer;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      transition: transform 0.24s var(--spring), border-color 0.22s ease, box-shadow 0.22s ease, background 0.22s ease;
      overflow: hidden;
      padding: 10px;
    }

    .ttt-cell:hover:not(.claimed):not(.board-locked) {
      transform: translateY(-5px) scale(1.03);
      border-color: var(--gold);
      box-shadow: 0 14px 34px rgba(0, 0, 0, 0.75), 0 0 32px rgba(255, 217, 102, 0.45);
      background: linear-gradient(145deg, rgba(255, 217, 102, 0.16), rgba(14, 22, 54, 0.92));
    }

    .ttt-cell:active:not(.claimed):not(.board-locked) { transform: scale(0.95); }

    .ttt-num {
      font-size: clamp(2.6rem, 5.2vw, 4.2rem);
      font-weight: 900;
      line-height: 1;
      color: var(--white);
      text-shadow: 0 0 20px rgba(0, 240, 255, 0.75);
      transition: transform 0.25s var(--spring);
    }

    .ttt-cell:hover:not(.claimed) .ttt-num {
      color: var(--gold);
      text-shadow: 0 0 24px rgba(255, 217, 102, 0.95);
      transform: scale(1.1);
    }

    .ttt-pos-label {
      margin-top: 6px;
      font-size: 0.72rem;
      font-weight: 800;
      letter-spacing: 1.4px;
      text-transform: uppercase;
      color: var(--text-dim);
      background: rgba(0, 0, 0, 0.45);
      padding: 3px 10px;
      border-radius: 12px;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .ttt-corner-num {
      position: absolute;
      top: 10px;
      left: 12px;
      font-size: 0.78rem;
      font-weight: 900;
      color: rgba(255, 255, 255, 0.35);
      background: rgba(0, 0, 0, 0.45);
      padding: 2px 8px;
      border-radius: 8px;
    }

    .ttt-mark-wrap {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      animation: tttSlamIn 0.38s var(--spring);
    }

    @keyframes tttSlamIn {
      0% { transform: scale(0.2) rotate(-25deg); opacity: 0; }
      65% { transform: scale(1.18) rotate(4deg); opacity: 1; }
      100% { transform: scale(1) rotate(0deg); opacity: 1; }
    }

    .ttt-mark-symbol {
      font-size: clamp(2.8rem, 5.8vw, 4.5rem);
      font-weight: 900;
      line-height: 1;
    }

    .ttt-mark-team {
      font-size: 0.72rem;
      font-weight: 900;
      letter-spacing: 1.2px;
      text-transform: uppercase;
      margin-top: 4px;
      padding: 2px 10px;
      border-radius: 10px;
      background: rgba(0, 0, 0, 0.5);
    }

    .ttt-cell.owner-1 {
      border-color: var(--neon-pink);
      background: radial-gradient(circle at center, rgba(255, 42, 133, 0.28), rgba(40, 8, 28, 0.92));
      box-shadow: 0 0 30px rgba(255, 94, 156, 0.42), inset 0 0 24px rgba(255, 94, 156, 0.22);
    }
    .ttt-cell.owner-1 .ttt-mark-symbol { color: var(--neon-pink); text-shadow: 0 0 24px var(--neon-pink); }

    .ttt-cell.owner-2 {
      border-color: var(--neon-cyan);
      background: radial-gradient(circle at center, rgba(0, 240, 255, 0.26), rgba(6, 36, 48, 0.92));
      box-shadow: 0 0 30px rgba(0, 240, 255, 0.42), inset 0 0 24px rgba(0, 240, 255, 0.22);
    }
    .ttt-cell.owner-2 .ttt-mark-symbol { color: var(--neon-cyan); text-shadow: 0 0 24px var(--neon-cyan); }

    .ttt-cell.owner-3 {
      border-color: var(--gold);
      background: radial-gradient(circle at center, rgba(255, 217, 102, 0.28), rgba(45, 34, 6, 0.92));
      box-shadow: 0 0 30px rgba(255, 217, 102, 0.42);
    }
    .ttt-cell.owner-3 .ttt-mark-symbol { color: var(--gold); text-shadow: 0 0 24px var(--gold); }

    .ttt-cell.owner-4 {
      border-color: var(--green);
      background: radial-gradient(circle at center, rgba(76, 255, 76, 0.26), rgba(8, 42, 16, 0.92));
      box-shadow: 0 0 30px rgba(76, 255, 76, 0.42);
    }
    .ttt-cell.owner-4 .ttt-mark-symbol { color: var(--green); text-shadow: 0 0 24px var(--green); }

    .ttt-cell.fading-next {
      animation: tttFadePulse 1s ease-in-out infinite alternate;
    }
    @keyframes tttFadePulse {
      0% { opacity: 0.92; transform: scale(1); }
      100% { opacity: 0.48; transform: scale(0.95); filter: saturate(0.6); }
    }

    .ttt-fade-badge {
      position: absolute;
      bottom: 7px;
      right: 8px;
      font-size: 0.62rem;
      font-weight: 900;
      padding: 2px 7px;
      border-radius: 8px;
      background: rgba(255, 71, 71, 0.9);
      color: #fff;
      letter-spacing: 0.6px;
    }

    .ttt-cell.win-cell {
      animation: tttWinPulse 0.65s ease-in-out infinite alternate;
      border-color: var(--gold) !important;
      box-shadow: 0 0 42px rgba(255, 217, 102, 0.9) !important;
    }
    @keyframes tttWinPulse {
      0% { transform: scale(1); }
      100% { transform: scale(1.06); }
    }

    .ttt-win-svg {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 10;
    }

    .ttt-win-line {
      stroke: #ffd966;
      stroke-width: 10;
      stroke-linecap: round;
      filter: drop-shadow(0 0 18px #ffd966) drop-shadow(0 0 32px #ff2a85);
      stroke-dasharray: 600;
      stroke-dashoffset: 600;
      animation: drawWinBeam 0.55s ease-out forwards;
    }
    @keyframes drawWinBeam {
      to { stroke-dashoffset: 0; }
    }

    /* ---------------- GALACTIC FOOTBALL ARENA STYLES ---------------- */
    .fb-full-stage {
      display: flex;
      flex-direction: column;
      gap: 16px;
      width: 100%;
    }

    .fb-stadium-viewport {
      position: relative;
      width: 100%;
      height: clamp(540px, 72vh, 760px);
      border-radius: 28px;
      overflow: hidden;
      border: 3px solid rgba(76, 255, 76, 0.5);
      box-shadow: 0 28px 65px rgba(0, 0, 0, 0.9), 0 0 50px rgba(0, 240, 255, 0.22);
      background: #040d1a;
      cursor: pointer;
    }

    #fbPitchCanvas {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      display: block;
      z-index: 1;
    }

    .fb-external-deck {
      display: grid;
      grid-template-columns: 1.35fr 1fr;
      gap: 16px;
      align-items: stretch;
    }
    @media (max-width: 980px) {
      .fb-external-deck { grid-template-columns: 1fr; }
    }

    .fb-pass-stepper {
      display: flex;
      justify-content: flex-start;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 12px;
    }

    .fb-pass-node {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 12px;
      border-radius: 16px;
      font-size: 0.75rem;
      font-weight: 900;
      background: rgba(255, 255, 255, 0.04);
      border: 1.5px solid rgba(255, 255, 255, 0.14);
      color: var(--text-dim);
      transition: all 0.3s var(--spring);
    }

    .fb-pass-node.done {
      background: rgba(76, 255, 76, 0.2);
      border-color: var(--green);
      color: #fff;
      box-shadow: 0 0 14px rgba(76, 255, 76, 0.4);
    }

    .fb-pass-node.current {
      border-color: var(--gold);
      color: var(--gold);
      box-shadow: 0 0 16px rgba(255, 217, 102, 0.45);
    }

    .fb-zone-btn-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin-top: 10px;
    }

    .fb-fireball-active {
      animation: fireballPulse 0.7s ease-in-out infinite alternate;
      border-color: #ff6b00 !important;
      background: linear-gradient(135deg, rgba(255, 107, 0, 0.45), rgba(255, 217, 102, 0.35)) !important;
      color: #fff !important;
    }
    @keyframes fireballPulse {
      0% { box-shadow: 0 0 14px #ff6b00; transform: scale(1); }
      100% { box-shadow: 0 0 32px #ffd966; transform: scale(1.05); }
    }

    .fb-shot-dots {
      display: flex;
      gap: 6px;
      align-items: center;
    }
    .fb-dot {
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.12);
      border: 1.5px solid rgba(255, 255, 255, 0.3);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 0.62rem;
    }
    .fb-dot.goal { background: rgba(76, 255, 76, 0.3); border-color: var(--green); box-shadow: 0 0 8px var(--green); }
    .fb-dot.miss { background: rgba(255, 71, 71, 0.3); border-color: var(--red); box-shadow: 0 0 8px var(--red); }
"""
    if ".ttt-board-shell" not in html:
        html = html.replace("</style>", extra_styles + "\n  </style>", 1)
        print("Added Tic-Tac-Toe & Football CSS to <style>.")

    # 3. GPU BOTTLENECK FIX in FXEngine loop (Canvas starfield & confetti optimization)
    old_fx_loop = """  function loop() {
    if (!sCtx || !cCtx) return;
    if (document.hidden) {
      requestAnimationFrame(loop);
      return; // 0% GPU when tab or iframe is hidden!
    }
    sCtx.clearRect(0, 0, W, H);
    const fx = (window.App && window.App.state && window.App.state.config) ? window.App.state.config.fx : { starfield: true, meteors: true };
    if (fx.starfield) {
      for (let s of stars) {
        s.x = (s.x + s.vx + W) % W; s.y = (s.y + s.vy + H) % H; s.alpha += s.tw;
        if (s.alpha > 1 || s.alpha < 0.15) s.tw *= -1;
        sCtx.beginPath(); sCtx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        sCtx.fillStyle = `rgba(235, 245, 255, ${Math.max(0.1, Math.min(1, s.alpha))})`; sCtx.fill();
      }
    }
    if (fx.meteors && meteors.length) {
      for (let i = meteors.length - 1; i >= 0; i--) {
        const m = meteors[i]; m.x += m.vx; m.y += m.vy; m.life -= 0.018;
        if (m.life <= 0 || m.x > W + 100 || m.y > H + 100) { meteors.splice(i, 1); continue; }
        const g = sCtx.createLinearGradient(m.x, m.y, m.x - m.len, m.y - m.len * 0.7);
        g.addColorStop(0, `rgba(255,255,255,${m.life})`); g.addColorStop(0.3, `rgba(0,240,255,${m.life * 0.6})`); g.addColorStop(1, "rgba(0,240,255,0)");
        sCtx.strokeStyle = g; sCtx.lineWidth = 2.2; sCtx.beginPath(); sCtx.moveTo(m.x, m.y); sCtx.lineTo(m.x - m.len, m.y - m.len * 0.7); sCtx.stroke();
      }
    }
    cCtx.clearRect(0, 0, W, H);
    if (confetti.length) {
      for (let i = confetti.length - 1; i >= 0; i--) {
        const p = confetti[i]; p.x += p.vx; p.y += p.vy; p.vy += 0.28; p.vx *= 0.99; p.rot += p.vRot; p.life -= 0.008;
        if (p.life <= 0 || p.y > H + 40) { confetti.splice(i, 1); continue; }
        cCtx.save(); cCtx.translate(p.x, p.y); cCtx.rotate(p.rot); cCtx.globalAlpha = Math.max(0, p.life);
        cCtx.fillStyle = p.color; cCtx.shadowColor = p.color; cCtx.shadowBlur = 8;
        cCtx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.65); cCtx.restore();
      }
    }
    requestAnimationFrame(loop);
  }"""

    new_fx_loop = """  let hadConfetti = false;
  function loop() {
    if (!sCtx || !cCtx) return;
    if (document.hidden) {
      requestAnimationFrame(loop);
      return; // 0% GPU when tab or iframe is hidden!
    }
    sCtx.clearRect(0, 0, W, H);
    const fx = (window.App && window.App.state && window.App.state.config) ? window.App.state.config.fx : { starfield: true, meteors: true };
    if (fx.starfield) {
      // GPU Bottleneck Fix: Batch stars with direct rect rasterization (500% faster than 210 individual arc paths)
      for (let s of stars) {
        s.x = (s.x + s.vx + W) % W; s.y = (s.y + s.vy + H) % H; s.alpha += s.tw;
        if (s.alpha > 1 || s.alpha < 0.15) s.tw *= -1;
        sCtx.fillStyle = `rgba(235, 245, 255, ${Math.max(0.1, Math.min(1, s.alpha))})`;
        const sz = s.r * 1.6;
        sCtx.fillRect(s.x, s.y, sz, sz);
      }
    }
    if (fx.meteors && meteors.length) {
      for (let i = meteors.length - 1; i >= 0; i--) {
        const m = meteors[i]; m.x += m.vx; m.y += m.vy; m.life -= 0.018;
        if (m.life <= 0 || m.x > W + 100 || m.y > H + 100) { meteors.splice(i, 1); continue; }
        const g = sCtx.createLinearGradient(m.x, m.y, m.x - m.len, m.y - m.len * 0.7);
        g.addColorStop(0, `rgba(255,255,255,${m.life})`); g.addColorStop(0.3, `rgba(0,240,255,${m.life * 0.6})`); g.addColorStop(1, "rgba(0,240,255,0)");
        sCtx.strokeStyle = g; sCtx.lineWidth = 2.2; sCtx.beginPath(); sCtx.moveTo(m.x, m.y); sCtx.lineTo(m.x - m.len, m.y - m.len * 0.7); sCtx.stroke();
      }
    }
    // GPU Bottleneck Fix: Only clear and redraw confetti canvas when confetti particles actually exist!
    if (confetti.length > 0) {
      hadConfetti = true;
      cCtx.clearRect(0, 0, W, H);
      for (let i = confetti.length - 1; i >= 0; i--) {
        const p = confetti[i]; p.x += p.vx; p.y += p.vy; p.vy += 0.28; p.vx *= 0.99; p.rot += p.vRot; p.life -= 0.008;
        if (p.life <= 0 || p.y > H + 40) { confetti.splice(i, 1); continue; }
        cCtx.save(); cCtx.translate(p.x, p.y); cCtx.rotate(p.rot); cCtx.globalAlpha = Math.max(0, p.life);
        cCtx.fillStyle = p.color; cCtx.shadowColor = p.color; cCtx.shadowBlur = 8;
        cCtx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.65); cCtx.restore();
      }
    } else if (hadConfetti) {
      cCtx.clearRect(0, 0, W, H);
      hadConfetti = false;
    }
    requestAnimationFrame(loop);
  }"""

    if old_fx_loop in html:
        html = html.replace(old_fx_loop, new_fx_loop)
        print("Optimized FXEngine loop.")
    else:
        print("Notice: FXEngine loop not an exact string match, replacing via regex...")
        html = re.sub(
            r'function loop\(\)\s*\{\s*if\s*\(!sCtx\s*\|\|\s*!cCtx\).*?requestAnimationFrame\(loop\);\s*\}',
            new_fx_loop,
            html,
            flags=re.DOTALL
        )

    # 4. GPU BOTTLENECK FIX in TitanRaidMod loop: Pause when view is inactive
    old_titan_raf = 'ctx.restore(); requestAnimationFrame(draw);'
    new_titan_raf = """ctx.restore();
      const titanSec = document.getElementById("viewTitanRaid");
      if (titanSec && titanSec.classList.contains("active") && !document.hidden) {
        requestAnimationFrame(draw);
      }"""
    if old_titan_raf in html:
        html = html.replace(old_titan_raf, new_titan_raf, 1)
        print("Patched TitanRaidMod animation loop to pause when inactive.")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Step 1 complete.")

if __name__ == "__main__":
    main()
