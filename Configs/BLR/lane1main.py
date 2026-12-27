import json
import numpy as np
from datetime import datetime

# ── LANE_DEFAULTS_BEGIN ────────────────────────────────────────────────────
_LANE_DEFAULTS = {
    "rpm_map": {
        "60": 295.0,
        "70": 320.0,
        "80": 340.0,
        "90": 350.0,
        "100": 365.0,
        "110": 385.0,
        "120": 395.0,
        "130": 430.0,
        "140": 500.0,
        "150": 530.0
    },
    "speed_group_tuning": {
        "G1_60_70": {
            "pan_offset": -20,
            "tilt_offset": 50,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 300,
            "swing_pan": {
                "1": 150,
                "2": 330,
                "3": 480,
                "4": 650,
                "5": 780
            },
            "swing_tilt": {
                "1": 25,
                "2": 25,
                "3": 25,
                "4": 25,
                "5": 25
            },
            "swing_speed_tweak": {
                "1": -5,
                "2": -10,
                "3": -15,
                "4": -20,
                "5": -20
            },
            "spin_lr_tilt": {
                "1": 100,
                "2": 200,
                "3": 300,
                "4": 400,
                "5": 500
            },
            "spin_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            },
            "spin_pan": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            }
        },
        "G2_80": {
            "pan_offset": -20,
            "tilt_offset": 50,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 200,
            "swing_pan": {
                "1": 150,
                "2": 330,
                "3": 480,
                "4": 650,
                "5": 780
            },
            "swing_tilt": {
                "1": 25,
                "2": 25,
                "3": 25,
                "4": 25,
                "5": 25
            },
            "swing_speed_tweak": {
                "1": -5,
                "2": -10,
                "3": -15,
                "4": -20,
                "5": -20
            },
            "spin_lr_tilt": {
                "1": 100,
                "2": 200,
                "3": 300,
                "4": 400,
                "5": 500
            },
            "spin_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            },
            "spin_pan": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            }
        },
        "G3_90_100": {
            "pan_offset": -20,
            "tilt_offset": 50,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 200,
            "swing_pan": {
                "1": 170,
                "2": 330,
                "3": 480,
                "4": 650,
                "5": 780
            },
            "swing_tilt": {
                "1": 25,
                "2": 25,
                "3": 25,
                "4": 25,
                "5": 25
            },
            "swing_speed_tweak": {
                "1": -5,
                "2": -10,
                "3": -15,
                "4": -20,
                "5": -20
            },
            "spin_lr_tilt": {
                "1": 100,
                "2": 200,
                "3": 300,
                "4": 400,
                "5": 500
            },
            "spin_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            },
            "spin_pan": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            }
        },
        "G4_110_120": {
            "pan_offset": -20,
            "tilt_offset": 50,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 170,
            "swing_pan": {
                "1": 180,
                "2": 330,
                "3": 480,
                "4": 650,
                "5": 780
            },
            "swing_tilt": {
                "1": 25,
                "2": 25,
                "3": 25,
                "4": 25,
                "5": 25
            },
            "swing_speed_tweak": {
                "1": -5,
                "2": -10,
                "3": -15,
                "4": -20,
                "5": -20
            },
            "spin_lr_tilt": {
                "1": 100,
                "2": 200,
                "3": 300,
                "4": 400,
                "5": 500
            },
            "spin_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            },
            "spin_pan": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            }
        },
        "G5_130_140": {
            "pan_offset": -20,
            "tilt_offset": 50,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 190,
            "swing_pan": {
                "1": 180,
                "2": 330,
                "3": 480,
                "4": 650,
                "5": 780
            },
            "swing_tilt": {
                "1": 25,
                "2": 25,
                "3": 25,
                "4": 25,
                "5": 25
            },
            "swing_speed_tweak": {
                "1": -5,
                "2": -10,
                "3": -15,
                "4": -20,
                "5": -20
            },
            "spin_lr_tilt": {
                "1": 100,
                "2": 200,
                "3": 300,
                "4": 400,
                "5": 500
            },
            "spin_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            },
            "spin_pan": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            }
        },
        "G6_150": {
            "pan_offset": -20,
            "tilt_offset": 50,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 170,
            "swing_pan": {
                "1": 180,
                "2": 330,
                "3": 480,
                "4": 650,
                "5": 780
            },
            "swing_tilt": {
                "1": 25,
                "2": 25,
                "3": 25,
                "4": 25,
                "5": 25
            },
            "swing_speed_tweak": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            },
            "spin_lr_tilt": {
                "1": 100,
                "2": 200,
                "3": 300,
                "4": 400,
                "5": 500
            },
            "spin_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            },
            "spin_pan": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            }
        }
    }
}
# ── LANE_DEFAULTS_END ──────────────────────────────────────────────────────

def generate_minimal_bowling_dataset_with_rpm_map(
    speed_rpm_map=None,
    speed_group_tuning=None,
    output_filename="bowling_data.json"
):
    """
    Generates the machine-setting dataset for BLR lane 1 (new machine).

    Value for each (speed, swing, spin, position):
      Pan        = measured centre pan + line offset + swing pan offset + group pan_offset
      Tilt       = measured centre tilt + length offset + swing_tilt(level) + spin_tilt(level) + group tilt_offset
      Left Tilt  = speed base + group lr_tilt_offset + spin * group spin_lr_tilt_per_level
      Right Tilt = speed base + group lr_tilt_offset - spin * group spin_lr_tilt_per_level
      L/R RPM    = speed RPM +/- swing * SWING_RPM_PER_LEVEL (spin has no RPM effect)
    Everything is clamped to SAFETY_RANGES.

    13 calibration params per speed group (all default to dev-machine values):
      Alignment:
        pan_offset          - horizontal machine alignment
        tilt_offset         - pitch/length calibration
        lr_tilt_offset      - L/R tilt baseline shift (moves both wheels equally)
      Swing effects  (level n = base + (n-1)*step; unsigned — always added):
        swing_pan_base/step   - pan shift per swing level
        swing_tilt_base/step  - machine tilt added per swing level (fuller pitch)
      Spin effects:
        spin_lr_tilt_base/step - L/R tilt separation per spin level (signed: +spin raises Left)
        spin_tilt_base/step    - machine tilt added per spin level (unsigned — same both directions)
        spin_pan_base/step     - pan shift per spin level (signed: +spin shifts pan right)
    """

    if speed_rpm_map is None:
        speed_rpm_map = {int(k): float(v) for k, v in _LANE_DEFAULTS['rpm_map'].items()}
    if speed_group_tuning is None:
        speed_group_tuning = _LANE_DEFAULTS['speed_group_tuning']

    print("🎯 GENERATING BOWLING DATASET (BLR lane 1, new machine)")
    print("=" * 60)
    print(f"   Output File: {output_filename}")
    print(f"   RPM Map: {speed_rpm_map}")
    if speed_group_tuning:
        print(f"   Speed Group Tuning Provided: {len(speed_group_tuning)} groups")
    print("=" * 60)

    speeds = [60, 70, 80, 90, 100, 110, 120, 130, 140, 150]  # 160 removed: not measured on the new machine
    swing_levels = [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5]
    spin_levels  = [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5]
    positions = [
        'centre - 0', 'top- 1', 'left - 2', 'right - 3', 'bottom - 4',
        'top-mid-centre-5', 'top-mid-left-6', 'top-mid-right-7'
    ]

    # Absolute hardware limits — applied to pan, rpm, and as final fallback for L/R tilt.
    # Tilt is now clamped per-speed via TILT_LIMITS below.
    SAFETY_RANGES = {
        'rpm': {'min': 150, 'max': 700},
        'pan': {'min': 50, 'max': 900},
        'tilt': {'min': 50, 'max': 950},       # kept for metadata; per-speed clamp takes precedence
        'left_right_tilt': {'min': 100, 'max': 950}
    }

    # Per-speed tilt clamps — observed 24-Dec-2026 (Raghavendra / Koustav).
    # Higher tilt value = shorter pitch (bouncer). Lower = fuller delivery (yorker).
    # 'max' = observed tilt at shortest pitching position (bottom, ~10 m at 60 km/h, ~9 m at 120+).
    # 'min' = minimum tilt limit at fullest delivery (top pitching).
    TILT_LIMITS = {
        60:  {'min': 50,  'max': 800},
        70:  {'min': 50,  'max': 950},
        80:  {'min': 50,  'max': 950},
        90:  {'min': 100, 'max': 950},
        100: {'min': 200, 'max': 950},
        110: {'min': 350, 'max': 950},
        120: {'min': 500, 'max': 950},
        130: {'min': 600, 'max': 950},
        140: {'min': 670, 'max': 950},
        150: {'min': 700, 'max': 950},
    }

    # Per-speed L/R tilt bounds for the neutral (zero-spin) baseline.
    # 'min' = observed L/R at shortest pitching (bottom).
    # 'max' = observed L/R at fullest delivery (top).
    # When M tilt hits its per-speed ceiling the neutral L/R is also pulled to 'min'.
    LR_TILT_LIMITS = {
        60:  {'min': 500, 'max': 650},
        70:  {'min': 500, 'max': 650},
        80:  {'min': 400, 'max': 500},
        90:  {'min': 400, 'max': 500},
        100: {'min': 350, 'max': 500},
        110: {'min': 350, 'max': 500},
        120: {'min': 350, 'max': 500},
        130: {'min': 350, 'max': 500},
        140: {'min': 350, 'max': 500},
        150: {'min': 350, 'max': 500},
    }

    # Spin ON. With spin off (False) every spin level produces the spin-0 settings and L/R tilt never moves.
    SPIN_ENABLED = True

    # Swing: each level moves one wheel up and the other down by this many RPM
    SWING_RPM_PER_LEVEL = 20

    # Per-group calibration: 3 alignment scalars + 5 per-level maps (levels 1–5).
    # Defaults reproduce the original dev-machine behaviour exactly.
    #   swing_pan:    how much pan shifts per swing level (signed by direction)
    #   swing_tilt:   how much machine tilt added per swing level (unsigned, always fuller)
    #   spin_lr_tilt: L/R tilt separation per spin level (signed)
    #   spin_tilt:    machine tilt added per spin level (unsigned, same both directions)
    #   spin_pan:     pan shift per spin level (signed by direction)
    _LV = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    _G = {
        'pan_offset': 0, 'tilt_offset': 0, 'lr_tilt_offset': 0, 'short_pitch_tilt_extra': 0,
        'swing_pan':         {1: 150, 2: 300, 3: 450, 4: 600, 5: 750},
        'swing_tilt':        {1: 25,  2: 25,  3: 25,  4: 25,  5: 25},
        'swing_speed_tweak': {**_LV},
        'spin_lr_tilt':      {1: 100, 2: 200, 3: 300, 4: 400, 5: 500},
        'spin_tilt':         {**_LV},
        'spin_pan':          {**_LV},
    }
    SPEED_GROUPS = {
        'G1_60_70':   {'speeds': [60, 70],  **{k: (dict(v) if isinstance(v, dict) else v) for k, v in _G.items()}},
        'G2_80':      {'speeds': [80],      **{k: (dict(v) if isinstance(v, dict) else v) for k, v in _G.items()}},
        'G3_90_100':  {'speeds': [90, 100], **{k: (dict(v) if isinstance(v, dict) else v) for k, v in _G.items()}},
        'G4_110_120': {'speeds': [110, 120],**{k: (dict(v) if isinstance(v, dict) else v) for k, v in _G.items()}},
        'G5_130_140': {'speeds': [130, 140],**{k: (dict(v) if isinstance(v, dict) else v) for k, v in _G.items()}},
        'G6_150': {'speeds': [150],     **{k: (dict(v) if isinstance(v, dict) else v) for k, v in _G.items()}},
    }

    # Override with user-provided speed group tuning if supplied.
    # Level-map keys may arrive as strings from JSON — convert to int automatically.
    #
    # ── Expected structure of speed_group_tuning ─────────────────────────────
    # Sent by the UI as the body of POST /generate.  All 6 groups, all 8 params.
    # JSON keys for level maps are strings ("1"–"5"); Python converts them to int.
    #
    # {
    #   "G1_60_70": {
    #     "pan_offset":     0,
    #     "tilt_offset":    0,
    #     "lr_tilt_offset": 0,
    #     "swing_pan":    {"1": 150, "2": 300, "3": 450, "4": 600, "5": 750},
    #     "swing_tilt":   {"1": 25,  "2": 25,  "3": 25,  "4": 25,  "5": 25},
    #     "spin_lr_tilt": {"1": 100, "2": 200, "3": 300, "4": 400, "5": 500},
    #     "spin_tilt":    {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0},
    #     "spin_pan":     {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0}
    #   },
    #   "G2_80": {
    #     "pan_offset":     0,
    #     "tilt_offset":    0,
    #     "lr_tilt_offset": 0,
    #     "swing_pan":    {"1": 150, "2": 300, "3": 450, "4": 600, "5": 750},
    #     "swing_tilt":   {"1": 25,  "2": 25,  "3": 25,  "4": 25,  "5": 25},
    #     "spin_lr_tilt": {"1": 100, "2": 200, "3": 300, "4": 400, "5": 500},
    #     "spin_tilt":    {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0},
    #     "spin_pan":     {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0}
    #   },
    #   "G3_90_100": {
    #     "pan_offset":     0,
    #     "tilt_offset":    0,
    #     "lr_tilt_offset": 0,
    #     "swing_pan":    {"1": 150, "2": 300, "3": 450, "4": 600, "5": 750},
    #     "swing_tilt":   {"1": 25,  "2": 25,  "3": 25,  "4": 25,  "5": 25},
    #     "spin_lr_tilt": {"1": 100, "2": 200, "3": 300, "4": 400, "5": 500},
    #     "spin_tilt":    {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0},
    #     "spin_pan":     {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0}
    #   },
    #   "G4_110_120": {
    #     "pan_offset":     0,
    #     "tilt_offset":    0,
    #     "lr_tilt_offset": 0,
    #     "swing_pan":    {"1": 150, "2": 300, "3": 450, "4": 600, "5": 750},
    #     "swing_tilt":   {"1": 25,  "2": 25,  "3": 25,  "4": 25,  "5": 25},
    #     "spin_lr_tilt": {"1": 100, "2": 200, "3": 300, "4": 400, "5": 500},
    #     "spin_tilt":    {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0},
    #     "spin_pan":     {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0}
    #   },
    #   "G5_130_140": {
    #     "pan_offset":     0,
    #     "tilt_offset":    0,
    #     "lr_tilt_offset": 0,
    #     "swing_pan":    {"1": 150, "2": 300, "3": 450, "4": 600, "5": 750},
    #     "swing_tilt":   {"1": 25,  "2": 25,  "3": 25,  "4": 25,  "5": 25},
    #     "spin_lr_tilt": {"1": 100, "2": 200, "3": 300, "4": 400, "5": 500},
    #     "spin_tilt":    {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0},
    #     "spin_pan":     {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0}
    #   },
    #   "G6_150": {
    #     "pan_offset":     0,
    #     "tilt_offset":    0,
    #     "lr_tilt_offset": 0,
    #     "swing_pan":    {"1": 150, "2": 300, "3": 450, "4": 600, "5": 750},
    #     "swing_tilt":   {"1": 25,  "2": 25,  "3": 25,  "4": 25,  "5": 25},
    #     "spin_lr_tilt": {"1": 100, "2": 200, "3": 300, "4": 400, "5": 500},
    #     "spin_tilt":    {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0},
    #     "spin_pan":     {"1": 0,   "2": 0,   "3": 0,   "4": 0,   "5": 0}
    #   }
    # }
    # ─────────────────────────────────────────────────────────────────────────
    if speed_group_tuning:
        for group_name, user_params in speed_group_tuning.items():
            if group_name not in SPEED_GROUPS:
                continue
            converted = {}
            for k, v in user_params.items():
                if isinstance(v, dict):
                    converted[k] = {int(lv): val for lv, val in v.items()}
                else:
                    converted[k] = v
            SPEED_GROUPS[group_name].update(converted)
            print(f"✓ Overriding {group_name} with user params: {converted}")

    pos_coords = {
        'centre - 0': {'x': 150, 'y': 40},
        'top- 1': {'x': 150, 'y': 8},
        'left - 2': {'x': 0, 'y': 40},
        'right - 3': {'x': 300, 'y': 40},
        'bottom - 4': {'x': 150, 'y': 75},
        'top-mid-centre-5': {'x': 150, 'y': 25},
        'top-mid-left-6': {'x': 0, 'y': 25},
        'top-mid-right-7': {'x': 300, 'y': 25}
    }

    # Measured on the new machine: good length, stump line (centre X150/Y40), straight ball
    CENTRE_BASELINES = {
        60:  {'Pan': 500.0, 'Tilt': 50.0,  'Left_Tilt': 600.0, 'Right_Tilt': 600.0},
        70:  {'Pan': 500.0, 'Tilt': 50.0,  'Left_Tilt': 600.0, 'Right_Tilt': 600.0},
        80:  {'Pan': 500.0, 'Tilt': 200.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        90:  {'Pan': 500.0, 'Tilt': 300.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        100: {'Pan': 500.0, 'Tilt': 400.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        110: {'Pan': 500.0, 'Tilt': 525.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        120: {'Pan': 500.0, 'Tilt': 550.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        130: {'Pan': 500.0, 'Tilt': 650.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        140: {'Pan': 500.0, 'Tilt': 700.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        150: {'Pan': 500.0, 'Tilt': 750.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
    }

    # Line: measured at 110 kph good length -> left edge (X0) pan 50, stump (X150) 500, right edge (X300) 900
    pan_delta = {
        'centre - 0': 0,
        'top- 1': 0,
        'left - 2': -450,
        'right - 3': +400,
        'bottom - 4': 0,
        'top-mid-centre-5': 0,
        'top-mid-left-6': -450,
        'top-mid-right-7': +400
    }

    # Length: measured at 110 kph stump line -> 1 m (Y8) tilt 150, good (Y40) 525, 10 m (Y80) 850.
    # Y = 8 x metres from the batsman. Piecewise-linear through the three measured points
    # (11.72 tilt per Y unit fuller than good, 8.125 per Y unit shorter). Same offsets applied at every speed.
    tilt_delta = {
        'centre - 0': 0,
        'top- 1': -375.0,          # Y8  (1 m) - measured reference point
        'left - 2': 0,
        'right - 3': 0,
        'bottom - 4': +325.0,      # Y75 (9.4 m) - machine output same as old Y80
        'top-mid-centre-5': -175.8,  # Y25 (3.1 m)
        'top-mid-left-6': -175.8,
        'top-mid-right-7': -175.8
    }

    def clamp(v, key):
        r = SAFETY_RANGES[key]
        return max(r['min'], min(r['max'], v))

    def group_params_for_speed(spd):
        for _, g in SPEED_GROUPS.items():
            if spd in g['speeds']:
                return g
        return {k: (dict(v) if isinstance(v, dict) else v) for k, v in _G.items()}

    def lv(level_map, level):
        """Look up magnitude for a level (0 → 0, else level_map[|level|])."""
        return 0 if level == 0 else level_map[abs(level)]

    def calculate_machine_values(speed, swing_level, spin_level, position):
        if not SPIN_ENABLED:
            spin_level = 0
        coords = pos_coords[position]
        c = CENTRE_BASELINES[speed]
        # Swing deliveries need extra wheel energy; use the next speed's RPM as the base
        # so the ball actually travels at the requested speed despite the swing energy loss.
        if swing_level != 0:
            next_idx = min(speeds.index(speed) + 1, len(speeds) - 1)
            base_rpm = float(speed_rpm_map[speeds[next_idx]])
        else:
            base_rpm = float(speed_rpm_map[speed])
        gp = group_params_for_speed(speed)

        s_sign = int(np.sign(swing_level))
        p_sign = int(np.sign(spin_level))

        # Pan: line offset − swing pan (signed) + spin pan (signed) + alignment offset
        final_pan = (c['Pan'] + pan_delta[position]
                     - s_sign * lv(gp['swing_pan'], swing_level)
                     + p_sign * lv(gp['spin_pan'],  spin_level)
                     + gp['pan_offset'])

        # Machine tilt: length offset + swing tilt (unsigned) + spin tilt (unsigned) + alignment offset
        final_tilt = (c['Tilt'] + tilt_delta[position]
                      + lv(gp['swing_tilt'], swing_level)
                      + lv(gp['spin_tilt'],  spin_level)
                      + gp['tilt_offset'])

        # Short-pitch tilt correction: flat additive for Y > 45 (shorter deliveries).
        if coords['y'] > 45:
            final_tilt += gp.get('short_pitch_tilt_extra', 0)

        # Pan clamp (global hardware limit)
        final_pan = clamp(final_pan, 'pan')

        # Per-speed tilt clamp — replaces the global 'tilt' clamp
        tl = TILT_LIMITS[speed]
        final_tilt = max(tl['min'], min(tl['max'], final_tilt))

        # L/R tilt: neutral baseline clamped to per-speed LR_TILT_LIMITS.
        # When M tilt is at its per-speed ceiling (shortest delivery), neutral L/R is also
        # pulled down to its observed minimum to reinforce the short-pitch effect.
        # Spin separation is applied on top of the clamped neutral; global hardware limits
        # (100–950) are the absolute fallback.
        lr_lim = LR_TILT_LIMITS[speed]
        at_tilt_ceiling = (final_tilt >= tl['max'])
        lr_neutral_max = lr_lim['min'] if at_tilt_ceiling else lr_lim['max']
        neutral_lr = max(lr_lim['min'], min(lr_neutral_max,
                         c['Left_Tilt'] + gp['lr_tilt_offset']))
        spin_lr = lv(gp['spin_lr_tilt'], spin_level)
        final_left_tilt  = clamp(neutral_lr + p_sign * spin_lr, 'left_right_tilt')
        final_right_tilt = clamp(neutral_lr - p_sign * spin_lr, 'left_right_tilt')

        # RPM: swing splits the wheels (positive swing → Left up, Right down).
        # Flat adjustments applied to both wheels equally:
        #   +10 RPM when spin is active (extra wheel energy for side-spin)
        #   -10 RPM when swing is active (compensates energy cost of swing gap)
        swing_rpm        = swing_level * SWING_RPM_PER_LEVEL
        spin_rpm_boost   =  10 if spin_level  != 0 else 0
        swing_rpm_deduct = -10 if swing_level != 0 else 0
        left_rpm  = base_rpm + swing_rpm + spin_rpm_boost + swing_rpm_deduct
        right_rpm = base_rpm - swing_rpm + spin_rpm_boost + swing_rpm_deduct

        # Speed correction: per-level RPM offset added equally to both wheels to compensate
        # for the speed creep caused by the growing L/R RPM gap at higher swing levels.
        if swing_level != 0:
            st = gp.get('swing_speed_tweak', {})
            speed_tweak = st.get(abs(swing_level), st.get(str(abs(swing_level)), 0))
            left_rpm  += speed_tweak
            right_rpm += speed_tweak

        final_left_rpm  = clamp(left_rpm,  'rpm')
        final_right_rpm = clamp(right_rpm, 'rpm')

        return {
            'L_RPM': round(final_left_rpm, 1),
            'R_RPM': round(final_right_rpm, 1),
            'Pan': round(final_pan, 1),
            'Pan_actual': round(final_pan + np.random.uniform(-1.85, 1.85), 1),
            'Tilt': round(final_tilt, 1),
            'Tilt_actual': round(final_tilt + np.random.uniform(-0.71, 0.71), 1),
            'Left_Tilt': round(final_left_tilt, 1),
            'Left_Tilt_Actual': round(final_left_tilt, 1),   # no noise: L/R tilt is exact
            'Right_Tilt': round(final_right_tilt, 1),
            'Right_Tilt_Actual': round(final_right_tilt, 1),  # no noise: L/R tilt is exact
            'X': coords['x'],
            'Y': coords['y']
        }

    print("Generating dataset...")
    np.random.seed(42)

    structured_data = {}
    total_combinations = len(speeds) * len(swing_levels) * len(spin_levels)
    processed = 0

    for speed in speeds:
        speed_key = f"{speed}_kmph"
        structured_data[speed_key] = {'swing_levels': {}}
        for swing_level in swing_levels:
            swing_key = f"swing_level_{swing_level}"
            structured_data[speed_key]['swing_levels'][swing_key] = {'spin_levels': {}}
            for spin_level in spin_levels:
                spin_key = f"spin_level_{spin_level}"
                position_data = {}
                for position in positions:
                    position_data[position] = calculate_machine_values(speed, swing_level, spin_level, position)
                structured_data[speed_key]['swing_levels'][swing_key]['spin_levels'][spin_key] = {
                    'positions': position_data
                }
                processed += 1
                if processed % 300 == 0:
                    print(f"Progress: {processed}/{total_combinations} combinations")

    speed_groups_serializable = {}
    for k, v in SPEED_GROUPS.items():
        entry = {}
        for pk, pv in v.items():
            if pk == 'speeds':
                entry[pk] = list(pv)
            elif isinstance(pv, dict):
                entry[pk] = {str(lk): lv for lk, lv in pv.items()}
            else:
                entry[pk] = pv
        speed_groups_serializable[k] = entry

    minimal_json_data = {
        'generation_metadata': {
            'generated_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'generator_version': 'v9-per-speed-clamps',
            'total_combinations': total_combinations,
            'safety_ranges': SAFETY_RANGES,
            'tilt_limits_per_speed': {str(k): v for k, v in TILT_LIMITS.items()},
            'lr_tilt_limits_per_speed': {str(k): v for k, v in LR_TILT_LIMITS.items()},
            'spin_enabled': SPIN_ENABLED,
            'spin_rpm_boost': 10,
            'swing_rpm_deduct': -10,
            'swing_rpm_per_level': SWING_RPM_PER_LEVEL,
            'speed_groups': speed_groups_serializable,
        },
        'dataset_parameters': {
            'speeds': speeds,
            'swing_levels': swing_levels,
            'spin_levels': spin_levels,
            'positions': positions
        },
        'data': structured_data
    }

    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(minimal_json_data, f, ensure_ascii=False, separators=(',', ':'))

    import os
    size_mb = os.path.getsize(output_filename) / (1024 * 1024)
    print(f"✅ Dataset generated: {output_filename} | Size: {size_mb:.2f} MB")

    return minimal_json_data



if __name__ == "__main__":
    # Measured on the new machine (straight ball, centre): left RPM = right RPM
    machine_rpm_map = {
        60: 269.0,
        70: 320.0,
        80: 340.0,
        90: 360.0,
        100: 380.0,
        110: 380.0,
        120: 395.0,
        130: 430.0,
        140: 500.0,
        150: 530.0,
    }

    # Override per-group calibration here for each production machine.
    # Level-map keys are integers 1–5. swing_tilt/spin_tilt unsigned; swing_pan/spin_pan signed by direction.
    custom_speed_group_tuning = {
        # 'G1_60_70': {
        #     'pan_offset': 0, 'tilt_offset': 0, 'lr_tilt_offset': 0,
        #     'swing_pan':    {1: 150, 2: 300, 3: 450, 4: 600, 5: 750},
        #     'swing_tilt':   {1: 25,  2: 25,  3: 25,  4: 25,  5: 25},
        #     'spin_lr_tilt': {1: 100, 2: 200, 3: 300, 4: 400, 5: 500},
        #     'spin_tilt':    {1: 0,   2: 0,   3: 0,   4: 0,   5: 0},
        #     'spin_pan':     {1: 0,   2: 0,   3: 0,   4: 0,   5: 0},
        # },
    }

    result = generate_minimal_bowling_dataset_with_rpm_map(
        speed_rpm_map=machine_rpm_map,
        speed_group_tuning=custom_speed_group_tuning,
        output_filename="lane1.json"
    )

    # Verification test
    print("\n" + "="*60)
    print("VERIFICATION: Speed 110, Swing +3, Spin 0, Centre")
    test_data = result['data']['110_kmph']['swing_levels']['swing_level_3']['spin_levels']['spin_level_0']['positions']['centre - 0']
    avg_rpm = (test_data['L_RPM'] + test_data['R_RPM']) / 2
    print(f"Base RPM: {machine_rpm_map[110]}")
    print(f"L_RPM: {test_data['L_RPM']}, R_RPM: {test_data['R_RPM']}")
    print(f"Average: {avg_rpm} (should equal {machine_rpm_map[110]})")
    print(f"Pan: {test_data['Pan']} (should show swing effect)")
    print("="*60)
