import sys

from app.api.security import hash_password
from app.database.repository import Repository


def seed(email: str, password: str):
    repo = Repository()
    if repo.get_user_by_email(email):
        print(f"{email} already exists")
        return
    repo.create_user(email, hash_password(password))
    print(f"created {email}")


if __name__ == "__main__":
    seed(sys.argv[1], sys.argv[2])  # usage: ... seed_users user@x.com secret123