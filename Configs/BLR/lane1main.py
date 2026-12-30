import json
from datetime import datetime

# ── LANE_DEFAULTS_BEGIN ────────────────────────────────────────────────────
_LANE_DEFAULTS = {
    "rpm_map": {
        "60": 295.0,
        "70": 320.0,
        "80": 340.0,
        "90": 350.0,
        "100": 370.0,
        "110": 380.0,
        "120": 395.0,
        "130": 430.0,
        "140": 500.0,
        "150": 530.0
    },
    "speed_group_tuning": {
        "G1_60_70": {
            "pan_offset": 0,
            "tilt_offset": 0,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 0,
            "swing_pan": {
                "1": 350,
                "2": 400,
                "3": 480,
                "4": 480,
                "5": 480
            },
            "swing_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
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
            "pan_offset": 0,
            "tilt_offset": 0,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 0,
            "swing_pan": {
                "1": 350,
                "2": 400,
                "3": 480,
                "4": 480,
                "5": 480
            },
            "swing_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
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
            "pan_offset": 0,
            "tilt_offset": 0,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 0,
            "swing_pan": {
                "1": 350,
                "2": 400,
                "3": 480,
                "4": 480,
                "5": 480
            },
            "swing_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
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
            "pan_offset": -80,
            "tilt_offset": 0,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 0,
            "swing_pan": {
                "1": 350,
                "2": 400,
                "3": 480,
                "4": 480,
                "5": 480
            },
            "swing_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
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
            "pan_offset": -80,
            "tilt_offset": 0,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 0,
            "swing_pan": {
                "1": 350,
                "2": 400,
                "3": 480,
                "4": 480,
                "5": 480
            },
            "swing_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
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
            "pan_offset": -80,
            "tilt_offset": 0,
            "lr_tilt_offset": 0,
            "short_pitch_tilt_extra": 0,
            "swing_pan": {
                "1": 350,
                "2": 400,
                "3": 480,
                "4": 480,
                "5": 480
            },
            "swing_tilt": {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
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
    Outputs the calibration parameters JSON for BLR lane 1 (new machine).

    The JS controller reads these parameters and computes Pan/Tilt/RPM/LR-Tilt
    at runtime using region-based anchor lookup — no interpolation, no formula.

    Design:
      Pan  = centre_pan + pan_delta(x) + pan_offset − swing_sign × swing_pan[level] + spin_sign × spin_pan[level]
      Tilt = nearest-anchor lookup from tilt_anchors[speed] by Y position
      LR   = nearest-anchor lookup from lr_tilt_anchors[speed] by Y position ± spin_lr_tilt[level]
      RPM  = rpm_map[speed] ± swing × swing_rpm_per_level + spin_rpm_boost + swing_rpm_deduct

    pan_delta(x): piecewise linear — x=10 → -420, x=150 → 0, x=290 → +420  (30 pan per 10 x-units)

    Y metre mapping (from batsman stumps):
      1m=5, 2m=12, 3m=20, 4m=32, 5m=40, 6m=52, 7m=60, 8m=70, 9m=80
    """

    if speed_rpm_map is None:
        speed_rpm_map = {int(k): float(v) for k, v in _LANE_DEFAULTS['rpm_map'].items()}
    if speed_group_tuning is None:
        speed_group_tuning = _LANE_DEFAULTS['speed_group_tuning']

    print("GENERATING BOWLING CALIBRATION JSON (BLR lane 1, new machine)")
    print("=" * 60)
    print(f"   Output File: {output_filename}")
    print(f"   RPM Map: {speed_rpm_map}")
    if speed_group_tuning:
        print(f"   Speed Group Tuning Provided: {len(speed_group_tuning)} groups")
    print("=" * 60)

    # Measured anchor points: (Y_value, tilt_value) per distance from batsman stumps.
    # Y metre mapping: 1m=5, 2m=12, 3m=20, 4m=32, 5m=40, 6m=52, 7m=60, 8m=70, 9m=80
    # 60/70 kmph: machine cannot pitch at short distances — topmost available tilt used for blank cells.
    TILT_ANCHORS = {
        60:  [(5, 50),  (12, 50),  (20, 50),  (32, 50),  (40, 50),  (52, 50),  (60, 307), (70, 500), (80, 600)],
        70:  [(5, 50),  (12, 50),  (20, 50),  (32, 85),  (40, 200), (52, 450), (60, 560), (70, 821), (80, 950)],
        80:  [(5, 50),  (12, 75),  (20, 160), (32, 330), (40, 450), (52, 570), (60, 690), (70, 870), (80, 950)],
        90:  [(5, 280), (12, 340), (20, 400), (32, 550), (40, 620), (52, 700), (60, 840), (70, 900), (80, 950)],
        100: [(5, 320), (12, 390), (20, 470), (32, 550), (40, 650), (52, 820), (60, 920), (70, 950), (80, 950)],
        110: [(5, 380), (12, 460), (20, 540), (32, 610), (40, 770), (52, 820), (60, 920), (70, 950), (80, 950)],
        120: [(5, 510), (12, 550), (20, 600), (32, 700), (40, 800), (52, 900), (60, 950), (70, 950), (80, 950)],
        130: [(5, 620), (12, 700), (20, 750), (32, 820), (40, 950), (52, 950), (60, 950), (70, 950), (80, 950)],
        140: [(5, 670), (12, 770), (20, 870), (32, 950), (40, 950), (52, 950), (60, 950), (70, 950), (80, 950)],
        150: [(5, 750), (12, 800), (20, 890), (32, 950), (40, 950), (52, 950), (60, 950), (70, 950), (80, 950)],
    }

    # Measured LR tilt anchors: (Y_value, lr_tilt_value). 500 = neutral (no LR bias).
    LR_TILT_ANCHORS = {
        60:  [(5, 500), (12, 500), (20, 500), (32, 500), (40, 650), (52, 620), (60, 500), (70, 500), (80, 500)],
        70:  [(5, 500), (12, 500), (20, 500), (32, 500), (40, 500), (52, 500), (60, 500), (70, 500), (80, 500)],
        80:  [(5, 500), (12, 500), (20, 500), (32, 500), (40, 500), (52, 500), (60, 500), (70, 500), (80, 500)],
        90:  [(5, 500), (12, 500), (20, 500), (32, 500), (40, 500), (52, 500), (60, 500), (70, 500), (80, 500)],
        100: [(5, 500), (12, 500), (20, 500), (32, 500), (40, 500), (52, 500), (60, 500), (70, 420), (80, 350)],
        110: [(5, 500), (12, 500), (20, 500), (32, 500), (40, 500), (52, 500), (60, 500), (70, 420), (80, 350)],
        120: [(5, 500), (12, 500), (20, 500), (32, 500), (40, 500), (52, 500), (60, 500), (70, 420), (80, 350)],
        130: [(5, 500), (12, 500), (20, 500), (32, 500), (40, 490), (52, 450), (60, 400), (70, 350), (80, 350)],
        140: [(5, 500), (12, 500), (20, 500), (32, 480), (40, 450), (52, 420), (60, 400), (70, 350), (80, 350)],
        150: [(5, 500), (12, 500), (20, 500), (32, 480), (40, 450), (52, 420), (60, 400), (70, 350), (80, 350)],
    }

    # Per-speed tilt clamps derived from anchor data (min/max of each speed's anchor set).
    TILT_LIMITS = {
        60:  {'min': 50,  'max': 600},
        70:  {'min': 50,  'max': 950},
        80:  {'min': 50,  'max': 950},
        90:  {'min': 280, 'max': 950},
        100: {'min': 320, 'max': 950},
        110: {'min': 380, 'max': 950},
        120: {'min': 510, 'max': 950},
        130: {'min': 620, 'max': 950},
        140: {'min': 670, 'max': 950},
        150: {'min': 750, 'max': 950},
    }

    # Per-speed LR tilt range (min/max of each speed's LR anchor set).
    LR_TILT_LIMITS = {
        60:  {'min': 500, 'max': 650},
        70:  {'min': 500, 'max': 500},
        80:  {'min': 500, 'max': 500},
        90:  {'min': 500, 'max': 500},
        100: {'min': 350, 'max': 500},
        110: {'min': 350, 'max': 500},
        120: {'min': 350, 'max': 500},
        130: {'min': 350, 'max': 500},
        140: {'min': 350, 'max': 500},
        150: {'min': 350, 'max': 500},
    }

    # Centre baselines at 5m (Y=40) — straight ball, stump line.
    CENTRE_BASELINES = {
        60:  {'Pan': 500.0, 'Tilt': 50.0,  'Left_Tilt': 650.0, 'Right_Tilt': 650.0},
        70:  {'Pan': 500.0, 'Tilt': 200.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        80:  {'Pan': 500.0, 'Tilt': 450.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        90:  {'Pan': 500.0, 'Tilt': 620.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        100: {'Pan': 500.0, 'Tilt': 650.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        110: {'Pan': 500.0, 'Tilt': 770.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        120: {'Pan': 500.0, 'Tilt': 800.0, 'Left_Tilt': 500.0, 'Right_Tilt': 500.0},
        130: {'Pan': 500.0, 'Tilt': 950.0, 'Left_Tilt': 490.0, 'Right_Tilt': 490.0},
        140: {'Pan': 500.0, 'Tilt': 950.0, 'Left_Tilt': 450.0, 'Right_Tilt': 450.0},
        150: {'Pan': 500.0, 'Tilt': 950.0, 'Left_Tilt': 450.0, 'Right_Tilt': 450.0},
    }

    _LV = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    _G = {
        'pan_offset': 0, 'tilt_offset': 0, 'lr_tilt_offset': 0,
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
        'G6_150':     {'speeds': [150],     **{k: (dict(v) if isinstance(v, dict) else v) for k, v in _G.items()}},
    }

    if speed_group_tuning:
        for group_name, user_params in speed_group_tuning.items():
            if group_name not in SPEED_GROUPS:
                continue
            converted = {}
            for k, v in user_params.items():
                if k == 'short_pitch_tilt_extra':
                    continue  # legacy field, unused in parametric formula
                if isinstance(v, dict):
                    converted[k] = {int(lv): val for lv, val in v.items()}
                else:
                    converted[k] = v
            SPEED_GROUPS[group_name].update(converted)
            print(f"✓ Overriding {group_name}: {converted}")

    # Serialize speed groups (level map keys as strings for JSON)
    speed_groups_out = {}
    for name, g in SPEED_GROUPS.items():
        entry = {}
        for k, v in g.items():
            if k == 'speeds':
                entry[k] = list(v)
            elif isinstance(v, dict):
                entry[k] = {str(lk): lv for lk, lv in v.items()}
            else:
                entry[k] = v
        speed_groups_out[name] = entry

    calibration_json = {
        'generation_metadata': {
            'generated_timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'generator_version': 'v13-anchor',
            'formula': {
                'swing_rpm_per_level': 15,
                'spin_rpm_boost': 10,
                'swing_rpm_deduct': -10,
                'pan_anchors': {'10': -420, '150': 0, '290': 420},
                'y_metre_map': {'1': 5, '2': 12, '3': 20, '4': 32, '5': 40, '6': 52, '7': 60, '8': 70, '9': 80},
            },
        },
        'rpm_map': {str(k): float(v) for k, v in speed_rpm_map.items()},
        'centre_baselines': {str(k): v for k, v in CENTRE_BASELINES.items()},
        'tilt_limits': {str(k): v for k, v in TILT_LIMITS.items()},
        'lr_tilt_limits': {str(k): v for k, v in LR_TILT_LIMITS.items()},
        'tilt_anchors': {str(k): [[y, t] for y, t in v] for k, v in TILT_ANCHORS.items()},
        'lr_tilt_anchors': {str(k): [[y, lr] for y, lr in v] for k, v in LR_TILT_ANCHORS.items()},
        'speed_groups': speed_groups_out,
    }

    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(calibration_json, f, ensure_ascii=False, indent=2)

    import os
    size_kb = os.path.getsize(output_filename) / 1024
    print(f"✅ Calibration JSON generated: {output_filename} | Size: {size_kb:.1f} KB")

    return calibration_json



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

    # Verification: show tilt and LR tilt at each metre anchor for each speed.
    def interpolate_anchor(anchors, y):
        if y <= anchors[0][0]:
            return anchors[0][1]
        if y >= anchors[-1][0]:
            return anchors[-1][1]
        for i in range(len(anchors) - 1):
            y0, t0 = anchors[i]
            y1, t1 = anchors[i + 1]
            if y0 <= y <= y1:
                return round(t0 + (t1 - t0) * (y - y0) / (y1 - y0))

    print("\n" + "="*72)
    print("VERIFICATION: Tilt at each metre distance (anchor lookup)")
    print(f"{'Speed':>5}  {'1m':>5}  {'2m':>5}  {'3m':>5}  {'4m':>5}  {'5m':>5}  {'6m':>5}  {'7m':>5}  {'8m':>5}  {'9m':>5}")
    Y_METRES = [8, 12, 20, 32, 40, 52, 60, 70, 80]
    for s in [60, 70, 80, 90, 100, 110, 120, 130, 140, 150]:
        anchors = result['tilt_anchors'][str(s)]
        vals = [interpolate_anchor(anchors, y) for y in Y_METRES]
        print(f"  {s:3}  " + "  ".join(f"{v:5}" for v in vals))
    print("-"*72)
    print("VERIFICATION: LR Tilt at each metre distance")
    print(f"{'Speed':>5}  {'1m':>5}  {'2m':>5}  {'3m':>5}  {'4m':>5}  {'5m':>5}  {'6m':>5}  {'7m':>5}  {'8m':>5}  {'9m':>5}")
    for s in [60, 70, 80, 90, 100, 110, 120, 130, 140, 150]:
        anchors = result['lr_tilt_anchors'][str(s)]
        vals = [interpolate_anchor(anchors, y) for y in Y_METRES]
        print(f"  {s:3}  " + "  ".join(f"{v:5}" for v in vals))
    print("="*72)
