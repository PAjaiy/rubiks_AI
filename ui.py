import pygame
import pygame_gui
import textwrap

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

        self.moves_y = self.dropdown_y + self.dropdown_height + self.content_gap
        self.moves_height = self.dropdown_vert_span - self.content_gap
        self.move_line_height = 20

        self.lock_y = self.moves_y + self.dropdown_vert_span

        self.controls_height = screen_height - content_padding - 20 - self.lock_y - self.content_gap

        self.shuffle_btn = self.create_shuffle_btn()
        self.solve_btn = self.create_solve_btn()
        self.dropdown = self.create_dropdown()
        self.moves_panel, self.moves_header, self.moves_display, self.move_labels = self.create_moves_panel()
        self.checkbox = self.create_checkbox()
        self.controls_box = self.create_controls_box()

        self.set_moves("Move Sequence", [])
    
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
            "'right-click + drag' to rotate view<br>"
            "'left-click + swipe' to twist a face<br>"
            "'UDLRFB' to turn (+ Shift for CCW)<br>"
            "press V to reset view"
        )

        return pygame_gui.elements.UITextBox(
            html_text = controls_html,
            relative_rect = pygame.Rect((self.sidebar_x, controls_y), (self.content_width, self.controls_height)),
            manager = self.ui_manager,
            object_id = pygame_gui.core.ObjectID(object_id="#controls_box")
        )

    def create_moves_panel (self):
        moves_panel = pygame_gui.elements.UIPanel(
            relative_rect = pygame.Rect((self.sidebar_x, self.moves_y), (self.content_width, self.moves_height)),
            manager = self.ui_manager,
            object_id = pygame_gui.core.ObjectID(object_id="#moves_panel")
        )

        moves_header = pygame_gui.elements.UILabel(
            relative_rect = pygame.Rect((0, 0), (self.content_width, 26)),
            text = "Move Sequence",
            manager = self.ui_manager,
            container = moves_panel,
            object_id = pygame_gui.core.ObjectID(object_id="#moves_header")
        )

        moves_display = pygame_gui.elements.UIPanel(
            relative_rect = pygame.Rect((0, 30), (self.content_width, self.moves_height - 30)),
            manager = self.ui_manager,
            container = moves_panel,
            object_id = pygame_gui.core.ObjectID(object_id="#move_display")
        )

        labels = [
            pygame_gui.elements.UILabel(
                relative_rect=pygame.Rect((0, 0), (self.content_width, self.move_line_height)),
                text = "",
                manager = self.ui_manager,
                container = moves_display,
                object_id = pygame_gui.core.ObjectID(object_id="#moves_label")
            )
            for _ in range(3)
        ]

        return moves_panel, moves_header, moves_display, labels

    def set_moves(self, title, moves):
        if not moves:
            self.moves_header.set_text("Move Sequence")
            self.set_lines(["Waiting for moves..."])
            return

        self.moves_header.set_text(f"{title} - {len(moves)} moves")
        full_str = " ".join(moves)

        chars_per_line = max(12, (self.content_width - 20) // 8)
        lines = textwrap.wrap(full_str, width = chars_per_line)[:len(self.move_labels)]
        self.set_lines(lines)

    def set_lines(self, lines):
        total_text_height = len(lines) * self.move_line_height
        start_y = (self.moves_height - total_text_height - 30) // 2

        for i, label in enumerate(self.move_labels):
            if i < len(lines):
                label.set_text(lines[i])
                label.set_relative_position((0, start_y + i * self.move_line_height))
                label.show()
            else:
                label.hide()