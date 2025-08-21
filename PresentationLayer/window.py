from tkinter import Tk
from . import title_name, default_size

class Window(Tk):
    def __init__(self, size: str = default_size):
        super().__init__()
        self.window_size = size
        self.title(title_name)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.geometry(self.window_size)

    def show(self):
        """اجرای حلقه اصلی برنامه"""
        self.mainloop()
