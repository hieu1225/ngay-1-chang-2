# anime_manager/main.py
import tkinter as tk
from tkinter import ttk # Import ttk để dùng style
from app_logic import AppLogic
from ui_components import LoginWindow, RegisterWindow, MainAppWindow
import db_logic # Để gọi setup_database
import os # Để tạo thư mục IMAGE_UPLOAD_DIR nếu chưa có
from config import IMAGE_UPLOAD_DIR # Để tạo thư mục

class AppController(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Anime Manager")
        self.withdraw() # Ẩn cửa sổ Tk root ban đầu

        # Khởi tạo logic ứng dụng       
        self.app_logic = AppLogic()

        # Thiết lập Style cho ttk (tùy chọn)
        self.style = ttk.Style(self)
        # Thử các theme có sẵn: 'clam', 'alt', 'default', 'classic'
        # Một số hệ thống có thể có 'vista' (Windows), 'aqua' (macOS)
        available_themes = self.style.theme_names()
        # print(f"Available themes: {available_themes}")
        desired_theme = 'clam' # hoặc 'vista' nếu trên Windows và có
        if desired_theme in available_themes:
            self.style.theme_use(desired_theme)
        else:
            print(f"Theme '{desired_theme}' not available, using default.")
        
        # Custom style cho nút Accent (ví dụ)
        self.style.configure("Accent.TButton", font=("Arial", 10, "bold"), foreground="white")
        # Tìm cách set background cho Accent.TButton (có thể phức tạp hơn tùy theme)
        # Ví dụ cho theme 'clam':
        if self.style.theme_use() == 'clam':
             self.style.map("Accent.TButton",
                background=[('active', '#005fA8'), ('!disabled', '#0078D4')], # Xanh dương
                foreground=[('!disabled', 'white')]
            )


        # Cửa sổ hiện tại (Login, Register, MainApp)
        self.current_window = None
        self.show_login_window()

    def show_login_window(self):
        if self.current_window:
            self.current_window.destroy()
        self.current_window = LoginWindow(self, self, self.show_register_window, self.show_main_app_window)

    def show_register_window(self):
        if self.current_window:
            self.current_window.destroy()
        self.current_window = RegisterWindow(self, self, self.show_login_window)

    def show_main_app_window(self):
        if self.current_window:
            self.current_window.destroy()
        self.current_window = MainAppWindow(self, self, self.handle_logout_action)

    def handle_logout_action(self):
        # Logic logout đã được xử lý trong app_logic.logout()
        # Chỉ cần hiển thị lại cửa sổ login
        self.show_login_window()

if __name__ == "__main__":
    # Đảm bảo thư mục lưu ảnh tồn tại
    if not os.path.exists(IMAGE_UPLOAD_DIR):
        try:
            os.makedirs(IMAGE_UPLOAD_DIR)
            print(f"Đã tạo thư mục: {IMAGE_UPLOAD_DIR}")
        except OSError as e:
            print(f"Không thể tạo thư mục {IMAGE_UPLOAD_DIR}: {e}")
            # Có thể thoát ứng dụng ở đây nếu thư mục ảnh là bắt buộc

    # Thiết lập database (tạo bảng nếu chưa có)
    print("Đang kiểm tra và thiết lập database...")
    db_logic.setup_database() # Gọi hàm này để tạo bảng
    print("Hoàn tất thiết lập database.")

    app = AppController()
    app.mainloop()