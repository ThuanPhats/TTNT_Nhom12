"""
constants.py
============
Chứa tất cả hằng số, cấu hình và màu sắc cho game.
"""

import pygame

# ============================================================================
# KHỞI TẠO PYGAME
# ============================================================================

pygame.init()
pygame.font.init()

# ============================================================================
# KÍCH THƯỚC MÀN HÌNH VÀ Ô LƯỚI
# ============================================================================

CELL_SIZE = 40          # Kích thước mỗi ô (pixel)
GRID_WIDTH = 21         # Số ô theo chiều ngang (nên là số lẻ)
GRID_HEIGHT = 15        # Số ô theo chiều dọc (nên là số lẻ)
PANEL_HEIGHT = 80       # Chiều cao panel điều khiển

SCREEN_WIDTH = GRID_WIDTH * CELL_SIZE
SCREEN_HEIGHT = GRID_HEIGHT * CELL_SIZE + PANEL_HEIGHT

# ============================================================================
# MÀU SẮC
# ============================================================================

COLORS = {
    'BLACK': (0, 0, 0),
    'WHITE': (255, 255, 255),
    'BLUE': (33, 33, 222),          # Tường
    'YELLOW': (255, 255, 0),         # Pacman
    'GREEN': (0, 255, 0),            # Nhà (Home)
    'GRAY': (40, 40, 40),            # Đường đi
    'RED': (255, 0, 0),              # Ma (Ghost)
    'ORANGE': (255, 165, 0),         # Đường đi A*
    'DARK_GRAY': (60, 60, 60),       # Nút bấm
    'LIGHT_BLUE': (100, 149, 237),   # Nút hover
    'PURPLE': (148, 0, 211),         # Nút tạo map mới
    'PINK': (255, 105, 180),         # Ghost màu hồng
    'CYAN': (0, 255, 255),           # Ghost màu cyan
    'BROWN': (139, 69, 19),          # Mái nhà
}

# ============================================================================
# CÁC LOẠI Ô TRONG BẢN ĐỒ
# ============================================================================

WALL = 1        # Tường - không đi qua được
PATH = 0        # Đường đi
PACMAN = 2      # Vị trí xuất phát Pacman
HOME = 3        # Nhà - đích đến
GHOST = 4       # Ma

# ============================================================================
# FONT CHỮ
# ============================================================================

FONT_SMALL = pygame.font.Font(None, 24)
FONT_MEDIUM = pygame.font.Font(None, 32)
FONT_LARGE = pygame.font.Font(None, 48)

# ============================================================================
# CẤU HÌNH GAME
# ============================================================================

FPS = 60                    # Frames per second
NUM_GHOSTS = 3              # Số lượng ma
EXTRA_PATHS_RATIO = 0.2     # Tỷ lệ đường đi phụ (0.0 - 1.0)
GHOST_MOVE_DELAY = 30       # Frames giữa các lần ghost di chuyển
AUTO_MOVE_DELAY = 12        # Frames giữa các lần auto move
MESSAGE_DURATION = 180      # Frames hiển thị message

# ============================================================================
# MÀU GHOST NGẪU NHIÊN
# ============================================================================

GHOST_COLORS = [
    COLORS['RED'],
    COLORS['PINK'],
    COLORS['CYAN'],
    COLORS['ORANGE'],
]