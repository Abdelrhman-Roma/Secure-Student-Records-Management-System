
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class User:
    username: str
    password_hash: str
    email: str
    user_role: str
    user_id: Optional[int] = None

    def to_dict(self):
        return {
            "UserID": self.user_id,
            "Username": self.username,
            "PasswordHash": self.password_hash,
            "Email": self.email,
            "UserRole": self.user_role
        }
