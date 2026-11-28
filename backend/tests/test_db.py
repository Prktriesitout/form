
from app.database import Base, engine, SessionLocal
from app import models, crud, schemas

# Create database tables
Base.metadata.create_all(bind=engine)

# Open database session
db = SessionLocal()

try:
    test_user = schemas.UserCreate(
        name="Rahul Kumar",
        email="rahul@example.com",
        phone="9876543210",
        designation="Python Developer"
    )

    # Insert user
    user = crud.create_user(db, test_user)
    print("User created:", user.id, user.name)

    # Update joke
    updated = crud.update_user_joke(
        db,
        user.id,
        "Why do Python developers wear glasses? Because they cannot C!"
    )

    print("Joke updated:", updated.ai_joke)

    # Retrieve users
    users = crud.get_all_users(db)
    print("Total users:", len(users))

finally:
    db.close()
