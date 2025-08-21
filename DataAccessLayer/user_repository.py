import sqlite3
from . import database_name
from CommonLayer.user import User

class UserDataAccess:
    def get_user(self, username, password):
        """دریافت کاربر با نام کاربری و رمز عبور"""
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id,
                       first_name,
                       last_name, 
                       username,
                       password,
                       status,
                       role_id
                FROM User
                WHERE username = ?
                  AND password = ?;
            """, (username, password))

            data = cursor.fetchone()
            return User(*data) if data else None

    def get_user_by_id(self, user_id: int):
        with sqlite3.connect(database_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM User WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return User(*row) if row else None

    def register(self, first_name, last_name, username, password, status=1, role_id=1):
        """ثبت نام کاربر جدید با نقش پیش‌فرض"""
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO User (
                    first_name,
                    last_name,
                    username,
                    password,
                    status,
                    role_id
                ) VALUES (?, ?, ?, ?, ?, ?);
            """, (first_name, last_name, username, password, status, role_id))
            connection.commit()
            return cursor.lastrowid is not None

    def edit_user(self, user_id:int, new_firstname:str,
                  new_lastname:str, new_username:str):
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                UPDATE User
                SET first_name = ?,
                    last_name = ?,
                    username = ?
                WHERE id = ?;
            """, (new_firstname, new_lastname, new_username, user_id))
            connection.commit()
            return cursor.rowcount > 0

    def update_user_role(self, user_id, new_role_id):
        """به‌روزرسانی نقش کاربر"""
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                UPDATE User 
                SET role_id = ?
                WHERE id = ?;
            """, (new_role_id, user_id))
            connection.commit()
            return cursor.rowcount > 0

    def get_users_by_role(self, role_id):
        """دریافت کاربران بر اساس نقش"""
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id, first_name, last_name, 
                       username, password, status, role_id
                FROM User
                WHERE role_id = ?;
            """, (role_id,))
            rows = cursor.fetchall()
            return [User(*row) for row in rows]

    def get_user_by_username(self, username):
        """دریافت کاربر بر اساس username"""
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id,
                       first_name,
                       last_name,
                       username,
                       password,
                       status,
                       role_id
                FROM User
                WHERE username = ?
            """, (username,))
            row = cursor.fetchone()
            return User(*row) if row else None

    def get_users_by_status(self, status: int):
        """دریافت کاربران بر اساس وضعیت"""
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id,
                       first_name,
                       last_name,
                       username,
                       password,
                       status,
                       role_id
                FROM User
                WHERE status = ?;
            """, (status,))
            rows = cursor.fetchall()
            return [User(*row) for row in rows] if rows else []

    def get_all_users(self):
        """دریافت همه کاربران"""
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT id,
                       first_name,
                       last_name,
                       username,
                       password,
                       status,
                       role_id
                FROM User;
            """)
            rows = cursor.fetchall()
            return [User(*row) for row in rows] if rows else []

    def search_users(self, search_term: str):
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            like_pattern = f"%{search_term}%"
            cursor.execute("""
                SELECT id,
                       first_name,
                       last_name,
                       username,
                       password,
                       status,
                       role_id
                FROM User
                WHERE first_name LIKE ?
                   OR last_name LIKE ?
                   OR username LIKE ?;
            """, (like_pattern, like_pattern, like_pattern))
            rows = cursor.fetchall()
            return [User(*row) for row in rows] if rows else []

    def update_user_status(self, user_id: int, new_status: int):
        """به‌روزرسانی وضعیت کاربر (فعال/غیرفعال)"""
        with sqlite3.connect(database_name) as connection:
            cursor = connection.cursor()
            cursor.execute("""
                UPDATE User 
                SET status = ?
                WHERE id = ?;
            """, (new_status, user_id))
            connection.commit()
            return cursor.rowcount > 0
