from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import models, schemas
from .database import engine, get_db
from .routers import auth, chat

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Konkur AI Platform API",
    description="Backend services for the AI-powered Konkur preparation platform.",
    version="0.1.0"
)

app.include_router(auth.router, prefix="/auth")
app.include_router(chat.router) 


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth")

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to Konkur AI Platform API"}
