from fastapi import APIRouter


router = APIRouter(prefix="/auth")


@router.post("/register")
async def register_user(): ...


@router.post("/login")
async def login(): ...


@router.post("/logout")
async def logout(): ...
