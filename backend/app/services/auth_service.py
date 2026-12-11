from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import (
    create_user,
    get_user_by_email
)
from app.schemas.auth import UserRegister


class DuplicateEmailError(Exception):
    pass


def register_user(db: Session, data: UserRegister) -> User:
    email = data.email.lower()

    if get_user_by_email(db, email):
        raise DuplicateEmailError("Email already registered")

    user = User(
        name=data.name.strip(),
        email=email,
        password_hash=hash_password(data.password),
        role="user"
    )

    try:
        create_user(db, user)
        db.commit()
    except IntegrityError as exc:
        db.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise DuplicateEmailError(
                "Email already registered"
            ) from exc

        raise

    return user