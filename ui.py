import pygame
import pygame_gui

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

class Rubiks_GUI:
    def __init__ (self, screen_width, screen_height, content_padding = 30, content_gap = 15, button_height = 42, dropdown_height = 40, dropdown_vert_span = 132):
        self.ui_manager = pygame_gui.UIManager((screen_width, screen_height), "theme.json")

        self.sidebar_width = screen_width - screen_height
        self.sidebar_x = screen_height + content_padding
        self.sidebar_center_x = screen_height + (self.sidebar_width // 2)
        self.content_padding, self.content_gap = content_padding, content_gap
        self.content_width = self.sidebar_width - 2 * content_padding

        self.button_width, self.button_height = (self.content_width - content_gap) // 2, button_height
        self.button_dim = (self.button_width, button_height)

        self.dropdown_y = self.content_padding + self.content_gap + self.button_height
        self.dropdown_height, self.dropdown_vert_span = dropdown_height, dropdown_vert_span

        self.lock_y = self.dropdown_y + self.dropdown_height + self.dropdown_vert_span + self.content_gap

        self.controls_height = screen_height - content_padding - 20 - self.lock_y - self.content_gap

        self.shuffle_btn = self.create_shuffle_btn()
        self.solve_btn = self.create_solve_btn()
        self.dropdown = self.create_dropdown()
        self.checkbox = self.create_checkbox()
        self.controls_box = self.create_controls_box()
    
    def create_shuffle_btn (self):
        return pygame_gui.elements.UIButton(
            relative_rect = pygame.Rect((self.sidebar_x, self.content_padding), self.button_dim),
            text = "Shuffle",
            manager = self.ui_manager
        )

    def create_solve_btn (self):
        return pygame_gui.elements.UIButton(
            relative_rect = pygame.Rect((self.sidebar_x + self.content_gap + self.button_width, self.content_padding), self.button_dim),
            text = "Solve",
            manager = self.ui_manager,
            object_id = pygame_gui.core.ObjectID(object_id = "#solve_button")
        )

    def create_dropdown (self):
        return pygame_gui.elements.UIDropDownMenu(
            options_list = list(PATTERN_TO_MOVES.keys()),
            starting_option = "Checkerboard",
            relative_rect = pygame.Rect((self.sidebar_x, self.dropdown_y), (self.content_width, self.dropdown_height)),
            manager = self.ui_manager,
            expansion_height_limit = self.dropdown_vert_span
        )

    def create_checkbox (self):
        face_lock_checkbox = pygame_gui.elements.UICheckBox(
            relative_rect = pygame.Rect((self.sidebar_x, self.lock_y), (24, 24)),
            text = "Lock keys to front face",
            manager = self.ui_manager,
            initial_state = False
        )
        total_width = face_lock_checkbox.relative_rect.width + face_lock_checkbox.text_offset + face_lock_checkbox.text_label.relative_rect.width

        centered_x = self.sidebar_center_x - (total_width // 2)
        face_lock_checkbox.set_relative_position((centered_x, self.lock_y))

        return face_lock_checkbox

    def create_controls_box (self):
        controls_y = self.lock_y + 25 + self.content_gap
        controls_html = (
            "right-click + drag to rotate view<br>"
            "left-click + swipe to twist a face<br>"
            "move keys to turn (+ shift for ccw)"
        )

        return pygame_gui.elements.UITextBox(
            html_text = controls_html,
            relative_rect = pygame.Rect((self.sidebar_x, controls_y), (self.content_width, self.controls_height)),
            manager = self.ui_manager,
            object_id = pygame_gui.core.ObjectID(object_id="#controls_box")
        )