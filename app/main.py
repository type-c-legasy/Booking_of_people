from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import engine, Base

#uvicorn app.main:app --reload


# Важно импортировать модели до create_all, чтобы SQLAlchemy о них знал
from app.employees.model import Employee
from app.lateness.model import LatenessRecord
from app.auth.router import router as auth_router
from app.employees.router import router as employees_router
from app.lateness.router import router as lateness_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="Контроль посещаемости", lifespan=lifespan)



app.include_router(auth_router)
app.include_router(employees_router)
app.include_router(lateness_router)