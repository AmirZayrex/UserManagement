from tkinter import Label, Button, Frame
from BusinessLogicLayer.user_business_logic import UserBusinessLogic
from CommonLayer.user import User
from CommonLayer.Enumerations.user_role import UserRole
from PresentationLayer.usermanagement_view import UserManagementView
from PresentationLayer.edit_profile_view import EditProfileView

class HomeFrame(Frame):
    def __init__(self, master, main_view, user_business_logic: UserBusinessLogic):
        super().__init__(master)
        self.main_view = main_view
        self.user_business_logic = user_business_logic
        self.current_user = None

        self._setup_layout()
        self._create_widgets()

    def _setup_layout(self):
        self.grid_columnconfigure(0, weight=1)

    def _create_widgets(self):
        self.welcome_label = Label(self, text='', font=('Arial', 14, 'bold'))
        self.welcome_label.grid(row=0, column=0, padx=10, pady=10, sticky='ew')

        self.edit_profile_button = Button(
            self,
            text="Edit Profile",
            command=self._open_edit_profile_view
        )
        self.edit_profile_button.grid(row=2, column=0, padx=10, pady=10, sticky='ew')

        self.logout_button = Button(
            self,
            text="Logout",
            fg='red',
            command=self._handle_logout
        )
        self.logout_button.grid(row=3, column=0, padx=10, pady=10, sticky='ew')

    def _show_admin_buttons(self):
        self.user_management_button = Button(
            self,
            text="User Management",
            command=self._open_user_management_view
        )
        self.user_management_button.grid(row=1, column=0, padx=10, pady=10, sticky='ew')

    def set_current_user(self, user: User):
        self.current_user = user
        self.welcome_label.config(text=self.current_user.get_information())
        if user.role == UserRole.ADMIN:
            self._show_admin_buttons()

    def _open_edit_profile_view(self):
        EditProfileView(
            master=self,
            main_view=self.main_view,
            user_business_logic=self.user_business_logic,
            on_save_callback=self._refresh_user_info,
            logged_in_user=self.current_user
        )

    def _refresh_user_info(self):
        response = self.user_business_logic.get_user_by_id(self.current_user.id)
        if response.success:
            self.current_user = response.data
            self.welcome_label.config(text=self.current_user.get_information())

    def _handle_logout(self):
        self.main_view.logout()

    def _open_user_management_view(self):
        UserManagementView(
            master=self,
            main_view=self.main_view,
            user_business_logic=self.user_business_logic,
            on_save_callback=self.user_management_button,
            logged_in_user=self.current_user
        )
