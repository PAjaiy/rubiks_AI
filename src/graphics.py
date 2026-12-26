import threading
import queue

import pygame
import pygame_gui
import pygame.gfxdraw

import ui
import solver
from constants import *
import rubiks_cube
from helpers import *

if __name__ == "__main__":
    reload_opt = input("Do you want to re-load the solver tables? (optional; Y/y to accept) ")
    solver.load(reload_opt.lower() == "y")

    pygame.init()

    screen_width = 800
    screen_height = 450
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("rubiks cube")

    clock = pygame.time.Clock()
    gui = ui.Rubiks_GUI(screen_width, screen_height)

    cube = rubiks_cube.GraphicRubiksCube(45, 20)
    cube_center = (screen_height / 2, screen_height / 2)

    solver_result = queue.Queue()
    
    is_solving = False
    running = True
    orbiting = False
    grabbed_state = None

    def check_solver():
        global is_solving

        try:
            status, result = solver_result.get_nowait()
        except queue.Empty:
            return

        is_solving = False

        if status == "success":
            cube.anim = None
            cube.move_queue.clear()

            for move in result: cube.process_move(move)
            gui.set_moves("Solve", result)
        
        else: print("Solver error:", result)

    def start_solving():
        global is_solving

        if is_solving: return
        is_solving = True

        shuffle_state = solver.to_cube_state(cube.cubies)

        def worker():
            try:
                solution = solver.get_soln_moves(shuffle_state)
                solver_result.put(("success", solution))
            except Exception as e:
                solver_result.put(("error", e))

        threading.Thread(target=worker, daemon=True).start()

    while running:
        time_delta = clock.tick(60) / 1000.0
        projected_polygons = cube.get_projected_polygons(cube_center)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if is_solving: continue

            if event.type == pygame_gui.UI_BUTTON_PRESSED:
                if event.ui_element == gui.shuffle_btn:
                    gui.set_moves("Shuffle", cube.shuffle_cube())
                elif event.ui_element == gui.solve_btn and cube.anim == None:
                    start_solving()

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
        check_solver()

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