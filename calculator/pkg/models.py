class User:
    """A simple User model."""

    def __init__(self, username: str, email: str):
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(username={self.username!r}, email={self.email!r})"

    def to_dict(self) -> dict:
        return {"username": self.username, "email": self.email}
