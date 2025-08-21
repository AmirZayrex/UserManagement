from PresentationLayer.window import Window
from PresentationLayer.login import LoginFrame
from PresentationLayer.home import HomeFrame
from BusinessLogicLayer.user_business_logic import UserBusinessLogic


class MainView:
    def __init__(self, user_logic: UserBusinessLogic):
        self._frames = {}
        self._window = Window()

        self._register_frame("home", HomeFrame(master=self._window, main_view=self, user_business_logic=user_logic))
        self._register_frame("login", LoginFrame(window=self._window, main_view=self, user_business_logic=user_logic))

        self._window.show()

    def _register_frame(self, name: str, frame):
        """Register a new frame to the main window."""
        self._frames[name] = frame
        frame.grid(row=0, column=0, sticky="nsew")

    def switch_frame(self, name: str):
        """Switch the visible frame."""
        self._frames[name].tkraise()
        return self._frames[name]


    def logout(self):
        """Log out and return to the login frame."""
        self._frames["login"].destroy()
        self._frames["login"] = LoginFrame(window=self._window, main_view=self, user_business_logic=self._frames["home"].user_business_logic)
        self._frames["login"].grid(row=0, column=0, sticky="nsew")
        self.switch_frame("login")
