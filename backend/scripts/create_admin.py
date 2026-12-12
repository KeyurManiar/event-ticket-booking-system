from getpass import getpass

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import (
    get_user_by_email
)
from app.schemas.auth import UserRegister


def main():

    print("\nEventora Administrator Setup\n")

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip()
    password = getpass("Enter admin password: ")
    confirmation = getpass("Confirm admin password: ")

    if password != confirmation:
        print("Passwords do not match.")
        return

    try:
        data = UserRegister(
            name=name,
            email=email,
            password=password
        )

    except ValidationError:
        print(
            "Invalid details. Enter a valid email, "
            "name and password of 8-128 characters."
        )
        return

    email = data.email.lower()

    with SessionLocal() as db:

        if get_user_by_email(db, email):
            print("Email already registered.")
            return

        admin = User(
            name=data.name,
            email=email,
            password_hash=hash_password(data.password),
            role="admin"
        )

        try:
            db.add(admin)
            db.commit()

        except IntegrityError:
            db.rollback()
            print("Unable to create administrator.")
            return

        print("\nAdministrator created successfully!")
        print(f"Email: {email}")
        print("Role: admin")


if __name__ == "__main__":
    main()