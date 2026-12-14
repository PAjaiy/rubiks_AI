import math
import random
from itertools import product
from pygame.math import Vector3

NORMAL_TO_COLOR = {
    (0, 1, 0): "W",
    (0, 0, 1): "B",
    (-1, 0, 0): "R",
    (0, 0, -1): "G",
    (1, 0, 0): "O",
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

NORMALS = [(0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (1, 0, 0), (0, -1, 0)]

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
        self.anim = None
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
    
    def find_axis_index(self, normal):
        for axis_idx in range(3):
            if normal[axis_idx] != 0: return axis_idx
    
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
            for normal in NORMALS:
                quad = self.get_raw_poly(pos, normal, 0.5, 0.5, 0.05)
                polygons.append((quad, normal, "C", pos))
            
            for normal, color in normal_to_color.items():
                poly = self.get_raw_poly(pos, normal, 0.43, 0.502, 0.08)
                polygons.append((poly, normal, color, pos))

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
        normal_vector = Vector3(normal)
        rot_axis = normal_vector.cross(tangent)

        rot_axis_idx = self.find_axis_index(rot_axis)
        layer_val = pos[rot_axis_idx]

        self.assign_new_colors(rot_axis, rot_axis_idx, layer_val)
    
    def twist_face (self, move, clockwise = True):
        face_normal = Vector3(MOVE_TO_NORMALS[move])
        norm_axis_idx = self.find_axis_index(face_normal)
        layer_val = face_normal[norm_axis_idx]

        rot_axis = -face_normal if clockwise else face_normal
        self.assign_new_colors(rot_axis, norm_axis_idx, layer_val)

    def assign_new_colors(self, norm_axis, norm_axis_idx, layer_val):
        def rotate(v):
            r = Vector3(v).rotate(90, norm_axis)
            return (round(r.x), round(r.y), round(r.z))

        new_cubies = {}
        for pos, normal_to_color in self.cubies.items():
            if pos[norm_axis_idx] != layer_val: new_cubies[pos] = normal_to_color
            else: new_cubies[rotate(pos)] = {rotate(normal): color for normal, color in normal_to_color.items()}

        self.cubies = new_cubies
    
    def shuffle_cube(self):
        self.reset_cubies()
        for _ in range(30):
            random_move = random.choice(list(MOVE_TO_NORMALS.keys()))
            random_bool = random.choice([True, False])
            self.twist_face(random_move, random_bool)

    def apply_pattern(self, moves_str):
        self.reset_cubies()
        
        moves = []
        for raw_move in moves_str.split():
            if raw_move[-1] == "'": moves.append((raw_move[0], False))
            elif len(raw_move) > 1 and raw_move[1:].isdigit(): moves.extend([(raw_move[0], True)] * int(raw_move[1:]))
            elif len(raw_move) == 1: moves.append((raw_move[0], True))
        
        for move, clockwise in moves:
            self.twist_face(move, clockwise)