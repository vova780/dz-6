from fastapi import APIRouter, HTTPException, status
import db as database
from schemas import UserRegister, UserLogin, UserOut, Token
from security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=UserOut, status_code=201)
async def register(data: UserRegister):
    if any(u["username"] == data.username for u in database.fake_users_db):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken",
        )

    new_user = {
        "id": database.next_user_id,
        "username": data.username,
        "hashed_password": hash_password(data.password),
        "role": data.role,
    }
    database.fake_users_db.append(new_user)
    database.next_user_id += 1
    return UserOut(**new_user)

@router.post("/login", response_model=Token)
async def login(data: UserLogin):
    user = next((u for u in database.fake_users_db if u["username"] == data.username), None)
    if not user or not verify_password(data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    token = create_access_token({"sub": user["username"], "role": user["role"]})
    return Token(access_token=token)