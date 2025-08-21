from DataAccessLayer.role_data_access import RoleDataAccess
from CommonLayer.response import Response

class RoleBusinessLogic:
    def __init__(self, role_data_access:RoleDataAccess):
        self.role_data_access = role_data_access

    def get_all_roles(self) -> Response:
        """دریافت تمام نقش‌ها از دیتابیس"""
        try:
            valid_roles = self.role_data_access.get_all_roles()
            roles_data = [{"id": role.id, "title": role.title} for role in valid_roles]
            return Response(success=True, data=roles_data, message="Roles retrieved successfully")
        except Exception as e:
            return Response(success=False, message=f"Error getting roles: {str(e)}")

    def validate_role(self, role_id: int) -> bool:
        """بررسی اینکه این role_id در دیتابیس وجود دارد یا نه"""
        try:
            role = self.role_data_access.get_role_by_id(role_id)
            return role is not None
        except Exception:
            return False
