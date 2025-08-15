# anime_manager/sql_queries.py

# --- User Table ---
CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);
"""

REGISTER_USER = "INSERT INTO users (username, password_hash) VALUES (%s, %s);"
GET_USER_BY_USERNAME = "SELECT id, username, password_hash FROM users WHERE username = %s;"

# --- Anime Table ---
CREATE_ANIME_TABLE = """
CREATE TABLE IF NOT EXISTS anime (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255),
    year INTEGER,
    status VARCHAR(50) CHECK (status IN ('Xong', 'Chưa xong', 'Đang hoàn thành')),
    genre VARCHAR(255),
    image_path VARCHAR(512)
);
"""

ADD_ANIME = """
INSERT INTO anime (title, author, year, status, genre, image_path)
VALUES (%s, %s, %s, %s, %s, %s) RETURNING id;
"""

GET_ALL_ANIME_PAGINATED = """
SELECT id, title, author, year, status, genre, image_path
FROM anime
ORDER BY id
LIMIT %s OFFSET %s;
"""

GET_ANIME_BY_ID = "SELECT * FROM anime WHERE id = %s;"

UPDATE_ANIME = """
UPDATE anime
SET title = %s, author = %s, year = %s, status = %s, genre = %s, image_path = %s
WHERE id = %s;
"""

DELETE_ANIME = "DELETE FROM anime WHERE id = %s;"

COUNT_ANIME = "SELECT COUNT(*) FROM anime;"

SEARCH_ANIME_PAGINATED = """
SELECT id, title, author, year, status, genre, image_path
FROM anime
WHERE
    (LOWER(title) LIKE LOWER(%s)) OR
    (LOWER(author) LIKE LOWER(%s)) OR
    (CAST(year AS TEXT) LIKE %s) OR
    (LOWER(genre) LIKE LOWER(%s))
ORDER BY id
LIMIT %s OFFSET %s;
"""

COUNT_SEARCH_ANIME = """
SELECT COUNT(*)
FROM anime
WHERE
    (LOWER(title) LIKE LOWER(%s)) OR
    (LOWER(author) LIKE LOWER(%s)) OR
    (CAST(year AS TEXT) LIKE %s) OR
    (LOWER(genre) LIKE LOWER(%s));
"""