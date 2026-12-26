import pygame
from pygame.math import Vector3

PATTERN_TO_MOVES = {
    "Solved": "",
    "Checkerboard": "U2 D2 F2 B2 L2 R2",
    "Cube in a Cube": "F L F U' R U F2 L2 U' L' B D' B' L2 U",
    "Cube in a Cube in a Cube": "U' L' U' F' R2 B' R F U B2 U B' L U' F U R F'",
    "Superflip": "U R2 F B R B2 R U2 L B2 R U' D' R2 F R' L B2 U2 F2",
    "Anaconda": "L U B' U' R L' B R' F B' D R D' F'",
    "Python": "F2 R' B' U R' L F' L F' B D' R B L2",
    "Cross": "U F B' L2 U2 L2 F' B U2 L2 U",
    "Six Spots": "U D' R L' F B' U D'",
}

MOVE_TO_NORMALS = {
    "U": (0, 1, 0),
    "D": (0, -1, 0),
    "L": (-1, 0, 0),
    "R": (1, 0, 0),
    "F": (0, 0, 1),
    "B": (0, 0, -1)
}

NORMAL_TO_COLOR = {
    (0, 1, 0): "W",
    (0, 0, 1): "G",
    (1, 0, 0): "R",
    (0, 0, -1): "B",
    (-1, 0, 0): "O",
    (0, -1, 0): "Y"
}

COLOR_TO_RGB = {
    "W": (252, 252, 250),
    "Y": (255, 224, 18),
    "B": (14, 108, 235),
    "G": (18, 198, 96),
    "R": (235, 36, 52),
    "O": (255, 106, 14),
    "C": (18, 18, 22)
}

FACE_AXES = {
    "U": 0, "D": 0,
    "L": 1, "R": 1,
    "F": 2, "B": 2
}

TWIST_KEYS = {
    pygame.K_u: "U",
    pygame.K_d: "D",
    pygame.K_l: "L",
    pygame.K_r: "R",
    pygame.K_f: "F",
    pygame.K_b: "B"
}

CORNERS = [(x, y, z) for y in (1, -1) for x, z in [(1, 1), (-1, 1), (-1, -1), (1, -1)]]
EDGES = [(x, y, z) for y in (1, -1) for x, z in [(1, 0), (0, 1), (-1, 0), (0, -1)]] + \
        [(x, 0, z) for x, z in [(1, 1), (-1, 1), (-1, -1), (1, -1)]]

CORNER_ORIENTS = ["URF", "UFL", "ULB", "UBR", "DFR", "DLF", "DBL", "DRB"]
CORNER_NORMALS_SET = [[MOVE_TO_NORMALS[orient] for orient in orient_set] for orient_set in CORNER_ORIENTS]
CORNER_COLORS_SET = [frozenset([NORMAL_TO_COLOR[corner_normal] for corner_normal in corner_normals]) for corner_normals in CORNER_NORMALS_SET]

EDGE_ORIENTS = ["UR", "UF", "UL", "UB", "DR", "DF", "DL", "DB", "FR", "FL", "BL", "BR"]
EDGE_NORMALS_SET = [[MOVE_TO_NORMALS[orient] for orient in orient_set] for orient_set in EDGE_ORIENTS]
EDGE_COLORS_SET = [frozenset([NORMAL_TO_COLOR[edge_normal] for edge_normal in edge_normals]) for edge_normals in EDGE_NORMALS_SET]

MODIFIERS = ["", "'", "2"]
BASE_MOVE_SET = ["U", "D", "L", "R", "F", "B"]

ALL_MOVES = [base_move + modif for base_move in BASE_MOVE_SET for modif in MODIFIERS]
PHASE2_MOVES = ["U", "U'", "U2", "D", "D'", "D2", "R2", "L2", "F2", "B2"]

FULL_MOVE_SET = [(base_move, modif) for base_move in BASE_MOVE_SET for modif in MODIFIERS]
NORMALS = [(0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (1, 0, 0), (0, -1, 0)]

FAST_DURATION = 0.20
SLOW_DURATION = 0.35

PANEL_BG_COLOR = (234, 240, 248)
CUBE_BG_COLOR = (226, 232, 240)
DIVIDER_COLOR = (188, 198, 212)
DEEP_GREY = (10, 10, 10)

LIGHT_SOURCE = Vector3(0, 0, 6)