import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# -------------------------------------------------------------------------
# 1. UPDATE computePoseAngles TO ADD FEET ANGLES + 5 NEW ANIMATION POSES
# -------------------------------------------------------------------------

pose_start = content.find('    function computePoseAngles(f, t) {')
pose_end = content.find('    function drawHyperSamurai(ctx, f, t, isAfterimage = false, cloneOverride = null) {')

if pose_start == -1 or pose_end == -1:
    raise ValueError("Could not find computePoseAngles block boundaries")

old_pose_block = content[pose_start:pose_end]

new_pose_block = '''    function computePoseAngles(f, t) {
      const p = Math.min(1, f.animTime / f.animDuration);
      const breath = Math.sin(t * 3.2 + f.id) * 0.04;

      // Default combat kamae stance with grounded feet and animated ankle flex
      let rig = {
        offsetX: 0, offsetY: 0, legBase: Math.PI / 2,
        torsoLean: 0.12 + breath,
        headTilt: -0.06,
        frontThigh: -0.42, frontShin: 0.52, frontFoot: -0.10 + breath * 0.45,
        backThigh: 0.36, backShin: -0.12, backFoot: 0.14,
        backShoulder: 0.35, backElbow: -0.65,
        frontShoulder: -0.45 + breath * 1.5, frontElbow: -0.55,
        wristAngle: 0.25,
        bladeSheathed: false
      };

      if (f.pose === "iai_dash") {
        // Crouched Iaijutsu draw with lunging forward footwork
        const dx = f.id === 1 ? 1 : -1;
        const forwardLunge = p < 0.35 ? p / 0.35 : (p < 0.75 ? 1 : 1 - (p - 0.75) / 0.25);
        rig.offsetX = dx * 560 * forwardLunge; // Reaches right in front of opponent!
        rig.offsetY = 14;
        rig.torsoLean = 0.52;
        rig.frontThigh = -0.88; rig.frontShin = 1.15; rig.frontFoot = 0.42; // Flat plant
        rig.backThigh = 0.72; rig.backShin = 0.40; rig.backFoot = -0.65; // Heel raised, pushing off
        rig.frontShoulder = p < 0.5 ? 0.95 : -0.75;
        rig.frontElbow = p < 0.5 ? 0.1 : -0.9;
        rig.wristAngle = p < 0.5 ? 0.45 : -0.55;
      } else if (f.pose === "whirlwind_jump") {
        // Leaping 360 aerial spin cleave closing the full distance to opponent
        const dx = f.id === 1 ? 1 : -1;
        const arc = Math.sin(p * Math.PI);
        rig.offsetX = dx * 550 * arc; // Leap arc directly over opponent!
        rig.offsetY = -arc * 155;
        rig.torsoLean = p * Math.PI * 2;
        rig.frontThigh = -0.85; rig.frontShin = 1.2; rig.frontFoot = 0.65; // Curved aerial toe
        rig.backThigh = -0.45; rig.backShin = 1.05; rig.backFoot = 0.55;
        rig.frontShoulder = -1.6 + p * 3.1;
        rig.frontElbow = -0.15;
        rig.wristAngle = 0.55;
      } else if (f.pose === "eclipse_ult") {
        const dx = f.id === 1 ? 1 : -1;
        const wave = Math.sin(p * Math.PI * 6);
        rig.offsetX = dx * 550 * Math.min(1, p / 0.2); // Rush to defender
        rig.offsetY = -45 + Math.cos(p * Math.PI * 4) * 35;
        rig.torsoLean = 0.35 + wave * 0.3;
        rig.frontThigh = -0.7; rig.frontShin = 0.9; rig.frontFoot = 0.35;
        rig.backThigh = 0.5; rig.backShin = 0.3; rig.backFoot = -0.45;
        rig.frontShoulder = wave * 1.45;
        rig.frontElbow = -0.2;
        rig.wristAngle = 0.4;
      } else if (f.pose === "kunai_toss") {
        const lunge = Math.sin(p * Math.PI);
        rig.offsetX = (f.id === 1 ? 1 : -1) * lunge * 110;
        rig.torsoLean = 0.32 * lunge;
        rig.frontThigh = -0.65; rig.frontShin = 0.85; rig.frontFoot = 0.25;
        rig.backThigh = 0.5; rig.backShin = -0.1; rig.backFoot = -0.3;
        rig.frontShoulder = -1.1 + lunge * 1.4;
        rig.frontElbow = -0.1;
      } else if (f.pose === "crescent_rising") {
        // Low crouch -> rising crescent leap right at opponent's chin
        const dx = f.id === 1 ? 1 : -1;
        const reach = Math.min(1, p / 0.25) * (p < 0.8 ? 1 : 1 - (p - 0.8) / 0.2);
        const rise = p < 0.2 ? 0 : (p < 0.5 ? (p - 0.2) / 0.3 : (p < 0.65 ? 1 : Math.max(0, 1 - (p - 0.65) / 0.25)));
        const sweep = Math.min(1, Math.max(0, (p - 0.18) / 0.34));
        rig.offsetX = dx * 555 * reach;
        rig.offsetY = (p < 0.2 ? 14 * Math.sin(p / 0.2 * Math.PI) : 0) - rise * 135;
        rig.torsoLean = rise > 0 ? 0.1 - 0.45 * rise : 0.45;
        rig.frontShoulder = 1.25 - sweep * 3.5;
        rig.frontElbow = -0.2;
        rig.wristAngle = 0.5;
        if (rise > 0.05) {
          rig.frontThigh = -0.65; rig.frontShin = 1.0; rig.frontFoot = 0.70;
          rig.backThigh = -0.4; rig.backShin = 0.85; rig.backFoot = 0.60;
        } else {
          rig.frontThigh = -0.92; rig.frontShin = 1.18; rig.frontFoot = 0.40;
          rig.backThigh = 0.75; rig.backShin = 0.35; rig.backFoot = -0.65;
        }
      } else if (f.pose === "tempest_flurry") {
        // Shadow-step right in front of defender -> 5 rapid slashes
        const dx = f.id === 1 ? 1 : -1;
        const reach = Math.min(1, p / 0.12) * (p < 0.86 ? 1 : 1 - (p - 0.86) / 0.14);
        rig.offsetX = dx * 560 * reach;
        rig.offsetY = 6;
        rig.torsoLean = 0.32 + Math.sin(p * Math.PI * 12) * 0.1;
        rig.frontThigh = -0.75; rig.frontShin = 0.95; rig.frontFoot = 0.35;
        rig.backThigh = 0.65; rig.backShin = 0.25; rig.backFoot = -0.55;
        rig.wristAngle = 0.45;
        if (p < 0.5) { rig.frontShoulder = Math.sin((p - 0.1) / 0.4 * Math.PI * 5) * 1.25 - 0.1; rig.frontElbow = -0.25; }
        else if (p < 0.62) { rig.frontShoulder = -2.0; rig.frontElbow = -0.3; }
        else { rig.frontShoulder = 0.95; rig.frontElbow = 0.05; rig.torsoLean = 0.5; }
      } else if (f.pose === "dragon_thrust") {
        // Celestial dragon piercing spear lunge closing full gap
        const dx = f.id === 1 ? 1 : -1;
        const reach = Math.sin(p * Math.PI);
        rig.offsetX = dx * reach * 560; // Clean contact with opponent
        rig.torsoLean = 0.55 * reach;
        rig.frontShoulder = 0.05;
        rig.frontElbow = -0.05;
        rig.wristAngle = 0.05;
        rig.frontThigh = -0.92; rig.frontShin = 1.25; rig.frontFoot = 0.45; // Firm front foot plant
        rig.backThigh = 0.80; rig.backShin = -0.20; rig.backFoot = -0.75; // Full back leg drive
      } else if (f.pose === "cyclone_sweep") {
        // Low ground-level spinning whirlwind closing into melee contact
        const dx = f.id === 1 ? 1 : -1;
        rig.offsetX = dx * 550 * Math.sin(p * Math.PI);
        rig.offsetY = 14;
        rig.torsoLean = p * Math.PI * 4; // Full 720 rotation
        rig.frontThigh = -0.98; rig.frontShin = 1.25; rig.frontFoot = 0.40;
        rig.backThigh = 0.88; rig.backShin = 0.55; rig.backFoot = -0.45;
        rig.frontShoulder = 0.9; rig.frontElbow = 0.15;
        rig.wristAngle = 0.65;
      } else if (f.pose === "earth_quake") {
        // Mountain splitter aerial leap right onto opponent
        const dx = f.id === 1 ? 1 : -1;
        rig.offsetX = dx * (p < 0.6 ? (p / 0.6) * 555 : 555);
        rig.offsetY = p < 0.6 ? -Math.sin(p / 0.6 * Math.PI) * 145 : 0;
        rig.torsoLean = p < 0.6 ? -0.45 : 0.72;
        rig.frontShoulder = p < 0.6 ? -2.25 : 1.2;
        rig.frontElbow = -0.25;
        rig.wristAngle = 0.35;
        if (p < 0.6) {
          rig.frontThigh = -0.7; rig.frontShin = 1.05; rig.frontFoot = 0.60;
          rig.backThigh = -0.5; rig.backShin = 0.95; rig.backFoot = 0.50;
        } else {
          rig.frontThigh = -1.05; rig.frontShin = 1.35; rig.frontFoot = 0.48; // Heavy impact foot plant
          rig.backThigh = 0.75; rig.backShin = 0.6; rig.backFoot = -0.3;
        }
      } else if (f.pose === "lotus_heal") {
        rig.offsetY = -Math.sin(p * Math.PI) * 28;
        rig.torsoLean = -0.05;
        rig.frontThigh = -0.85; rig.frontShin = 1.1; rig.frontFoot = 0.2;
        rig.backThigh = -0.85; rig.backShin = 1.1; rig.backFoot = 0.2;
        rig.frontShoulder = -1.25;
        rig.frontElbow = -0.85;
        rig.wristAngle = -0.6;
      } else if (f.pose === "parry_counter") {
        const dx = f.id === 1 ? 1 : -1;
        if (p < 0.5) {
          rig.torsoLean = -0.18;
          rig.frontShoulder = -1.35;
          rig.frontElbow = -0.35;
          rig.wristAngle = -0.85;
          rig.frontThigh = -0.55; rig.frontShin = 0.7; rig.frontFoot = 0.25;
          rig.backThigh = 0.45; rig.backShin = 0.1; rig.backFoot = -0.2;
        } else {
          // Counter riposte slash lunging into contact
          rig.offsetX = dx * 520 * Math.sin((p - 0.5) * 2 * Math.PI);
          rig.torsoLean = 0.45;
          rig.frontShoulder = 0.95;
          rig.frontElbow = 0.05;
          rig.wristAngle = 0.45;
          rig.frontThigh = -0.85; rig.frontShin = 1.1; rig.frontFoot = 0.4;
          rig.backThigh = 0.7; rig.backShin = 0.2; rig.backFoot = -0.5;
        }

      // ====================================================================
      // 5 BRAND NEW ANIMATIONS
      // ====================================================================
      } else if (f.pose === "void_step") {
        // NEW 1: Shadow teleport behind opponent's back -> lethal neck-level cleave
        const dx = f.id === 1 ? 1 : -1;
        // At p=0.25, instantly teleport behind defender (dx * 640px)
        const tele = p >= 0.22 && p <= 0.82;
        rig.offsetX = tele ? dx * 640 : 0;
        rig.offsetY = tele ? 6 : 0;
        rig.torsoLean = tele ? -0.35 : 0.12;
        rig.frontThigh = tele ? -0.8 : -0.42; rig.frontShin = tele ? 1.05 : 0.52; rig.frontFoot = tele ? 0.35 : -0.1;
        rig.backThigh = tele ? 0.65 : 0.36; rig.backShin = tele ? 0.3 : -0.12; rig.backFoot = tele ? -0.55 : 0.14;
        rig.frontShoulder = tele ? -1.8 + (p - 0.22) * 4.5 : -0.45;
        rig.frontElbow = -0.25;
        rig.wristAngle = 0.45;
      } else if (f.pose === "phoenix_strike") {
        // NEW 2: High aerial leap into 45-degree dive kick and flame wing cross slash
        const dx = f.id === 1 ? 1 : -1;
        const leap = p < 0.45 ? (p / 0.45) : 1;
        const dive = p < 0.45 ? 0 : Math.min(1, (p - 0.45) / 0.35);
        rig.offsetX = dx * (leap * 200 + dive * 360);
        rig.offsetY = p < 0.45 ? -Math.sin(p / 0.45 * Math.PI) * 160 : -160 + dive * 160;
        rig.torsoLean = p < 0.45 ? -0.5 : 0.65;
        rig.frontThigh = p < 0.45 ? -0.9 : -1.2; // Extended dive kick leg
        rig.frontShin = p < 0.45 ? 1.1 : 0.1;
        rig.frontFoot = 0.75; // Pointed kick foot!
        rig.backThigh = 0.65; rig.backShin = 0.85; rig.backFoot = -0.4;
        rig.frontShoulder = -1.8 + dive * 3.2;
        rig.frontElbow = -0.1;
      } else if (f.pose === "raijin_palm") {
        // NEW 3: Electric charge-up followed by heavy concussion thrust right into opponent's chest
        const dx = f.id === 1 ? 1 : -1;
        const lunge = p < 0.3 ? 0 : Math.min(1, (p - 0.3) / 0.3) * (p < 0.8 ? 1 : 1 - (p - 0.8) / 0.2);
        rig.offsetX = dx * 560 * lunge;
        rig.torsoLean = p < 0.3 ? -0.25 : 0.58;
        rig.frontThigh = -0.95; rig.frontShin = 1.25; rig.frontFoot = 0.45;
        rig.backThigh = 0.82; rig.backShin = -0.15; rig.backFoot = -0.75;
        rig.frontShoulder = p < 0.3 ? -1.6 : 0.15;
        rig.frontElbow = p < 0.3 ? -0.9 : -0.05;
        rig.wristAngle = p < 0.3 ? -0.6 : 0.65; // Palm open facing opponent!
      } else if (f.pose === "blossom_dance") {
        // NEW 4: Senbonzakura swirling petal blade cyclone across opponent
        const dx = f.id === 1 ? 1 : -1;
        rig.offsetX = dx * 555 * Math.sin(p * Math.PI);
        rig.offsetY = Math.sin(p * Math.PI * 4) * 18;
        rig.torsoLean = p * Math.PI * 6; // 3 full spins
        rig.frontThigh = -0.85; rig.frontShin = 1.15; rig.frontFoot = 0.55;
        rig.backThigh = 0.75; rig.backShin = 0.45; rig.backFoot = -0.45;
        rig.frontShoulder = Math.sin(p * Math.PI * 4) * 1.5;
        rig.frontElbow = -0.2;
        rig.wristAngle = 0.55;
      } else if (f.pose === "judgment_cut") {
        // NEW 5: Absolute calm stance with thumb click, sphere of spatial slashes, and delayed sheath snap
        rig.offsetY = 0;
        rig.torsoLean = 0.08;
        rig.frontThigh = -0.38; rig.frontShin = 0.48; rig.frontFoot = -0.08;
        rig.backThigh = 0.32; rig.backShin = -0.10; rig.backFoot = 0.12;
        rig.frontShoulder = p < 0.7 ? -0.85 : -0.35;
        rig.frontElbow = p < 0.7 ? -0.8 : -0.2;
        rig.wristAngle = p < 0.7 ? -0.45 : 0.35;
        rig.bladeSheathed = p >= 0.7; // Sheath snap!

      // Hit and defeat poses
      } else if (f.pose === "hit_stagger") {
        const recoil = Math.sin(p * Math.PI);
        rig.torsoLean = -0.52 * recoil;
        rig.headTilt = -0.48 * recoil;
        rig.frontShoulder = -1.1 * recoil;
        rig.frontThigh = -0.15; rig.frontShin = 0.3; rig.frontFoot = 0.55; // Heel slide backward!
        rig.backThigh = 0.65; rig.backShin = 0.2; rig.backFoot = 0.45;
      } else if (f.pose === "hit_airborne") {
        rig.torsoLean = -0.88;
        rig.headTilt = -0.55;
        rig.frontThigh = -0.95; rig.frontShin = 0.85; rig.frontFoot = 0.65;
        rig.backThigh = -0.65; rig.backShin = 0.95; rig.backFoot = 0.55;
        rig.frontShoulder = -1.45;
      } else if (f.pose === "defeated") {
        rig.offsetY = 38; rig.legBase = 0;
        rig.torsoLean = 0.72;
        rig.headTilt = 0.55;
        rig.frontThigh = 1.25; rig.frontShin = -2.1; rig.frontFoot = 0.2;
        rig.backThigh = 1.15; rig.backShin = -2.0; rig.backFoot = 0.2;
        rig.frontShoulder = 0.85; rig.frontElbow = 0.4;
        rig.bladeSheathed = true;
      } else if (f.pose === "victory") {
        rig.torsoLean = -0.06;
        rig.frontShoulder = -1.45;
        rig.frontElbow = -0.25;
        rig.wristAngle = -0.35;
        rig.frontThigh = -0.42; rig.frontShin = 0.52; rig.frontFoot = 0.1;
        rig.backThigh = 0.36; rig.backShin = -0.12; rig.backFoot = -0.1;
      }

      return rig;
    }
'''

content = content[:pose_start] + new_pose_block + content[pose_end:]
print("Updated computePoseAngles with articulated feet and 5 new poses!")

# -------------------------------------------------------------------------
# 2. UPDATE drawHyperSamurai TO DRAW ARTICULATED FEET WITH ANIMATED ANKLES
# -------------------------------------------------------------------------

old_legs_draw = '''      // 4. BACK LEG (Thigh -> Knee -> Suneate Greave -> Waraji Boot)
      ctx.save();
      ctx.translate(-14, -64);
      ctx.rotate(rig.legBase + rig.backThigh);
      drawLimbSegment(ctx, 34, 22, 17, "#10121c", "#1d2233", mainTrim); // Hakama thigh
      ctx.translate(32, 0);
      ctx.rotate(rig.backShin);
      drawLimbSegment(ctx, 32, 16, 12, darkArmor, mainTrim, "#ffd966"); // Armored Suneate shin
      // Foot
      ctx.fillStyle = "#111";
      ctx.beginPath();
      ctx.ellipse(32, 4, 11, 5, 0.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      // 5. FRONT LEG (Thigh -> Knee -> Suneate Greave -> Waraji Boot)
      ctx.save();
      ctx.translate(12, -64);
      ctx.rotate(rig.legBase + rig.frontThigh);
      drawLimbSegment(ctx, 34, 23, 18, "#141826", "#252b40", mainTrim);
      // Knee Guard (Tateage)
      ctx.fillStyle = "#ffd966";
      ctx.fillRect(26, -9, 8, 18);
      ctx.translate(32, 0);
      ctx.rotate(rig.frontShin);
      drawLimbSegment(ctx, 32, 17, 12, darkArmor, mainTrim, "#ffd966");
      ctx.fillStyle = "#15151f";
      ctx.beginPath();
      ctx.ellipse(32, 4, 12, 5.5, 0.15, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();'''

new_legs_draw = '''      // 4. BACK LEG (Thigh -> Knee -> Suneate Greave -> Articulated Waraji Boot)
      ctx.save();
      ctx.translate(-14, -64);
      ctx.rotate(rig.legBase + rig.backThigh);
      drawLimbSegment(ctx, 34, 22, 17, "#10121c", "#1d2233", mainTrim); // Hakama thigh
      ctx.translate(32, 0);
      ctx.rotate(rig.backShin);
      drawLimbSegment(ctx, 32, 16, 12, darkArmor, mainTrim, "#ffd966"); // Armored Suneate shin
      // Articulated Animated Back Foot with Waraji Sandal
      ctx.save();
      ctx.translate(30, 2);
      ctx.rotate(rig.backFoot || 0);
      // Ankle wrapping / Kohaze cloth
      ctx.fillStyle = "#1a1e2d";
      ctx.fillRect(-2, -4, 9, 5);
      // Tabi boot base
      ctx.fillStyle = "#111420";
      ctx.beginPath();
      ctx.roundRect(-4, 0, 21, 7, [2, 4, 3, 2]);
      ctx.fill();
      // Waraji straw sole
      ctx.fillStyle = "#c29b38";
      ctx.fillRect(-4, 6, 21, 2.5);
      // Golden laces
      ctx.strokeStyle = "#ffd966";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(0, 0); ctx.lineTo(6, 6);
      ctx.moveTo(8, 0); ctx.lineTo(14, 6);
      ctx.stroke();
      ctx.restore();
      ctx.restore();

      // 5. FRONT LEG (Thigh -> Knee -> Suneate Greave -> Articulated Waraji Boot)
      ctx.save();
      ctx.translate(12, -64);
      ctx.rotate(rig.legBase + rig.frontThigh);
      drawLimbSegment(ctx, 34, 23, 18, "#141826", "#252b40", mainTrim);
      // Knee Guard (Tateage)
      ctx.fillStyle = "#ffd966";
      ctx.fillRect(26, -9, 8, 18);
      ctx.translate(32, 0);
      ctx.rotate(rig.frontShin);
      drawLimbSegment(ctx, 32, 17, 12, darkArmor, mainTrim, "#ffd966");
      // Articulated Animated Front Foot with Waraji Sandal
      ctx.save();
      ctx.translate(30, 2);
      ctx.rotate(rig.frontFoot || 0);
      // Ankle wrapping / Kohaze cloth
      ctx.fillStyle = "#222738";
      ctx.fillRect(-2, -4, 10, 5);
      // Tabi boot base
      ctx.fillStyle = "#151824";
      ctx.beginPath();
      ctx.roundRect(-4, 0, 23, 8, [2, 4, 4, 2]);
      ctx.fill();
      // Waraji straw sole
      ctx.fillStyle = "#d4af37";
      ctx.fillRect(-4, 7, 23, 2.5);
      // Golden laces
      ctx.strokeStyle = "#ffd966";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(0, 0); ctx.lineTo(7, 7);
      ctx.moveTo(9, 0); ctx.lineTo(16, 7);
      ctx.stroke();
      ctx.restore();
      ctx.restore();'''

if old_legs_draw in content:
    content = content.replace(old_legs_draw, new_legs_draw)
    print("Updated drawHyperSamurai with articulated feet animations!")
else:
    print("WARN: old_legs_draw snippet not found directly")

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Pose and feet update applied!")
