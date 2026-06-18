from typing import List, Dict, Any

fake_users_db: List[Dict[str, Any]] = [
    {
        "id": 1,
        "username": "admin",
        "hashed_password": None,
        "role": "admin",
    },
    {
        "id": 2,
        "username": "author1",
        "hashed_password": None,
        "role": "author",
    },
    {
        "id": 3,
        "username": "user1",
        "hashed_password": None,
        "role": "user",
    },
]

fake_articles_db: List[Dict[str, Any]] = []

fake_comments_db: List[Dict[str, Any]] = []

next_user_id: int = 4
next_article_id: int = 1
next_comment_id: int = 1