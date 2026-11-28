from sqlalchemy.orm import Session

from . import models, schemas


def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(
        name=user.name,
        email=user.email,
        phone=user.phone,
        designation=user.designation
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


def update_user_joke(db: Session, user_id: int, joke: str):
    db_user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()

    if db_user:
        db_user.ai_joke = joke
        db.commit()
        db.refresh(db_user)

    return db_user


def get_all_users(db: Session):
    return db.query(models.User).order_by(
        models.User.id.desc()
    ).all()