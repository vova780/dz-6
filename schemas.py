from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

class UserRole(str, Enum):
    user = "user"
    author = "author"
    admin = "admin"

class UserRegister(BaseModel):
    username: str
    password: str
    role: UserRole = UserRole.user

class UserLogin(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    role: UserRole

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class SortBy(str, Enum):
    created_at = "created_at"
    views = "views"
    likes = "likes"
    title = "title"

class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"

class ArticleCreate(BaseModel):
    title: str
    content: str
    author: str
    category: Optional[str] = None
    tags: List[str] = []

class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    author: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None

class Article(ArticleCreate):
    id: int
    created_at: str
    updated_at: Optional[str] = None
    views: int = 0
    likes: int = 0

class CommentCreate(BaseModel):
    text: str

class CommentUpdate(BaseModel):
    text: str

class CommentOut(BaseModel):
    id: int
    news_id: int
    author_username: str
    text: str
    created_at: str