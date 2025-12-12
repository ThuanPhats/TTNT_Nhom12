# 🎮 Pacman Game với Thuật toán A*

Game Pacman đơn giản với tính năng tự động tìm đường về nhà sử dụng thuật toán A*.
Bản đồ được tạo ngẫu nhiên mỗi lần chơi.

## 📁 Cấu trúc thư mục

pacman_game/
├── main.py # File chính để chạy game
├── constants.py # Hằng số và cấu hình
├── map_generator.py # Tạo bản đồ ngẫu nhiên (Recursive Backtracking)
├── pathfinder.py # Thuật toán A*
├── entities.py # Pacman, Ghost, Button
├── game.py # Logic game chính
└── README.md # Hướng dẫn


## 🚀 Cài đặt và chạy

```bash
# Cài đặt Pygame
pip install pygame

# Chạy game
python main.py

🎯 Cách chơi
Phím	Chức năng
↑ ↓ ← →	Di chuyển Pacman
Space	Tìm đường A*
N	Tạo bản đồ mới
R	Reset game

Nút bấm
Tìm đường A*: Hiển thị đường đi ngắn nhất
Tự động đi: Pacman tự di chuyển theo đường A*
Reset: Chơi lại với bản đồ hiện tại
Bản đồ mới: Tạo mê cung ngẫu nhiên mới

🧠 Thuật toán
A* Pathfinding
g(n): Chi phí từ điểm bắt đầu đến node n
h(n): Heuristic (Manhattan distance) từ n đến đích
f(n) = g(n) + h(n): Tổng chi phí ước lượng
Maze Generation (Recursive Backtracking)
Khởi tạo lưới toàn tường
DFS để tạo đường đi
Thêm đường phụ để tăng kết nối
Đặt Pacman, Home, Ghost