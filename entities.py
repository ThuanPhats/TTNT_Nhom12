"""
entities.py
===========
Chứa các lớp đối tượng trong game: Pacman, Ghost, Button.
"""

import pygame
import math
import random
from typing import List, Tuple

from constants import (
    CELL_SIZE, COLORS, WALL, GHOST_COLORS,
    FONT_SMALL, GHOST_MOVE_DELAY
)


class Button:
    """Lớp tạo nút bấm đơn giản với Pygame."""
    
    def __init__(self, x: int, y: int, width: int, height: int, 
                 text: str, color: Tuple[int, int, int], 
                 hover_color: Tuple[int, int, int]):
        """
        Khởi tạo nút bấm.
        
        Args:
            x, y: Vị trí góc trên trái
            width, height: Kích thước nút
            text: Chữ hiển thị trên nút
            color: Màu nền bình thường
            hover_color: Màu nền khi hover
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
    
    def draw(self, screen: pygame.Surface):
        """Vẽ nút lên màn hình."""
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, COLORS['WHITE'], self.rect, 2, border_radius=8)
        
        text_surface = FONT_SMALL.render(self.text, True, COLORS['WHITE'])
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def check_hover(self, mouse_pos: Tuple[int, int]):
        """Kiểm tra chuột có đang hover trên nút không."""
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def is_clicked(self, mouse_pos: Tuple[int, int], mouse_pressed: bool) -> bool:
        """Kiểm tra nút có được click không."""
        return self.rect.collidepoint(mouse_pos) and mouse_pressed


class Pacman:
    """Lớp đại diện cho nhân vật Pacman."""
    
    def __init__(self, row: int, col: int):
        """
        Khởi tạo Pacman.
        
        Args:
            row: Hàng ban đầu
            col: Cột ban đầu
        """
        self.row = row
        self.col = col
        self.start_row = row
        self.start_col = col
        self.direction = 0  # 0: phải, 1: trái, 2: lên, 3: xuống
        self.mouth_open = True
        self.animation_timer = 0
    
    def move(self, drow: int, dcol: int, grid: List[List[int]]) -> bool:
        """
        Di chuyển Pacman nếu ô đích không phải tường.
        
        Args:
            drow: Thay đổi hàng (-1: lên, 1: xuống)
            dcol: Thay đổi cột (-1: trái, 1: phải)
            grid: Ma trận bản đồ
            
        Returns:
            True nếu di chuyển thành công
        """
        new_row = self.row + drow
        new_col = self.col + dcol
        
        if 0 <= new_row < len(grid) and 0 <= new_col < len(grid[0]):
            if grid[new_row][new_col] != WALL:
                self.row = new_row
                self.col = new_col
                
                # Cập nhật hướng
                if dcol > 0:
                    self.direction = 0  # Phải
                elif dcol < 0:
                    self.direction = 1  # Trái
                elif drow < 0:
                    self.direction = 2  # Lên
                elif drow > 0:
                    self.direction = 3  # Xuống
                
                return True
        return False
    
    def reset(self):
        """Đặt lại vị trí ban đầu."""
        self.row = self.start_row
        self.col = self.start_col
    
    def update_animation(self):
        """Cập nhật animation miệng đóng/mở."""
        self.animation_timer += 1
        if self.animation_timer >= 10:
            self.mouth_open = not self.mouth_open
            self.animation_timer = 0
    
    def draw(self, screen: pygame.Surface):
        """Vẽ Pacman lên màn hình."""
        center_x = self.col * CELL_SIZE + CELL_SIZE // 2
        center_y = self.row * CELL_SIZE + CELL_SIZE // 2
        radius = CELL_SIZE // 2 - 4
        
        if self.mouth_open:
            # Tính góc miệng dựa trên hướng
            if self.direction == 0:    # Phải
                start_angle = 30
            elif self.direction == 1:  # Trái
                start_angle = 210
            elif self.direction == 2:  # Lên
                start_angle = 120
            else:                      # Xuống
                start_angle = 300
            
            # Vẽ hình quạt (Pacman với miệng mở)
            points = [(center_x, center_y)]
            for angle in range(start_angle, start_angle + 300, 10):
                rad = math.radians(angle)
                x = center_x + radius * math.cos(rad)
                y = center_y - radius * math.sin(rad)
                points.append((x, y))
            points.append((center_x, center_y))
            
            if len(points) > 2:
                pygame.draw.polygon(screen, COLORS['YELLOW'], points)
        else:
            # Vẽ Pacman đóng miệng (hình tròn)
            pygame.draw.circle(screen, COLORS['YELLOW'], 
                             (center_x, center_y), radius)
        
        # Vẽ mắt
        eye_offset_x = 5 if self.direction in [0, 2, 3] else -5
        eye_offset_y = -5
        pygame.draw.circle(screen, COLORS['BLACK'], 
                          (center_x + eye_offset_x, center_y + eye_offset_y), 3)


class Ghost:
    """Lớp đại diện cho ma trong game."""
    
    def __init__(self, row: int, col: int, color: Tuple[int, int, int] = None):
        """
        Khởi tạo Ghost.
        
        Args:
            row: Hàng ban đầu
            col: Cột ban đầu
            color: Màu của ghost (None = ngẫu nhiên)
        """
        self.row = row
        self.col = col
        self.start_row = row
        self.start_col = col
        self.move_timer = 0
        self.move_delay = GHOST_MOVE_DELAY
        
        # Màu ngẫu nhiên cho mỗi ghost
        self.color = color or random.choice(GHOST_COLORS)
    
    def update(self, grid: List[List[int]]):
        """
        Cập nhật vị trí ma (di chuyển ngẫu nhiên).
        
        Args:
            grid: Ma trận bản đồ
        """
        self.move_timer += 1
        if self.move_timer >= self.move_delay:
            self.move_timer = 0
            
            # Di chuyển ngẫu nhiên
            directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            random.shuffle(directions)
            
            for drow, dcol in directions:
                new_row = self.row + drow
                new_col = self.col + dcol
                
                if 0 <= new_row < len(grid) and 0 <= new_col < len(grid[0]):
                    if grid[new_row][new_col] != WALL:
                        self.row = new_row
                        self.col = new_col
                        break
    
    def reset(self):
        """Đặt lại vị trí ban đầu."""
        self.row = self.start_row
        self.col = self.start_col
    
    def draw(self, screen: pygame.Surface):
        """Vẽ ma lên màn hình."""
        center_x = self.col * CELL_SIZE + CELL_SIZE // 2
        center_y = self.row * CELL_SIZE + CELL_SIZE // 2
        radius = CELL_SIZE // 2 - 4
        
        # Phần trên (bán nguyệt)
        pygame.draw.circle(screen, self.color, (center_x, center_y - 2), radius)
        
        # Phần dưới (hình chữ nhật)
        pygame.draw.rect(screen, self.color, 
                        (center_x - radius, center_y - 2, radius * 2, radius))
        
        # Vẽ răng cưa phía dưới
        wave_points = []
        wave_y = center_y + radius - 4
        for i in range(5):
            x = center_x - radius + i * (radius * 2 // 4)
            wave_points.append((x, wave_y))
            wave_points.append((x + radius // 4, wave_y + 6))
        wave_points.append((center_x + radius, wave_y))
        wave_points.append((center_x + radius, center_y - 2))
        wave_points.append((center_x - radius, center_y - 2))
        
        if len(wave_points) >= 3:
            pygame.draw.polygon(screen, self.color, wave_points)
        
        # Vẽ mắt
        pygame.draw.circle(screen, COLORS['WHITE'], 
                          (center_x - 6, center_y - 5), 5)
        pygame.draw.circle(screen, COLORS['WHITE'], 
                          (center_x + 6, center_y - 5), 5)
        pygame.draw.circle(screen, COLORS['BLUE'], 
                          (center_x - 5, center_y - 5), 3)
        pygame.draw.circle(screen, COLORS['BLUE'], 
                          (center_x + 7, center_y - 5), 3)