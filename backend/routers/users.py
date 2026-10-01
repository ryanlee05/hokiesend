import jwt
import os
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import text
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.utils.schemas import UserCreate, UserLogin
from backend.utils.security import hash_password, verify_password
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY=os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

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
        ).fetchone()

        row = dict(result._mapping)
        db.commit()


        expiration = datetime.utcnow() + timedelta(hours=8) # token expires in 8 hours
        token_payload = {
            "sub": str(row["user_id"]),
            "role": str(row["permission"]),
            "exp": expiration
        }
        access_token = jwt.encode(token_payload, SECRET_KEY, algorithm=ALGORITHM)

        return {
                "message": "Account created successfully.",
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "user_id": row["user_id"],
                    "name": row["name"],
                    "email": row["email"],
                    "role": row["permission"]
                }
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

# tries to login a user: if credentials are correct, assign them an access_token.
@router.post("/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)):
    # find user by email
    result = db.execute(
        text("SELECT * FROM users WHERE email = :email"), {"email": form_data.username}
    ).fetchone()

    if not result:
        raise HTTPException(status_code=400, detail="Invalid email or password")

    # grab the user from the database
    user = dict(result._mapping)

    # verify that the password matches the hashed password in the database
    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=400, detail="Invalid email or password")

    expiration = datetime.utcnow() + timedelta(hours=8) # token expires in 8 hours
    token_payload = {
        "sub": str(user["user_id"]),
        "role": str(user["permission"]),
        "exp": expiration
    }
    access_token = jwt.encode(token_payload, SECRET_KEY, algorithm=ALGORITHM)

    return {
        "message": "Login successful.",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "user_id": user["user_id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["permission"]
        }
    }

