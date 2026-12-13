//! Rust + WebAssembly 3D Space Physics & Orbital Mechanics Engine
//!
//! Computes 3D Keplerian asteroid belt orbits, gravitational perturbation,
//! 4x4 column-major transformation matrices for `THREE.InstancedMesh`,
//! 3D volumetric starfield streaming, and planetary ephemeris directly
//! inside linear WebAssembly memory with zero garbage collection.

#![no_std]

/// Memory Layout in WebAssembly Linear Memory (64KB pages):
/// - Offset 0..64: Global simulation telemetry & ephemeris output (16 x f32)
/// - Offset 256..13056: Asteroid orbital state table (up to 200 asteroids * 16 floats * 4 bytes = 12,800 bytes)
///   Per-asteroid state (16 x f32 = 64 bytes):
///     [0] semi_major_axis (a)
///     [1] eccentricity (e)
///     [2] inclination (inc)
///     [3] angle (theta)
///     [4] angular_speed (omega)
///     [5] vertical_phase (v_phase)
///     [6] scale_x
///     [7] scale_y
///     [8] scale_z
///     [9] rot_angle
///     [10] rot_speed
///     [11] radial_offset_perturbation
///     [12..15] reserved
/// - Offset 16384..29184: Output 4x4 Column-Major Instance Matrices for Three.js `InstancedMesh`
///   (up to 200 asteroids * 16 floats * 4 bytes = 12,800 bytes)
/// - Offset 32768..51968: 3D Volumetric Starfield State & Positions
///   (up to 1600 stars * 3 floats (x, y, z) * 4 bytes = 19,200 bytes)

pub const EPHEMERIS_OFFSET: usize = 0;
pub const ASTEROID_STATE_OFFSET: usize = 256;
pub const ASTEROID_MATRICES_OFFSET: usize = 16384;
pub const STARFIELD_POS_OFFSET: usize = 32768;

/// Fast polynomial sine approximation on [-PI, PI] for `#![no_std]` Wasm execution
#[inline(always)]
pub fn fast_sin(mut x: f32) -> f32 {
    const PI: f32 = 3.141592653589793;
    const TWO_PI: f32 = 6.283185307179586;
    const INV_TWO_PI: f32 = 0.15915494309189535;

    // Wrap x to [-PI, PI]
    let k = (x * INV_TWO_PI).floor();
    x -= k * TWO_PI;
    if x > PI {
        x -= TWO_PI;
    } else if x < -PI {
        x += TWO_PI;
    }

    // Parabolic + cubic refinement (max error < 0.001)
    let y = 1.27323954 * x - 0.405284735 * x * x.abs();
    0.225 * (y * y.abs() - y) + y
}

#[inline(always)]
pub fn fast_cos(x: f32) -> f32 {
    fast_sin(x + 1.5707963267948966)
}

/// Computes a single asteroid's 3D Keplerian orbit position and writes its
/// 4x4 column-major transform matrix for `THREE.InstancedMesh`.
#[no_mangle]
pub extern "C" fn get_matrices_offset() -> u32 {
    ASTEROID_MATRICES_OFFSET as u32
}

#[no_mangle]
pub extern "C" fn get_starfield_offset() -> u32 {
    STARFIELD_POS_OFFSET as u32
}

#[no_mangle]
pub extern "C" fn get_ephemeris_offset() -> u32 {
    EPHEMERIS_OFFSET as u32
}

/// Advances all `count` asteroids by `dt` seconds with `warp_factor` and `expansion`
/// and writes `count * 16` f32 values to `ASTEROID_MATRICES_OFFSET`.
#[no_mangle]
pub unsafe extern "C" fn step_asteroid_belt(
    count: u32,
    dt: f32,
    time: f32,
    speed_mult: f32,
    expansion: f32,
    warp_impulse: f32,
) -> u32 {
    let state_ptr = ASTEROID_STATE_OFFSET as *mut f32;
    let mat_ptr = ASTEROID_MATRICES_OFFSET as *mut f32;
    let clamped_dt = if dt > 0.05 { 0.05 } else if dt < 0.0 { 0.0 } else { dt };
    let eff_speed = speed_mult + warp_impulse * 2.5;
    let radial_scale = 1.0 + expansion * 0.45;

    let mut i: usize = 0;
    let n = count as usize;
    while i < n {
        let s_base = i * 16;
        let m_base = i * 16;

        let a = *state_ptr.add(s_base) * radial_scale;
        let ecc = *state_ptr.add(s_base + 1);
        let inc = *state_ptr.add(s_base + 2);
        let mut theta = *state_ptr.add(s_base + 3);
        let omega = *state_ptr.add(s_base + 4);
        let v_phase = *state_ptr.add(s_base + 5);
        let sx = *state_ptr.add(s_base + 6);
        let sy = *state_ptr.add(s_base + 7);
        let sz = *state_ptr.add(s_base + 8);
        let mut rot = *state_ptr.add(s_base + 9);
        let rot_speed = *state_ptr.add(s_base + 10);

        theta += omega * clamped_dt * eff_speed;
        rot += rot_speed * clamped_dt * (1.0 + warp_impulse);

        *state_ptr.add(s_base + 3) = theta;
        *state_ptr.add(s_base + 9) = rot;

        let cos_t = fast_cos(theta);
        let sin_t = fast_sin(theta);
        let r = a * (1.0 - ecc * cos_t);

        let x = r * cos_t;
        let z = r * sin_t;
        let y = fast_sin(theta + v_phase) * inc * a * 0.25
            + fast_cos(time * 0.7 + v_phase) * 0.35;

        let cr = fast_cos(rot);
        let sr = fast_sin(rot);

        // Column-major 4x4 rotation + non-uniform scale + translation matrix
        // Column 0
        *mat_ptr.add(m_base) = cr * sx;
        *mat_ptr.add(m_base + 1) = sr * 0.5 * sx;
        *mat_ptr.add(m_base + 2) = -sr * 0.866 * sx;
        *mat_ptr.add(m_base + 3) = 0.0;

        // Column 1
        *mat_ptr.add(m_base + 4) = -sr * sy;
        *mat_ptr.add(m_base + 5) = cr * sy;
        *mat_ptr.add(m_base + 6) = 0.0;
        *mat_ptr.add(m_base + 7) = 0.0;

        // Column 2
        *mat_ptr.add(m_base + 8) = sr * 0.866 * sz;
        *mat_ptr.add(m_base + 9) = sr * 0.5 * sz;
        *mat_ptr.add(m_base + 10) = cr * sz;
        *mat_ptr.add(m_base + 11) = 0.0;

        // Column 3 (Translation x, y, z, 1.0)
        *mat_ptr.add(m_base + 12) = x;
        *mat_ptr.add(m_base + 13) = y;
        *mat_ptr.add(m_base + 14) = z;
        *mat_ptr.add(m_base + 15) = 1.0;

        i += 1;
    }

    ASTEROID_MATRICES_OFFSET as u32
}

/// Advances 3D starfield Z coordinates toward the viewer and wraps stars
/// that pass `z_near` back to `z_far`.
#[no_mangle]
pub unsafe extern "C" fn step_starfield_warp(
    star_count: u32,
    dt: f32,
    base_speed: f32,
    warp_impulse: f32,
    z_near: f32,
    z_far: f32,
) -> u32 {
    let pos_ptr = STARFIELD_POS_OFFSET as *mut f32;
    let clamped_dt = if dt > 0.05 { 0.05 } else if dt < 0.0 { 0.0 } else { dt };
    let dz = (base_speed + warp_impulse * 95.0) * clamped_dt;
    let depth_span = z_far - z_near; // Note: z_near > z_far (e.g. z_near = 35.0, z_far = -165.0)

    let mut i: usize = 0;
    let n = star_count as usize;
    while i < n {
        let idx = i * 3 + 2;
        let mut z = *pos_ptr.add(idx) + dz;
        if z > z_near {
            z += depth_span; // wraps back to negative z_far
        }
        *pos_ptr.add(idx) = z;
        i += 1;
    }

    STARFIELD_POS_OFFSET as u32
}

/// Computes 3D ephemeris coordinates for Moon 1, Moon 2, Orbital Station, and Patrol Cruiser
/// and writes 16 floats to `EPHEMERIS_OFFSET`.
#[no_mangle]
pub unsafe extern "C" fn compute_ephemeris(
    time: f32,
    speed_mult: f32,
    expansion: f32,
) -> u32 {
    let out_ptr = EPHEMERIS_OFFSET as *mut f32;
    let t = time * speed_mult;
    let exp_scale = 1.0 + expansion * 0.35;

    // Moon 1 (Aegis): inclined inner orbit around gas giant
    let m1_angle = t * 0.42;
    let m1_r = 16.5 * exp_scale;
    *out_ptr.add(0) = fast_cos(m1_angle) * m1_r;
    *out_ptr.add(1) = fast_sin(m1_angle * 1.3) * 2.8;
    *out_ptr.add(2) = fast_sin(m1_angle) * m1_r;

    // Moon 2 (Pyros): wider outer counter-tilted orbit
    let m2_angle = -t * 0.24 + 2.1;
    let m2_r = 25.0 * exp_scale;
    *out_ptr.add(3) = fast_cos(m2_angle) * m2_r;
    *out_ptr.add(4) = fast_cos(m2_angle) * 4.2;
    *out_ptr.add(5) = fast_sin(m2_angle) * m2_r;

    // Deep-Space Orbital Station: figure-8 halo orbit in foreground flank
    let st_angle = t * 0.18 + 0.8;
    *out_ptr.add(6) = 19.0 + fast_cos(st_angle) * 4.5 * exp_scale;
    *out_ptr.add(7) = 5.5 + fast_sin(st_angle * 2.0) * 1.8;
    *out_ptr.add(8) = 8.0 + fast_sin(st_angle) * 4.5 * exp_scale;

    // Sentinel Patrol Cruiser: sweeping 3D Lissajous patrol trajectory + heading tangent
    let cr_angle = t * 0.55;
    let cx = fast_sin(cr_angle) * 22.0;
    let cy = -4.2 + fast_cos(cr_angle * 2.0) * 3.2;
    let cz = 12.0 + fast_cos(cr_angle) * 11.0;
    // Tangent velocity vector for smooth 3D banking orientation
    let vx = fast_cos(cr_angle) * 22.0 * 0.55;
    let vy = -fast_sin(cr_angle * 2.0) * 6.4 * 0.55;
    let vz = -fast_sin(cr_angle) * 11.0 * 0.55;

    *out_ptr.add(9) = cx;
    *out_ptr.add(10) = cy;
    *out_ptr.add(11) = cz;
    *out_ptr.add(12) = vx;
    *out_ptr.add(13) = vy;
    *out_ptr.add(14) = vz;
    *out_ptr.add(15) = t;

    EPHEMERIS_OFFSET as u32
}
