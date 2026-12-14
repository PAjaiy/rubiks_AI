import math
import random
from itertools import product
from pygame.math import Vector3

NORMAL_TO_COLOR = {
    (0, 1, 0): "W",
    (0, 0, 1): "G",
    (1, 0, 0): "R",
    (0, 0, -1): "B",
    (-1, 0, 0): "O",
    (0, -1, 0): "Y"
}

MOVE_TO_NORMALS = {
    "U": (0, 1, 0),
    "D": (0, -1, 0),
    "L": (-1, 0, 0),
    "R": (1, 0, 0),
    "F": (0, 0, 1),
    "B": (0, 0, -1)
}

FACE_AXES = {
    "U": 0, "D": 0,
    "L": 1, "R": 1,
    "F": 2, "B": 2
}

MODIFIERS = ["", "'", "2"]
BASE_MOVE_SET = ["U", "D", "L", "R", "F", "B"]
NORMALS = [(0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (1, 0, 0), (0, -1, 0)]

FAST_DURATION = 0.10
SLOW_DURATION = 0.35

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

class CubeCamera:
    def __init__ (self, cube_yaw = 0, cube_pitch = 0, fov = 1050, camera_distance = 15.0):
        self.right = Vector3(1, 0, 0)
        self.up = Vector3(0, 1, 0)
        self.forward = Vector3(0, 0, 1)

        self.fov = fov
        self.camera_distance = camera_distance

        self.rotate_camera(-cube_yaw, -cube_pitch)

    def rotate_camera (self, yaw_deg, pitch_deg):
        up_axis = Vector3(self.up)
        for axis in (self.right, self.up, self.forward):
            axis.rotate_ip(yaw_deg, up_axis)

        right_axis = Vector3(self.right)
        for axis in (self.right, self.up, self.forward):
            axis.rotate_ip(pitch_deg, right_axis)

        self.forward.normalize_ip()
        self.right = self.up.cross(self.forward).normalize()
        self.up = self.forward.cross(self.right).normalize()

    def to_camera(self, v):
        vec3_v = Vector3(v)
        return Vector3(vec3_v.dot(self.right), vec3_v.dot(self.up), vec3_v.dot(self.forward))

    def project(self, trans_v: Vector3, screen_center):
        cx, cy = screen_center
        scale = self.fov / (self.camera_distance - trans_v.z)
        return (int(cx + trans_v.x * scale), int(cy - trans_v.y * scale))

class GraphicRubiksCube:
    def __init__ (self, yaw_deg = 0, pitch_deg = 0):
        self.cubies = {}
        self.camera = CubeCamera(yaw_deg, pitch_deg)

        self.lock_to_front = False
        self.animate = True
        self.anim = None
        self.move_queue = []
        self.reset_cubies()

    def reset_cubies(self):
        self.cubies = {
            pos : {
                normal : color for normal, color in NORMAL_TO_COLOR.items()
                if sum(p * n for p, n in zip(pos, normal)) > 0
            } 
            for pos in product((-1, 0, 1), repeat=3) 
            if any(pos)
        }

    def enqueue_twist (self, rot_axis, axis_idx, layer_val, duration = SLOW_DURATION, target_angle = 90.0):
        self.move_queue.append((Vector3(rot_axis), axis_idx, layer_val, duration, target_angle))

    def find_axis_index(self, normal):
        for axis_idx in range(3):
            if normal[axis_idx] != 0: return axis_idx

    def update(self, dt):
        if self.anim is None and self.move_queue:
            rot_axis, axis_idx, layer_val, duration, target_angle = self.move_queue.pop(0)
            self.anim = {
                "rot_axis": rot_axis,
                "axis_idx": axis_idx,
                "layer_val": layer_val,
                "target_angle": target_angle,
                "elapsed": 0.0,
                "duration": duration * (abs(target_angle) / 90.0),
                "angle": 0.0
            }
        
        if self.anim is not None:
            self.anim["elapsed"] += dt
            t = min(1.0, self.anim["elapsed"] / self.anim["duration"])
            eased_t = 3.0 * t**2 - 2.0 * t**3
            self.anim["angle"] = self.anim["target_angle"] * eased_t

            if t >= 1.0:
                steps = int(self.anim["target_angle"] / 90.0)
                for _ in range(steps): self.assign_new_colors(self.anim["rot_axis"], self.anim["axis_idx"], self.anim["layer_val"])
                self.anim = None

    def update_rotation (self, yaw_deg, pitch_deg):
        self.camera.rotate_camera(-yaw_deg, -pitch_deg)

    def get_raw_poly (self, pos, normal, half_size = 0.42, offset = 0.5, radius = 0):
        pos_vector, normal_vector = Vector3(pos), Vector3(normal)
        quad_center = pos_vector + normal_vector * offset

        inner = half_size - radius

        t1 = Vector3(normal_vector.y, normal_vector.z, normal_vector.x)
        t2 = normal_vector.cross(t1)

        tang_offsets = [t1 + t2, -t1 + t2, -t1 - t2, t1 - t2]
        if radius == 0: return [quad_center + tang_offsets[i] * inner for i in range(4)]
        else:
            return [
                quad_center + tang_offsets[i] * inner + \
                math.cos(angle := (math.pi/2) * (i + j/4)) * t1 * radius + \
                math.sin(angle) * t2 * radius
                for i in range(4)
                for j in range(5)
            ]

    def get_raw_polygons (self):
        polygons = []

        for pos, normal_to_color in self.cubies.items():
            is_animating = self.anim is not None and pos[self.anim["axis_idx"]] == self.anim["layer_val"]
            anim_pos = tuple(Vector3(pos).rotate(self.anim["angle"], self.anim["rot_axis"])) if is_animating else None

            for normal in NORMALS:
                quad = self.get_raw_poly(pos, normal, 0.5, 0.5, 0.05)

                if is_animating:
                    quad = [v.rotate(self.anim["angle"], self.anim["rot_axis"]) for v in quad]
                    normal = tuple(Vector3(normal).rotate(self.anim["angle"], self.anim["rot_axis"]))
                
                polygons.append((quad, normal, "C", anim_pos if is_animating else pos))       
            
            for normal, color in normal_to_color.items():
                poly = self.get_raw_poly(pos, normal, 0.43, 0.502, 0.08)

                if is_animating:
                    poly = [v.rotate(self.anim["angle"], self.anim["rot_axis"]) for v in poly]
                    normal = tuple(Vector3(normal).rotate(self.anim["angle"], self.anim["rot_axis"]))
                
                polygons.append((poly, normal, color, anim_pos if is_animating else pos))

        return polygons

    def get_projected_polygons (self, screen_center):
        raw_polygons = self.get_raw_polygons()
        proj_polygons = []

        for raw_poly, normal, color, pos in raw_polygons:
            cam_normal = self.camera.to_camera(normal)
            if cam_normal.z <= 0: continue

            trans_poly = [self.camera.to_camera(vertex) for vertex in raw_poly]
            average_dist = sum(vertex.z for vertex in trans_poly) / len(trans_poly)
            proj_poly = [self.camera.project(vertex, screen_center) for vertex in trans_poly]

            proj_polygons.append((average_dist, proj_poly, color, normal, pos))

        proj_polygons.sort(key = lambda item: item[0])
        return [(proj_poly, color, normal, pos) for _, proj_poly, color, normal, pos in proj_polygons]

    def process_swipe (self, pos, normal, disp, cube_center):
        normal_vector = Vector3(normal)
        
        t1 = Vector3(normal_vector.y, normal_vector.z, normal_vector.x)
        t2 = normal_vector.cross(t1)

        p0 = self.camera.project(self.camera.to_camera(Vector3(0, 0, 0)), cube_center)
        p1 = self.camera.project(self.camera.to_camera(t1), cube_center)
        p2 = self.camera.project(self.camera.to_camera(t2), cube_center)

        proj_t1 = Vector3(p1[0] - p0[0], p1[1] - p0[1], 0).normalize()
        proj_t2 = Vector3(p2[0] - p0[0], p2[1] - p0[1], 0).normalize()

        score_1 = disp[0] * proj_t1.x + disp[1] * proj_t1.y
        score_2 = disp[0] * proj_t2.x + disp[1] * proj_t2.y

        if abs(score_1) > abs(score_2): self.twist(pos, normal, t1 if score_1 > 0 else -t1)
        else: self.twist(pos, normal, t2 if score_2 > 0 else -t2)

    def twist (self, pos, normal, tangent):
        if self.anim is not None: return
        normal_vector = Vector3(normal)
        rot_axis = normal_vector.cross(tangent)

        rot_axis_idx = self.find_axis_index(rot_axis)
        layer_val = pos[rot_axis_idx]

        if self.animate: self.enqueue_twist(rot_axis, rot_axis_idx, layer_val, SLOW_DURATION, 90.0)
        else: self.assign_new_colors(rot_axis, rot_axis_idx, layer_val)
    
    def get_best_normal(self, move):
        best_up = Vector3(MOVE_TO_NORMALS[max(BASE_MOVE_SET, key = lambda x: Vector3(MOVE_TO_NORMALS[x]).dot(self.camera.up))])

        perp_moves = [m for m in BASE_MOVE_SET if Vector3(MOVE_TO_NORMALS[m]).dot(best_up) == 0]
        best_forward = Vector3(MOVE_TO_NORMALS[max(perp_moves, key = lambda x: Vector3(MOVE_TO_NORMALS[x]).dot(self.camera.forward))])

        mod_move_to_normals = {
            "U": best_up,
            "D": -best_up,
            "F": best_forward,
            "B": -best_forward,
            "L": -best_up.cross(best_forward),
            "R": best_up.cross(best_forward)
        }

        return mod_move_to_normals[move]

    def twist_face (self, move, clockwise = True, twist_count = 1, duration = SLOW_DURATION, lock_to_front = False):
        face_normal = Vector3(MOVE_TO_NORMALS[move]) if lock_to_front == False else self.get_best_normal(move)
        norm_axis_idx = self.find_axis_index(face_normal)
        layer_val = face_normal[norm_axis_idx]

        rot_axis = -face_normal if clockwise else face_normal
        
        if self.animate: self.enqueue_twist(rot_axis, norm_axis_idx, layer_val, duration, 90.0 * twist_count)
        else:
            for i in range(twist_count):
                self.assign_new_colors(rot_axis, norm_axis_idx, layer_val)

    def assign_new_colors (self, norm_axis, norm_axis_idx, layer_val):
        def rotate(v):
            r = Vector3(v).rotate(90, norm_axis)
            return (round(r.x), round(r.y), round(r.z))

        new_cubies = {}
        for pos, normal_to_color in self.cubies.items():
            if pos[norm_axis_idx] != layer_val: new_cubies[pos] = normal_to_color
            else: new_cubies[rotate(pos)] = {rotate(normal): color for normal, color in normal_to_color.items()}

        self.cubies = new_cubies

    def process_move (self, raw_move, duration = SLOW_DURATION):
        if raw_move[-1] == "'": self.twist_face(raw_move[0], False, 1, duration)
        elif len(raw_move) > 1 and raw_move[1:].isdigit(): self.twist_face(raw_move[0], True, int(raw_move[1:]), duration)
        elif len(raw_move) == 1: self.twist_face(raw_move, True, 1, duration)

    def shuffle_cube (self):
        self.reset_cubies()
        self.anim = None
        self.move_queue.clear()

        scramble = generate_scramble()
        for move in scramble: self.process_move(move, FAST_DURATION)

        return scramble

    def apply_pattern (self, moves_str):
        self.reset_cubies()
        self.anim = None
        self.move_queue.clear()

        pattern = moves_str.split()
        for raw_move in pattern: self.process_move(raw_move)

        return pattern