from tkinter import Frame, Button

class UserActionsFrame(Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent

        self.deactivate_button = Button(
            self,
            text="Deactivate",
            fg='red',
            width=8,
            command=self.parent.deactivate_user
        )
        self.deactivate_button.grid(row=0, column=0, padx=10, pady=10, sticky='w')

        self.activate_button = Button(
            self,
            text="Activate",
            width=8,
            command=self.parent.activate_user
        )
        self.activate_button.grid(row=0, column=1, padx=10, pady=10, sticky='w')

        self.promote_to_admin_button = Button(
            self,
            text="Promote to Admin",
            width=14,
            command=self.parent.change_user_role
        )
        self.promote_to_admin_button.grid(row=0, column=2, padx=10, pady=10, sticky='w')

    def update_buttons_based_on_role(self, user_role):
        """Show or hide buttons depending on the selected user's role."""
        if user_role != "Default User":
            self.promote_to_admin_button.grid_forget()
            self.activate_button.grid_forget()
            self.deactivate_button.grid_forget()
        else:
            self.promote_to_admin_button.grid(row=0, column=2, padx=10, pady=10, sticky='w')
            self.activate_button.grid(row=0, column=1, padx=10, pady=10, sticky='w')
            self.deactivate_button.grid(row=0, column=0, padx=10, pady=10, sticky='w')
