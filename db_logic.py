# anime_manager/db_logic.py
import psycopg2
import bcrypt
import os
from psycopg2 import extras # Để dùng DictCursor
from config import DB_CONFIG, IMAGE_UPLOAD_DIR
import sql_queries

def get_db_connection():
    """Tạo kết nối đến database."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        print(f"Lỗi kết nối Database: {e}")
        return None

def execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False):
    """Thực thi một câu lệnh SQL."""
    conn = get_db_connection()
    if not conn:
        return None
    
    result = None
    try:
        with conn.cursor(cursor_factory=extras.DictCursor) as cur: # Sử dụng DictCursor
            cur.execute(query, params)
            if fetch_one:
                result = cur.fetchone()
            elif fetch_all:
                result = cur.fetchall()
            
            if commit:
                conn.commit()
                if cur.description and "id" in [desc[0] for desc in cur.description] and (query.strip().upper().startswith("INSERT") or query.strip().upper().startswith("UPDATE")):
                    # Nếu là INSERT hoặc UPDATE và có RETURNING id, cố gắng lấy id
                    try:
                        if not result and cur.rowcount > 0: # Nếu insert không có returning
                             pass # không làm gì đặc biệt nếu không có returning id
                        # Nếu có returning id thì result đã được gán ở fetch_one
                    except psycopg2.ProgrammingError: # Nếu không có RETURNING clause
                        pass


    except psycopg2.Error as e:
        print(f"Lỗi thực thi query: {e}")
        conn.rollback() # Rollback nếu có lỗi
    finally:
        if conn:
            conn.close()
    return result

def setup_database():
    """Tạo các bảng nếu chưa tồn tại."""
    if not os.path.exists(IMAGE_UPLOAD_DIR):
        os.makedirs(IMAGE_UPLOAD_DIR)
        print(f"Đã tạo thư mục: {IMAGE_UPLOAD_DIR}")

    execute_query(sql_queries.CREATE_USERS_TABLE, commit=True)
    execute_query(sql_queries.CREATE_ANIME_TABLE, commit=True)
    print("Kiểm tra và tạo bảng hoàn tất.")

# --- User Functions ---
def hash_password(password):
    """Mã hóa mật khẩu."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def check_password(plain_password, hashed_password):
    """Kiểm tra mật khẩu."""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def register_user(username, password):
    """Đăng ký người dùng mới."""
    if get_user_by_username(username):
        return False, "Tên đăng nhập đã tồn tại."
    hashed_pw = hash_password(password)
    execute_query(sql_queries.REGISTER_USER, (username, hashed_pw), commit=True)
    return True, "Đăng ký thành công!"

def get_user_by_username(username):
    """Lấy thông tin người dùng bằng username."""
    return execute_query(sql_queries.GET_USER_BY_USERNAME, (username,), fetch_one=True)

def verify_user(username, password):
    """Xác thực người dùng."""
    user = get_user_by_username(username)
    if user and check_password(password, user['password_hash']):
        return user
    return None

# --- Anime Functions ---
def add_anime(title, author, year, status, genre, image_path):
    """Thêm anime mới."""
    try:
        year_int = int(year) if year else None
    except ValueError:
        year_int = None # Hoặc xử lý lỗi cụ thể hơn
    return execute_query(sql_queries.ADD_ANIME, (title, author, year_int, status, genre, image_path), commit=True, fetch_one=True)


def get_all_anime_paginated(limit, offset):
    """Lấy danh sách anime phân trang."""
    return execute_query(sql_queries.GET_ALL_ANIME_PAGINATED, (limit, offset), fetch_all=True)

def get_anime_by_id(anime_id):
    """Lấy thông tin anime bằng ID."""
    return execute_query(sql_queries.GET_ANIME_BY_ID, (anime_id,), fetch_one=True)

def update_anime(anime_id, title, author, year, status, genre, image_path):
    """Cập nhật thông tin anime."""
    try:
        year_int = int(year) if year else None
    except ValueError:
        year_int = None
    execute_query(sql_queries.UPDATE_ANIME, (title, author, year_int, status, genre, image_path, anime_id), commit=True)

def delete_anime(anime_id):
    """Xóa anime."""
    # Tùy chọn: Xóa file ảnh liên quan khỏi thư mục IMAGE_UPLOAD_DIR
    anime_data = get_anime_by_id(anime_id)
    if anime_data and anime_data['image_path']:
        try:
            if os.path.exists(anime_data['image_path']):
                 os.remove(anime_data['image_path'])
        except OSError as e:
            print(f"Lỗi xóa file ảnh: {e}")
            
    execute_query(sql_queries.DELETE_ANIME, (anime_id,), commit=True)

def count_total_anime():
    """Đếm tổng số anime."""
    result = execute_query(sql_queries.COUNT_ANIME, fetch_one=True)
    return result[0] if result else 0

def search_anime_paginated(search_term, limit, offset):
    """Tìm kiếm anime phân trang."""
    like_term = f"%{search_term}%"
    return execute_query(sql_queries.SEARCH_ANIME_PAGINATED, (like_term, like_term, like_term, like_term, limit, offset), fetch_all=True)

def count_search_results(search_term):
    """Đếm tổng số kết quả tìm kiếm."""
    like_term = f"%{search_term}%"
    result = execute_query(sql_queries.COUNT_SEARCH_ANIME, (like_term, like_term, like_term, like_term), fetch_one=True)
    return result[0] if result else 0

# Gọi hàm này một lần khi khởi động ứng dụng để đảm bảo bảng đã được tạo
if __name__ == '__main__':
    print("Đang thiết lập database...")
    setup_database()
    print("Thiết lập database hoàn tất.")
    # Test
    # register_user("testuser", "password123")
    # user = verify_user("testuser", "password123")
    # print(user)