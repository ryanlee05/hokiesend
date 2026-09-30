from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from backend.database import get_db

# Prefix groups all paths in this file under /users
router = APIRouter(prefix="/users", tags=["Users"])

@router.get("")
@router.get("/")
def read_users(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM users"))
    users = [dict(row._mapping) for row in result]

    print("=== USERS IN DATABASE ===", flush=True)
    for user in users:
        print(user, flush=True)
    print("=========================", flush=True)

    return {"message": "Users printed to console", "count": len(users), "users": users}