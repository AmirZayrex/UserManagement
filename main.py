from PresentationLayer.main_view import MainView
from BusinessLogicLayer.user_business_logic import UserBusinessLogic
from DataAccessLayer.role_data_access import RoleDataAccess
from DataAccessLayer.user_repository import UserDataAccess

user_repo = UserDataAccess()
role_repo = RoleDataAccess()
user_business_logic = UserBusinessLogic(user_data_access=user_repo, role_data_access=role_repo)
main_view = MainView(UserBusinessLogic(user_data_access=user_repo, role_data_access=role_repo))


# Fake comment!