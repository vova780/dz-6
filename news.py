from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from datetime import datetime
import db as database
from schemas import Article, ArticleCreate, ArticleUpdate, SortBy, SortOrder
from security import get_author_or_admin

router = APIRouter(prefix="/articles", tags=["News / Articles"])

def _get_article_or_404(article_id: int) -> dict:
    article = next((a for a in database.fake_articles_db if a["id"] == article_id), None)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article

def _dict_to_article(d: dict) -> Article:
    return Article(**d)

@router.get("/", response_model=List[Article])
async def get_articles(
    author: Optional[str] = None,
    title: Optional[str] = None,
    category: Optional[str] = None,
    tag: Optional[str] = None,
    q: Optional[str] = Query(None, description="Full-text search in title + content"),
    sort_by: SortBy = SortBy.created_at,
    order: SortOrder = SortOrder.desc,
    skip: int = 0,
    limit: int = 20,
):
    results = list(database.fake_articles_db)

    if author:
        results = [a for a in results if author.lower() in a["author"].lower()]
    if title:
        results = [a for a in results if title.lower() in a["title"].lower()]
    if category:
        results = [a for a in results if a.get("category") and a["category"].lower() == category.lower()]
    if tag:
        results = [a for a in results if any(tag.lower() == t.lower() for t in a.get("tags", []))]
    if q:
        ql = q.lower()
        results = [a for a in results if ql in a["title"].lower() or ql in a["content"].lower()]

    reverse = order == SortOrder.desc
    results = sorted(results, key=lambda a: a.get(sort_by.value, ""), reverse=reverse)
    return [Article(**a) for a in results[skip: skip + limit]]

@router.get("/count")
async def get_articles_count():
    return {"count": len(database.fake_articles_db)}

@router.get("/stats")
async def get_stats():
    articles = database.fake_articles_db
    comments = database.fake_comments_db
    total_views = sum(a.get("views", 0) for a in articles)
    total_likes = sum(a.get("likes", 0) for a in articles)
    authors_count: dict = {}
    for a in articles:
        authors_count[a["author"]] = authors_count.get(a["author"], 0) + 1
    top_author = max(authors_count, key=authors_count.get) if authors_count else None
    return {
        "total_articles": len(articles),
        "total_comments": len(comments),
        "total_views": total_views,
        "total_likes": total_likes,
        "top_author": top_author,
    }

@router.get("/{article_id}", response_model=Article)
async def get_article(article_id: int):
    article = _get_article_or_404(article_id)
    article["views"] = article.get("views", 0) + 1
    return Article(**article)

@router.post("/", response_model=Article, status_code=201)
async def create_article(
    data: ArticleCreate,
    current_user: dict = Depends(get_author_or_admin),
):
    article = {
        "id": database.next_article_id,
        "created_at": datetime.now().isoformat(),
        "updated_at": None,
        "views": 0,
        "likes": 0,
        **data.model_dump(),
    }
    database.fake_articles_db.append(article)
    database.next_article_id += 1
    return Article(**article)

@router.put("/{article_id}", response_model=Article)
async def replace_article(
    article_id: int,
    data: ArticleCreate,
    current_user: dict = Depends(get_author_or_admin),
):
    article = _get_article_or_404(article_id)
    article.update(data.model_dump())
    article["updated_at"] = datetime.now().isoformat()
    return Article(**article)

@router.patch("/{article_id}", response_model=Article)
async def update_article(
    article_id: int,
    data: ArticleUpdate,
    current_user: dict = Depends(get_author_or_admin),
):
    article = _get_article_or_404(article_id)
    article.update(data.model_dump(exclude_unset=True))
    article["updated_at"] = datetime.now().isoformat()
    return Article(**article)

@router.delete("/{article_id}", response_model=Article)
async def delete_article(
    article_id: int,
    current_user: dict = Depends(get_author_or_admin),
):
    article = _get_article_or_404(article_id)
    database.fake_articles_db.remove(article)
    database.fake_comments_db[:] = [
        c for c in database.fake_comments_db if c["news_id"] != article_id
    ]
    return Article(**article)

@router.post("/{article_id}/like", response_model=Article)
async def like_article(article_id: int):
    article = _get_article_or_404(article_id)
    article["likes"] = article.get("likes", 0) + 1
    return Article(**article)