from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import async_session

from .models import User
from .schemas import UserCreate


async def get_user_from_db(username: str, session: AsyncSession) -> User | None:
    user = select(User).where(User.username == username)
    res = await session.execute(user)
    return res.scalar_one_or_none()


async def add_user(user: UserCreate, hashed_password: str, session: AsyncSession):
    user = User(
        **user.model_dump(exclude={"password"}), hashed_password=hashed_password
    )
    session.add(user)
    await session.commit()
    return user
