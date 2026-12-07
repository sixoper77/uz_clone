from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.auth.models import *
from src.booking.models import *
from src.db.models import Base, engine
from src.payment.models import *
from src.trains.models import *
from src.trains.router import router as train_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(list(Base.metadata.tables))
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(train_router)
