from tkinter import Toplevel, Label, Entry, Button, END, VERTICAL, messagebox
from tkinter.ttk import Treeview, Combobox, Scrollbar, Style
from CommonLayer.Decorators.performance_logger_decorator import performance_logger
from PresentationLayer.user_options_frame import UserActionsFrame

class UserManagementView(Toplevel):
    def __init__(self, master, main_view, user_business_logic, on_save_callback=None, logged_in_user=None):
        super().__init__(master)

        self.main_view = main_view
        self.user_business_logic = user_business_logic
        self.on_save_callback = on_save_callback
        self.logged_in_user = logged_in_user

        self.selected_user_id = None
        self.selected_user_status = None
        self.selected_user_role = None

        self._setup_window()
        self._setup_search_area()
        self._setup_status_filter()
        self._setup_treeview()
        self._load_users()
        self._create_action_buttons()
        self._setup_bindings()

    def _setup_window(self):
        self.title("User Management")
        self.geometry("580x450")

    def _setup_search_area(self):
        Label(self, text="Search:").grid(row=0, column=0, padx=(10, 0), pady=10, sticky='e')
        self.search_entry = Entry(self, width=21)
        self.search_entry.grid(row=0, column=1, padx=0, pady=10, sticky='w')
        self.search_entry.insert(0, "Type anything to search")

        def clear_placeholder(event):
            if self.search_entry.get() == "Type anything to search":
                self.search_entry.delete(0, END)

        def restore_placeholder(event):
            if self.search_entry.get() == "":
                self.search_entry.insert(0, "Type anything to search")

        self.search_entry.bind("<FocusIn>", clear_placeholder)
        self.search_entry.bind("<FocusOut>", restore_placeholder)

        self.search_button = Button(self, text="🔍", command=self.search_users)
        self.search_button.grid(row=0, column=1, padx=(0, 10), pady=10, sticky='e')

    def _setup_status_filter(self):
        Label(self, text="Status:").grid(row=0, column=3, padx=(10, 0), pady=10, sticky="e")

        status_options = ["All", "Pending", "Active", "De Active"]
        self.status_combobox = Combobox(self, values=status_options, state="readonly", width=8)
        self.status_combobox.grid(row=0, column=4, padx=(0, 10), pady=10, sticky="w")
        self.status_combobox.current(0)
        self.status_combobox.bind("<<ComboboxSelected>>", self.filter_users_by_status)

    def _setup_treeview(self):
        style = Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview", background="white", foreground="black", rowheight=25,
                        fieldbackground="white")
        style.map("Custom.Treeview", background=[("selected", "#0078D7")], foreground=[("selected", "white")])
        style.configure("Vertical.TScrollbar", gripcount=0, background="#0078D7", darkcolor="#005a9e",
                        lightcolor="#3399ff", troughcolor="#f0f0f0", bordercolor="#d9d9d9", arrowcolor="white")

        columns = ("id", "first_name", "last_name", "username", "status", "role")
        self.treeview = Treeview(self, columns=columns, show="headings", height=12, style="Custom.Treeview")

        self.treeview.heading("id", text="ID")
        self.treeview.heading("first_name", text="First Name")
        self.treeview.heading("last_name", text="Last Name")
        self.treeview.heading("username", text="Username")
        self.treeview.heading("status", text="Status")
        self.treeview.heading("role", text="Role")

        for col in columns:
            self.treeview.column(col, width=90, anchor='center')

        self.treeview.grid(row=1, column=0, columnspan=6, padx=(10, 0), pady=10, sticky='ns')

        scrollbar = Scrollbar(self, orient=VERTICAL, command=self.treeview.yview, style="Vertical.TScrollbar")
        self.treeview.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=6, padx=(0, 10), pady=10, sticky="ns")

        self.treeview.bind("<<TreeviewSelect>>", self._on_user_selected)

    @performance_logger
    def filter_users_by_status(self, event=None):
        status = self.status_combobox.get()
        if status == "Pending":
            response = self.user_business_logic.get_users_by_status(1)
        elif status == "Active":
            response = self.user_business_logic.get_users_by_status(2)
        elif status == "De Active":
            response = self.user_business_logic.get_users_by_status(3)
        else:
            response = self.user_business_logic.get_all_users()

        if response.success and response.data:
            self._render_users(response.data)
        else:
            self._render_users([])
            print("Error loading users:", response.message)

    def _render_users(self, users):
        self.treeview.delete(*self.treeview.get_children())
        if not isinstance(users, (list, tuple)):
            users = [users]
        filtered_users = [u for u in users if u.id != (self.logged_in_user.id if self.logged_in_user else None)]
        for user in filtered_users:
            status_text = {1: "Pending", 2: "Active", 3: "De Active"}.get(user.status, "Unknown")
            role_text = {2: "Admin", 1: "Default User"}.get(user.role_id, str(user.role))
            self.treeview.insert("", END, values=(
                user.id,
                user.first_name,
                user.last_name,
                user.username,
                status_text,
                role_text
            ))

    def _on_user_selected(self, event):
        selected = self.treeview.selection()
        if selected:
            values = self.treeview.item(selected[0], 'values')
            self.selected_user_id = values[0]
            self.selected_user_status = values[4]
            self.selected_user_role = values[5]

            self.user_actions_frame.update_buttons_based_on_role(self.selected_user_role)

    @performance_logger
    def search_users(self, event=None):
        search_term = self.search_entry.get().strip()
        if not search_term or search_term == "Type anything to search":
            self._load_users()
            return

        response = self.user_business_logic.search_users(search_term)
        if response.success:
            self._render_users(response.data)
        else:
            self._render_users([])
            print("No users found matching the search term.")

    def _create_action_buttons(self):
        self.back_button = Button(self, text="←", command=self._go_back_home, fg="red")
        self.back_button.grid(row=2, column=0, padx=10, pady=10, sticky='w')

        self.user_actions_frame = UserActionsFrame(self)
        self.user_actions_frame.grid(row=2, column=1, columnspan=5, sticky='w')

    def _setup_bindings(self):
        self.search_entry.bind('<Return>', lambda e: self.search_users())

    @performance_logger
    def activate_user(self, event=None):
        if not self._validate_user_selection():
            return

        if self.selected_user_status == "Active":
            messagebox.showerror("Error", "User is already activated.")
            return

        new_status_code = 2  # Active status code

        response = self.user_business_logic.active_user(self.selected_user_id, new_status_code)
        if response.success:
            messagebox.showinfo("Success", "User activated successfully.")
            self._load_users()
        else:
            messagebox.showerror("Error", "Failed to activate user.")

    @performance_logger
    def deactivate_user(self, event=None):
        if not self._validate_user_selection():
            return

        if self.selected_user_role == "Admin":
            messagebox.showerror("Error", "Cannot deactivate an Admin user.")
            return

        if self.selected_user_status == "De Active":
            messagebox.showinfo("Info", "User is already deactivated.")
            return

        confirm = messagebox.askyesno("Deactivate User", "Are you sure you want to deactivate this user?")
        if not confirm:
            return

        new_status_code = 3  # Deactivated status code
        response = self.user_business_logic.de_active_user(self.selected_user_id, new_status_code)
        if response.success:
            messagebox.showinfo("Success", "User deactivated successfully.")
            self._load_users()
        else:
            messagebox.showerror("Error", "Failed to deactivate user.")

    @performance_logger
    def change_user_role(self, event=None):
        if not self._validate_user_selection():
            return

        if self.selected_user_role == "Admin":
            messagebox.showerror("Error", "User is already an Admin.")
            return

        if self.selected_user_status != "Active":
            messagebox.showerror("Error", "User must be active to change role.")
            return

        confirm = messagebox.askyesno("Change Role", "Are you sure you want to promote this user to Admin?")
        if not confirm:
            messagebox.showinfo("Info", "Role update cancelled.")
            return

        new_role_id = 2  # Admin role id
        response = self.user_business_logic.change_user_role(self.selected_user_id, new_role_id)
        if response.success:
            messagebox.showinfo("Success", "Role updated successfully.")
            self._load_users()
        else:
            messagebox.showerror("Error", "Failed to update role.")


    @performance_logger
    def _load_users(self):
        response = self.user_business_logic.get_all_users()
        if response.success and response.data:
            self._render_users(response.data)
        else:
            self._render_users([])
            print("Error loading users:", response.message)


    def _validate_user_selection(self):
        if not self.treeview.selection():
            messagebox.showwarning("Warning", "Please select a user!")
            return False
        return True

    def _go_back_home(self):
        self.destroy()
