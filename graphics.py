import pygame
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

    cube = rubiks_cube.GraphicRubiksCube(45, 20)
    cube_center = (screen_height / 2, screen_height / 2)

    running = True
    orbiting = False
    grabbed_state = None

    while running:
        projected_polygons = cube.get_projected_polygons(cube_center)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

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
                    if (disp[0]**2 + disp[1]**2) ** 0.5 > 20: cube.process_swipe(pos, normal, disp, cube_center)
                    grabbed_state = None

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
        
        pygame.display.update()

    pygame.quit()