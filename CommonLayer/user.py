from CommonLayer.Enumerations.user_role import UserRole

class ValidateDescriptor:
    def __init__(self, min_len, max_len):
        self.min_length = min_len
        self.max_length = max_len

    def __set_name__(self, owner, name):
        self._attribute_name = name

    def __get__(self, instance, owner):
        return instance.__dict__.get(self._attribute_name)

    def __set__(self, instance, value):
        if not isinstance(value, str):
            raise ValueError(f"Invalid type for {self._attribute_name}. Expected string.")
        if not (self.min_length <= len(value) <= self.max_length):
            raise ValueError(
                f"Invalid length for {self._attribute_name}. "
                f"Must be between {self.min_length} and {self.max_length} characters."
            )
        instance.__dict__[self._attribute_name] = value

class User:
    first_name = ValidateDescriptor(3, 15)
    last_name = ValidateDescriptor(4, 15)

    def __init__(self, id, firstname, lastname, username, password, status=1, role_id=1):
        print(f"INIT User: id={id}, firstname={firstname}, lastname={lastname}, role_id={role_id}")
        self.id = id
        self.first_name = firstname
        self.last_name = lastname

        self.username = username
        self.password = password
        self.status = status
        self._role = None
        self.role = self._validate_role(role_id)

    def get_information(self):
        print(f"{self.first_name} {self.last_name} ({self.role_title})")
        return f"{self.first_name} {self.last_name} ({self.role_title})"

    @property
    def username(self):
        return self._username

    @username.setter
    def username(self, new_username):
        if not isinstance(new_username, str) or not (4 <= len(new_username) <= 15):
            raise ValueError("Invalid username. Must be 4-15 characters.")
        self._username = new_username

    @property
    def password(self):
        return self._password

    @password.setter
    def password(self, new_password):
        if not isinstance(new_password, str) or len(new_password) < 6:
            raise ValueError("Password must be at least 6 characters.")
        self._password = new_password

    def _validate_role(self, role_id):
        """اعتبارسنجی و تنظیم نقش کاربر"""
        try:
            role = UserRole.get_by_id(role_id)
            self._role = role
            return role
        except ValueError as e:
            raise ValueError(f"Invalid role id: {role_id}") from e

    @property
    def role(self):
        """دریافت نقش کاربر"""
        return self._role

    @role.setter
    def role(self, value):
        """تنظیم نقش با اعتبارسنجی"""
        if not isinstance(value, UserRole):
            raise ValueError("Role must be a UserRole enum")
        self._role = value
        self.role_id = value.value

    @property
    def role_title(self):
        return self.role.name.replace('_', ' ').title()

    @classmethod
    def from_tuple(cls, tuple_data):
        """ساخت کاربر از تاپل دیتابیس"""
        return cls(*tuple_data)

    def __repr__(self):
        return f"User(id={self.id}, username={self.username}, role={self.role_id})"