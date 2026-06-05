from fastapi import FastAPI
from .database import engine, Base
from .routers import cards, sync, users, srs, auth
import app.user_models  # noqa: F401
import app.srs_models   # noqa: F401

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SRS Demo API", version="0.1.0")

app.include_router(cards.router)
app.include_router(sync.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(srs.router)


@app.get("/")
def root():
    return {"message": "SRS Demo API is running"}
