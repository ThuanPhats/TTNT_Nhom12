"""
pathfinder.py
=============
Cài đặt thuật toán A* để tìm đường đi ngắn nhất trên lưới.

Thuật toán A* kết hợp:
- g(n): Chi phí thực tế từ điểm bắt đầu đến node n
- h(n): Heuristic (Manhattan distance) từ n đến đích
- f(n) = g(n) + h(n): Tổng chi phí ước lượng
"""

import heapq
from typing import List, Tuple, Optional, Dict, Set
from dataclasses import dataclass, field

from constants import WALL


@dataclass(order=True)
class Node:
    """
    Node đại diện cho một ô trong thuật toán A*.
    
    Attributes:
        f: Tổng chi phí (f = g + h)
        g: Chi phí từ điểm bắt đầu đến node hiện tại
        h: Heuristic - ước lượng chi phí từ node đến đích
        position: Tọa độ (row, col) của node
        parent: Node cha (để truy vết đường đi)
    """
    f: int
    g: int = field(compare=False)
    h: int = field(compare=False)
    position: Tuple[int, int] = field(compare=False)
    parent: Optional['Node'] = field(default=None, compare=False)


class AStarPathfinder:
    """
    Lớp cài đặt thuật toán A* để tìm đường đi ngắn nhất.
    
    A* sử dụng:
    - Open List: Các node cần xét (priority queue theo f)
    - Closed Set: Các node đã xét xong
    """
    
    def __init__(self, grid: List[List[int]]):
        """
        Khởi tạo pathfinder với bản đồ lưới.
        
        Args:
            grid: Ma trận 2D biểu diễn bản đồ (1 = tường, 0 = đường đi)
        """
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if self.rows > 0 else 0
        
        # Các hướng di chuyển: lên, xuống, trái, phải
        self.directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    @staticmethod
    def manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
        """
        Tính khoảng cách Manhattan giữa 2 điểm.
        
        Manhattan distance = |x1 - x2| + |y1 - y2|
        Heuristic phù hợp cho di chuyển 4 hướng trên lưới.
        
        Args:
            pos1: Tọa độ điểm 1 (row, col)
            pos2: Tọa độ điểm 2 (row, col)
            
        Returns:
            Khoảng cách Manhattan
        """
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
    
    def is_valid_position(self, row: int, col: int) -> bool:
        """
        Kiểm tra vị trí có hợp lệ và đi được không.
        
        Args:
            row: Chỉ số hàng
            col: Chỉ số cột
            
        Returns:
            True nếu vị trí hợp lệ và không phải tường
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col] != WALL
        return False
    
    def get_neighbors(self, position: Tuple[int, int]) -> List[Tuple[int, int]]:
        """
        Lấy danh sách các ô lân cận đi được.
        
        Args:
            position: Vị trí hiện tại (row, col)
            
        Returns:
            Danh sách các vị trí lân cận hợp lệ
        """
        neighbors = []
        row, col = position
        
        for dr, dc in self.directions:
            new_row, new_col = row + dr, col + dc
            if self.is_valid_position(new_row, new_col):
                neighbors.append((new_row, new_col))
        
        return neighbors
    
    def find_path(self, start: Tuple[int, int], 
                  goal: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
        """
        Tìm đường đi ngắn nhất từ start đến goal bằng A*.
        
        Các bước của thuật toán:
        1. Khởi tạo open list với node bắt đầu
        2. Lặp cho đến khi open list rỗng:
           a. Lấy node có f nhỏ nhất từ open list
           b. Nếu đó là đích -> truy vết và trả về đường đi
           c. Thêm node vào closed set
           d. Xét các neighbor và cập nhật nếu tốt hơn
        3. Nếu open list rỗng mà chưa tìm thấy -> không có đường
        
        Args:
            start: Vị trí bắt đầu (row, col)
            goal: Vị trí đích (row, col)
            
        Returns:
            Danh sách các vị trí tạo thành đường đi, hoặc None
        """
        # Kiểm tra điểm bắt đầu và kết thúc hợp lệ
        if not self.is_valid_position(start[0], start[1]):
            return None
        if not self.is_valid_position(goal[0], goal[1]):
            return None
        
        # Khởi tạo node bắt đầu
        h_start = self.manhattan_distance(start, goal)
        start_node = Node(f=h_start, g=0, h=h_start, position=start, parent=None)
        
        # Open List: Priority queue chứa các node cần xét
        open_list: List[Node] = []
        heapq.heappush(open_list, start_node)
        
        # Dictionary để truy cập nhanh node theo vị trí
        open_dict: Dict[Tuple[int, int], Node] = {start: start_node}
        
        # Closed Set: Tập các vị trí đã xét xong
        closed_set: Set[Tuple[int, int]] = set()
        
        while open_list:
            # Lấy node có f nhỏ nhất
            current = heapq.heappop(open_list)
            current_pos = current.position
            
            # Bỏ qua nếu đã xét rồi
            if current_pos in closed_set:
                continue
            
            # Xóa khỏi open_dict
            if current_pos in open_dict:
                del open_dict[current_pos]
            
            # Kiểm tra đã đến đích chưa
            if current_pos == goal:
                # Truy vết đường đi từ đích về nguồn
                path = []
                node = current
                while node is not None:
                    path.append(node.position)
                    node = node.parent
                path.reverse()
                return path
            
            # Đánh dấu đã xét
            closed_set.add(current_pos)
            
            # Xét các neighbor
            for neighbor_pos in self.get_neighbors(current_pos):
                if neighbor_pos in closed_set:
                    continue
                
                # Tính chi phí mới
                new_g = current.g + 1  # Chi phí mỗi bước = 1
                new_h = self.manhattan_distance(neighbor_pos, goal)
                new_f = new_g + new_h
                
                if neighbor_pos in open_dict:
                    existing_node = open_dict[neighbor_pos]
                    # Nếu đường mới tốt hơn, cập nhật
                    if new_g < existing_node.g:
                        new_node = Node(f=new_f, g=new_g, h=new_h, 
                                       position=neighbor_pos, parent=current)
                        heapq.heappush(open_list, new_node)
                        open_dict[neighbor_pos] = new_node
                else:
                    # Thêm node mới vào open list
                    new_node = Node(f=new_f, g=new_g, h=new_h, 
                                   position=neighbor_pos, parent=current)
                    heapq.heappush(open_list, new_node)
                    open_dict[neighbor_pos] = new_node
        
        # Không tìm được đường đi
        return None