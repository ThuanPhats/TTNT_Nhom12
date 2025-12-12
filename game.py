"""
game.py
=======
Lop quan ly toan bo logic game Pacman.
"""

import pygame
from typing import List, Tuple, Optional

from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, GRID_WIDTH, GRID_HEIGHT,
    CELL_SIZE, PANEL_HEIGHT, COLORS, WALL, PATH, PACMAN, HOME, GHOST,
    FONT_SMALL, FONT_MEDIUM, FPS, NUM_GHOSTS, EXTRA_PATHS_RATIO,
    AUTO_MOVE_DELAY, MESSAGE_DURATION
)
from map_generator import MapGenerator
from pathfinder import AStarPathfinder
from entities import Button, Pacman, Ghost


class PacmanGame:
    """Lop quan ly toan bo game Pacman."""
    
    def __init__(self):
        """Khoi tao game."""
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pacman - Tim duong A*")
        self.clock = pygame.time.Clock()
        
        # Tao map generator
        self.map_generator = MapGenerator(GRID_WIDTH, GRID_HEIGHT)
        
        # Khoi tao cac bien
        self.grid = None
        self.original_grid = None
        self.pacman: Optional[Pacman] = None
        self.home_pos: Optional[Tuple[int, int]] = None
        self.ghosts: List[Ghost] = []
        
        # Duong di A*
        self.path: Optional[List[Tuple[int, int]]] = None
        self.path_message = ""
        self.message_timer = 0
        
        # Trang thai auto move
        self.auto_move = False
        self.auto_move_index = 0
        self.auto_move_timer = 0
        
        # Trang thai game
        self.running = True
        
        # Tao ban do va nut bam
        self._generate_new_map()
        self._create_buttons()
    
    def _generate_new_map(self):
        """Tao ban do moi va khoi tao cac doi tuong."""
        # Tao ban do ngau nhien
        self.grid = self.map_generator.generate(
            num_ghosts=NUM_GHOSTS, 
            extra_paths_ratio=EXTRA_PATHS_RATIO
        )
        self.original_grid = [row[:] for row in self.grid]
        
        # Reset cac doi tuong
        self.pacman = None
        self.home_pos = None
        self.ghosts = []
        
        # Phan tich ban do
        self._parse_map()
        
        # Reset duong di va thong bao
        self.path = None
        self.path_message = "Ban do moi da duoc tao!"
        self.message_timer = 120
        
        # Reset auto move
        self.auto_move = False
        self.auto_move_index = 0
        self.auto_move_timer = 0
        
        # Log thong tin
        print(f"[MapGenerator] Ban do {GRID_WIDTH}x{GRID_HEIGHT}")
        if self.pacman:
            print(f"[MapGenerator] Pacman: ({self.pacman.row}, {self.pacman.col})")
        print(f"[MapGenerator] Home: {self.home_pos}")
        print(f"[MapGenerator] Ghosts: {len(self.ghosts)}")
    
    def _parse_map(self):
        """Phan tich ban do de tim vi tri cac doi tuong."""
        for row in range(len(self.grid)):
            for col in range(len(self.grid[row])):
                cell = self.grid[row][col]
                
                if cell == PACMAN:
                    self.pacman = Pacman(row, col)
                    self.grid[row][col] = PATH
                elif cell == HOME:
                    self.home_pos = (row, col)
                elif cell == GHOST:
                    self.ghosts.append(Ghost(row, col))
                    self.grid[row][col] = PATH
    
    def _create_buttons(self):
        """Tao cac nut bam dieu khien."""
        panel_y = GRID_HEIGHT * CELL_SIZE + 15
        
        self.btn_find_path = Button(
            x=20, y=panel_y, width=180, height=35,
            text="Tim duong A*",
            color=COLORS['DARK_GRAY'],
            hover_color=COLORS['LIGHT_BLUE']
        )
        
        self.btn_auto_move = Button(
            x=220, y=panel_y, width=140, height=35,
            text="Tu dong di",
            color=COLORS['DARK_GRAY'],
            hover_color=COLORS['GREEN']
        )
        
        self.btn_reset = Button(
            x=380, y=panel_y, width=100, height=35,
            text="Reset",
            color=COLORS['DARK_GRAY'],
            hover_color=COLORS['RED']
        )
        
        self.btn_new_map = Button(
            x=500, y=panel_y, width=140, height=35,
            text="Ban do moi",
            color=COLORS['PURPLE'],
            hover_color=(180, 0, 255)
        )
        
        self.buttons = [
            self.btn_find_path, 
            self.btn_auto_move, 
            self.btn_reset, 
            self.btn_new_map
        ]
    
    def handle_events(self):
        """Xu ly cac su kien input."""
        mouse_pos = pygame.mouse.get_pos()
        
        # Cap nhat hover cho cac nut
        for button in self.buttons:
            button.check_hover(mouse_pos)
        
        # Xu ly events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self._handle_keyboard(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self._handle_mouse_click(mouse_pos)
    
    def _handle_keyboard(self, key):
        """Xu ly input tu ban phim."""
        if self.pacman is None:
            return
        
        moved = False
        
        if key == pygame.K_UP:
            moved = self.pacman.move(-1, 0, self.grid)
        elif key == pygame.K_DOWN:
            moved = self.pacman.move(1, 0, self.grid)
        elif key == pygame.K_LEFT:
            moved = self.pacman.move(0, -1, self.grid)
        elif key == pygame.K_RIGHT:
            moved = self.pacman.move(0, 1, self.grid)
        elif key == pygame.K_SPACE:
            self._find_path_astar()
        elif key == pygame.K_n:
            self._generate_new_map()
        elif key == pygame.K_r:
            self._reset_game()
        
        if moved:
            # Xoa duong di A* khi di chuyen thu cong
            if not self.auto_move:
                self.path = None
            
            # Kiem tra den nha
            pos = (self.pacman.row, self.pacman.col)
            if pos == self.home_pos:
                self._on_reach_home()
                return
            
            # Kiem tra va cham Ghost
            self._check_ghost_collision()
    
    def _handle_mouse_click(self, mouse_pos: Tuple[int, int]):
        """Xu ly click chuot."""
        # Nut tim duong A*
        if self.btn_find_path.is_clicked(mouse_pos, True):
            self._find_path_astar()
            self.auto_move = False
        
        # Nut Reset
        elif self.btn_reset.is_clicked(mouse_pos, True):
            self._reset_game()
        
        # Nut tu dong di chuyen
        elif self.btn_auto_move.is_clicked(mouse_pos, True):
            if self.path and len(self.path) > 1:
                self.auto_move = True
                self.auto_move_index = 1
                self.auto_move_timer = 0
            else:
                # Tu dong tim duong roi di chuyen
                self._find_path_astar()
                if self.path:
                    self.auto_move = True
                    self.auto_move_index = 1
        
        # Nut tao ban do moi
        elif self.btn_new_map.is_clicked(mouse_pos, True):
            self._generate_new_map()
    
    def _find_path_astar(self):
        """Tim duong di tu Pacman ve nha su dung thuat toan A*."""
        if self.pacman is None or self.home_pos is None:
            self.path_message = "Loi: Khong tim thay Pacman hoac Home!"
            self.message_timer = MESSAGE_DURATION
            return
        
        start = (self.pacman.row, self.pacman.col)
        goal = self.home_pos
        
        # Tao pathfinder va tim duong
        pathfinder = AStarPathfinder(self.grid)
        self.path = pathfinder.find_path(start, goal)
        
        if self.path:
            path_length = len(self.path) - 1
            self.path_message = f"Tim thay duong di! Do dai: {path_length} buoc"
            print(f"[A*] Duong di: {path_length} buoc")
        else:
            self.path_message = "Khong tim duoc duong ve nha!"
            print("[A*] Khong tim duoc duong di!")
        
        self.message_timer = MESSAGE_DURATION
    
    def _reset_game(self):
        """Dat lai game ve trang thai ban dau (giu nguyen ban do)."""
        # Reset ban do
        self.grid = [row[:] for row in self.original_grid]
        
        # Reset cac doi tuong
        self.pacman = None
        self.ghosts = []
        self._parse_map()
        
        # Reset trang thai
        self.path = None
        self.path_message = "Game da duoc reset!"
        self.message_timer = 120
        self.auto_move = False
        self.auto_move_index = 0
        self.auto_move_timer = 0
    
    def _check_ghost_collision(self):
        """Kiem tra va cham voi Ghost."""
        if self.pacman is None:
            return
        
        for ghost in self.ghosts:
            if self.pacman.row == ghost.row and self.pacman.col == ghost.col:
                # Va cham! Quay ve diem bat dau
                self.pacman.reset()
                self.path = None
                self.auto_move = False
                self.path_message = "Bi Ghost bat! Quay lai diem dau"
                self.message_timer = MESSAGE_DURATION
                print("[Game] Pacman bi Ghost bat!")
                break
    
    def _on_reach_home(self):
        """Xu ly khi Pacman ve den nha."""
        self.auto_move = False
        self.path = None
        self.path_message = "Da ve den nha! Tao ban do moi..."
        self.message_timer = 60
        print("[Game] Pacman da ve den nha!")
        
        # Ve lai man hinh truoc khi doi
        self.draw()
        
        # Doi 0.5 giay de nguoi choi thay thong bao
        pygame.time.delay(500)
        
        # Tao ban do moi
        self._generate_new_map()
    
    def update(self):
        """Cap nhat trang thai game moi frame."""
        # Cap nhat animation Pacman
        if self.pacman:
            self.pacman.update_animation()
        
        # Cap nhat Ghost
        for ghost in self.ghosts:
            ghost.update(self.grid)
        
        # Giam timer message
        if self.message_timer > 0:
            self.message_timer -= 1
        
        # Xu ly tu dong di chuyen
        if self.auto_move and self.path and self.pacman:
            self.auto_move_timer += 1
            if self.auto_move_timer >= AUTO_MOVE_DELAY:
                self.auto_move_timer = 0
                
                if self.auto_move_index < len(self.path):
                    next_pos = self.path[self.auto_move_index]
                    drow = next_pos[0] - self.pacman.row
                    dcol = next_pos[1] - self.pacman.col
                    
                    self.pacman.move(drow, dcol, self.grid)
                    self.auto_move_index += 1
                    
                    # Kiem tra den nha
                    pos = (self.pacman.row, self.pacman.col)
                    if pos == self.home_pos:
                        self._on_reach_home()
                        return
                else:
                    self.auto_move = False
        
        # Kiem tra va cham Ghost
        self._check_ghost_collision()
    
    def draw(self):
        """Ve toan bo game len man hinh."""
        # Xoa man hinh
        self.screen.fill(COLORS['BLACK'])
        
        # Ve cac thanh phan
        self._draw_map()
        self._draw_path()
        
        # Ve Ghost
        for ghost in self.ghosts:
            ghost.draw(self.screen)
        
        # Ve Pacman
        if self.pacman:
            self.pacman.draw(self.screen)
        
        # Ve panel dieu khien
        self._draw_panel()
        
        # Cap nhat man hinh
        pygame.display.flip()
    
    def _draw_map(self):
        """Ve ban do luoi len man hinh."""
        for row in range(len(self.grid)):
            for col in range(len(self.grid[row])):
                cell = self.grid[row][col]
                x = col * CELL_SIZE
                y = row * CELL_SIZE
                
                # Xac dinh mau
                if cell == WALL:
                    color = COLORS['BLUE']
                elif cell == HOME:
                    color = COLORS['GREEN']
                else:
                    color = COLORS['GRAY']
                
                # Ve o
                pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE))
                
                # Ve vien cho tuong
                if cell == WALL:
                    pygame.draw.rect(self.screen, (50, 50, 180), 
                                    (x, y, CELL_SIZE, CELL_SIZE), 2)
                
                # Ve icon cho nha
                if cell == HOME:
                    self._draw_home_icon(x, y)
    
    def _draw_home_icon(self, x: int, y: int):
        """Ve icon ngoi nha."""
        center_x = x + CELL_SIZE // 2
        center_y = y + CELL_SIZE // 2
        
        # Mai nha
        roof_points = [
            (center_x, y + 5),
            (x + 5, center_y),
            (x + CELL_SIZE - 5, center_y)
        ]
        pygame.draw.polygon(self.screen, COLORS['BROWN'], roof_points)
        
        # Than nha
        pygame.draw.rect(self.screen, COLORS['YELLOW'],
                        (x + 10, center_y, CELL_SIZE - 20, CELL_SIZE // 2 - 5))
    
    def _draw_path(self):
        """Ve duong di tim duoc boi A*."""
        if self.path is None:
            return
        
        for i, (row, col) in enumerate(self.path):
            # Bo qua vi tri Pacman va Home
            if self.pacman and (row, col) == (self.pacman.row, self.pacman.col):
                continue
            if (row, col) == self.home_pos:
                continue
            
            x = col * CELL_SIZE
            y = row * CELL_SIZE
            
            # Ve o duong di voi mau cam
            pygame.draw.rect(self.screen, COLORS['ORANGE'], 
                           (x + 4, y + 4, CELL_SIZE - 8, CELL_SIZE - 8), 
                           border_radius=4)
            
            # Ve so thu tu buoc
            step_text = FONT_SMALL.render(str(i), True, COLORS['WHITE'])
            text_rect = step_text.get_rect(
                center=(x + CELL_SIZE // 2, y + CELL_SIZE // 2)
            )
            self.screen.blit(step_text, text_rect)
    
    def _draw_panel(self):
        """Ve panel dieu khien phia duoi."""
        panel_y = GRID_HEIGHT * CELL_SIZE
        
        # Ve nen panel
        pygame.draw.rect(self.screen, (30, 30, 30), 
                        (0, panel_y, SCREEN_WIDTH, PANEL_HEIGHT))
        pygame.draw.line(self.screen, COLORS['WHITE'], 
                        (0, panel_y), (SCREEN_WIDTH, panel_y), 2)
        
        # Ve cac nut
        for button in self.buttons:
            button.draw(self.screen)
        
        # Ve message
        if self.message_timer > 0 and self.path_message:
            msg_text = FONT_SMALL.render(self.path_message, True, COLORS['YELLOW'])
            self.screen.blit(msg_text, (660, panel_y + 20))
    
    def run(self):
        """Vong lap chinh cua game."""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()