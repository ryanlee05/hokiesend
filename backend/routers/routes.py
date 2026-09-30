from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from backend.database import get_db

router = APIRouter(prefix="/routes", tags=["Routes"])

@router.get("")
@router.get("/")
def read_routes(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM routes"))
    routes = [dict(row._mapping) for row in result]

    for route in routes:
        print(route, flush=True)

    return {"message": "Routes printed to console", "count": len(routes), "routes": routes}

