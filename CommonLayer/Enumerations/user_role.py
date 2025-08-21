from enum import Enum

class UserRole(Enum):
    DEFAULT_USER = 1
    ADMIN = 2

    @classmethod
    def get_by_id(cls, role_id):
        """یافتن نقش بر اساس شناسه"""
        for _role_id in cls:
            if _role_id.value == role_id:
                return _role_id
        raise ValueError(f"Invalid role id: {role_id}")

    @classmethod
    def get_all_roles(cls):
        """دریافت تمام نقش‌های موجود"""
        return list(cls)

    @property
    def title(self):
        """دریافت عنوان خوانا برای نقش"""
        return self.name.replace('_', ' ').title()

    def to_dict(self):
        """تبدیل به دیکشنری"""
        return {
            'id': self.value,
            'name': self.name,
            'title': self.title
        }
