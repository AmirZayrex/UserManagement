import hashlib

from DataAccessLayer.user_repository import UserDataAccess
from DataAccessLayer.role_data_access import RoleDataAccess
from CommonLayer.response import Response


class UserBusinessLogic:
    def __init__(self, user_data_access: UserDataAccess, role_data_access: RoleDataAccess):
        self.user_data_access = user_data_access
        self.role_data_access = role_data_access

    def login(self, username: str, password: str) -> Response:
        if not username or not password:
            return Response(success=False, message="Username and password are required")

        try:
            password_hash = self._hash_password(password)
            user = self.user_data_access.get_user(username, password_hash)

            if not user:
                return Response(success=False, message="Invalid username or password")

            if user.status == 1:
                return Response(success=False, message="Your account is pending\ncall to support.")
            elif user.status != 2:
                return Response(success=False, message="Your account is De Activated.")

            return Response(success=True, message="Login successful", data=user)

        except Exception as e:
            return Response(success=False, message=f"Unexpected error: {e}")

    def get_user_by_id(self, user_id: int) -> Response:
        try:
            user = self.user_data_access.get_user_by_id(user_id)
            if user:
                return Response(success=True, data=user, message="")
            else:
                return Response(success=False, message="User not found.")
        except Exception as e:
            return Response(success=False, message=f"Error getting user: {e}")

    def register(self, first_name: str, last_name: str,
                 username: str, password: str,
                 status: int = 1, role_id: int = 1) -> Response:
        try:
            self._validate_role(role_id)
            self._validate_user_input(first_name, last_name, username, password)

            password_hash = self._hash_password(password)
            user = self.user_data_access.register(
                first_name, last_name, username, password_hash, status, role_id
            )

            if user:
                return Response(success=True, message="Registration successful", data={"role_id": role_id})
            else:
                return Response(success=False, message="Registration failed")

        except ValueError as e:
            return self._handle_validation_error(e)
        except Exception as e:
            return Response(success=False, message=f"Registration error: {e}")

    def edit_user(self, user_id: int, new_firstname: str,
                  new_lastname: str, new_username: str) -> Response:
        try:
            success = self.user_data_access.edit_user(user_id, new_firstname, new_lastname, new_username)
            if success:
                return Response(success=True, message="Update successfully")
            else:
                return Response(success=False, message="Update failed")
        except Exception as e:
            return Response(success=False, message=f"Error while update: {e}")

    def change_user_role(self, target_user_id: int, new_role_id: int) -> Response:
        try:
            self._validate_role(new_role_id)
            success = self.user_data_access.update_user_role(target_user_id, new_role_id)

            if success:
                return Response(success=True, message="Role updated successfully")
            else:
                return Response(success=False, message="Role update failed")

        except Exception as e:
            return Response(success=False, message=f"Role change error: {e}")

    def get_users_by_status(self, status: int) -> Response:
        try:
            users = self.user_data_access.get_users_by_status(status)
            return Response(success=True, data=users,message="")
        except Exception as e:
            return Response(success=False, message=f"Error show users filter by status ({status}): {e}")

    def get_all_users(self) -> Response:
        try:
            users = self.user_data_access.get_all_users()
            return Response(success=True, data=users, message="")
        except Exception as e:
            return Response(success=False, message=f"Error show users by all status: {e}")

    def search_users(self, search_term: str) -> Response:
        try:
            users = self.user_data_access.search_users(search_term)
            return Response(success=True, data=users, message="")
        except Exception as e:
            return Response(success=False, message=f"Error searching: {e}")

    def active_user(self, user_id: int, new_status: int) -> Response:
        try:
            success = self.user_data_access.update_user_status(user_id, new_status)
            if success:
                return Response(success=True, message="Active user successfully.")
            else:
                return Response(success=False, message="Active user failed")
        except Exception as e:
            return Response(success=False, message=f"Error while active user: {e}")

    def de_active_user(self, user_id: int, new_status: int) -> Response:
        try:
            success = self.user_data_access.update_user_status(user_id, new_status)
            if success:
                return Response(success=True, message="De Active user successfully.")
            else:
                return Response(success=False, message="De Active user failed")
        except Exception as e:
            return Response(success=False, message=f"Error while de active user: {e}")

    # ======= Helper Methods =======

    def _hash_password(self, password: str) -> str:
        """هش کردن رمز عبور"""
        return hashlib.md5(password.encode()).hexdigest()

    def _validate_role(self, role_id: int) -> None:
        """اعتبارسنجی نقش"""
        valid_roles = [role.id for role in self.role_data_access.get_all_roles()]
        if role_id not in valid_roles:
            raise ValueError("Invalid role ID")

    def _validate_user_input(self, first_name: str, last_name: str,
                             username: str, password: str) -> None:
        """اعتبارسنجی اطلاعات کاربر"""
        if not all([first_name, last_name, username, password]):
            raise ValueError("All fields are required")

    def _handle_validation_error(self, error: ValueError) -> Response:
        """مدیریت خطاهای اعتبارسنجی با پیام‌های دقیق و واضح"""
        msg = str(error).lower()
        if "username" in msg:
            return Response(False, "Invalid username format. Please check the username rules.")
        elif "password" in msg:
            return Response(False, "Invalid password format. Please follow the password requirements.")
        elif "first name" in msg or "last name" in msg or "name" in msg:
            return Response(False, "Invalid name format. Names should contain only valid characters.")
        elif "role" in msg:
            return Response(False, f"Invalid role specified: {msg}")
        elif "status" in msg:
            return Response(False, f"Invalid status value: {msg}")
        else:
            return Response(False, f"Validation error: {error}")
