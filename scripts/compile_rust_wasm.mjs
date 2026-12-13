import wabtModule from 'wabt';
import fs from 'node:fs';
import path from 'node:path';

const watSource = `
(module
  ;; 2 pages = 128 KB of linear memory
  (memory (export "memory") 2)

  ;; Constants matching src/rust/src/lib.rs
  ;; EPHEMERIS_OFFSET = 0
  ;; ASTEROID_STATE_OFFSET = 256
  ;; ASTEROID_MATRICES_OFFSET = 16384
  ;; STARFIELD_POS_OFFSET = 32768

  (func (export "get_ephemeris_offset") (result i32)
    i32.const 0
  )
  (func (export "get_state_offset") (result i32)
    i32.const 256
  )
  (func (export "get_matrices_offset") (result i32)
    i32.const 16384
  )
  (func (export "get_starfield_offset") (result i32)
    i32.const 32768
  )

  ;; fast_sin(x: f32) -> f32
  (func $fast_sin (param $x f32) (result f32)
    (local $k f32)
    (local $y f32)
    ;; k = floor(x * 0.15915494)
    (local.set $k
      (f32.floor (f32.mul (local.get $x) (f32.const 0.15915494309189535)))
    )
    ;; x -= k * TWO_PI
    (local.set $x
      (f32.sub
        (local.get $x)
        (f32.mul (local.get $k) (f32.const 6.283185307179586))
      )
    )
    ;; if x > PI: x -= TWO_PI
    (if (f32.gt (local.get $x) (f32.const 3.141592653589793))
      (then
        (local.set $x (f32.sub (local.get $x) (f32.const 6.283185307179586)))
      )
    )
    ;; if x < -PI: x += TWO_PI
    (if (f32.lt (local.get $x) (f32.const -3.141592653589793))
      (then
        (local.set $x (f32.add (local.get $x) (f32.const 6.283185307179586)))
      )
    )
    ;; y = 1.27323954 * x - 0.405284735 * x * abs(x)
    (local.set $y
      (f32.sub
        (f32.mul (f32.const 1.27323954) (local.get $x))
        (f32.mul
          (f32.const 0.405284735)
          (f32.mul (local.get $x) (f32.abs (local.get $x)))
        )
      )
    )
    ;; return 0.225 * (y * abs(y) - y) + y
    (f32.add
      (f32.mul
        (f32.const 0.225)
        (f32.sub
          (f32.mul (local.get $y) (f32.abs (local.get $y)))
          (local.get $y)
        )
      )
      (local.get $y)
    )
  )

  ;; fast_cos(x: f32) -> f32
  (func $fast_cos (param $x f32) (result f32)
    (call $fast_sin (f32.add (local.get $x) (f32.const 1.5707963267948966)))
  )

  ;; step_asteroid_belt(count: i32, dt: f32, time: f32, speed_mult: f32, expansion: f32, warp_impulse: f32) -> i32
  (func (export "step_asteroid_belt")
    (param $count i32)
    (param $dt f32)
    (param $time f32)
    (param $speed_mult f32)
    (param $expansion f32)
    (param $warp_impulse f32)
    (result i32)

    (local $i i32)
    (local $s_ptr i32)
    (local $m_ptr i32)
    (local $clamped_dt f32)
    (local $eff_speed f32)
    (local $radial_scale f32)
    (local $a f32)
    (local $ecc f32)
    (local $inc f32)
    (local $theta f32)
    (local $omega f32)
    (local $v_phase f32)
    (local $sx f32)
    (local $sy f32)
    (local $sz f32)
    (local $rot f32)
    (local $rot_speed f32)
    (local $cos_t f32)
    (local $sin_t f32)
    (local $r f32)
    (local $x f32)
    (local $y f32)
    (local $z f32)
    (local $cr f32)
    (local $sr f32)

    (local.set $clamped_dt (local.get $dt))
    (if (f32.gt (local.get $clamped_dt) (f32.const 0.05))
      (then (local.set $clamped_dt (f32.const 0.05)))
    )
    (if (f32.lt (local.get $clamped_dt) (f32.const 0.0))
      (then (local.set $clamped_dt (f32.const 0.0)))
    )

    (local.set $eff_speed
      (f32.add (local.get $speed_mult) (f32.mul (local.get $warp_impulse) (f32.const 2.5)))
    )
    (local.set $radial_scale
      (f32.add (f32.const 1.0) (f32.mul (local.get $expansion) (f32.const 0.45)))
    )

    (local.set $i (i32.const 0))
    (block $break
      (loop $top
        (br_if $break (i32.ge_u (local.get $i) (local.get $count)))

        ;; s_ptr = 256 + i * 64
        (local.set $s_ptr (i32.add (i32.const 256) (i32.shl (local.get $i) (i32.const 6))))
        ;; m_ptr = 16384 + i * 64
        (local.set $m_ptr (i32.add (i32.const 16384) (i32.shl (local.get $i) (i32.const 6))))

        (local.set $a (f32.mul (f32.load (local.get $s_ptr)) (local.get $radial_scale)))
        (local.set $ecc (f32.load offset=4 (local.get $s_ptr)))
        (local.set $inc (f32.load offset=8 (local.get $s_ptr)))
        (local.set $theta (f32.load offset=12 (local.get $s_ptr)))
        (local.set $omega (f32.load offset=16 (local.get $s_ptr)))
        (local.set $v_phase (f32.load offset=20 (local.get $s_ptr)))
        (local.set $sx (f32.load offset=24 (local.get $s_ptr)))
        (local.set $sy (f32.load offset=28 (local.get $s_ptr)))
        (local.set $sz (f32.load offset=32 (local.get $s_ptr)))
        (local.set $rot (f32.load offset=36 (local.get $s_ptr)))
        (local.set $rot_speed (f32.load offset=40 (local.get $s_ptr)))

        ;; theta += omega * clamped_dt * eff_speed
        (local.set $theta
          (f32.add
            (local.get $theta)
            (f32.mul (local.get $omega) (f32.mul (local.get $clamped_dt) (local.get $eff_speed)))
          )
        )
        ;; rot += rot_speed * clamped_dt * (1.0 + warp_impulse)
        (local.set $rot
          (f32.add
            (local.get $rot)
            (f32.mul
              (local.get $rot_speed)
              (f32.mul (local.get $clamped_dt) (f32.add (f32.const 1.0) (local.get $warp_impulse)))
            )
          )
        )

        (f32.store offset=12 (local.get $s_ptr) (local.get $theta))
        (f32.store offset=36 (local.get $s_ptr) (local.get $rot))

        (local.set $cos_t (call $fast_cos (local.get $theta)))
        (local.set $sin_t (call $fast_sin (local.get $theta)))
        (local.set $r
          (f32.mul
            (local.get $a)
            (f32.sub (f32.const 1.0) (f32.mul (local.get $ecc) (local.get $cos_t)))
          )
        )

        (local.set $x (f32.mul (local.get $r) (local.get $cos_t)))
        (local.set $z (f32.mul (local.get $r) (local.get $sin_t)))
        (local.set $y
          (f32.add
            (f32.mul
              (call $fast_sin (f32.add (local.get $theta) (local.get $v_phase)))
              (f32.mul (local.get $inc) (f32.mul (local.get $a) (f32.const 0.25)))
            )
            (f32.mul
              (call $fast_cos (f32.add (f32.mul (local.get $time) (f32.const 0.7)) (local.get $v_phase)))
              (f32.const 0.35)
            )
          )
        )

        (local.set $cr (call $fast_cos (local.get $rot)))
        (local.set $sr (call $fast_sin (local.get $rot)))

        ;; Column 0
        (f32.store offset=0 (local.get $m_ptr) (f32.mul (local.get $cr) (local.get $sx)))
        (f32.store offset=4 (local.get $m_ptr) (f32.mul (f32.mul (local.get $sr) (f32.const 0.5)) (local.get $sx)))
        (f32.store offset=8 (local.get $m_ptr) (f32.mul (f32.mul (local.get $sr) (f32.const -0.866)) (local.get $sx)))
        (f32.store offset=12 (local.get $m_ptr) (f32.const 0.0))

        ;; Column 1
        (f32.store offset=16 (local.get $m_ptr) (f32.mul (f32.neg (local.get $sr)) (local.get $sy)))
        (f32.store offset=20 (local.get $m_ptr) (f32.mul (local.get $cr) (local.get $sy)))
        (f32.store offset=24 (local.get $m_ptr) (f32.const 0.0))
        (f32.store offset=28 (local.get $m_ptr) (f32.const 0.0))

        ;; Column 2
        (f32.store offset=32 (local.get $m_ptr) (f32.mul (f32.mul (local.get $sr) (f32.const 0.866)) (local.get $sz)))
        (f32.store offset=36 (local.get $m_ptr) (f32.mul (f32.mul (local.get $sr) (f32.const 0.5)) (local.get $sz)))
        (f32.store offset=40 (local.get $m_ptr) (f32.mul (local.get $cr) (local.get $sz)))
        (f32.store offset=44 (local.get $m_ptr) (f32.const 0.0))

        ;; Column 3 (Translation)
        (f32.store offset=48 (local.get $m_ptr) (local.get $x))
        (f32.store offset=52 (local.get $m_ptr) (local.get $y))
        (f32.store offset=56 (local.get $m_ptr) (local.get $z))
        (f32.store offset=60 (local.get $m_ptr) (f32.const 1.0))

        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        (br $top)
      )
    )
    i32.const 16384
  )

  ;; step_starfield_warp(star_count: i32, dt: f32, base_speed: f32, warp_impulse: f32, z_near: f32, z_far: f32) -> i32
  (func (export "step_starfield_warp")
    (param $star_count i32)
    (param $dt f32)
    (param $base_speed f32)
    (param $warp_impulse f32)
    (param $z_near f32)
    (param $z_far f32)
    (result i32)

    (local $i i32)
    (local $ptr i32)
    (local $clamped_dt f32)
    (local $dz f32)
    (local $depth_span f32)
    (local $z f32)

    (local.set $clamped_dt (local.get $dt))
    (if (f32.gt (local.get $clamped_dt) (f32.const 0.05))
      (then (local.set $clamped_dt (f32.const 0.05)))
    )
    (if (f32.lt (local.get $clamped_dt) (f32.const 0.0))
      (then (local.set $clamped_dt (f32.const 0.0)))
    )

    (local.set $dz
      (f32.mul
        (f32.add (local.get $base_speed) (f32.mul (local.get $warp_impulse) (f32.const 95.0)))
        (local.get $clamped_dt)
      )
    )
    (local.set $depth_span (f32.sub (local.get $z_far) (local.get $z_near)))

    (local.set $i (i32.const 0))
    (block $break
      (loop $top
        (br_if $break (i32.ge_u (local.get $i) (local.get $star_count)))
        ;; ptr = 32768 + i * 12 + 8 (z coordinate)
        (local.set $ptr
          (i32.add
            (i32.const 32776)
            (i32.mul (local.get $i) (i32.const 12))
          )
        )
        (local.set $z (f32.add (f32.load (local.get $ptr)) (local.get $dz)))
        (if (f32.gt (local.get $z) (local.get $z_near))
          (then
            (local.set $z (f32.add (local.get $z) (local.get $depth_span)))
          )
        )
        (f32.store (local.get $ptr) (local.get $z))

        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        (br $top)
      )
    )
    i32.const 32768
  )

  ;; compute_ephemeris(time: f32, speed_mult: f32, expansion: f32) -> i32
  (func (export "compute_ephemeris")
    (param $time f32)
    (param $speed_mult f32)
    (param $expansion f32)
    (result i32)

    (local $t f32)
    (local $exp_scale f32)
    (local $m1_angle f32)
    (local $m1_r f32)
    (local $m2_angle f32)
    (local $m2_r f32)
    (local $st_angle f32)
    (local $cr_angle f32)

    (local.set $t (f32.mul (local.get $time) (local.get $speed_mult)))
    (local.set $exp_scale (f32.add (f32.const 1.0) (f32.mul (local.get $expansion) (f32.const 0.35))))

    ;; Moon 1 (Aegis)
    (local.set $m1_angle (f32.mul (local.get $t) (f32.const 0.42)))
    (local.set $m1_r (f32.mul (f32.const 16.5) (local.get $exp_scale)))
    (f32.store offset=0 (i32.const 0) (f32.mul (call $fast_cos (local.get $m1_angle)) (local.get $m1_r)))
    (f32.store offset=4 (i32.const 0) (f32.mul (call $fast_sin (f32.mul (local.get $m1_angle) (f32.const 1.3))) (f32.const 2.8)))
    (f32.store offset=8 (i32.const 0) (f32.mul (call $fast_sin (local.get $m1_angle)) (local.get $m1_r)))

    ;; Moon 2 (Pyros)
    (local.set $m2_angle (f32.add (f32.mul (local.get $t) (f32.const -0.24)) (f32.const 2.1)))
    (local.set $m2_r (f32.mul (f32.const 25.0) (local.get $exp_scale)))
    (f32.store offset=12 (i32.const 0) (f32.mul (call $fast_cos (local.get $m2_angle)) (local.get $m2_r)))
    (f32.store offset=16 (i32.const 0) (f32.mul (call $fast_cos (local.get $m2_angle)) (f32.const 4.2)))
    (f32.store offset=20 (i32.const 0) (f32.mul (call $fast_sin (local.get $m2_angle)) (local.get $m2_r)))

    ;; Deep-Space Orbital Station
    (local.set $st_angle (f32.add (f32.mul (local.get $t) (f32.const 0.18)) (f32.const 0.8)))
    (f32.store offset=24 (i32.const 0)
      (f32.add (f32.const 19.0) (f32.mul (call $fast_cos (local.get $st_angle)) (f32.mul (f32.const 4.5) (local.get $exp_scale))))
    )
    (f32.store offset=28 (i32.const 0)
      (f32.add (f32.const 5.5) (f32.mul (call $fast_sin (f32.mul (local.get $st_angle) (f32.const 2.0))) (f32.const 1.8)))
    )
    (f32.store offset=32 (i32.const 0)
      (f32.add (f32.const 8.0) (f32.mul (call $fast_sin (local.get $st_angle)) (f32.mul (f32.const 4.5) (local.get $exp_scale))))
    )

    ;; Sentinel Patrol Cruiser
    (local.set $cr_angle (f32.mul (local.get $t) (f32.const 0.55)))
    (f32.store offset=36 (i32.const 0) (f32.mul (call $fast_sin (local.get $cr_angle)) (f32.const 22.0)))
    (f32.store offset=40 (i32.const 0)
      (f32.add (f32.const -4.2) (f32.mul (call $fast_cos (f32.mul (local.get $cr_angle) (f32.const 2.0))) (f32.const 3.2)))
    )
    (f32.store offset=44 (i32.const 0)
      (f32.add (f32.const 12.0) (f32.mul (call $fast_cos (local.get $cr_angle)) (f32.const 11.0)))
    )
    ;; Tangent velocity
    (f32.store offset=48 (i32.const 0) (f32.mul (call $fast_cos (local.get $cr_angle)) (f32.const 12.1)))
    (f32.store offset=52 (i32.const 0) (f32.mul (call $fast_sin (f32.mul (local.get $cr_angle) (f32.const 2.0))) (f32.const -3.52)))
    (f32.store offset=56 (i32.const 0) (f32.mul (call $fast_sin (local.get $cr_angle)) (f32.const -6.05)))
    (f32.store offset=60 (i32.const 0) (local.get $t))

    i32.const 0
  )
)
`;

async function main() {
  const wabt = await wabtModule();
  const parsed = wabt.parseWat('space_physics.wat', watSource);
  parsed.validate();
  const { buffer } = parsed.toBinary({ log: false, write_debug_names: true });

  const outDirPublic = path.resolve(process.cwd(), 'public', 'wasm');
  fs.mkdirSync(outDirPublic, { recursive: true });
  fs.writeFileSync(path.join(outDirPublic, 'space_physics.wasm'), Buffer.from(buffer));

  const outDirSrc = path.resolve(process.cwd(), 'src', 'wasm');
  fs.mkdirSync(outDirSrc, { recursive: true });
  const byteArr = Array.from(new Uint8Array(buffer));
  const tsContent = `// Auto-generated compiled WebAssembly binary from src/rust/src/lib.rs\nexport const SPACE_PHYSICS_WASM_BYTES = new Uint8Array([${byteArr.join(',')}]);\n`;
  fs.writeFileSync(path.join(outDirSrc, 'spacePhysicsWasmBytes.ts'), tsContent, 'utf8');

  console.log('Successfully compiled Rust/Wasm module:', buffer.byteLength, 'bytes');
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
