"""A request after the login check."""
from dataclasses import dataclass, field


@dataclass
class User:
    name: str
    role: str


@dataclass
class Request:
    method: str
    path: str
    user: User
    values: dict = field(default_factory=dict)

    def number(self, name):
        return int(self.values[name])

    def text(self, name):
        return str(self.values[name])
