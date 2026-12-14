import ui
import pygame
import pygame_gui
from pygame.math import Vector3
import pygame.gfxdraw
import rubiks_cube

COLOR_TO_RGB = {
    "W": (252, 252, 250),
    "Y": (255, 224, 18),
    "B": (14, 108, 235),
    "G": (18, 198, 96),
    "R": (235, 36, 52),
    "O": (255, 106, 14),
    "C": (18, 18, 22)
}

TWIST_KEYS = {
    pygame.K_u: "U",
    pygame.K_d: "D",
    pygame.K_l: "L",
    pygame.K_r: "R",
    pygame.K_f: "F",
    pygame.K_b: "B"
}

PANEL_BG_COLOR = (234, 240, 248)
CUBE_BG_COLOR = (226, 232, 240)
DIVIDER_COLOR = (188, 198, 212)
DEEP_GREY = (10, 10, 10)

# print(pygame.font.get_fonts())

LIGHT_SOURCE = Vector3(0, 0, 6)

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

if __name__ == "__main__":
    pygame.init()

    screen_width = 800
    screen_height = 450
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("rubiks cube")

    clock = pygame.time.Clock()
    gui = ui.Rubiks_GUI(screen_width, screen_height)

    cube = rubiks_cube.GraphicRubiksCube(45, 20)
    cube_center = (screen_height / 2, screen_height / 2)

    running = True
    orbiting = False
    grabbed_state = None

    while running:
        time_delta = clock.tick(60) / 1000.0
        projected_polygons = cube.get_projected_polygons(cube_center)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if event.type == pygame_gui.UI_BUTTON_PRESSED:
                if event.ui_element == gui.shuffle_btn:
                    gui.set_moves("Shuffle", cube.shuffle_cube())
                elif event.ui_element == gui.solve_btn and cube.anim == None:
                    pass

            elif event.type == pygame_gui.UI_CHECK_BOX_CHECKED:
                if event.ui_element == gui.checkbox:
                    cube.lock_to_front = True
            
            elif event.type == pygame_gui.UI_CHECK_BOX_UNCHECKED:
                if event.ui_element == gui.checkbox:
                    cube.lock_to_front = False

            elif event.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
                if event.ui_element == gui.dropdown:
                    gui.set_moves("Pattern", cube.apply_pattern(ui.PATTERN_TO_MOVES[event.text]))

            if gui.ui_manager.process_events(event):
                continue

            if event.type == pygame.KEYDOWN:
                if cube.anim == None and event.key in TWIST_KEYS:
                    clockwise = not bool(event.mod & pygame.KMOD_SHIFT)
                    cube.twist_face(TWIST_KEYS[event.key], clockwise = clockwise, lock_to_front = cube.lock_to_front)
                elif event.key == pygame.K_v:
                    cube.camera = rubiks_cube.CubeCamera(45, 20)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 3: orbiting = True
                elif event.button == 1 and cube.anim == None:
                    for proj_poly, color, normal, pos in projected_polygons[::-1]:
                        if color != "C" and inside_polygon(event.pos, proj_poly):
                            grabbed_state = (pos, normal, event.pos)
                            break

            elif event.type == pygame.MOUSEMOTION and orbiting:
                dx, dy = event.rel
                cube.update_rotation(dx * 0.5, dy * 0.5)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 3: orbiting = False
                elif event.button == 1 and grabbed_state is not None:
                    pos, normal, start_pos = grabbed_state
                    end_pos = event.pos
                    disp = (end_pos[0] - start_pos[0], end_pos[1] - start_pos[1])
                    grabbed_state = None

                    if (disp[0]**2 + disp[1]**2) ** 0.5 > 20: cube.process_swipe(pos, normal, disp, cube_center)

        cube.update(time_delta)
        gui.ui_manager.update(time_delta)

        screen.fill(PANEL_BG_COLOR)
        cube_rect = pygame.Rect(0, 0, screen_height, screen_height)
        pygame.draw.rect(screen, CUBE_BG_COLOR, cube_rect)
        pygame.draw.line(screen, DIVIDER_COLOR, (screen_height, 0), (screen_height, screen_height), 2)

        for proj_poly, color, normal, pos in projected_polygons:
            rgb = correct_color(cube.camera, COLOR_TO_RGB[color], normal, pos)
            pygame.draw.polygon(screen, rgb, proj_poly, width=0)

            if color != "C":
                edge_rgb = tuple(int(c * 0.65) for c in rgb)
                pygame.gfxdraw.aapolygon(screen, proj_poly, edge_rgb)
                pygame.draw.polygon(screen, edge_rgb, proj_poly, width=1)
            else:
                pygame.draw.polygon(screen, DEEP_GREY, proj_poly, width=1)

        gui.ui_manager.draw_ui(screen)
        pygame.display.update()

    pygame.quit()