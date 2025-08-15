# anime_manager/ui_components.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os 
import threading 
import queue     
from config import IMAGE_UPLOAD_DIR, DEFAULT_ANIME_IMAGE, ITEMS_PER_PAGE 

# --- Constants --- (Giữ nguyên)
FORM_FONT = ("Arial", 11)
BUTTON_FONT = ("Arial", 10, "bold")
LABEL_FONT = ("Arial", 10)
TITLE_FONT = ("Arial", 14, "bold")
STATUS_OPTIONS = ['Đang hoàn thành', 'Xong', 'Chưa xong']
IMAGE_DISPLAY_SIZE = (90, 135) 
TREEVIEW_ROW_HEIGHT = IMAGE_DISPLAY_SIZE[1] + 15 
FORM_IMAGE_PREVIEW_SIZE = (150, 225)

class BaseWindow(tk.Toplevel): # Giữ nguyên
    def __init__(self, master, title, app_controller):
        super().__init__(master)
        self.app_controller = app_controller 
        self.title(title)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.center_window()

    def on_closing(self):
        self.destroy()
        if hasattr(self.master, 'deiconify') and self.master.winfo_exists(): 
             self.master.deiconify() 

    def center_window(self, width_ratio=0.4, height_ratio=0.5):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        width, height = 450, 350 

        if isinstance(self, MainAppWindow):
            width = int(screen_width * 0.85) 
            height = int(screen_height * 0.8)
        elif not isinstance(self, (LoginWindow, RegisterWindow)): 
            width = int(screen_width * width_ratio)
            height = int(screen_height * height_ratio)
        
        self.geometry(f"{width}x{height}")
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')


class LoginWindow(BaseWindow): # Giữ nguyên
    def __init__(self, master, app_controller, show_register_callback, login_success_callback):
        super().__init__(master, "Đăng Nhập", app_controller)
        self.show_register_callback = show_register_callback
        self.login_success_callback = login_success_callback
        self.create_widgets()

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(expand=True, fill=tk.BOTH)
        ttk.Label(main_frame, text="Đăng Nhập Tài Khoản", font=TITLE_FONT).pack(pady=(0, 20))
        form_frame = ttk.Frame(main_frame); form_frame.pack(pady=10)
        ttk.Label(form_frame, text="Tên đăng nhập:", font=LABEL_FONT).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.username_entry = ttk.Entry(form_frame, width=30, font=FORM_FONT)
        self.username_entry.grid(row=0, column=1, padx=5, pady=5); self.username_entry.focus()
        ttk.Label(form_frame, text="Mật khẩu:", font=LABEL_FONT).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.password_entry = ttk.Entry(form_frame, width=30, show="*", font=FORM_FONT)
        self.password_entry.grid(row=1, column=1, padx=5, pady=5)
        self.password_entry.bind("<Return>", lambda event: self.handle_login())
        button_frame = ttk.Frame(main_frame); button_frame.pack(pady=20)
        login_btn = ttk.Button(button_frame, text="Đăng Nhập", command=self.handle_login, style="Accent.TButton")
        login_btn.pack(side=tk.LEFT, padx=10)
        register_btn = ttk.Button(button_frame, text="Đăng Ký", command=self.show_register_callback)
        register_btn.pack(side=tk.LEFT, padx=10)

    def handle_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        success, message = self.app_controller.app_logic.login(username, password)
        if success:
            messagebox.showinfo("Thành công", message, parent=self)
            self.login_success_callback()
            self.destroy()
        else:
            messagebox.showerror("Lỗi", message, parent=self)

    def on_closing(self): 
        if messagebox.askokcancel("Thoát", "Bạn có muốn thoát ứng dụng?", parent=self):
            if hasattr(self.master, 'destroy'): 
                self.master.destroy()
            else: 
                self.destroy()


class RegisterWindow(BaseWindow): # Giữ nguyên
    def __init__(self, master, app_controller, show_login_callback):
        super().__init__(master, "Đăng Ký", app_controller)
        self.show_login_callback = show_login_callback
        self.create_widgets()

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(expand=True, fill=tk.BOTH)
        ttk.Label(main_frame, text="Tạo Tài Khoản Mới", font=TITLE_FONT).pack(pady=(0, 20))
        form_frame = ttk.Frame(main_frame); form_frame.pack(pady=10)
        ttk.Label(form_frame, text="Tên đăng nhập:", font=LABEL_FONT).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.username_entry = ttk.Entry(form_frame, width=30, font=FORM_FONT)
        self.username_entry.grid(row=0, column=1, padx=5, pady=5); self.username_entry.focus()
        ttk.Label(form_frame, text="Mật khẩu:", font=LABEL_FONT).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.password_entry = ttk.Entry(form_frame, width=30, show="*", font=FORM_FONT)
        self.password_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Label(form_frame, text="Xác nhận MK:", font=LABEL_FONT).grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.confirm_password_entry = ttk.Entry(form_frame, width=30, show="*", font=FORM_FONT)
        self.confirm_password_entry.grid(row=2, column=1, padx=5, pady=5)
        self.confirm_password_entry.bind("<Return>", lambda event: self.handle_register())
        button_frame = ttk.Frame(main_frame); button_frame.pack(pady=20)
        register_btn = ttk.Button(button_frame, text="Đăng Ký", command=self.handle_register, style="Accent.TButton")
        register_btn.pack(side=tk.LEFT, padx=10)
        login_btn = ttk.Button(button_frame, text="Quay lại Đăng Nhập", command=self.show_login_callback)
        login_btn.pack(side=tk.LEFT, padx=10)

    def handle_register(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        success, message = self.app_controller.app_logic.register(username, password, confirm_password)
        if success:
            messagebox.showinfo("Thành công", message + "\nVui lòng đăng nhập.", parent=self)
            self.show_login_callback() 
            self.destroy()
        else:
            messagebox.showerror("Lỗi", message, parent=self)

    def on_closing(self): 
        self.destroy()
        if hasattr(self.master, 'deiconify') and self.master.winfo_exists():
            self.master.deiconify()

class MainAppWindow(BaseWindow):
    def __init__(self, master, app_controller, logout_callback):
        super().__init__(master, "Quản Lý Anime", app_controller)
        self.logout_callback = logout_callback
        self.selected_anime_id = None
        self.selected_image_path = None 
        self.current_displayed_image_path = None 
        self.anime_photo_references = [] 
        self.detail_photo_reference = None 
        self.task_queue = queue.Queue()
        self.action_buttons_main = [] 
        self.action_buttons_pagination = [] 
        
        self.create_widgets()
        self.load_initial_data() 
        self.after(100, self.process_task_queue) 

    def process_task_queue(self): 
        try:
            while True: 
                task_name, success, message, data = self.task_queue.get_nowait()
                self.enable_action_buttons() 

                if task_name == "error_in_thread":
                    messagebox.showerror("Lỗi Thread", f"Lỗi trong tác vụ nền:\n{message}", parent=self)
                    self.update_pagination_controls() 
                    continue 

                if success:
                    if task_name in ["add_anime_done", "update_anime_done", "delete_anime_done"]:
                        messagebox.showinfo("Thành công", message, parent=self)
                        self.refresh_anime_list() 
                        if task_name != "update_anime_done": 
                            self.clear_form()
                    elif task_name in ["load_page_done", "search_done", "clear_search_done"]:
                        self.update_anime_tree(data) 
                        if task_name not in ["load_page_done", "update_anime_done"]: 
                             self.clear_form()
                else: 
                    messagebox.showerror("Lỗi", message, parent=self)
                
                self.update_pagination_controls() 
        except queue.Empty:
            pass 
        finally:
            self.after(100, self.process_task_queue) 

    def disable_action_buttons(self): 
        for btn in self.action_buttons_main: btn.config(state=tk.DISABLED)
        for btn in self.action_buttons_pagination: btn.config(state=tk.DISABLED)

    def enable_action_buttons(self): 
        for btn in self.action_buttons_main: btn.config(state=tk.NORMAL)
        self.update_pagination_controls() 

    def create_widgets(self):
        top_bar = ttk.Frame(self, padding=(10,5)); top_bar.pack(fill=tk.X, side=tk.TOP)
        self.welcome_label = ttk.Label(top_bar, text=f"Xin chào: {self.app_controller.app_logic.get_current_username()}", font=LABEL_FONT)
        self.welcome_label.pack(side=tk.LEFT, padx=10)
        logout_button = ttk.Button(top_bar, text="Đăng Xuất", command=self.handle_logout, style="Accent.TButton")
        logout_button.pack(side=tk.RIGHT, padx=10)

        paned_window = ttk.PanedWindow(self, orient=tk.HORIZONTAL); paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        left_pane = ttk.Frame(paned_window, padding=5); paned_window.add(left_pane, weight=2)
        
        search_frame = ttk.Frame(left_pane); search_frame.pack(fill=tk.X, pady=(0,10))
        # ... (search widgets giữ nguyên) ...
        ttk.Label(search_frame, text="Tìm kiếm:", font=LABEL_FONT).pack(side=tk.LEFT, padx=(0,5))
        self.search_entry = ttk.Entry(search_frame, font=FORM_FONT, width=30)
        self.search_entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
        self.search_entry.bind("<Return>", lambda e: self.handle_search_threaded())
        self.search_button = ttk.Button(search_frame, text="Tìm", command=self.handle_search_threaded)
        self.search_button.pack(side=tk.LEFT, padx=5)
        self.clear_search_button = ttk.Button(search_frame, text="Xóa tìm", command=self.handle_clear_search_threaded)
        self.clear_search_button.pack(side=tk.LEFT, padx=5)
        self.action_buttons_main.extend([self.search_button, self.clear_search_button])


        list_frame = ttk.LabelFrame(left_pane, text="Danh sách Anime", padding=10); list_frame.pack(fill=tk.BOTH, expand=True)
        # ... (Treeview setup giữ nguyên như phiên bản trước) ...
        cols_display = ("Hình ảnh", "Tiêu đề", "Tác giả", "Năm", "Tiến độ", "Thể loại")
        tree_cols_data = ("title", "author", "year", "status", "genre") 
        self.anime_tree = ttk.Treeview(list_frame, columns=tree_cols_data, show="headings", height=ITEMS_PER_PAGE)
        self.anime_tree.column("#0", width=IMAGE_DISPLAY_SIZE[0] + 10, stretch=tk.NO, anchor=tk.CENTER)
        self.anime_tree.heading("#0", text=cols_display[0])
        col_widths_data = (200, 120, 60, 100, 120)
        for i, col_key in enumerate(tree_cols_data):
            self.anime_tree.column(col_key, width=col_widths_data[i], anchor=tk.W, stretch=tk.YES, minwidth=col_widths_data[i]//2)
            self.anime_tree.heading(col_key, text=cols_display[i+1])
        style = ttk.Style(self) 
        style.configure("Treeview", rowheight=TREEVIEW_ROW_HEIGHT, font=LABEL_FONT) 
        style.configure("Treeview.Heading", font=BUTTON_FONT)
        tree_scrollbar_y = ttk.Scrollbar(list_frame, orient="vertical", command=self.anime_tree.yview); tree_scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        tree_scrollbar_x = ttk.Scrollbar(list_frame, orient="horizontal", command=self.anime_tree.xview); tree_scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.anime_tree.configure(yscrollcommand=tree_scrollbar_y.set, xscrollcommand=tree_scrollbar_x.set)
        self.anime_tree.pack(fill=tk.BOTH, expand=True)
        self.anime_tree.bind("<<TreeviewSelect>>", self.on_anime_select)

        # --- Pagination Frame ---
        # Tạo container cho pagination và pack nó ngay, nó sẽ luôn ở đó.
        self.pagination_frame_container = ttk.Frame(left_pane, padding=(0, 5, 0, 0))
        self.pagination_frame_container.pack(fill=tk.X, side=tk.BOTTOM, pady=(5,0)) # Pack ở dưới cùng của left_pane

        self.prev_button = ttk.Button(self.pagination_frame_container, text="<< Trước", command=self.handle_prev_page_threaded)
        self.page_label = ttk.Label(self.pagination_frame_container, text="Trang 1/1", font=LABEL_FONT)
        self.next_button = ttk.Button(self.pagination_frame_container, text="Sau >>", command=self.handle_next_page_threaded)
        
        # Các nút này sẽ được pack/pack_forget bên trong update_pagination_controls
        # nhưng chúng thuộc về self.pagination_frame_container
        self.action_buttons_pagination.extend([self.prev_button, self.next_button])
        # --- Kết thúc Pagination Frame ---

        # ... (Right pane và form setup )
        right_pane = ttk.Frame(paned_window, padding=5); paned_window.add(right_pane, weight=1)
        form_container = ttk.LabelFrame(right_pane, text="Thông tin Anime", padding=15); form_container.pack(fill=tk.BOTH, expand=True)
        fields = ["Tiêu đề:", "Tác giả:", "Năm:", "Tiến độ:", "Thể loại:"]
        self.form_entries = {}
        for i, field_text in enumerate(fields):
            ttk.Label(form_container, text=field_text, font=LABEL_FONT).grid(row=i, column=0, padx=5, pady=7, sticky="w")
            if field_text == "Tiến độ:":
                self.form_entries[field_text] = ttk.Combobox(form_container, values=STATUS_OPTIONS, state="readonly", font=FORM_FONT, width=28)
                self.form_entries[field_text].set(STATUS_OPTIONS[0]) 
            else:
                self.form_entries[field_text] = ttk.Entry(form_container, font=FORM_FONT, width=30)
            self.form_entries[field_text].grid(row=i, column=1, padx=5, pady=7, sticky="ew")
        form_container.grid_columnconfigure(1, weight=1)
        ttk.Label(form_container, text="Hình ảnh:", font=LABEL_FONT).grid(row=len(fields), column=0, padx=5, pady=7, sticky="w")
        self.image_path_label = ttk.Label(form_container, text="Chưa chọn ảnh", font=LABEL_FONT, wraplength=220) 
        self.image_path_label.grid(row=len(fields), column=1, padx=5, pady=7, sticky="w")
        choose_image_button = ttk.Button(form_container, text="Chọn Ảnh", command=self.handle_choose_image)
        choose_image_button.grid(row=len(fields)+1, column=0, columnspan=2, pady=(10,5))
        self.form_image_preview_label = ttk.Label(form_container)
        self.form_image_preview_label.grid(row=len(fields)+2, column=0, columnspan=2, pady=(5,15))
        self.set_default_form_image()
        action_button_frame = ttk.Frame(form_container); action_button_frame.grid(row=len(fields)+3, column=0, columnspan=2, pady=15)
        self.add_btn = ttk.Button(action_button_frame, text="Thêm", command=self.handle_add_anime_threaded, style="Accent.TButton")
        self.add_btn.pack(side=tk.LEFT, padx=5)
        self.update_btn = ttk.Button(action_button_frame, text="Sửa", command=self.handle_update_anime_threaded)
        self.update_btn.pack(side=tk.LEFT, padx=5)
        self.delete_btn = ttk.Button(action_button_frame, text="Xóa", command=self.handle_delete_anime_threaded)
        self.delete_btn.pack(side=tk.LEFT, padx=5)
        clear_btn = ttk.Button(action_button_frame, text="Làm mới Form", command=self.clear_form) 
        clear_btn.pack(side=tk.LEFT, padx=5)
        self.action_buttons_main.extend([self.add_btn, self.update_btn, self.delete_btn]) 


    def run_task_in_thread(self, task_func, args_tuple, task_name_on_done): 
        self.disable_action_buttons() 
        def wrapper():
            try:
                success, message, data = task_func(*args_tuple)
                self.task_queue.put((task_name_on_done, success, message, data))
            except Exception as e:
                import traceback
                error_msg = f"{type(e).__name__}: {e}\n{traceback.format_exc()}"
                self.task_queue.put(("error_in_thread", False, error_msg, None))
        thread = threading.Thread(target=wrapper, daemon=True)
        thread.start()

    def load_initial_data(self): 
        self.run_task_in_thread(self.app_controller.app_logic.load_anime_page, (1,), "load_page_done")
    
    def refresh_anime_list(self): 
         self.run_task_in_thread(self.app_controller.app_logic.load_anime_page, (self.app_controller.app_logic.current_page,), "load_page_done")

    def update_anime_tree(self, anime_list_of_dicts): 
        for item in self.anime_tree.get_children(): self.anime_tree.delete(item)
        self.anime_photo_references.clear()
        if anime_list_of_dicts:
            for anime_data in anime_list_of_dicts: 
                img_display = None
                image_path = anime_data.get('image_path') 
                if image_path and os.path.exists(image_path): 
                    print(f"DEBUG UI: Trying to load image: {image_path}") 
                    try:
                        img = Image.open(image_path)
                        img.thumbnail(IMAGE_DISPLAY_SIZE) 
                        photo = ImageTk.PhotoImage(img)
                        self.anime_photo_references.append(photo) 
                        img_display = photo
                    except Exception as e: 
                        print(f"ERROR UI: Could not load image {image_path} for treeview: {e}")
                elif image_path: 
                    print(f"WARNING UI: Image path exists in DB but file not found: {image_path}")

                values_for_tree = (
                    anime_data.get('title', ''), anime_data.get('author', ''),
                    anime_data.get('year', ''), anime_data.get('status', ''),
                    anime_data.get('genre', '')
                )
                item_id = anime_data.get('id') 
                if item_id is None:
                    print(f"WARNING UI: Anime data is missing ID: {anime_data.get('title')}")
                    continue 
                
                if img_display:
                    self.anime_tree.insert("", tk.END, iid=item_id, image=img_display, values=values_for_tree)
                else:
                    self.anime_tree.insert("", tk.END, iid=item_id, text="", values=values_for_tree)
    
    # ... (Các hàm handle_*_threaded, on_anime_select, set_default_form_image, handle_choose_image, clear_form, handle_logout, on_closing giữ nguyên) ...
    def handle_add_anime_threaded(self): 
        title = self.form_entries["Tiêu đề:"].get()
        if not title: messagebox.showerror("Lỗi", "Tiêu đề không được để trống.", parent=self); return
        args = (title, self.form_entries["Tác giả:"].get(), self.form_entries["Năm:"].get(),
                self.form_entries["Tiến độ:"].get(), self.form_entries["Thể loại:"].get(), 
                self.selected_image_path)
        self.run_task_in_thread(self.app_controller.app_logic.add_anime, args, "add_anime_done")

    def handle_update_anime_threaded(self): # Giữ nguyên
        if not self.selected_anime_id: messagebox.showwarning("Chú ý", "Vui lòng chọn anime để sửa.", parent=self); return
        title = self.form_entries["Tiêu đề:"].get()
        if not title: messagebox.showerror("Lỗi", "Tiêu đề không được để trống.", parent=self); return
        args = (self.selected_anime_id, title, self.form_entries["Tác giả:"].get(), 
                self.form_entries["Năm:"].get(), self.form_entries["Tiến độ:"].get(), 
                self.form_entries["Thể loại:"].get(), self.selected_image_path, 
                self.current_displayed_image_path)
        self.run_task_in_thread(self.app_controller.app_logic.update_anime, args, "update_anime_done")

    def handle_delete_anime_threaded(self): # Giữ nguyên
        if not self.selected_anime_id: messagebox.showwarning("Chú ý", "Vui lòng chọn anime để xóa.", parent=self); return
        if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa anime này?", parent=self):
            self.run_task_in_thread(self.app_controller.app_logic.delete_anime, (self.selected_anime_id,), "delete_anime_done")

    def handle_search_threaded(self): # Giữ nguyên
        search_term = self.search_entry.get()
        self.run_task_in_thread(self.app_controller.app_logic.search_anime, (search_term,), "search_done")

    def handle_clear_search_threaded(self): # Giữ nguyên
        self.search_entry.delete(0, tk.END)
        self.run_task_in_thread(self.app_controller.app_logic.clear_search, (), "clear_search_done")

    def handle_next_page_threaded(self): # Giữ nguyên
        self.run_task_in_thread(self.app_controller.app_logic.next_page, (), "load_page_done")

    def handle_prev_page_threaded(self): # Giữ nguyên
        self.run_task_in_thread(self.app_controller.app_logic.prev_page, (), "load_page_done")

    def on_anime_select(self, event): # Giữ nguyên
        selected_items = self.anime_tree.selection()
        if not selected_items: self.clear_form(); return
        self.selected_anime_id = self.anime_tree.selection()[0]
        anime_data = self.app_controller.app_logic.get_anime_details(self.selected_anime_id)
        if anime_data:
            self.form_entries["Tiêu đề:"].delete(0, tk.END); self.form_entries["Tiêu đề:"].insert(0, anime_data.get('title', ''))
            self.form_entries["Tác giả:"].delete(0, tk.END); self.form_entries["Tác giả:"].insert(0, anime_data.get('author', ''))
            self.form_entries["Năm:"].delete(0, tk.END); self.form_entries["Năm:"].insert(0, str(anime_data.get('year', '')))
            self.form_entries["Thể loại:"].delete(0, tk.END); self.form_entries["Thể loại:"].insert(0, anime_data.get('genre', ''))
            status = anime_data.get('status', STATUS_OPTIONS[0])
            self.form_entries["Tiến độ:"].set(status if status in STATUS_OPTIONS else STATUS_OPTIONS[0])
            self.current_displayed_image_path = anime_data.get('image_path')
            self.selected_image_path = None 
            path_to_display = os.path.basename(self.current_displayed_image_path) if self.current_displayed_image_path and os.path.exists(self.current_displayed_image_path) else "Chưa có ảnh"
            self.image_path_label.config(text=path_to_display)
            if self.current_displayed_image_path and os.path.exists(self.current_displayed_image_path):
                try:
                    img = Image.open(self.current_displayed_image_path)
                    img.thumbnail(FORM_IMAGE_PREVIEW_SIZE) 
                    photo = ImageTk.PhotoImage(img)
                    self.form_image_preview_label.config(image=photo); self.detail_photo_reference = photo 
                except Exception as e: print(f"Lỗi hiển thị ảnh chi tiết: {e}"); self.set_default_form_image()
            else: self.set_default_form_image()
        else: self.clear_form()
            
    def set_default_form_image(self): # Giữ nguyên
        try:
            img_path_to_load = DEFAULT_ANIME_IMAGE
            if not (img_path_to_load and os.path.exists(img_path_to_load)):
                img = Image.new('RGB', FORM_IMAGE_PREVIEW_SIZE, color = (220,220,220)) 
            else:
                img = Image.open(img_path_to_load)
            
            img.thumbnail(FORM_IMAGE_PREVIEW_SIZE)
            photo = ImageTk.PhotoImage(img)
            self.form_image_preview_label.config(image=photo); self.detail_photo_reference = photo
        except Exception as e:
            print(f"Lỗi tải ảnh mặc định cho form: {e}")
            self.form_image_preview_label.config(text="Lỗi ảnh"); self.detail_photo_reference = None
            
    def handle_choose_image(self): # Giữ nguyên
        filepath = filedialog.askopenfilename(title="Chọn ảnh Anime", filetypes=(("Image files", "*.jpg *.jpeg *.png *.gif *.bmp *.tiff"), ("All files", "*.*")))
        if filepath:
            self.selected_image_path = filepath
            self.image_path_label.config(text=os.path.basename(filepath))
            try:
                img = Image.open(filepath); img.thumbnail(FORM_IMAGE_PREVIEW_SIZE)
                photo = ImageTk.PhotoImage(img)
                self.form_image_preview_label.config(image=photo); self.detail_photo_reference = photo 
            except Exception as e:
                messagebox.showerror("Lỗi Ảnh", f"Không thể mở file ảnh: {e}", parent=self)
                self.selected_image_path = None
                path_to_display = os.path.basename(self.current_displayed_image_path) if self.current_displayed_image_path and os.path.exists(self.current_displayed_image_path) else "Chưa chọn ảnh"
                self.image_path_label.config(text="Lỗi tải ảnh" if path_to_display=="Chưa chọn ảnh" else path_to_display)
                
                if self.current_displayed_image_path and os.path.exists(self.current_displayed_image_path):
                     img_old = Image.open(self.current_displayed_image_path); img_old.thumbnail(FORM_IMAGE_PREVIEW_SIZE)
                     photo_old = ImageTk.PhotoImage(img_old)
                     self.form_image_preview_label.config(image=photo_old); self.detail_photo_reference = photo_old
                else: self.set_default_form_image()
                    
    def clear_form(self): # Giữ nguyên
        self.form_entries["Tiêu đề:"].delete(0, tk.END)
        self.form_entries["Tác giả:"].delete(0, tk.END)
        self.form_entries["Năm:"].delete(0, tk.END)
        self.form_entries["Thể loại:"].delete(0, tk.END)
        self.form_entries["Tiến độ:"].set(STATUS_OPTIONS[0])
        self.image_path_label.config(text="Chưa chọn ảnh")
        self.selected_image_path = None
        self.current_displayed_image_path = None
        self.selected_anime_id = None
        if self.anime_tree.selection(): self.anime_tree.selection_remove(self.anime_tree.selection()[0])
        self.set_default_form_image()
        if hasattr(self.search_entry, 'focus_set'): self.search_entry.focus_set() 
        
    def update_pagination_controls(self):
        logic = self.app_controller.app_logic
        self.page_label.config(text=f"Trang {logic.current_page}/{logic.total_pages}")
        
        is_main_task_processing = any(btn['state'] == tk.DISABLED for btn in self.action_buttons_main)
        show_pagination_widgets = logic.total_pages > 1

        # print(f"DEBUG UI: update_pagination_controls - total_pages: {logic.total_pages}, show_pagination_widgets: {show_pagination_widgets}") # DEBUG

        if show_pagination_widgets:
            # Pack các widget con vào container nếu chúng chưa được pack
            if not self.prev_button.winfo_ismapped(): self.prev_button.pack(side=tk.LEFT, padx=5)
            if not self.page_label.winfo_ismapped(): self.page_label.pack(side=tk.LEFT, padx=10)
            if not self.next_button.winfo_ismapped(): self.next_button.pack(side=tk.LEFT, padx=5)
            
            self.prev_button.config(state=tk.NORMAL if logic.current_page > 1 and not is_main_task_processing else tk.DISABLED)
            self.next_button.config(state=tk.NORMAL if logic.current_page < logic.total_pages and not is_main_task_processing else tk.DISABLED)
        else:
            # Ẩn các widget con bên trong container
            if self.prev_button.winfo_ismapped(): self.prev_button.pack_forget()
            if self.page_label.winfo_ismapped(): self.page_label.pack_forget()
            if self.next_button.winfo_ismapped(): self.next_button.pack_forget()

    def handle_logout(self): # Giữ nguyên
        if messagebox.askyesno("Đăng Xuất", "Bạn có chắc muốn đăng xuất?", parent=self):
            self.app_controller.app_logic.logout()
            self.logout_callback() 
            self.destroy()

    def on_closing(self): # Giữ nguyên
        if messagebox.askokcancel("Thoát", "Bạn có muốn thoát ứng dụng?", parent=self):
            if hasattr(self.master, 'destroy'):
                self.master.destroy()
            else:
                self.destroy()