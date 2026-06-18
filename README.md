# News API with RBAC

Модульний REST API на **FastAPI** з JWT-автентифікацією та рольовим контролем доступу (RBAC).

---

## Структура проєкту

```
news_api/
├── main.py              # Ініціалізація FastAPI, підключення роутерів
├── db.py                # Імітація бази даних (in-memory списки/словники)
├── schemas.py           # Pydantic-моделі
├── security.py          # JWT, хешування паролів, залежності для ролей
├── requirements.txt
└── routers/
    ├── auth.py          # POST /auth/register, POST /auth/login
    ├── news.py          # CRUD для статей /articles/
    └── comments.py      # CRUD для коментарів
```

---

## Ролі та права доступу

| Роль | Реєстрація | Читання | Створення статей | Коментарі (своє) | Коментарі (чужі) |
|------|:---:|:---:|:---:|:---:|:---:|
| `user` | + | + | - | - | - |
| `author` | + | + | + | + | - |
| `admin` | + | + | + | + | + |

---

## Автентифікація

API використовує **JWT Bearer токени**.

### Тестові облікові записи (pre-seeded)

| Логін | Пароль | Роль |
|-------|--------|------|
| `admin` | `admin123` | admin |
| `author1` | `author123` | author |
| `user1` | `user123` | user |

### Отримати токен

```http
POST /auth/login
Content-Type: application/json

{
  "username": "author1",
  "password": "author123"
}
```

```json
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

Далі передавайте токен у заголовку:

```
Authorization: Bearer <access_token>
```

У Swagger UI натисніть кнопку **Authorize** та вставте токен.

---

## Ендпоїнти

### Auth

| Метод | URL | Доступ | Опис |
|-------|-----|--------|------|
| `POST` | `/auth/register` | Всі | Реєстрація нового користувача |
| `POST` | `/auth/login` | Всі | Вхід, повертає JWT токен |

### Articles

| Метод | URL | Доступ | Опис |
|-------|-----|--------|------|
| `GET` | `/articles/` | Всі | Список статей з фільтрацією та сортуванням |
| `GET` | `/articles/{id}` | Всі | Отримати статтю (лічильник переглядів +1) |
| `GET` | `/articles/count` | Всі | Кількість статей |
| `GET` | `/articles/stats` | Всі | Загальна статистика |
| `POST` | `/articles/` | author, admin | Створити статтю |
| `PUT` | `/articles/{id}` | author, admin | Повністю замінити статтю |
| `PATCH` | `/articles/{id}` | author, admin | Частково оновити статтю |
| `DELETE` | `/articles/{id}` | author, admin | Видалити статтю |
| `POST` | `/articles/{id}/like` | Всі | Поставити лайк |

**Query-параметри для `GET /articles/`:**

| Параметр | Тип | Опис |
|----------|-----|------|
| `author` | string | Фільтр по автору |
| `title` | string | Фільтр по заголовку |
| `category` | string | Фільтр по категорії |
| `tag` | string | Фільтр по тегу |
| `q` | string | Повнотекстовий пошук (title + content) |
| `sort_by` | enum | `created_at` · `views` · `likes` · `title` |
| `order` | enum | `asc` · `desc` |
| `skip` | int | Зміщення для пагінації |
| `limit` | int | Кількість результатів (макс. 20) |

### Comments

| Метод | URL | Доступ | Опис |
|-------|-----|--------|------|
| `GET` | `/news/{news_id}/comments` | Всі | Список коментарів до статті |
| `POST` | `/news/{news_id}/comments` | author, admin | Додати коментар |
| `PUT` | `/comments/{id}` | author (свій), admin | Оновити текст коментаря |
| `DELETE` | `/comments/{id}` | author (свій), admin | Видалити коментар |

### System

| Метод | URL | Опис |
|-------|-----|------|
| `GET` | `/health` | Перевірка стану сервера |
| `GET` | `/categories/` | Список унікальних категорій |
| `GET` | `/tags/` | Список унікальних тегів |
| `GET` | `/authors/{author}/articles` | Статті конкретного автора |

---

## Приклади помилок

**403 Forbidden** — спроба `user` створити коментар:
```json
{
  "detail": "Access denied: requires 'author' or 'admin' role"
}
```

**403 Forbidden** — `author` намагається видалити чужий коментар:
```json
{
  "detail": "You can only modify your own comments"
}
```

**401 Unauthorized** — відсутній або невалідний токен:
```json
{
  "detail": "Invalid or expired token"
}
```

---

## Залежності

```
fastapi
uvicorn[standard]
pydantic>=2.0
python-jose[cryptography]
passlib[bcrypt]
python-multipart
```

---

## Моделі даних

### User (в `fake_users_db`)
```python
{
  "id": 1,
  "username": "author1",
  "hashed_password": "...",
  "role": "author"          # "user" | "author" | "admin"
}
```

### Article (в `fake_articles_db`)
```python
{
  "id": 1,
  "title": "...",
  "content": "...",
  "author": "author1",
  "category": "tech",
  "tags": ["python", "api"],
  "created_at": "2025-01-01T12:00:00",
  "updated_at": null,
  "views": 0,
  "likes": 0
}
```

### Comment (в `fake_comments_db`)
```python
{
  "id": 1,
  "news_id": 1,
  "author_username": "author1",
  "text": "Чудова стаття!",
  "created_at": "2025-01-01T12:05:00"
}
```