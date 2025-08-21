class Role:
    def __init__(self, id: int, title: str):
        self.id = id
        self.title = title

    def __repr__(self):
        return f"<Role id={self.id}, title='{self.title}'>"
