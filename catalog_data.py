# catalog_data.py

CMH_TO_CFM = 1 / 1.69901
PA_TO_MMWC = 1 / 9.80665

CATALOG = {
    "KRUGER CCE Series (Cabinet Inline)": {
        "CCE 140 4P-1 1SY": {
            "speeds": {"High Speed": (641, 157, 1450, 61)},
            "power": "112 W", "phase": "1Ph / 220V / 50Hz", "duct": "198 x 111 mm (Outlet)"
        },
        "CCE 160 4P-1 1SY": {
            "speeds": {"High Speed": (914, 258, 1400, 52)},
            "power": "148 W", "phase": "1Ph / 220V / 50Hz", "duct": "204 x 204 mm (Outlet)"
        },
        "CCE 7-7 4P-1 1SY": {
            "speeds": {"High Speed": (1577, 318, 1300, 52)},
            "power": "255 W", "phase": "1Ph / 220V / 50Hz", "duct": "263 x 232 mm (Outlet)"
        },
        "CCE 8-8 4P-1 1SY": {
            "speeds": {"High Speed": (1613, 437, 1300, 50)},
            "power": "328 W", "phase": "1Ph / 220V / 50Hz", "duct": "291 x 260 mm (Outlet)"
        },
        "CCE 9-7T 4P-1 3SY": {
            "speeds": {
                "High Speed": (1879, 513, 1200, 51),
                "Mid Speed":  (1620, 470, 1150, 50),
                "Low Speed":  (1350, 440, 1100, 48)
            },
            "power": "560/500/430 W", "phase": "1Ph / 220V / 50Hz", "duct": "236 x 266 mm (Outlet)"
        },
        "CCE 9-7 4P-1 3SY": {
            "speeds": {
                "High Speed": (2084, 568, 1200, 47),
                "Mid Speed":  (1800, 515, 1150, 46),
                "Low Speed":  (1550, 460, 1100, 45)
            },
            "power": "590/500/430 W", "phase": "1Ph / 220V / 50Hz", "duct": "236 x 266 mm (Outlet)"
        },
        "CCE 9-9T 4P-1 3SY": {
            "speeds": {
                "High Speed": (2426, 556, 1300, 56),
                "Mid Speed":  (1850, 520, 1100, 52),
                "Low Speed":  (1400, 480, 800, 48)
            },
            "power": "780/520/360 W", "phase": "1Ph / 220V / 50Hz", "duct": "302 x 266 mm (Outlet)"
        },
        "CCE 9-9 4P-1 3SY": {
            "speeds": {
                "High Speed": (2574, 522, 1300, 51),
                "Mid Speed":  (1950, 495, 1100, 48),
                "Low Speed":  (1450, 460, 800, 45)
            },
            "power": "800/520/360 W", "phase": "1Ph / 220V / 50Hz", "duct": "302 x 266 mm (Outlet)"
        },
        "CCE 10-8 4P-1 3SY": {
            "speeds": {
                "High Speed": (3639, 740, 1300, 59),
                "Mid Speed":  (3200, 680, 1250, 57),
                "Low Speed":  (2850, 610, 1150, 55)
            },
            "power": "1370/1120/940 W", "phase": "1Ph / 220V / 50Hz", "duct": "269 x 293 mm (Outlet)"
        },
        "CCE 10-10 4P-1 3SY": {
            "speeds": {
                "High Speed": (3857, 752, 1300, 59),
                "Mid Speed":  (3450, 685, 1250, 57),
                "Low Speed":  (3000, 615, 1150, 55)
            },
            "power": "1420/1100/950 W", "phase": "1Ph / 220V / 50Hz", "duct": "335 x 293 mm (Outlet)"
        },
        "CCE 12-9 6P-1 3SY": {
            "speeds": {
                "High Speed": (4547, 427, 940, 59),
                "Mid Speed":  (3000, 395, 820, 55),
                "Low Speed":  (2200, 355, 620, 51)
            },
            "power": "1150/700/450 W", "phase": "1Ph / 220V / 50Hz", "duct": "313 x 345 mm (Outlet)"
        },
        "CCE 12-12 6P-1 3SY": {
            "speeds": {
                "High Speed": (5200, 455, 940, 62),
                "Mid Speed":  (3400, 420, 820, 58),
                "Low Speed":  (2400, 375, 620, 54)
            },
            "power": "1220/700/450 W", "phase": "1Ph / 220V / 50Hz", "duct": "399 x 345 mm (Outlet)"
        },
        "CCE 15-11 6P-3 1S (50Hz)": {
            "speeds": {"High Speed": (9770, 570, 950, 65)},
            "power": "3563 W", "phase": "3Ph / 380V / 50Hz", "duct": "377 x 408 mm (Outlet)"
        },
        "CCE 15-15 6P-3 1S (50Hz)": {
            "speeds": {"High Speed": (11490, 577, 950, 68)},
            "power": "3987 W", "phase": "3Ph / 380V / 50Hz", "duct": "475 x 408 mm (Outlet)"
        },
        "CCE 18-13 6P-3 1S (50Hz)": {
            "speeds": {"High Speed": (16463, 710, 960, 71)},
            "power": "7953 W", "phase": "3Ph / 380V / 50Hz", "duct": "434 x 482 mm (Outlet)"
        },
        "CCE 18-18 6P-3 1S (50Hz)": {
            "speeds": {"High Speed": (18645, 745, 960, 71)},
            "power": "8511 W", "phase": "3Ph / 380V / 50Hz", "duct": "561 x 482 mm (Outlet)"
        },
    },
    "ASTBERG Ceiling Cassette / Mounted Fans": {
        "ASP-1001 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (170, 120, 1400, 32)},
            "power": "25 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "ASP-1002 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (200, 150, 1450, 32)},
            "power": "28 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "ASP-1010 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (200, 170, 1500, 31)},
            "power": "30 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "ASE-1003 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (200, 150, 1450, 29)},
            "power": "26 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "ASE-1501 / 1502 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (270, 170, 1450, 34)},
            "power": "45 W", "phase": "1Ph / 220V / 50Hz", "duct": "6 inch (150 mm)"
        },
        "ASE-1503 (Ceiling Heavy Duty)": {
            "speeds": {"High Speed": (300, 180, 1500, 34)},
            "power": "48 W", "phase": "1Ph / 220V / 50Hz", "duct": "6 inch (150 mm)"
        },
        "ASP-5050 (Multi-Point Ceiling Cassette)": {
            "speeds": {"High Speed": (200, 170, 1500, 31)},
            "power": "30 W", "phase": "1Ph / 220V / 50Hz", "duct": "100 mm Main + 75 mm Aux"
        },
        "APT10-21S (Ceiling Cassette)": {
            "speeds": {"High Speed": (150, 100, 1350, 33)},
            "power": "25 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "APT10-24SL (Ceiling Cassette)": {
            "speeds": {"High Speed": (200, 110, 1400, 35)},
            "power": "30 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "APT15-27SL (Ceiling Cassette)": {
            "speeds": {"High Speed": (300, 120, 1400, 33)},
            "power": "45 W", "phase": "1Ph / 220V / 50Hz", "duct": "6 inch (150 mm)"
        },
        "ASL-1005 (Ceiling Cassette + LED)": {
            "speeds": {"High Speed": (200, 140, 1400, 33)},
            "power": "30 W Fan + 15 W LED", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        }
    },
    "ASTBERG AF Series (Mixed Flow Inline)": {
        "AF-100": {
            "speeds": {"High Speed": (198, 156, 2200, 31), "Low Speed": (165, 130, 1850, 26)},
            "power": "26/23 W", "phase": "1Ph / 220V / 50Hz", "duct": "4 inch (100 mm)"
        },
        "AF-125": {
            "speeds": {"High Speed": (284, 159, 2250, 31), "Low Speed": (248, 132, 1850, 26)},
            "power": "33/28 W", "phase": "1Ph / 220V / 50Hz", "duct": "5 inch (125 mm)"
        },
        "AF-150": {
            "speeds": {"High Speed": (530, 300, 2550, 33), "Low Speed": (410, 240, 1850, 29)},
            "power": "54/44 W", "phase": "1Ph / 220V / 50Hz", "duct": "6 inch (150 mm)"
        },
        "AF-200": {
            "speeds": {"High Speed": (840, 352, 2450, 63), "Low Speed": (690, 274, 1950, 55)},
            "power": "128/123 W", "phase": "1Ph / 220V / 50Hz", "duct": "8 inch (200 mm)"
        },
        "AF-250": {
            "speeds": {"High Speed": (1405, 488, 2450, 66), "Low Speed": (1064, 381, 1850, 58)},
            "power": "225/165 W", "phase": "1Ph / 220V / 50Hz", "duct": "10 inch (250 mm)"
        },
        "AF-315": {
            "speeds": {"High Speed": (2206, 693, 2350, 69), "Low Speed": (1750, 547, 1650, 61)},
            "power": "390/275 W", "phase": "1Ph / 220V / 50Hz", "duct": "12 inch (315 mm)"
        }
    }
}
