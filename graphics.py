import pygame
import rubiks_cube

COLOR_TO_RGB = {
    "W": (245, 245, 245),
    "Y": (255, 213, 0),
    "B": (0, 81, 186),
    "G": (0, 158, 96),
    "R": (196, 30, 58),
    "O": (255, 88, 0),
    "C": (10, 10, 10)
}

LIGHT_GREY = (150, 170, 185)
DARK_GREY = (70, 85, 90)

if __name__ == "__main__":
    # pygame starts
    pygame.init()

    screen_width = 750
    screen_height = 450
    screen = pygame.display.set_mode((screen_width, screen_height))

    cube = rubiks_cube.GraphicRubiksCube(45, 0)
    cube_center = (screen_height / 2, screen_height / 2)

    running = True
    orbiting = False

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 3: orbiting = True

            elif event.type == pygame.MOUSEMOTION and orbiting:
                dx, dy = event.rel
                cube.update_rotation(dx * 0.5, dy * 0.5)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 3: orbiting = False

        screen.fill(DARK_GREY)
        cube_rect = pygame.Rect(0, 0, screen_height, screen_height)
        pygame.draw.rect(screen, LIGHT_GREY, cube_rect)

        projected_polygons = cube.get_projected_polygons(cube_center)
        for proj_quad, color in projected_polygons:
            quad_rgb = COLOR_TO_RGB[color]
            pygame.draw.polygon(screen, quad_rgb, proj_quad, width=0)
        
        pygame.display.update()

    pygame.quit()