import sqlite3
from CommonLayer.role import Role
from . import database_name

class RoleDataAccess:
    def get_all_roles(self) -> list[Role]:
        """دریافت تمام نقش‌ها از دیتابیس"""
        with sqlite3.connect(database_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, title FROM Role")
            rows = cursor.fetchall()
            return [Role(id=row[0], title=row[1]) for row in rows]


    def get_role_by_id(self, role_id: int) -> Role | None:
        """دریافت یک نقش خاص با توجه به role_id"""
        with sqlite3.connect(database_name) as conn:
            cursor = conn.cursor()
            query = """SELECT id,
                            title
                        FROM Role
                         WHERE id = ?;"""
            cursor.execute(query, (role_id,))
            row = cursor.fetchone()
            if row:
                return Role(id=row[0], title=row[1])
            return None


    def get_role_name(self, role_id: int) -> str:
        """دریافت نام خوانا برای نقش با توجه به id"""
        role = self.get_role_by_id(role_id)
        return role.title if role else "Unknown Role"


    def get_role_permissions(self, role_id: int) -> list[str]:
        """دریافت لیست دسترسی‌های هر نقش"""
        if role_id == 2:  # Admin
            return ["user_management", "edit_profile", "logout"]
        elif role_id == 1:  # Default User
            return ["edit_profile", "logout"]
        return []
