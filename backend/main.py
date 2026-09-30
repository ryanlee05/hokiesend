from fastapi import FastAPI
from backend.routers import users, routes

app = FastAPI(title="HokieSend Backend")

# Include the routers
app.include_router(users.router)
app.include_router(routes.router)

@app.get("/")
def root():
    return {"message": "Welcome to HokieSend API"}