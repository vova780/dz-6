from fastapi import FastAPI
import uvicorn
from security import init_fake_user_passwords
from routers import auth, news, comments

app = FastAPI(
    title="News API with RBAC",
    version="3.0",
    description=(
        "Modular FastAPI app with JWT authentication and role-based access control.\n\n"
        "**Default test credentials:**\n"
        "- `admin` / `admin123` (role: admin)\n"
        "- `author1` / `author123` (role: author)\n"
        "- `user1` / `user123` (role: user)\n\n"
        "Use `/auth/login` to get a Bearer token, then click **Authorize** above."
    ),
)

@app.on_event("startup")
async def startup_event():
    init_fake_user_passwords()

app.include_router(auth.router)
app.include_router(news.router)
app.include_router(comments.router)

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok"}

@app.get("/categories/", tags=["System"])
async def get_categories():
    from db import fake_articles_db
    categories = {a["category"] for a in fake_articles_db if a.get("category")}
    return sorted(categories)

@app.get("/tags/", tags=["System"])
async def get_tags():
    from db import fake_articles_db
    tags = {t for a in fake_articles_db for t in a.get("tags", [])}
    return sorted(tags)

@app.get("/authors/{author}/articles", tags=["System"])
async def get_articles_by_author(author: str):
    from db import fake_articles_db
    from schemas import Article
    return [
        Article(**a)
        for a in fake_articles_db
        if a["author"].lower() == author.lower()
    ]

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)