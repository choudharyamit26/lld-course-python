"""
Group - name, description, image and its members.

Quiz idea: if users need roles (admin/member) and must quickly see their
groups, denormalise into group_metadata + group_members(group_id, user_id,
role) tables instead of growing this object.
"""
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Group:
    name: str
    description: str
    image_url: str
    user_ids: Tuple[str, ...]          # tuple: immutable member list

    def has_member(self, user_id: str) -> bool:
        return user_id in self.user_ids
