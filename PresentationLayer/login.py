import random
import os
import csv
from tkinter.ttk import Frame
from tkinter import Label, Button, Entry, Checkbutton, BooleanVar, messagebox, PhotoImage
from captcha.image import ImageCaptcha
from CommonLayer.Decorators.performance_logger_decorator import performance_logger
from BusinessLogicLayer.user_business_logic import UserBusinessLogic
from PresentationLayer.register import RegisterView

REMEMBER_ME_FILE = "remember_me.csv"


class LoginFrame(Frame):
    def __init__(self, window, main_view, user_business_logic: UserBusinessLogic):
        super().__init__(window)
        self.main_view = main_view
        self.user_business_logic = user_business_logic
        self.temp_captcha_code = ""

        self._configure_layout()
        self._create_input_fields()
        self._create_action_buttons()
        self._load_images()
        self._initialize_captcha()
        self._setup_keyboard_bindings()
        self._load_saved_username()

    def _configure_layout(self):
        """Configure the grid layout for the frame."""
        self.grid_columnconfigure(1, weight=1)

    def _create_input_fields(self):
        """Create username, password, and 'remember me' widgets."""
        Label(self, text="Username:", font=('Arial', 13, 'bold')).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.username_entry = Entry(self, width=25)
        self.username_entry.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="ew")

        Label(self, text="Password:", font=('Arial', 13, 'bold')).grid(row=1, column=0, padx=10, pady=(0, 10), sticky="w")
        self.password_entry = Entry(self, show="*", width=25)
        self.password_entry.grid(row=1, column=1, padx=(0, 10), pady=(0, 10), sticky="ew")

        self.remember_me_var = BooleanVar(value=False)
        Checkbutton(self, text="Remember me?", variable=self.remember_me_var)\
            .grid(row=2, column=1, padx=(20, 0), pady=(0, 10), sticky="w")

    def _create_action_buttons(self):
        """Create login and register buttons."""
        self.login_button = Button(self, text="Login", command=self._handle_login)
        self.login_button.grid(row=5, column=1, padx=10, pady=(0, 10), sticky="w")

        self.register_button = Button(self, text="Sign Up", command=self._navigate_to_register)
        self.register_button.grid(row=6, column=1, padx=10, pady=(0, 10), sticky="w")

    def _load_images(self):
        """Load and configure images for UI elements."""
        try:
            self.image_show = PhotoImage(file="PresentationLayer/Images/image_1.png").subsample(25, 25)
            self.image_hide = PhotoImage(file="PresentationLayer/Images/image_2.png").subsample(25, 25)
            self.refresh_icon = PhotoImage(file="PresentationLayer/Images/refresh_icon.png").subsample(25, 25)

            self.show_password_button = Button(self, image=self.image_show, command=self._toggle_password_visibility)
            self.show_password_button.grid(row=1, column=1, padx=(0, 10), pady=(0, 10), sticky="e")

            self.refresh_button = Button(self, image=self.refresh_icon, command=self._refresh_captcha)
            self.refresh_button.grid(row=3, column=1, padx=0, pady=1, sticky="w")

        except Exception as e:
            messagebox.showerror("Image Error", f"Failed to load images: {str(e)}")

    def _initialize_captcha(self):
        """Initialize captcha system."""
        self.captcha_entry = Entry(self, width=12)
        self.captcha_entry.grid(row=4, column=1, padx=33, pady=10, sticky="w")
        self._generate_captcha()

    def _setup_keyboard_bindings(self):
        """Setup keyboard shortcuts for navigation."""
        self.username_entry.focus_set()
        self.username_entry.bind('<Return>', lambda e: self.password_entry.focus())
        self.password_entry.bind('<Return>', lambda e: self.captcha_entry.focus())
        self.captcha_entry.bind('<Return>', lambda e: self._handle_login())

    def _generate_captcha(self):
        """Generate a new captcha."""
        self.temp_captcha_code = str(random.randint(123456, 999999))
        image_captcha = ImageCaptcha(width=200, height=100)
        image_captcha.write(self.temp_captcha_code, 'captcha_image.png')

        try:
            self.captcha_icon = PhotoImage(file='captcha_image.png').subsample(2, 4)
            if hasattr(self, 'captcha_label'):
                self.captcha_label.config(image=self.captcha_icon)
            else:
                self.captcha_label = Label(self, image=self.captcha_icon)
                self.captcha_label.grid(row=3, column=1, padx=(40, 0), pady=1, sticky="w")
        except Exception as e:
            messagebox.showerror("Captcha Error", f"Failed to load captcha: {str(e)}")

    @performance_logger
    def _handle_login(self):
        """Process user login."""
        try:
            username = self.username_entry.get().strip()
            password = self.password_entry.get()
            captcha_input = self.captcha_entry.get()

            if not username:
                return self._show_error_and_focus("Username cannot be empty", self.username_entry)
            if not password:
                return self._show_error_and_focus("Password cannot be empty", self.password_entry)
            if not captcha_input:
                return self._show_error_and_focus("Please enter the captcha", self.captcha_entry)

            if captcha_input != self.temp_captcha_code:
                messagebox.showerror("Invalid Captcha", "The captcha code is incorrect!")
                self._refresh_captcha()
                return

            response = self.user_business_logic.login(username, password)
            if response.success:
                self._handle_successful_login(username, response.data)
            else:
                messagebox.showerror("Login Failed", response.message)
                self._clear_fields()
                self._refresh_captcha()

        except Exception as e:
            messagebox.showerror("System Error", f"Exception: {str(e)}")
            raise

    def _handle_successful_login(self, username, user):
        """Handle actions after successful login."""
        if self.remember_me_var.get():
            self._save_username(username)
        else:
            self._delete_saved_username()

        home_frame = self.main_view.switch_frame("home")
        home_frame.set_current_user(user)
        self._clear_fields()

    def _navigate_to_register(self):
        """Navigate to register view."""
        self._clear_fields()
        RegisterView(self, self.user_business_logic, self.main_view, self.register_button).grab_set()

    def _save_username(self, username):
        """Save username for 'remember me' feature."""
        try:
            with open(REMEMBER_ME_FILE, mode="w", newline="", encoding="utf-8") as file:
                csv.writer(file).writerow([username])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save username: {str(e)}")

    def _load_saved_username(self):
        """Load saved username if 'remember me' was checked."""
        if os.path.exists(REMEMBER_ME_FILE):
            try:
                with open(REMEMBER_ME_FILE, mode="r", encoding="utf-8") as file:
                    row = next(csv.reader(file), None)
                    if row:
                        self.username_entry.insert(0, row[0])
                        self.remember_me_var.set(True)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load username: {str(e)}")

    def _delete_saved_username(self):
        """Delete saved username file."""
        if os.path.exists(REMEMBER_ME_FILE):
            os.remove(REMEMBER_ME_FILE)

    def _toggle_password_visibility(self):
        """Toggle visibility of password field."""
        if self.password_entry['show'] == '*':
            self.password_entry.config(show='')
            self.show_password_button.config(image=self.image_hide)
        else:
            self.password_entry.config(show='*')
            self.show_password_button.config(image=self.image_show)

    def _refresh_captcha(self):
        """Refresh captcha image."""
        self._generate_captcha()
        self.captcha_entry.delete(0, 'end')
        self.captcha_entry.focus_set()

    def _clear_fields(self):
        """Clear all input fields."""
        self.username_entry.delete(0, 'end')
        self.password_entry.delete(0, 'end')
        self.captcha_entry.delete(0, 'end')
        self.username_entry.focus_set()

    @staticmethod
    def _show_error_and_focus(message, widget):
        """Show error message and focus a specific widget."""
        messagebox.showerror("Error", message)
        widget.focus_set()
