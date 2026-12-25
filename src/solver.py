import gc
import pickle
from itertools import product
from constants import *
from helpers import *
from math import factorial

MOVE_CYCLES = {}

class CubeState:
    def __init__ (self, cp = None, co = None, ep = None, eo = None):
        self.cp = cp[:] if cp else list(range(8))
        self.co = co[:] if co else [0] * 8
        self.ep = ep[:] if ep else list(range(12))
        self.eo = eo[:] if eo else [0] * 12
    
    def get_integers (self):
        co_int = sum(self.co[i] * (3 ** (6-i)) for i in range(7))
        eo_int = sum(self.eo[i] * (2 ** (10-i)) for i in range(11))
        cp_int = sum(
            len([1 for j in range(i) if self.cp[j] > self.cp[i]]) * factorial(i)
            for i in range(1, 8)
        )
        ep_int = sum(
            len([1 for j in range(i) if self.ep[j] > self.ep[i]]) * factorial(i)
            for i in range(1, 12)
        )

        return cp_int, co_int, ep_int, eo_int

def load (reload = False):
    if reload:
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

def get_soln_moves(state):
    print(state.cp, state.ep, state.get_integers())
    return ["U"]