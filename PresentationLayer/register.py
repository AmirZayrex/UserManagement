import traceback
from tkinter import Label, Entry, Button, messagebox, Toplevel
from BusinessLogicLayer.user_business_logic import UserBusinessLogic
from CommonLayer.Decorators.performance_logger_decorator import performance_logger


class RegisterView(Toplevel):
    def __init__(self, master, user_business_logic: UserBusinessLogic, main_view, on_save_callback=None):
        super().__init__(master)

        self._main_view = main_view
        self._user_logic = user_business_logic
        self._on_save_callback = on_save_callback

        self._configure_window()
        self._init_widgets()
        self._init_buttons()
        self._bind_events()

    def _configure_window(self):
        self.title("Sign Up")
        self.grid_columnconfigure(0, weight=1)
        self.geometry("300x350")

    def _init_widgets(self):
        Label(self, text="First Name:", font=('Arial', 12, 'bold')).pack(pady=5)
        self._entry_first_name = Entry(self)
        self._entry_first_name.pack(pady=(0, 5))

        Label(self, text="Last Name:", font=('Arial', 12, 'bold')).pack(pady=5)
        self._entry_last_name = Entry(self)
        self._entry_last_name.pack(pady=(0, 5))

        Label(self, text="Username:", font=('Arial', 12, 'bold')).pack(pady=5)
        self._entry_username = Entry(self)
        self._entry_username.pack(pady=(0, 5))

        Label(self, text="Password:", font=('Arial', 12, 'bold')).pack(pady=5)
        self._entry_password = Entry(self, show="*")
        self._entry_password.pack(pady=(0, 5))

    def _init_buttons(self):
        self._btn_register = Button(
            self,
            text="Confirm",
            command=self._process_registration
        )
        self._btn_register.pack(pady=5)

        self._btn_back = Button(
            self,
            text="←",
            command=self._return_to_login,
            fg='red'
        )
        self._btn_back.pack(pady=5)

    @performance_logger
    def _process_registration(self):
        try:
            first_name = self._entry_first_name.get().strip()
            last_name = self._entry_last_name.get().strip()
            username = self._entry_username.get().strip()
            password = self._entry_password.get()

            if not first_name:
                messagebox.showerror("Error", "First name cannot be empty.")
                self._entry_first_name.focus_set()
                return

            if not last_name:
                messagebox.showerror("Error", "Last name cannot be empty.")
                self._entry_last_name.focus_set()
                return

            if not username:
                messagebox.showerror("Error", "Username cannot be empty.")
                self._entry_username.focus_set()
                return

            if len(password) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters.")
                self._entry_password.focus_set()
                return

            print(f"[DEBUG] Inputs: first_name='{first_name}', last_name='{last_name}', username='{username}', password_len={len(password)}")

            try:
                response = self._user_logic.register(first_name, last_name, username, password)
            except Exception as ex:
                print("[ERROR] Business logic exception:", ex)
                traceback.print_exc()
                messagebox.showerror("Register Error", f"Business layer error: {ex}")
                return

            print("[DEBUG] Register response:", repr(response))

            if getattr(response, 'success', False):
                self._clear_fields()
                messagebox.showinfo("Success", "Registration successful!")
                self.destroy()
                try:
                    self._main_view.switch_frame("login")
                except Exception as ex:
                    print("[WARNING] Failed to switch frame:", ex)
                return
            else:
                self._handle_registration_errors(response)
                return

        except Exception as ex:
            print("[CRITICAL] Unexpected error:", ex)
            traceback.print_exc()
            messagebox.showerror("System Error", f"System error: {ex}")

    def _bind_events(self):
        fields = [
            self._entry_first_name,
            self._entry_last_name,
            self._entry_username,
            self._entry_password
        ]

        def on_enter_press(index):
            if index < len(fields) - 1:
                fields[index + 1].focus()
            else:
                self._process_registration()
            return 'break'

        for i, field in enumerate(fields):
            field.bind('<Return>', lambda e, idx=i: on_enter_press(idx))

        fields[0].focus_set()

    def _return_to_login(self):
        all_empty = all(
            not entry.get().strip()
            for entry in [
                self._entry_first_name,
                self._entry_last_name,
                self._entry_username,
                self._entry_password,
            ]
        )
        if all_empty:
            self.destroy()
        else:
            confirm = messagebox.askyesno("Back to login", "Are you sure you want to go back to login?")
            if confirm:
                self._clear_fields()
                self.destroy()

    def _handle_registration_errors(self, response):
        print("[DEBUG] Handling registration errors:", repr(response))
        raw_error = None

        if hasattr(response, 'error') and getattr(response, 'error'):
            raw_error = str(getattr(response, 'error'))
        elif hasattr(response, 'message') and getattr(response, 'message'):
            raw_error = str(getattr(response, 'message'))
        elif hasattr(response, 'data') and isinstance(getattr(response, 'data'), dict):
            data = getattr(response, 'data')
            if 'error' in data:
                raw_error = str(data.get('error'))
            elif 'message' in data:
                raw_error = str(data.get('message'))
        else:
            raw_error = str(response)

        error_msg = (raw_error or "Unknown error").lower()

        if "username" in error_msg or "unique" in error_msg or "already exists" in error_msg:
            message = "Username error: "
            if "already exists" in error_msg or "unique" in error_msg:
                message += "This username is already taken."
            elif "invalid" in error_msg:
                message += "Username contains invalid characters."
            else:
                message += "Please choose a different username."
            self._entry_username.focus_set()

        elif "password" in error_msg or "weak" in error_msg:
            message = "Password error: "
            if "too short" in error_msg or "at least" in error_msg:
                message += "Must be at least 6 characters."
            elif "weak" in error_msg:
                message += "Password is too weak."
            else:
                message += "Invalid password format."
            self._entry_password.focus_set()

        elif "first" in error_msg or "last" in error_msg or "name" in error_msg:
            message = "Name error: "
            if "first" in error_msg:
                message += "Invalid first name."
                self._entry_first_name.focus_set()
            elif "last" in error_msg:
                message += "Invalid last name."
                self._entry_last_name.focus_set()
            else:
                message += "Invalid name format."

        else:
            message = f"Registration failed: {raw_error}"

        messagebox.showerror("Registration Error", message)

    def _clear_fields(self):
        self._entry_first_name.delete(0, 'end')
        self._entry_last_name.delete(0, 'end')
        self._entry_username.delete(0, 'end')
        self._entry_password.delete(0, 'end')
