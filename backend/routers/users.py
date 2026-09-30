from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.utils.schemas import UserCreate
from backend.utils.security import hash_password

# Prefix groups all paths in this file under /users
router = APIRouter(prefix="/users", tags=["Users"])

# GETS all users from database
@router.get("")
def read_users(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM users"))
    users = [dict(row._mapping) for row in result]

    print("=== USERS IN DATABASE ===", flush=True)
    for user in users:
        print(user, flush=True)
    print("=========================", flush=True)

    return {"message": "Users printed to console", "count": len(users), "users": users}

# INSERTING a new user into database
@router.post("", status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # check for a user that is already in the database
    existing_user = db.execute(
        text("SELECT * FROM users WHERE email = :email"), 
        {"email": user.email}
    ).fetchone()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists."
        )

    try:
        # Hash the password securely
        hash_pass = hash_password(user.password)

        # The insertion query with RETURNING clause
        insert_query = text(
            "INSERT INTO users (name, email, hashed_password) "
            "VALUES (:name, :email, :hashed_password) "
            "RETURNING *"
        )

        result = db.execute(
            insert_query, {"name": user.name, "email": user.email, "hashed_password": hash_pass}
        )
        row = result.fetchone()
        db.commit()

        # Fetch the newly created user details
        new_user = dict(row._mapping) if row else {}
        new_user.pop("hashed_password", None)
        new_user.pop("password", None)

        return {
            "message": "User created successfully!",
            "user": new_user
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error creating user: {e}", flush=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database/Server error: {str(e)}"
        )