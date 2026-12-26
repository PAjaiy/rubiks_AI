import pickle
from pathlib import Path

from math import factorial
from itertools import combinations
from collections import deque

from constants import *
from helpers import *

MOVE_CYCLES = {}
TABLE_FILE = Path(__file__).with_name("tables.dat")
TABLES = {}

UD_SLICE_COMBINATIONS = list(combinations(range(12), 4))
UD_SLICE_TO_INT = {
    positions: i
    for i, positions in enumerate(UD_SLICE_COMBINATIONS)
}

get_co_int = lambda co: sum(co[i] * (3 ** (6-i)) for i in range(7))
get_eo_int = lambda eo: sum(eo[i] * (2 ** (10-i)) for i in range(11))
get_cp_int = lambda cp: sum(
    len([1 for j in range(i) if cp[j] > cp[i]]) * factorial(i)
    for i in range(1, 8)
)
get_ep_int = lambda ep: sum(
    len([1 for j in range(i) if ep[j] > ep[i]]) * factorial(i)
    for i in range(1, 12)
)

class CubeState:
    def __init__ (self, cp = None, co = None, ep = None, eo = None):
        self.cp = cp[:] if cp else list(range(8))
        self.co = co[:] if co else [0] * 8
        self.ep = ep[:] if ep else list(range(12))
        self.eo = eo[:] if eo else [0] * 12

def get_co(coord):
    co = [0] * 8
    for i in range(6, -1, -1):
        coord, co[i] = divmod(coord, 3)

    co[7] = -sum(co) % 3
    return co

def get_eo(coord):
    eo = [0] * 12
    for i in range(10, -1, -1):
        coord, eo[i] = divmod(coord, 2)

    eo[11] = -sum(eo) % 2
    return eo

def get_cp(coord):
    remaining = list(range(8))
    cp = [0] * 8

    digits = [0] * 8
    for i in range(7, 0, -1):
        digits[i], coord = divmod(coord, factorial(i))

    for i in range(7, 0, -1):
        cp[i] = remaining.pop(-(digits[i] + 1))

    cp[0] = remaining[0]

    return cp

def get_ep(coord):
    remaining = list(range(12))
    ep = [0] * 12

    digits = [0] * 12
    for i in range(11, 0, -1):
        digits[i], coord = divmod(coord, factorial(i))

    for i in range(11, 0, -1):
        ep[i] = remaining.pop(-(digits[i] + 1))

    ep[0] = remaining[0]

    return ep

def load (reload = False):
    global MOVE_CYCLES, TABLES

    if not reload:
        with TABLE_FILE.open("rb") as file:
            saved_data = pickle.load(file)

        MOVE_CYCLES = saved_data["move_cycles"]
        TABLES = saved_data["tables"]
        return
    
    for base_move, modif in FULL_MOVE_SET:
        test_cubies = generate_fresh_cubies()

        face_normal = Vector3(MOVE_TO_NORMALS[base_move])
        norm_axis_idx = find_axis_index(face_normal)
        layer_val = face_normal[norm_axis_idx]

        rot_axis = -face_normal if modif != "'" else face_normal
        iter_count = 1 if modif != "2" else 2
        for _ in range(iter_count): test_cubies = get_new_colors(test_cubies, rot_axis, norm_axis_idx, layer_val)
        conv_state = to_cube_state(test_cubies)
        
        MOVE_CYCLES[base_move + modif] = {
            "corner_orient": conv_state.co[:],
            "edge_orient": conv_state.eo[:],
            "corner_perm": conv_state.cp[:],
            "edge_perm": conv_state.ep[:]
        }
    
    co_table = []
    for coord in range(2187):
        cur_co = get_co(coord)
        cur_coord_dict = {}

        for move in ALL_MOVES:
            move_co = MOVE_CYCLES[move]["corner_orient"]
            move_cp = MOVE_CYCLES[move]["corner_perm"]
            new_co = [(cur_co[move_cp[i]] + move_co[i]) % 3 for i in range(8)]
            cur_coord_dict[move] = get_co_int(new_co)
        
        co_table.append(cur_coord_dict)

    eo_table = []
    for coord in range(2048):
        cur_eo = get_eo(coord)
        cur_coord_dict = {}

        for move in ALL_MOVES:
            move_eo = MOVE_CYCLES[move]["edge_orient"]
            move_ep = MOVE_CYCLES[move]["edge_perm"]
            new_eo = [(cur_eo[move_ep[i]] + move_eo[i]) % 2 for i in range(12)]
            cur_coord_dict[move] = get_eo_int(new_eo)
        
        eo_table.append(cur_coord_dict)
    
    ud_slice_table = []
    for coord in range(495):
        current_positions = set(UD_SLICE_COMBINATIONS[coord])
        cur_coord_dict = {}

        for move in ALL_MOVES:
            move_ep = MOVE_CYCLES[move]["edge_perm"]

            new_positions = tuple(
                i for i in range(12)
                if move_ep[i] in current_positions
            )

            cur_coord_dict[move] = UD_SLICE_TO_INT[new_positions]

        ud_slice_table.append(cur_coord_dict)

    co_slice_prune = [-1] * 2187 * 495
    eo_slice_prune = [-1] * 2048 * 495

    solved_state = (0, UD_SLICE_TO_INT[(8, 9, 10, 11)])
    solved_index = UD_SLICE_TO_INT[(8, 9, 10, 11)]

    queue = deque([solved_state])
    co_slice_prune[solved_index] = 0
    eo_slice_prune[solved_index] = 0

    while queue:
        cur_state = queue.popleft()
        cur_co, cur_ud_slice = cur_state
        cur_index = cur_co * 495 + cur_ud_slice

        for move in ALL_MOVES:
            next_co = co_table[cur_co][move]
            next_ud_slice = ud_slice_table[cur_ud_slice][move]

            next_state = (next_co, next_ud_slice)
            next_index = next_co * 495 + next_ud_slice

            if co_slice_prune[next_index] == -1:
                co_slice_prune[next_index] = co_slice_prune[cur_index] + 1
                queue.append(next_state)

    queue = deque([solved_state])

    while queue:
        cur_state = queue.popleft()
        cur_eo, cur_ud_slice = cur_state
        cur_index = cur_eo * 495 + cur_ud_slice

        for move in ALL_MOVES:
            next_eo = eo_table[cur_eo][move]
            next_ud_slice = ud_slice_table[cur_ud_slice][move]

            next_state = (next_eo, next_ud_slice)
            next_index = next_eo * 495 + next_ud_slice
            
            if eo_slice_prune[next_index] == -1:
                eo_slice_prune[next_index] = eo_slice_prune[cur_index] + 1
                queue.append(next_state)

    TABLES = {
        "co": co_table,
        "eo": eo_table,
        "ud_slice": ud_slice_table,
        "co_slice_prune": co_slice_prune,
        "eo_slice_prune": eo_slice_prune
    }

    with TABLE_FILE.open("wb") as file:
        pickle.dump({
            "move_cycles": MOVE_CYCLES,
            "tables": TABLES
        }, file, protocol=pickle.HIGHEST_PROTOCOL)

def to_cube_state (cubies):
    res_state = CubeState()

    for corner_ind in range(8):
        corner_pos = CORNERS[corner_ind]
        corner_normals = CORNER_NORMALS_SET[corner_ind]
        cubie_stickers = cubies[corner_pos]
        corner_colors = frozenset(cubie_stickers.values())

        res_state.co[corner_ind] = next(
            i for i, corner_normal in enumerate(corner_normals)
            if cubie_stickers[corner_normal] in "WY"
        )

        res_state.cp[corner_ind] = next(
            i for i, colors in enumerate(CORNER_COLORS_SET)
            if colors == corner_colors
        )

    for edge_ind in range(12):
        edge_pos = EDGES[edge_ind]
        edge_normals = EDGE_NORMALS_SET[edge_ind]
        cubie_stickers = cubies[edge_pos]
        edge_colors = frozenset(cubie_stickers.values())

        ref_colors = "WY" if any(
            color in "WY" for color in edge_colors
        ) else "GB"

        res_state.eo[edge_ind] = next(
            i for i, edge_normal in enumerate(edge_normals)
            if cubie_stickers[edge_normal] in ref_colors
        )

        res_state.ep[edge_ind] = next(
            i for i, colors in enumerate(EDGE_COLORS_SET)
            if colors == edge_colors
        )

    return res_state

def apply_move (state, move):
    cycles = MOVE_CYCLES[move]

    move_cp = cycles["corner_perm"]
    move_co = cycles["corner_orient"]
    move_ep = cycles["edge_perm"]
    move_eo = cycles["edge_orient"]

    return CubeState(
        cp = [state.cp[move_cp[i]] for i in range(8)],
        co = [(state.co[move_cp[i]] + move_co[i]) % 3 for i in range(8)],
        ep = [state.ep[move_ep[i]] for i in range(12)],
        eo = [(state.eo[move_ep[i]] + move_eo[i]) % 2 for i in range(12)]
    )

def phase1_dfs (co, eo, ud_slice, bound, depth, prev_face, path):
    co_index = co * 495 + ud_slice
    eo_index = eo * 495 + ud_slice

    max_moves_left = max(
        TABLES["co_slice_prune"][co_index],
        TABLES["eo_slice_prune"][eo_index]
    )

    if max_moves_left == 0: return True
    if depth + max_moves_left > bound: return False

    for move in ALL_MOVES:
        if move[0] == prev_face: continue

        new_co = TABLES["co"][co][move]
        new_eo = TABLES["eo"][eo][move]
        new_ud_slice = TABLES["ud_slice"][ud_slice][move]

        path.append(move)
        if phase1_dfs(
            new_co, new_eo, new_ud_slice, bound, depth + 1,
            move[0], path
        ):
            return True

        path.pop()

    return False

def phase1_search (co, eo, ud_slice):
    path = []

    bound = max(
        TABLES["co_slice_prune"][co * 495 + ud_slice],
        TABLES["eo_slice_prune"][eo * 495 + ud_slice]
    )

    while True:
        if phase1_dfs(co, eo, ud_slice, bound, 0, None, path):
            return path

        bound += 1

def get_soln_moves (state):
    state_coords = {
        "cp": get_cp_int(state.cp),
        "co": get_co_int(state.co),
        "ep": get_ep_int(state.ep),
        "eo": get_eo_int(state.eo)
    }

    ud_slice = UD_SLICE_TO_INT[tuple(i for i in range(12) if state.ep[i] in (8, 9, 10, 11))]
    phase1_path = phase1_search(state_coords["co"], state_coords["eo"], ud_slice)
    return phase1_path