from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import items

Base.metadata.create_all(bind=engine)

app = FastAPI(title="装备分解系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(items.router)


@app.get("/")
def root():
    return {"message": "装备分解系统 API 正在运行", "docs": "/docs"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
