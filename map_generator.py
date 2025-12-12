"""
map_generator.py
================
Lớp tạo bản đồ mê cung ngẫu nhiên cho game Pacman.

Sử dụng thuật toán Recursive Backtracking (DFS) để tạo mê cung.
"""

import random
from typing import List, Tuple, Optional
from collections import deque

from constants import WALL, PATH, PACMAN, HOME, GHOST


class MapGenerator:
    """
    Lớp tạo bản đồ mê cung ngẫu nhiên.
    
    Thuật toán Recursive Backtracking:
    1. Bắt đầu với lưới toàn tường
    2. Chọn một ô bắt đầu, đánh dấu là đường đi
    3. Chọn ngẫu nhiên một hướng chưa thăm, phá tường để đi
    4. Đệ quy cho đến khi không còn hướng nào
    5. Backtrack và tiếp tục
    6. Thêm các đường đi phụ để tăng tính kết nối
    """
    
    def __init__(self, width: int, height: int):
        """
        Khởi tạo generator với kích thước bản đồ.
        
        Args:
            width: Chiều rộng bản đồ (số cột)
            height: Chiều cao bản đồ (số hàng)
        """
        # Đảm bảo kích thước là số lẻ để thuật toán hoạt động đúng
        self.width = width if width % 2 == 1 else width + 1
        self.height = height if height % 2 == 1 else height + 1
        
        # Các hướng di chuyển: (delta_row, delta_col)
        self.directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]
    
    def generate(self, num_ghosts: int = 2, 
                 extra_paths_ratio: float = 0.15) -> List[List[int]]:
        """
        Tạo bản đồ mê cung ngẫu nhiên hoàn chỉnh.
        
        Args:
            num_ghosts: Số lượng ma trong bản đồ
            extra_paths_ratio: Tỷ lệ đường đi phụ thêm vào (0.0 - 1.0)
            
        Returns:
            Ma trận 2D biểu diễn bản đồ
        """
        # Bước 1: Khởi tạo lưới toàn tường
        grid = [[WALL for _ in range(self.width)] for _ in range(self.height)]
        
        # Bước 2: Tạo mê cung bằng thuật toán Recursive Backtracking
        self._generate_maze(grid)
        
        # Bước 3: Thêm các đường đi phụ
        self._add_extra_paths(grid, extra_paths_ratio)
        
        # Bước 4: Đặt Pacman ở góc trên trái
        pacman_pos = self._find_valid_position(grid, prefer_top_left=True)
        if pacman_pos:
            grid[pacman_pos[0]][pacman_pos[1]] = PACMAN
        
        # Bước 5: Đặt Home ở góc dưới phải
        home_pos = self._find_valid_position(grid, prefer_bottom_right=True)
        if home_pos:
            grid[home_pos[0]][home_pos[1]] = HOME
        
        # Bước 6: Đặt các Ghost
        self._place_ghosts(grid, num_ghosts, pacman_pos, home_pos)
        
        # Bước 7: Đảm bảo có đường đi từ Pacman đến Home
        if pacman_pos and home_pos:
            if not self._is_path_exists(grid, pacman_pos, home_pos):
                # Nếu không có đường, tạo lại bản đồ
                return self.generate(num_ghosts, extra_paths_ratio)
        
        return grid
    
    def _generate_maze(self, grid: List[List[int]]):
        """
        Tạo mê cung sử dụng thuật toán Recursive Backtracking (DFS).
        
        Thuật toán:
        1. Chọn ô bắt đầu (1,1)
        2. Đánh dấu ô hiện tại là đường đi
        3. Lấy danh sách các ô lân cận chưa thăm (cách 2 ô)
        4. Nếu có ô chưa thăm:
           - Chọn ngẫu nhiên một ô
           - Phá tường giữa ô hiện tại và ô được chọn
           - Đệ quy với ô được chọn
        5. Nếu không còn ô nào, backtrack
        """
        # Stack để thực hiện DFS
        stack = [(1, 1)]
        grid[1][1] = PATH
        
        while stack:
            current_row, current_col = stack[-1]
            
            # Tìm các ô lân cận chưa thăm
            neighbors = []
            for dr, dc in self.directions:
                new_row = current_row + dr
                new_col = current_col + dc
                
                if (1 <= new_row < self.height - 1 and 
                    1 <= new_col < self.width - 1 and
                    grid[new_row][new_col] == WALL):
                    neighbors.append((new_row, new_col, dr // 2, dc // 2))
            
            if neighbors:
                # Chọn ngẫu nhiên một neighbor
                next_row, next_col, wall_dr, wall_dc = random.choice(neighbors)
                
                # Phá tường giữa ô hiện tại và neighbor
                wall_row = current_row + wall_dr
                wall_col = current_col + wall_dc
                grid[wall_row][wall_col] = PATH
                
                # Đánh dấu neighbor là đường đi
                grid[next_row][next_col] = PATH
                
                # Thêm neighbor vào stack
                stack.append((next_row, next_col))
            else:
                # Backtrack
                stack.pop()
    
    def _add_extra_paths(self, grid: List[List[int]], ratio: float):
        """
        Thêm các đường đi phụ để tạo nhiều lựa chọn đường hơn.
        
        Args:
            grid: Ma trận bản đồ
            ratio: Tỷ lệ tường được phá bỏ (0.0 - 1.0)
        """
        walls_to_remove = []
        
        # Tìm các tường có thể phá
        for row in range(2, self.height - 2):
            for col in range(2, self.width - 2):
                if grid[row][col] == WALL:
                    # Kiểm tra tường nằm giữa 2 đường đi
                    if (grid[row-1][col] == PATH and grid[row+1][col] == PATH and
                        grid[row][col-1] == WALL and grid[row][col+1] == WALL):
                        walls_to_remove.append((row, col))
                    elif (grid[row][col-1] == PATH and grid[row][col+1] == PATH and
                          grid[row-1][col] == WALL and grid[row+1][col] == WALL):
                        walls_to_remove.append((row, col))
        
        # Phá ngẫu nhiên một số tường
        num_to_remove = int(len(walls_to_remove) * ratio)
        random.shuffle(walls_to_remove)
        
        for i in range(min(num_to_remove, len(walls_to_remove))):
            row, col = walls_to_remove[i]
            grid[row][col] = PATH
    
    def _find_valid_position(self, grid: List[List[int]], 
                            prefer_top_left: bool = False,
                            prefer_bottom_right: bool = False) -> Optional[Tuple[int, int]]:
        """
        Tìm vị trí hợp lệ (đường đi) trong bản đồ.
        
        Args:
            grid: Ma trận bản đồ
            prefer_top_left: Ưu tiên góc trên trái
            prefer_bottom_right: Ưu tiên góc dưới phải
            
        Returns:
            Tọa độ (row, col) hoặc None
        """
        valid_positions = []
        
        for row in range(1, self.height - 1):
            for col in range(1, self.width - 1):
                if grid[row][col] == PATH:
                    valid_positions.append((row, col))
        
        if not valid_positions:
            return None
        
        if prefer_top_left:
            valid_positions.sort(key=lambda p: p[0] + p[1])
            return valid_positions[0]
        
        if prefer_bottom_right:
            valid_positions.sort(key=lambda p: p[0] + p[1], reverse=True)
            return valid_positions[0]
        
        return random.choice(valid_positions)
    
    def _place_ghosts(self, grid: List[List[int]], num_ghosts: int,
                     pacman_pos: Optional[Tuple[int, int]],
                     home_pos: Optional[Tuple[int, int]]):
        """
        Đặt các Ghost ở vị trí ngẫu nhiên, tránh xa Pacman và Home.
        """
        valid_positions = []
        
        for row in range(1, self.height - 1):
            for col in range(1, self.width - 1):
                if grid[row][col] == PATH:
                    dist_to_pacman = float('inf')
                    dist_to_home = float('inf')
                    
                    if pacman_pos:
                        dist_to_pacman = abs(row - pacman_pos[0]) + abs(col - pacman_pos[1])
                    if home_pos:
                        dist_to_home = abs(row - home_pos[0]) + abs(col - home_pos[1])
                    
                    if dist_to_pacman >= 4 and dist_to_home >= 4:
                        valid_positions.append((row, col))
        
        random.shuffle(valid_positions)
        for i in range(min(num_ghosts, len(valid_positions))):
            row, col = valid_positions[i]
            grid[row][col] = GHOST
    
    def _is_path_exists(self, grid: List[List[int]], 
                       start: Tuple[int, int], 
                       goal: Tuple[int, int]) -> bool:
        """
        Kiểm tra có đường đi từ start đến goal không (BFS).
        """
        if start == goal:
            return True
        
        visited = set()
        queue = deque([start])
        visited.add(start)
        
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        
        while queue:
            row, col = queue.popleft()
            
            for dr, dc in directions:
                new_row, new_col = row + dr, col + dc
                
                if (0 <= new_row < self.height and 
                    0 <= new_col < self.width and
                    (new_row, new_col) not in visited and
                    grid[new_row][new_col] != WALL):
                    
                    if (new_row, new_col) == goal:
                        return True
                    
                    visited.add((new_row, new_col))
                    queue.append((new_row, new_col))
        
        return False