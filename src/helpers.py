from itertools import product
from constants import *
import random

def correct_color(camera, color, normal, pos):
    normal_vector = Vector3(normal)
    cam_normal = camera.to_camera(normal_vector)
    light_dir = (LIGHT_SOURCE - camera.to_camera(Vector3(pos) + 0.5 * normal_vector)).normalize()
    facing = max(0.0, cam_normal.dot(light_dir))
    brightness = 0.8 + 0.2 * facing
    return tuple(min(255, int(c * brightness)) for c in color)

def on_segment(x1, y1, x2, y2, x, y):
    c = (x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)
    if c != 0: return False
    return (min(x1, x2) <= x <= max(x1, x2) and min(y1, y2) <= y <= max(y1, y2))

def inside_polygon(pt, poly):
    px, py = pt
    n = len(poly)
    inside = 0

    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i+1)%n]

        if on_segment(x1, y1, x2, y2, px, py): return 1
        inside ^= ((y1 > py) != (y2 > py) and px < x1 + (x2 - x1) * (py - y1) / (y2 - y1))

    return inside

def generate_fresh_cubies():
    return {
        pos : {
            normal : color for normal, color in NORMAL_TO_COLOR.items()
            if sum(p * n for p, n in zip(pos, normal)) > 0
        } 
        for pos in product((-1, 0, 1), repeat=3) 
        if any(pos)
    }

def get_new_colors (cubies, norm_axis, norm_axis_idx, layer_val):
    def rotate(v):
        r = Vector3(v).rotate(90, norm_axis)
        return (round(r.x), round(r.y), round(r.z))

    new_cubies = {}
    for pos, normal_to_color in cubies.items():
        if pos[norm_axis_idx] != layer_val: new_cubies[pos] = normal_to_color
        else: new_cubies[rotate(pos)] = {rotate(normal): color for normal, color in normal_to_color.items()}

    return new_cubies

def find_axis_index(normal):
    for axis_idx in range(3):
        if normal[axis_idx] != 0: return axis_idx

def generate_scramble (length = 20):
    scramble = []
    prev_face, prev2_face = None, None
    
    while len(scramble) < length:
        face = random.choice(BASE_MOVE_SET)
        move = face + random.choice(MODIFIERS)

        if face == prev_face: continue
        if prev2_face and FACE_AXES[face] == FACE_AXES[prev_face] == FACE_AXES[prev2_face]: continue

        scramble.append(move)
        prev2_face = prev_face
        prev_face = face

    return scramble