"""
main.py
=======
File chính để khởi chạy game Pacman.

Cách chạy:
    python main.py

Yêu cầu:
    pip install pygame
"""

from game import PacmanGame


def print_welcome():
    """In thông tin hướng dẫn khi khởi động game."""
    print("=" * 65)
    print("     🎮 PACMAN GAME - TÌM ĐƯỜNG A* (BẢN ĐỒ NGẪU NHIÊN) 🎮")
    print("=" * 65)
    print()
    print("📋 HƯỚNG DẪN CHƠI:")
    print("-" * 65)
    print("  ⌨️  PHÍM TẮT:")
    print("      ↑ ↓ ← →   : Di chuyển Pacman")
    print("      Space     : Tìm đường về nhà (thuật toán A*)")
    print("      N         : Tạo bản đồ mới")
    print("      R         : Reset game (giữ nguyên bản đồ)")
    print()
    print("  🖱️  NÚT BẤM:")
    print("      [Tìm đường A*]  : Hiển thị đường đi ngắn nhất")
    print("      [Tự động đi]    : Pacman tự di chuyển theo đường A*")
    print("      [Reset]         : Chơi lại với bản đồ hiện tại")
    print("      [Bản đồ mới]    : Tạo mê cung ngẫu nhiên mới")
    print()
    print("📖 CHÚ THÍCH:")
    print("-" * 65)
    print("  🟡 Pacman      - Nhân vật chính")
    print("  🟢 Home        - Đích đến (nhà)")
    print("  🔵 Tường       - Không đi qua được")
    print("  🟠 Đường A*    - Đường đi tìm được")
    print("  👻 Ghost       - Ma (di chuyển ngẫu nhiên)")
    print("  ⚪ Điểm        - Ăn để ghi điểm")
    print()
    print("=" * 65)
    print("🚀 Đang khởi động game...")
    print("=" * 65)
    print()


def main():
    """Hàm khởi chạy game."""
    print_welcome()
    
    # Tạo và chạy game
    game = PacmanGame()
    game.run()
    
    print()
    print("=" * 65)
    print("👋 Cảm ơn bạn đã chơi! Hẹn gặp lại!")
    print("=" * 65)


if __name__ == "__main__":
    main()