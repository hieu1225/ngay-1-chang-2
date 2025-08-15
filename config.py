# anime_manager/config.py

DB_CONFIG = {
    'dbname': 'anime',  # THAY THẾ BẰNG TÊN DATABASE CỦA BẠN
    'user': 'hieu',    # THAY THẾ BẰNG USER POSTGRESQL
    'password': 'hieu', # THAY THẾ BẰNG PASSWORD
    'host': 'localhost',             # Hoặc địa chỉ IP của server PostgreSQL
    'port': '5432'                   # Cổng mặc định của PostgreSQL
}

ITEMS_PER_PAGE = 5
IMAGE_UPLOAD_DIR = r"img" # Thư mục lưu ảnh
DEFAULT_ANIME_IMAGE = r"D:\HỌC TẬP CHẶNG 2 NÂNG CAO\img\df.jpg" # Tùy chọn: ảnh mặc định nếu không có