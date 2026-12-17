"""User - plain data. Its CRUD service is not coded: "These are simple APIs,
which you don't need to code... You are expected to code the algorithmically
complex bits." """
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    id: str
    first_name: str
    last_name: str = ""
    bio: str = ""
    image_url: str = ""
