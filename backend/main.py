from fastapi import FastAPI
from backend.routers import users, routes, sends

app = FastAPI(title="HokieSend Backend")

# Include the routers
app.include_router(users.router)
app.include_router(routes.router)
app.include_router(sends.router)

@app.get("/")
def root():
    return {"message": "Welcome to HokieSend API"}