class BowlingMachineController {
  constructor() {
    this.jsonData = null;
    this.isDataLoaded = false;
    this.loadingPromise = null;


    this.safety = {
      // New machine (measured): L/R tilt 100-950 (500 for straight balls, ±100 per spin level), pan 50-900, tilt 50-950
      leftRightTilt: { min: 100, max: 950 },
      pan: { min: 50, max: 900 },
      tilt: { min: 50, max: 950 },
      wideLine: { RHB: { min: 60, max: 160 }, LHB: { min: 140, max: 260 } },
    };

    // Per-speed pitching limits — observed 24-Dec-2026 (Raghavendra / Koustav).
    // Common across all lanes; enforced at runtime on every value before hardware output.
    // Higher tilt value = shorter pitch (bouncer). Lower = fuller delivery (yorker).
    this.pitchingLimits = {
      tilt: {
        60:  { min: 50,  max: 800 },
        70:  { min: 50,  max: 950 },
        80:  { min: 50,  max: 950 },
        90:  { min: 100, max: 950 },
        100: { min: 200, max: 950 },
        110: { min: 350, max: 950 },
        120: { min: 500, max: 950 },
        130: { min: 600, max: 950 },
        140: { min: 670, max: 950 },
        150: { min: 700, max: 950 },
      },
      // Neutral (zero-spin) L/R tilt bounds. min = observed at shortest pitch, max = at fullest delivery.
      // When M tilt reaches per-speed ceiling, L/R is also pulled to min to reinforce short-pitch effect.
      lrTilt: {
        60:  { min: 500, max: 650 },
        70:  { min: 500, max: 650 },
        80:  { min: 400, max: 500 },
        90:  { min: 400, max: 500 },
        100: { min: 350, max: 500 },
        110: { min: 350, max: 500 },
        120: { min: 350, max: 500 },
        130: { min: 350, max: 500 },
        140: { min: 350, max: 500 },
        150: { min: 350, max: 500 },
      },
    };

    this._loadVersion = 0;

    // ─────────────────────────────────────────────────────────────────────────
    //  CALIBRATION
    //
    //  Every drift/delta field has two layers:
    //    _default : { 1:{min,max,minGap}, 2:{…}, 3:{…} }   ← global fallback
    //    [speed]  : { 1:{min,max,minGap}, 2:{…}, 3:{…} }   ← per-speed override
    //
    //  _getCalRange(field, speed, level) picks the speed-specific entry first,
    //  then falls back to _default.
    //
    //  LEVEL RULES (variation balls only — default balls never come here):
    //    L1: up to 2 variation balls/over. Speed ±5–7. Length ±20 cm. Line ±20 cm (symmetric). Spin→0 only. Swing locked.
    //    L2: exactly 2.              Speed ±7–10. Length ±30 cm. Line ±30 cm (symmetric). Spin intensity swap. Swing locked.
    //    L3: 2 or 3.                 Speed ±10–15. Length ±50 cm. Line ±40 cm (symmetric). Full spin+swing changes.
    //
    //  X (line) shift is ALWAYS ±random magnitude:
    //    • min/max = MAGNITUDE only (always positive in calibration)
    //    • sign is chosen fresh randomly for every ball  → left OR right of default
    //    • higher level = wider magnitude range = more deflection
    //
    //  All values TBC — fill from machine tests, then call loadCalibrationData().
    // ─────────────────────────────────────────────────────────────────────────
    this.calibration = {
      // Unit scalars (set via machine measurement)
      // Pitch target area is 2 m wide × 10 m long, mapped to X 0–300 and Y 0–80
      X_UNITS_PER_CM: 1.5,    // 300 units / 200 cm — lateral (line)
      Y_UNITS_PER_CM: 0.08,   // 80 units / 1000 cm — longitudinal (length)

      // ── Speed drift (km/h, variation balls only) ──────────────────────────
      speedDrift: {
        _default: {
          1: { min: 0, max: 7, minGap: 3 },
          2: { min: 3, max: 10, minGap: 4 },
          3: { min: 10, max: 15, minGap: 5 },
        },
        // Per-speed overrides (fill after testing):
        // 60:  { 1:{min:4, max:6,  minGap:3}, 2:{min:6,  max:9,  minGap:4}, 3:{min:9,  max:13, minGap:5} },
        // 160: { 1:{min:6, max:9,  minGap:3}, 2:{min:9,  max:12, minGap:4}, 3:{min:12, max:18, minGap:5} },
      },

      // ── Length shift in cm → Y coordinate (magnitude, sign random ±) ─────
      lengthDelta: {
        _default: {
          1: { min: 15, max: 25, minGap: 8 },
          2: { min: 25, max: 35, minGap: 10 },
          3: { min: 45, max: 55, minGap: 15 },
        },
      },

      // ── Line shift in cm → X coordinate (MAGNITUDE ONLY, sign random ±) ──
      //  Sign is always chosen independently per ball in _buildBallParams.
      //  null at L1 for ball types that have no line shift at all.
      lineDelta: {
        _default: {
          1: { min: 28, max: 35, minGap: 12 },
          2: { min: 32, max: 41, minGap: 12 },
          3: { min: 37, max: 50, minGap: 12 },
        },
      },

      // ── Direct machine-value drift ranges ────────────────────────────────
      rpmDrift: {
        _default: {
          1: { min: 5, max: 15, minGap: 5 },
          2: { min: 10, max: 25, minGap: 8 },
          3: { min: 15, max: 40, minGap: 10 },
        },
      },

      tiltDrift: {
        _default: {
          1: { min: 10, max: 30, minGap: 10 },
          2: { min: 20, max: 60, minGap: 15 },
          3: { min: 40, max: 100, minGap: 20 },
        },
      },

      leftTiltDrift: {
        _default: {
          1: { min: 10, max: 40, minGap: 15 },
          2: { min: 30, max: 80, minGap: 20 },
          3: { min: 60, max: 150, minGap: 30 },
        },
      },

      rightTiltDrift: {
        _default: {
          1: { min: 10, max: 40, minGap: 15 },
          2: { min: 30, max: 80, minGap: 20 },
          3: { min: 60, max: 150, minGap: 30 },
        },
      },

      // ── Swing / spin level deltas (L3 only) ──────────────────────────────
      swingDelta: { min: 1, max: 2, minGap: 1 },
      spinDelta: { min: 1, max: 2, minGap: 1 },
    };

    this._lastVarValues = {
      speed: null, tilt: null, leftTilt: null, rightTilt: null,
      leftRPM: null, rightRPM: null,
    };

    this.SUPPORTED_SPEEDS = [60, 70, 80, 90, 100, 110, 120, 130, 140, 150];  // 160 not measured on the new machine

    this.loadJsonData();
  }

  // ═══════════════════════════════════════════════════════════════════════════
  //  _getCalRange(field, speed, level)
  //
  //  Returns { min, max, minGap } for a calibration drift field.
  //  Checks calibration[field][speed][level] first, then _default[level].
  // ═══════════════════════════════════════════════════════════════════════════
  _getCalRange(field, speed, level) {
    const entry = this.calibration[field];
    if (!entry) return null;
    return entry[speed]?.[level] ?? entry._default?.[level] ?? null;
  }

  loadCalibrationData(data) {
    const driftFields = [
      'speedDrift', 'lengthDelta', 'lineDelta',
      'rpmDrift', 'tiltDrift', 'leftTiltDrift', 'rightTiltDrift',
    ];

    if (data.X_UNITS_PER_CM !== undefined) this.calibration.X_UNITS_PER_CM = data.X_UNITS_PER_CM;
    if (data.Y_UNITS_PER_CM !== undefined) this.calibration.Y_UNITS_PER_CM = data.Y_UNITS_PER_CM;

    for (const field of driftFields) {
      if (!data[field]) continue;
      const incoming = data[field];
      // Detect full object (has _default or a speed key) vs legacy {1,2,3} shape
      const isFullObject = '_default' in incoming ||
        this.SUPPORTED_SPEEDS.some(s => s in incoming);

      if (isFullObject) {
        // Merge speed-by-speed so existing speed overrides aren't wiped
        for (const [k, v] of Object.entries(incoming)) {
          this.calibration[field][k] = { ...(this.calibration[field][k] ?? {}), ...v };
        }
      } else {
        // Legacy: treat as replacement _default
        this.calibration[field]._default = {
          ...this.calibration[field]._default,
          ...incoming,
        };
      }
    }

    if (data.swingDelta) this.calibration.swingDelta = data.swingDelta;
    if (data.spinDelta) this.calibration.spinDelta = data.spinDelta;

    console.log('[Controller] Calibration updated:', JSON.stringify(this.calibration, null, 2));
  }

  // ═══════════════════════════════════════════════════════════════════════════
  //  getSessionConfig  ←  PRIMARY ENTRY POINT (signature unchanged)
  // ═══════════════════════════════════════════════════════════════════════════
  async getSessionConfig(ballConfig, sessionOptions = {}) {
    const { speed, x, swingLevel, spinLevel } = ballConfig;
    const y = Math.max(5, Math.min(90,ballConfig.y));
    const isAllRandom = sessionOptions.isAllRandom ?? false;
    const isRandom = (sessionOptions.isRandom ?? false) || isAllRandom;
    const randomLevel = sessionOptions.randomLevel ?? 1;
    const totalBalls = Math.min(999, Math.max(1, sessionOptions.totalBalls ?? 135));
    const handedness = sessionOptions.handedness ?? 'RHB'; // 'RHB' | 'LHB'

    const validation = await this._validateAndLoad(speed, x, y, swingLevel, spinLevel);
    if (validation.error) return { error: validation.error };

    // Playable corridor per handedness: RHB [60–160], LHB [140–260]. Pitch centre = 160.
    // Only variation balls are adjusted; the user's base X is used as-is.
    const xBounds = this.safety.wideLine[handedness] ?? this.safety.wideLine.RHB;

    const sessionSeed = (Date.now() ^ Math.floor(Math.random() * 0xFFFFFFFF)) >>> 0;
    const sessionId = `ses_${Date.now()}_${sessionSeed.toString(16)}`;
    const rng = this._createRNG(sessionSeed);
    const baseParams = { speed, x, y, swing: swingLevel, spin: spinLevel };

    // ── NON-RANDOM ──────────────────────────────────────────────────────────
    if (!isRandom) {
      const raw = await this.getMachineConfig(speed, x, y, swingLevel, spinLevel);
      if (raw.error) return { error: raw.error };
      const sharedConfig = raw.machineSettings ?? raw;
      const balls = Array.from({ length: totalBalls }, (_, i) => ({
        ballIndex: i + 1,
        overNum: Math.floor(i / 6) + 1,
        ballInOver: (i % 6) + 1,
        ballType: 'default',
        isVariation: false,
        params: { ...baseParams },
        machineConfig: sharedConfig,
        matchType: raw.matchType,
        accuracy: raw.accuracy,
        confidence: raw.confidence,
      }));
      return {
        sessionId, seed: sessionSeed, isRandom: false, randomLevel: null,
        handedness, xBounds,
        totalBalls, overs: Math.ceil(totalBalls / 6), balls,
      };
    }

    // ── RANDOM ──────────────────────────────────────────────────────────────
    this._lastVarValues = {
      speed: null, tilt: null, leftTilt: null, rightTilt: null,
      leftRPM: null, rightRPM: null,
    };

    // Compete mode: user always configures from RHB perspective.
    // For LHB, unconditionally mirror x around the pitch centre (X=160) so the ball
    // lands on the symmetric offside position — no manual re-input needed.
    // For RHB, reflect back if out-of-bounds, otherwise use as-is.
    const pitchCentre = this.safety.wideLine.RHB.max; // 160
    let baseX = handedness === 'LHB'
      ? 2 * pitchCentre - x                                    // always mirror for LHB
      : (x < xBounds.min ? 2 * xBounds.min - x                // RHB: reflect off offside wall
       : x > xBounds.max ? 2 * xBounds.max - x : x);          // RHB: reflect off leg wall
    baseX = Math.max(xBounds.min, Math.min(xBounds.max, baseX));
    baseParams.x = baseX;

    const baseRaw = await this.getMachineConfig(speed, baseX, y, swingLevel, spinLevel);
    if (baseRaw.error) return { error: baseRaw.error };
    const baseConfig = baseRaw.machineSettings ?? baseRaw;

    let overNum = 1, ballInOver = 0;
    let varTypeHistory = [], oversSinceHeavy = 0;
    let { overVarSlots, overVarTypes } =
      this._planOver(rng, randomLevel, spinLevel, oversSinceHeavy, varTypeHistory);

    const balls = [];

    for (let i = 0; i < totalBalls; i++) {
      const isVarBall = isAllRandom || overVarSlots.includes(ballInOver);
      const ballType = isAllRandom
        ? this._pickAllRandomType(rng, randomLevel, varTypeHistory)
        : (isVarBall ? overVarTypes[ballInOver] : 'default');

      let params, machineConfig, matchType, accuracy, confidence;

      if (!isVarBall) {
        params = { ...baseParams };
        machineConfig = baseConfig;
        matchType = baseRaw.matchType;
        accuracy = baseRaw.accuracy;
        confidence = baseRaw.confidence;
      } else {
        // _buildBallParams now produces symmetric X drift
        params = this._buildBallParams(ballType, baseParams, rng, randomLevel);
        // Variation drift may still push x outside the corridor — second-pass reflection.
        const rx = params.x > xBounds.max ? 2 * xBounds.max - params.x
                 : params.x < xBounds.min ? (handedness === 'LHB'
                     ? 2 * pitchCentre - params.x   // LHB leg-overshoot → mirror to offside
                     : 2 * xBounds.min - params.x)  // RHB offside-overshoot → reflect back
                 : params.x;
        params.x = Math.max(xBounds.min, Math.min(xBounds.max, rx));
        params.y = Math.max(5, Math.min(90,params.y));
        params.spin = Math.max(-5, Math.min(5, params.spin));
        params.swing = Math.max(-5, Math.min(5, params.swing));

        const raw = await this.getMachineConfig(
          params.speed, params.x, params.y, params.swing, params.spin);
        const rawSettings = raw.machineSettings ?? raw;

        // Pass params.speed so drift uses speed-specific calibration
        machineConfig = this._applyMachineValueDrift(rawSettings, rng, randomLevel, params.speed);
        matchType = raw.matchType;
        accuracy = raw.accuracy;
        confidence = raw.confidence;
      }

      balls.push({
        ballIndex: i + 1, overNum, ballInOver: ballInOver + 1,
        ballType, isVariation: isVarBall,
        params, machineConfig, matchType, accuracy, confidence,
      });

      if (isVarBall) {
        varTypeHistory.push(ballType);
        if (varTypeHistory.length > 2) varTypeHistory.shift();
      }

      ballInOver++;
      if (ballInOver >= 6 && i < totalBalls - 1) {
        overNum++; ballInOver = 0; oversSinceHeavy++;
        const next = this._planOver(rng, randomLevel, spinLevel, oversSinceHeavy, varTypeHistory);
        overVarSlots = next.overVarSlots;
        overVarTypes = next.overVarTypes;
        if (Object.values(overVarTypes).includes('opp_turn_heavy')) oversSinceHeavy = 0;
      }
    }

    return {
      sessionId, seed: sessionSeed, isRandom: true, randomLevel, isAllRandom,
      handedness, xBounds,
      totalBalls, overs: Math.ceil(totalBalls / 6), balls,
    };
  }

  // ═══════════════════════════════════════════════════════════════════════════
  //  RANDOMISATION – PRIVATE METHODS
  // ═══════════════════════════════════════════════════════════════════════════

  _createRNG(seed) {
    let s = seed >>> 0;
    const rng = {
      next() { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; },
      int(a, b) { return a + Math.floor(rng.next() * (b - a + 1)); },
      float(a, b) { return a + rng.next() * (b - a); },
      pick(arr) { return arr[rng.int(0, arr.length - 1)]; },
      shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = rng.int(0, i);[a[i], a[j]] = [a[j], a[i]]; } return a; },
      sign() { return rng.next() < 0.5 ? 1 : -1; },  // ★ always fresh random sign
    };
    return rng;
  }

  _snapSpeed(speed) {
    return this.SUPPORTED_SPEEDS.reduce(
      (p, c) => Math.abs(c - speed) < Math.abs(p - speed) ? c : p);
  }

  // ── Over planner (unchanged) ──────────────────────────────────────────────
  _pickAllRandomType(rng, level, history) {
    const pools = {
      1: ['length_shift', 'straight_ball'],
      2: ['length_and_line', 'straight_and_line', 'length_spin_swap'],
      3: ['length_line_heavy', 'straight_and_line', 'opp_turn_light',
        'opp_turn_heavy_swing', 'swing_change', 'spin_intensity_shift'],
    };
    const pool = pools[level] ?? pools[1];
    const fresh = pool.filter(t => !history.slice(-2).includes(t));
    return rng.pick(fresh.length ? fresh : pool);
  }

  _planOver(rng, level, baseSpin, oversSinceHeavy, varTypeHistory) {
    const varCount = level === 1 ? rng.int(1, 2) : level === 2 ? 2 : rng.int(2, 3);

    const candidates = rng.shuffle([1, 2, 3, 4, 5]);
    const slots = [];
    for (const c of candidates) {
      if (slots.length >= varCount) break;
      if (slots.some(s => Math.abs(s - c) === 1)) continue;
      slots.push(c);
    }
    const finalSlots = slots.length >= varCount
      ? slots.sort((a, b) => a - b)
      : [1, 3, 5].slice(0, varCount);

    const types = {};

    if (level === 1) {
      const l1Pool = ['length_shift', 'straight_ball'];
      finalSlots.forEach((slot, idx) => {
        const avoid = idx > 0 ? [types[finalSlots[idx - 1]]] : varTypeHistory.slice(-1);
        const fresh = l1Pool.filter(t => !avoid.includes(t));
        types[slot] = rng.pick(fresh.length ? fresh : l1Pool);
      });
    }

    if (level === 2) {
      const l2Pool = ['length_and_line', 'straight_and_line', 'length_spin_swap'];
      const v2Fresh = l2Pool.filter(t => !varTypeHistory.slice(-2).includes(t));
      types[finalSlots[0]] = rng.pick(v2Fresh.length ? v2Fresh : l2Pool);
      const remaining = l2Pool.filter(t => t !== types[finalSlots[0]]);
      types[finalSlots[1]] = rng.pick(remaining);
    }

    if (level === 3) {
      types[finalSlots[0]] = 'length_line_heavy';
      const v3v2Pool = ['straight_and_line', 'opp_turn_light'];
      const v3v2Fresh = v3v2Pool.filter(t => !varTypeHistory.slice(-2).includes(t));
      types[finalSlots[1]] = rng.pick(v3v2Fresh.length ? v3v2Fresh : v3v2Pool);
      if (finalSlots[2] !== undefined) {
        types[finalSlots[2]] = oversSinceHeavy >= 2
          ? 'opp_turn_heavy_swing'
          : this._pickNonRepeat(rng, ['swing_change', 'spin_intensity_shift'], varTypeHistory);
      }
    }

    return { overVarSlots: finalSlots, overVarTypes: types };
  }

  _pickNonRepeat(rng, options, history) {
    const fresh = options.filter(t => !history.slice(-2).includes(t));
    return rng.pick(fresh.length ? fresh : options);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  //  _buildBallParams
  //
  //  ★ X DRIFT IS SYMMETRIC:
  //    - lineDelta.min/max are MAGNITUDES (always positive in calibration)
  //    - rng.sign() picks a fresh + or − for every X shift independently
  //    - The result:  x = base.x  ±  random_magnitude
  //    - Higher level → wider magnitude range → larger deflection left or right
  //
  //  Y drift also uses rng.sign() (unchanged behaviour, just explicit now).
  //  All other logic (speed drift, spin, swing) unchanged.
  // ═══════════════════════════════════════════════════════════════════════════
  _buildBallParams(ballType, base, rng, level) {
    let { speed, x, y, swing, spin } = { ...base };

    // ── Speed drift — every variation ball ────────────────────────────────
    const dr = this._getCalRange('speedDrift', speed, level) ?? { min: 5, max: 7 };
    const amt = rng.float(dr.min, dr.max) * rng.sign();
    speed = this._snapSpeed(Math.max(60, speed + amt));

    const X = this.calibration.X_UNITS_PER_CM;
    const Y = this.calibration.Y_UNITS_PER_CM;
    const ld = this._getCalRange('lengthDelta', speed, level) ?? { min: 15, max: 25 };
    const li = this._getCalRange('lineDelta', speed, level);  // null = no line shift

    // ★ Always fresh random sign for each axis independently
    const ySign = rng.sign();   // length direction: shorter or fuller
    const xSign = rng.sign();   // line direction: LEFT or RIGHT of default

    switch (ballType) {

      // ── Level 1 ─────────────────────────────────────────────────────────
      case 'length_shift':
        // Y shifts, X shifts if L1 has lineDelta (currently has it — symmetric)
        y += rng.float(ld.min, ld.max) * Y * ySign;
        if (li) x += rng.float(li.min, li.max) * X * xSign;
        break;

      case 'straight_ball':
        // Spin → 0, small Y drift, optional symmetric X
        spin = 0;
        y += rng.float(ld.min * 0.5, ld.max * 0.5) * Y * ySign;
        if (li) x += rng.float(li.min, li.max) * X * xSign;
        break;

      // ── Level 2 ─────────────────────────────────────────────────────────
      case 'length_and_line':
        y += rng.float(ld.min, ld.max) * Y * ySign;
        x += rng.float(li.min, li.max) * X * xSign;   // symmetric ±
        break;

      case 'straight_and_line':
        spin = 0;
        x += rng.float(li.min, li.max) * X * xSign;   // symmetric ±
        y += rng.float(ld.min * 0.5, ld.max * 0.5) * Y * ySign;
        break;

      case 'length_spin_swap':
        y += rng.float(ld.min, ld.max) * Y * ySign;
        if (li) x += rng.float(li.min, li.max) * X * xSign;
        spin = base.spin > 0
          ? Math.max(1, base.spin + (rng.next() < 0.5 ? -1 : 1))
          : base.spin < 0
            ? Math.min(-1, base.spin + (rng.next() < 0.5 ? 1 : -1))
            : 0;
        break;

      // ── Level 3 ─────────────────────────────────────────────────────────
      case 'length_line_heavy':
        y += rng.float(ld.min, ld.max) * Y * ySign;
        x += rng.float(li.min, li.max) * X * xSign;   // symmetric ±
        break;

      case 'opp_turn_light':
        spin = -(Math.min(Math.abs(base.spin), 1));
        x += rng.float(li.min, li.max) * X * xSign;   // symmetric ±
        y += rng.float(ld.min * 0.4, ld.max * 0.4) * Y * ySign;
        break;

      case 'opp_turn_heavy_swing': {
        const spd = this.calibration.spinDelta ?? { min: 1, max: 2 };
        const spAmt = rng.int(spd.min, spd.max);
        spin = base.spin >= 0
          ? -Math.min(5, Math.abs(base.spin) + spAmt)
          : Math.min(5, Math.abs(base.spin) + spAmt);
        const sd = this.calibration.swingDelta ?? { min: 1, max: 2 };
        const swD = rng.int(sd.min, sd.max);
        swing = base.swing >= 0
          ? Math.min(5, base.swing + swD)
          : Math.max(-5, base.swing - swD);
        x += rng.float(li.min, li.max) * X * xSign;   // symmetric ±
        y += rng.float(ld.min * 0.5, ld.max * 0.5) * Y * ySign;
        break;
      }

      case 'swing_change': {
        const sd = this.calibration.swingDelta;
        const swD = rng.float(sd.min, sd.max);
        swing = base.swing >= 0
          ? Math.min(5, base.swing + Math.round(swD) + 1)
          : Math.max(-5, base.swing - Math.round(swD) - 1);
        y += rng.float(ld.min, ld.max) * Y * ySign;
        x += rng.float(li.min, li.max) * X * xSign;   // symmetric ±
        break;
      }

      case 'spin_intensity_shift': {
        y += rng.float(ld.min, ld.max) * Y * ySign;
        x += rng.float(li.min, li.max) * X * xSign;
        const spd3 = this.calibration.spinDelta ?? { min: 1, max: 2 };
        const spAmt3 = rng.int(spd3.min, spd3.max) * rng.sign();
        spin = base.spin > 0
          ? Math.max(1, Math.min(5, base.spin + spAmt3))
          : base.spin < 0
            ? Math.max(-5, Math.min(-1, base.spin + spAmt3))
            : 0;
        break;
      }

      default:
        break;
    }

    return {
      speed: Math.round(speed),
      x: Math.round(x * 10) / 10,
      y: Math.round(y * 10) / 10,
      swing,
      spin,
    };
  }

  // ═══════════════════════════════════════════════════════════════════════════
  //  _applyMachineValueDrift
  //
  //  Now accepts `ballSpeed` so it can resolve speed-specific drift ranges.
  //  All other behaviour unchanged (gap enforcement, safety clamps, tracker).
  // ═══════════════════════════════════════════════════════════════════════════
  _applyMachineValueDrift(settings, rng, level, ballSpeed) {
    const last = this._lastVarValues;
    const out = { ...settings };

    const driftField = (baseVal, range, lastVal, safeMin, safeMax) => {
      if (!range) return baseVal;
      const shift = rng.float(range.min, range.max);
      let sign = rng.sign();
      let newVal = baseVal + sign * shift;
      // Non-repetition: flip sign if too close to last variation ball's value
      if (lastVal !== null && Math.abs(newVal - lastVal) < (range.minGap ?? 0)) {
        sign = -sign;
        newVal = baseVal + sign * shift;
      }
      return Math.round(Math.max(safeMin, Math.min(safeMax, newVal)));
    };

    const PAN_MIN = this.safety.pan.min, PAN_MAX = this.safety.pan.max;
    const tltLim = this.pitchingLimits.tilt[ballSpeed] ?? this.safety.tilt;
    const TLT_MIN = tltLim.min, TLT_MAX = tltLim.max;
    const LRT_MIN = this.safety.leftRightTilt.min, LRT_MAX = this.safety.leftRightTilt.max;
    // Resolve speed-specific (or default) drift ranges
    const tltR = this._getCalRange('tiltDrift', ballSpeed, level);
    // Left/Right tilt is set only by the spin level (exactly ±100 per level from the dataset):
    // no random L/R drift, for any ball. leftTiltDrift/rightTiltDrift calibration is ignored.
    const ltrR = null;
    const rtrR = null;

    if (tltR) {
      out.tilt = driftField(settings.tilt, tltR, last.tilt, TLT_MIN, TLT_MAX);
      out.tiltActual = out.tilt;
    }
    if (ltrR) {
      out.leftTilt = driftField(settings.leftTilt, ltrR, last.leftTilt, LRT_MIN, LRT_MAX);
      out.leftTiltActual = out.leftTilt;
    }
    if (rtrR) {
      out.rightTilt = driftField(settings.rightTilt, rtrR, last.rightTilt, LRT_MIN, LRT_MAX);
      out.rightTiltActual = out.rightTilt;
    }

    this._lastVarValues = {
      speed: ballSpeed,
      tilt: out.tilt,
      leftTilt: out.leftTilt,
      rightTilt: out.rightTilt,
      leftRPM: out.leftRPM,
      rightRPM: out.rightRPM,
    };

    return out;
  }

  // ═══════════════════════════════════════════════════════════════════════════
  //  ALL ORIGINAL INTERNALS BELOW — UNCHANGED
  // ═══════════════════════════════════════════════════════════════════════════

  async _validateAndLoad(speed, x, y, swingLevel, spinLevel) {
    if (!Number.isFinite(speed) || !Number.isFinite(x) || !Number.isFinite(y) ||
      !Number.isFinite(swingLevel) || !Number.isFinite(spinLevel))
      return { error: 'Invalid input parameters' };
    y = Math.max(5, Math.min(90,y));
    if (x < 0 || x > 300)
      return { error: 'Coordinates out of bounds (X: 0–300, Y: 5–90)' };
    if (swingLevel < -5 || swingLevel > 5 || spinLevel < -5 || spinLevel > 5)
      return { error: 'swingLevel and spinLevel must be -5 to +5' };
    try { await this.ensureDataLoaded(); } catch (e) { return { error: `Failed to load data: ${e.message}` }; }
    if (!this.jsonData.rpm_map?.[String(speed)])
      return { error: `Speed ${speed} km/h not in dataset. Supported: ${this.SUPPORTED_SPEEDS.join(', ')}` };
    return { ok: true };
  }

  async getMachineConfig(speed, x, y, swingLevel, spinLevel) {
    if (!Number.isFinite(speed) || !Number.isFinite(x) || !Number.isFinite(y) ||
      !Number.isFinite(swingLevel) || !Number.isFinite(spinLevel))
      return { error: 'Invalid input parameters' };
    y = Math.max(5, Math.min(90,y));
    if (x < 0 || x > 300) return { error: 'Coordinates out of bounds' };
    if (swingLevel < -5 || swingLevel > 5 || spinLevel < -5 || spinLevel > 5) return { error: 'Levels out of bounds' };
    try { await this.ensureDataLoaded(); } catch (e) { return { error: `Failed to load data: ${e.message}` }; }
    const speedStr = String(speed);
    if (!this.jsonData.rpm_map?.[speedStr])
      return { error: `Speed ${speed} not supported. Available: ${this.SUPPORTED_SPEEDS.join(', ')}` };

    const fc = this.jsonData.generation_metadata.formula;
    const centre = this.jsonData.centre_baselines[speedStr];
    const gp = this._getSpeedGroup(speed);
    const absSwing = Math.abs(swingLevel);
    const absSpin = Math.abs(spinLevel);
    const sSign = Math.sign(swingLevel);
    const pSign = Math.sign(spinLevel);

    // Pan: piecewise-linear from X, plus group alignment and swing/spin
    const swingPan = absSwing > 0 ? (gp.swing_pan?.[absSwing] ?? 0) : 0;
    const spinPan  = absSpin  > 0 ? (gp.spin_pan?.[absSpin]   ?? 0) : 0;
    const pan = this.clampRange('pan', Math.round(
      centre.Pan + this._panDeltaForX(x, fc) + (gp.pan_offset ?? 0)
      - sSign * swingPan + pSign * spinPan
    ));

    // Tilt: region-based anchor lookup — nearest Y anchor value, no other tilt added
    const tilt = this.clampTiltForSpeed(
      Math.round(this._tiltForY(y, speed)), speed
    );

    // LR tilt: region-based anchor lookup for neutral, shifted by spin
    const neutralLR = this._lrTiltForY(y, speed) + (gp.lr_tilt_offset ?? 0);
    const spinLR = absSpin > 0 ? (gp.spin_lr_tilt?.[absSpin] ?? 0) : 0;
    const leftTilt  = Math.round(this.clampLRTilt(neutralLR + pSign * spinLR));
    const rightTilt = Math.round(this.clampLRTilt(neutralLR - pSign * spinLR));

    // RPM: use next speed's RPM as base for swing deliveries to maintain actual speed
    const baseRpm = swingLevel !== 0 ? this._nextSpeedRpm(speed) : parseFloat(this.jsonData.rpm_map[speedStr]);
    const swingRpm   = swingLevel * (fc.swing_rpm_per_level ?? 20);
    const spinBoost  = spinLevel !== 0 ? (fc.spin_rpm_boost  ?? 10) : 0;
    const swingDeduct= swingLevel !== 0 ? (fc.swing_rpm_deduct ?? -10) : 0;
    const speedTweak = absSwing > 0 ? (gp.swing_speed_tweak?.[absSwing] ?? 0) : 0;
    const leftRPM  = Math.max(150, Math.min(700, Math.round(baseRpm + swingRpm  + spinBoost + swingDeduct + speedTweak)));
    const rightRPM = swingLevel === 0 ? leftRPM
                   : Math.max(150, Math.min(700, Math.round(baseRpm - swingRpm + spinBoost + swingDeduct + speedTweak)));

    return {
      speed, swingLevel, spinLevel, coordinates: { x, y },
      machineSettings: { pan, panActual: pan, tilt, tiltActual: tilt, leftTilt, leftTiltActual: leftTilt, rightTilt, rightTiltActual: rightTilt, leftRPM, rightRPM },
      matchType: 'computed', accuracy: 100, confidence: 100,
    };
  }

  _panDeltaForX(x, fc) {
    const a = fc.pan_anchors;
    const xc = Math.max(10, Math.min(290, x));
    if (xc <= 150) return a['10'] + (a['150'] - a['10']) / 140 * (xc - 10);
    return a['150'] + (a['290'] - a['150']) / 140 * (xc - 150);
  }

  _interpolateAnchor(anchors, y) {
    if (y <= anchors[0][0]) return anchors[0][1];
    if (y >= anchors[anchors.length - 1][0]) return anchors[anchors.length - 1][1];
    for (let i = 0; i < anchors.length - 1; i++) {
      const [y0, t0] = anchors[i];
      const [y1, t1] = anchors[i + 1];
      if (y >= y0 && y <= y1) {
        return t0 + (t1 - t0) * (y - y0) / (y1 - y0);
      }
    }
    return anchors[anchors.length - 1][1];
  }

  _tiltForY(y, speed) {
    const anchors = this.jsonData.tilt_anchors?.[String(speed)];
    if (!anchors || anchors.length === 0) return 500;
    return this._interpolateAnchor(anchors, y);
  }

  _lrTiltForY(y, speed) {
    const anchors = this.jsonData.lr_tilt_anchors?.[String(speed)];
    if (!anchors || anchors.length === 0) return 500;
    return this._interpolateAnchor(anchors, y);
  }

  _getSpeedGroup(speed) {
    const sg = this.jsonData?.speed_groups;
    if (!sg) return {};
    for (const g of Object.values(sg)) {
      if (g.speeds && g.speeds.includes(speed)) return g;
    }
    return {};
  }

  _nextSpeedRpm(speed) {
    const idx = this.SUPPORTED_SPEEDS.indexOf(speed);
    const nextIdx = Math.min(idx + 1, this.SUPPORTED_SPEEDS.length - 1);
    return parseFloat(this.jsonData.rpm_map[String(this.SUPPORTED_SPEEDS[nextIdx])]);
  }

  round1(n) { return Math.round(n * 10) / 10; }
  clampRange(key, v) { const r = this.safety[key]; return Math.max(r.min, Math.min(r.max, v)); }
  clampLRTilt(v) { const r = this.safety.leftRightTilt; return Math.max(r.min, Math.min(r.max, v)); }
  clampTiltForSpeed(tilt, speed) {
    const lim = this.pitchingLimits.tilt[speed] ?? this.safety.tilt;
    return Math.max(lim.min, Math.min(lim.max, tilt));
  }
  clampLRTiltForSpeed(lrTilt, currentTilt, speed) {
    const tl = this.pitchingLimits.tilt[speed] ?? this.safety.tilt;
    const lr = this.pitchingLimits.lrTilt[speed];
    if (!lr) return this.clampLRTilt(lrTilt);
    const atCeiling = currentTilt >= tl.max;
    const lrMax = atCeiling ? lr.min : lr.max;
    const clamped = Math.max(lr.min, Math.min(lrMax, lrTilt));
    return Math.max(this.safety.leftRightTilt.min, Math.min(this.safety.leftRightTilt.max, clamped));
  }

  _syncLimitsFromJson(data) {
    if (data.tilt_limits) {
      this.pitchingLimits.tilt = {};
      for (const [k, v] of Object.entries(data.tilt_limits))
        this.pitchingLimits.tilt[parseInt(k)] = v;
    }
    if (data.lr_tilt_limits) {
      this.pitchingLimits.lrTilt = {};
      for (const [k, v] of Object.entries(data.lr_tilt_limits))
        this.pitchingLimits.lrTilt[parseInt(k)] = v;
    }
  }

  async loadJsonData() {
    if (this.loadingPromise) return this.loadingPromise;
    const myVersion = ++this._loadVersion;
    this.loadingPromise = new Promise(async (resolve, reject) => {
      try {
        const r = await fetch('bowling_data.json');
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        if (myVersion !== this._loadVersion) return;
        this.jsonData = await r.json();
        this._syncLimitsFromJson(this.jsonData);
        this.isDataLoaded = true;
        resolve(this.jsonData);
      } catch (e) { if (myVersion === this._loadVersion) { this.isDataLoaded = false; reject(e); } }
    });
    return this.loadingPromise;
  }

  async loadFromUrl(url) {
    const myVersion = ++this._loadVersion;
    this.jsonData = null;
    this.isDataLoaded = false;
    this.loadingPromise = null;
    this.loadingPromise = new Promise(async (resolve, reject) => {
      try {
        const r = await fetch(url);
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        if (myVersion !== this._loadVersion) return;
        this.jsonData = await r.json();
        this._syncLimitsFromJson(this.jsonData);
        this.isDataLoaded = true;
        resolve(this.jsonData);
      } catch (e) { if (myVersion === this._loadVersion) { this.isDataLoaded = false; reject(e); } }
    });
    return this.loadingPromise;
  }

  async ensureDataLoaded() { if (this.isDataLoaded) return this.jsonData; return await this.loadJsonData(); }

  async preload() { await this.ensureDataLoaded(); return true; }
}