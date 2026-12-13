import pygame
import pygame_gui
import pygame.gfxdraw
import rubiks_cube

COLOR_TO_RGB = {
    "W": (238, 238, 235),
    "Y": (235, 198, 25),
    "B": (26, 86, 175),
    "G": (28, 155, 88),
    "R": (192, 42, 54),
    "O": (232, 96, 24),
    "C": (15, 15, 15)
}

TWIST_KEYS = {
    pygame.K_u: "U",
    pygame.K_d: "D",
    pygame.K_l: "L",
    pygame.K_r: "R",
    pygame.K_f: "F",
    pygame.K_b: "B"
}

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

LIGHT_GREY = (33, 33, 33)
DARK_GREY = (30, 30, 30)
DEEP_GREY = (10, 10, 10)

LIGHT_DIR = pygame.math.Vector3(-0.35, 0.85, 0.4).normalize()

def correct_color(color, normal):
    facing = max(0.0, normal.dot(LIGHT_DIR))
    brightness = 0.74 + 0.26 * facing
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
    # pygame starts
    pygame.init()

    screen_width = 800
    screen_height = 450
    screen = pygame.display.set_mode((screen_width, screen_height))
    ui_manager = pygame_gui.UIManager((screen_width, screen_height), "theme.json")
    clock = pygame.time.Clock()

    shuffle_btn = pygame_gui.elements.UIButton(relative_rect = pygame.Rect((480, 75), (138, 42)), text = "Shuffle", manager = ui_manager)
    solve_btn = pygame_gui.elements.UIButton(
        relative_rect = pygame.Rect((632, 75), (138, 42)),
        text = "Solve",
        manager = ui_manager,
        object_id = pygame_gui.core.ObjectID(object_id = "#solve_button")
    )
    pattern_dropdown = pygame_gui.elements.UIDropDownMenu(
        options_list = list(PATTERN_TO_MOVES.keys()),
        starting_option = "Checkerboard",
        relative_rect = pygame.Rect((480, 135), (290, 40)),
        manager = ui_manager,
    )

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
                if event.ui_element == shuffle_btn: cube.shuffle_cube()
                elif event.ui_element == solve_btn:
                    pass

            elif event.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
                if event.ui_element == pattern_dropdown:
                    cube.apply_pattern(PATTERN_TO_MOVES[event.text])

            if ui_manager.process_events(event):
                continue

            if event.type == pygame.KEYDOWN:
                if event.key in TWIST_KEYS:
                    clockwise = not bool(event.mod & pygame.KMOD_SHIFT)
                    cube.twist_face(TWIST_KEYS[event.key], clockwise = clockwise)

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
        
        ui_manager.update(time_delta)

        screen.fill(LIGHT_GREY)
        cube_rect = pygame.Rect(0, 0, screen_height, screen_height)
        pygame.draw.rect(screen, DARK_GREY, cube_rect)

        for proj_poly, color, normal, _ in projected_polygons:
            rgb = correct_color(COLOR_TO_RGB[color], cube.camera.to_camera(normal))
            pygame.draw.polygon(screen, rgb, proj_poly, width=0)

            if color != "C":
                edge_rgb = tuple(int(c * 0.65) for c in rgb)
                pygame.gfxdraw.aapolygon(screen, proj_poly, edge_rgb)
                pygame.draw.polygon(screen, edge_rgb, proj_poly, width=1)
            else:
                pygame.draw.polygon(screen, DEEP_GREY, proj_poly, width=1)

        ui_manager.draw_ui(screen)
        pygame.display.update()

    pygame.quit()