# anime_manager/app_logic.py
import db_logic
import shutil
import os
import uuid
from config import IMAGE_UPLOAD_DIR, ITEMS_PER_PAGE
from PIL import Image # Cần Pillow (mặc dù không dùng trực tiếp ở đây nhưng thường đi kèm khi xử lý ảnh)

class AppLogic:
    def __init__(self):
        self.current_user = None
        self.current_page = 1
        self.total_pages = 1
        self.current_search_term = None

    def register(self, username, password, confirm_password):
        if not username or not password:
            return False, "Tên đăng nhập và mật khẩu không được để trống."
        if password != confirm_password:
            return False, "Mật khẩu không khớp."
        # Thêm các validate khác nếu cần (độ dài, ký tự đặc biệt...)
        success, message = db_logic.register_user(username, password)
        return success, message

    def login(self, username, password):
        if not username or not password:
            self.current_user = None
            return False, "Tên đăng nhập và mật khẩu không được để trống."
        user = db_logic.verify_user(username, password)
        if user:
            self.current_user = user # Lưu thông tin user, ví dụ: user['username']
            return True, "Đăng nhập thành công!"
        else:
            self.current_user = None
            return False, "Tên đăng nhập hoặc mật khẩu không đúng."

    def logout(self):
        self.current_user = None
        self.current_page = 1
        self.total_pages = 1
        self.current_search_term = None
        # Không cần trả về gì vì UI sẽ xử lý

    def get_current_username(self):
        return self.current_user['username'] if self.current_user else "Khách"

    def _calculate_total_pages(self, total_items):
        self.total_pages = (total_items + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE
        if self.total_pages == 0: self.total_pages = 1 # Luôn có ít nhất 1 trang

    def load_anime_page(self, page_num=None):
        if page_num is None:
            page_num = self.current_page
        else:
            self.current_page = page_num
            
        offset = (self.current_page - 1) * ITEMS_PER_PAGE
        
        try:
            if self.current_search_term:
                anime_list = db_logic.search_anime_paginated(self.current_search_term, ITEMS_PER_PAGE, offset)
                total_items = db_logic.count_search_results(self.current_search_term)
            else:
                anime_list = db_logic.get_all_anime_paginated(ITEMS_PER_PAGE, offset)
                total_items = db_logic.count_total_anime()
                
            self._calculate_total_pages(total_items)
            return True, "Tải dữ liệu thành công", anime_list # anime_list là data
        except Exception as e:
            import traceback
            print(f"Lỗi trong AppLogic.load_anime_page: {traceback.format_exc()}")
            return False, f"Lỗi tải dữ liệu: {e}", None


    def next_page(self):
        if self.current_page < self.total_pages:
            self.current_page += 1
            return self.load_anime_page(self.current_page)
        return False, "Đã ở trang cuối.", None 

    def prev_page(self): 
        
        
        if self.current_page > 1:
            self.current_page -= 1
            return self.load_anime_page(self.current_page)
        return False, "Đã ở trang đầu.", None

    def search_anime(self, search_term):
        self.current_search_term = search_term.strip()
        # Không cần kiểm tra search_term rỗng ở đây, vì load_anime_page sẽ xử lý
        # if not self.current_search_term: 
        #     return self.clear_search() # Nếu search rỗng thì coi như clear search
            
        self.current_page = 1 
        return self.load_anime_page(self.current_page) # load_anime_page đã trả về tuple (success, message, data)
    
    def clear_search(self):
        self.current_search_term = None
        self.current_page = 1
        return self.load_anime_page(self.current_page)

    def add_anime(self, title, author, year, status, genre, image_file_path):
        if not title: # Validate cơ bản
            return False, "Tiêu đề không được để trống.", None
        
        final_image_path = None
        if image_file_path:
            try:
                if not os.path.exists(IMAGE_UPLOAD_DIR):
                    os.makedirs(IMAGE_UPLOAD_DIR)
                _, ext = os.path.splitext(image_file_path)
                unique_filename = f"{uuid.uuid4()}{ext}"
                destination_path = os.path.join(IMAGE_UPLOAD_DIR, unique_filename)
                shutil.copy(image_file_path, destination_path)
                final_image_path = destination_path
            except Exception as e:
                return False, f"Lỗi lưu ảnh: {e}", None

        try:
            result = db_logic.add_anime(title, author, year, status, genre, final_image_path)
            # Giả sử db_logic.add_anime trả về dict có key 'id' khi thành công
            if result and result.get('id'):
                return True, "Thêm anime thành công!", None 
            else:
                # Xóa ảnh đã copy nếu thêm vào DB thất bại
                if final_image_path and os.path.exists(final_image_path):
                    try: os.remove(final_image_path)
                    except OSError: pass # Bỏ qua nếu không xóa được
                return False, "Thêm anime thất bại (Lỗi DB hoặc không có ID trả về).", None
        except Exception as e:
            if final_image_path and os.path.exists(final_image_path):
                    try: os.remove(final_image_path)
                    except OSError: pass
            return False, f"Lỗi khi thêm anime vào DB: {e}", None


    def update_anime(self, anime_id, title, author, year, status, genre, image_file_path, current_image_path):
        if not title:
            return False, "Tiêu đề không được để trống.", None

        final_image_path = current_image_path # Giữ ảnh cũ nếu không có ảnh mới
        
        if image_file_path: # Nếu người dùng chọn ảnh mới
            try:
                if not os.path.exists(IMAGE_UPLOAD_DIR):
                    os.makedirs(IMAGE_UPLOAD_DIR)
                _, ext = os.path.splitext(image_file_path)
                unique_filename = f"{uuid.uuid4()}{ext}"
                destination_path = os.path.join(IMAGE_UPLOAD_DIR, unique_filename)
                shutil.copy(image_file_path, destination_path)
                final_image_path = destination_path

                # Xóa ảnh cũ nếu nó tồn tại và khác ảnh mới
                if current_image_path and os.path.exists(current_image_path) and current_image_path != final_image_path:
                    try: os.remove(current_image_path)
                    except OSError as e: print(f"Không thể xóa ảnh cũ: {e}") # Log lỗi, không làm dừng chương trình
            except Exception as e:
                return False, f"Lỗi cập nhật ảnh: {e}", None
        
        try:
            db_logic.update_anime(anime_id, title, author, year, status, genre, final_image_path)
            return True, "Cập nhật anime thành công!", None
        except Exception as e:
            return False, f"Lỗi khi cập nhật anime vào DB: {e}", None

    def delete_anime(self, anime_id):
        try:
            # db_logic.delete_anime đã bao gồm việc xóa file ảnh
            db_logic.delete_anime(anime_id)
            return True, "Xóa anime thành công!", None
        except Exception as e:
            return False, f"Lỗi khi xóa anime: {e}", None
    
    def get_anime_details(self, anime_id):
        # Hàm này thường nhanh, không nhất thiết phải qua thread trừ khi query rất phức tạp.
        # Nó không trả về (success, message, data) vì được dùng trực tiếp bởi on_anime_select.
        try:
            anime_data = db_logic.get_anime_by_id(anime_id)
            return anime_data # Trả về dict hoặc None
        except Exception as e:
            print(f"Lỗi lấy chi tiết anime (ID: {anime_id}): {e}")
            return None