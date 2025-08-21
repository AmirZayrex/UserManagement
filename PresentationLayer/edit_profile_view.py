from tkinter import Button, Label, Entry, Toplevel, messagebox
from CommonLayer.Decorators.performance_logger_decorator import performance_logger

class EditProfileView(Toplevel):
    def __init__(self, master, main_view, user_business_logic, on_save_callback=None, logged_in_user=None):
        super().__init__(master)

        self._main_view = main_view
        self._user_logic = user_business_logic
        self._on_save_callback = on_save_callback
        self._current_user = logged_in_user

        self._initialize_widgets()
        self._initialize_buttons()
        self._populate_user_data()
        self._setup_bindings()

    def _initialize_widgets(self):
        Label(self, text="First Name:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self._entry_first_name = Entry(self, width=15)
        self._entry_first_name.grid(row=0, column=1, padx=(0,10), pady=10, sticky="ew")

        Label(self, text="Last Name:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self._entry_last_name = Entry(self, width=15)
        self._entry_last_name.grid(row=1, column=1, padx=(0,10), pady=10, sticky="ew")

        Label(self, text="Username:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self._entry_username = Entry(self, width=15)
        self._entry_username.grid(row=2, column=1, padx=(0,10), pady=10, sticky="ew")

    def _initialize_buttons(self):
        self._btn_save_changes = Button(self,
                                        text="Save Changes",
                                        command=self._submit_changes)
        self._btn_save_changes.grid(row=3, column=1, padx=10, pady=10, sticky='w')

        self._btn_back = Button(self,
                                text="←",
                                fg='red',
                                command=self._close_view)
        self._btn_back.grid(row=4, column=0, padx=10, pady=10, sticky='w')

    def _populate_user_data(self):
        if not self._current_user:
            messagebox.showerror("Error", "No user data found.")
            return

        try:
            # If current_user is a dict
            self._entry_first_name.insert(0, self._current_user.get("first_name", ""))
            self._entry_last_name.insert(0, self._current_user.get("last_name", ""))
            self._entry_username.insert(0, self._current_user.get("username", ""))
        except AttributeError:
            # If current_user is an object
            self._entry_first_name.insert(0, getattr(self._current_user, "first_name", ""))
            self._entry_last_name.insert(0, getattr(self._current_user, "last_name", ""))
            self._entry_username.insert(0, getattr(self._current_user, "username", ""))

    @performance_logger
    def _submit_changes(self):
        try:
            user_id = (self._current_user.get("id")
                       if isinstance(self._current_user, dict)
                       else getattr(self._current_user, "id", None))
        except Exception:
            user_id = None

        if user_id is None:
            messagebox.showerror("Error", "User ID not found.")
            return

        new_first_name = self._entry_first_name.get().strip()
        new_last_name = self._entry_last_name.get().strip()
        new_username = self._entry_username.get().strip()

        response = self._user_logic.edit_user(user_id, new_first_name, new_last_name, new_username)

        if response.success:
            messagebox.showinfo("Success", "Profile updated successfully.")
            if self._on_save_callback:
                self._on_save_callback()
            self.destroy()
        else:
            messagebox.showerror("Update Failed", getattr(response, 'message', "Failed to update profile."))

    def _setup_bindings(self):
        self._entry_first_name.focus_set()
        self._entry_first_name.bind('<Return>', lambda e: self._entry_last_name.focus())
        self._entry_last_name.bind('<Return>', lambda e: self._entry_username.focus())
        self._entry_username.bind('<Return>', lambda e: self._submit_changes())

    def _close_view(self):
        self._clear_fields()
        self.destroy()

    def _clear_fields(self):
        self._entry_first_name.delete(0, 'end')
        self._entry_last_name.delete(0, 'end')
        self._entry_username.delete(0, 'end')
