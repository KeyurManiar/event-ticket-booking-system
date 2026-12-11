from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


def get_user_by_email(db: Session, email: str):
    return db.scalar(
        select(User).where(User.email == email)
    )


def create_user(db: Session, user: User) -> User:
    db.add(user)
    db.flush()
    db.refresh(user)

    return user

def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)