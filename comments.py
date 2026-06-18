from fastapi import APIRouter, HTTPException, Depends, status
from typing import List
from datetime import datetime
import db as database
from schemas import CommentCreate, CommentUpdate, CommentOut, UserRole
from security import get_author_or_admin

router = APIRouter(tags=["Comments"])

def _get_article_or_404(news_id: int) -> dict:
    article = next((a for a in database.fake_articles_db if a["id"] == news_id), None)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article

def _get_comment_or_404(comment_id: int) -> dict:
    comment = next((c for c in database.fake_comments_db if c["id"] == comment_id), None)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

def _check_ownership(comment: dict, current_user: dict) -> None:
    if current_user["role"] == UserRole.admin:
        return  # admin can do anything
    if comment["author_username"] != current_user["username"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only modify your own comments",
        )

@router.get("/news/{news_id}/comments", response_model=List[CommentOut])
async def get_comments(news_id: int):
    _get_article_or_404(news_id)
    return [
        CommentOut(**c)
        for c in database.fake_comments_db
        if c["news_id"] == news_id
    ]

@router.post(
    "/news/{news_id}/comments",
    response_model=CommentOut,
    status_code=201,
)
async def add_comment(
    news_id: int,
    data: CommentCreate,
    current_user: dict = Depends(get_author_or_admin),
):
    _get_article_or_404(news_id)

    comment = {
        "id": database.next_comment_id,
        "news_id": news_id,
        "author_username": current_user["username"],
        "text": data.text,
        "created_at": datetime.now().isoformat(),
    }
    database.fake_comments_db.append(comment)
    database.next_comment_id += 1
    return CommentOut(**comment)

@router.put("/comments/{comment_id}", response_model=CommentOut)
async def update_comment(
    comment_id: int,
    data: CommentUpdate,
    current_user: dict = Depends(get_author_or_admin),
):
    comment = _get_comment_or_404(comment_id)
    _check_ownership(comment, current_user)

    comment["text"] = data.text
    return CommentOut(**comment)

@router.delete("/comments/{comment_id}", response_model=CommentOut)
async def delete_comment(
    comment_id: int,
    current_user: dict = Depends(get_author_or_admin),
):
    comment = _get_comment_or_404(comment_id)
    _check_ownership(comment, current_user)

    database.fake_comments_db.remove(comment)
    return CommentOut(**comment)