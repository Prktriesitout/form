
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine, get_db
from . import models, schemas, crud
from .ai_service import generate_joke

# Initialize database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI
app = FastAPI(
    title="Designation Joke API",
    description="An API that generates jokes based on professional designation.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def home():
    return {
        "message": "Designation Joke API is running!"
    }


@app.post("/api/submit")
def submit_user(
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    try:
        # 1. Save user details
        db_user = crud.create_user(db, user)

        # 2. Generate AI joke or fallback joke
        ai_result = generate_joke(user.designation)

        # 3. Update database with generated joke
        updated_user = crud.update_user_joke(
            db,
            db_user.id,
            ai_result["joke"]
        )

        # 4. Return response
        return {
            "success": True,
            "user_id": updated_user.id,
            "name": updated_user.name,
            "designation": updated_user.designation,
            "joke": ai_result["joke"],
            "source": ai_result["source"]
        }

    except Exception as error:
        db.rollback()
        print(f"Submission error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing your submission."
        )


@app.get("/api/users")
def get_users(db: Session = Depends(get_db)):
    users = crud.get_all_users(db)

    return {
        "success": True,
        "total": len(users),
        "users": [
            {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone,
                "designation": user.designation,
                "ai_joke": user.ai_joke,
                "created_at": user.created_at
            }
            for user in users
        ]
    }
