from enum import Enum

class ProjectRole(str, Enum):
    OWNER="owner"
    ADMIN="admin"
    MEMBER="member"
    