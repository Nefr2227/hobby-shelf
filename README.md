# ОДэн (Hobby Shelf) — приложение для учёта коллекций

Учебное клиент-серверное приложение для учёта личных коллекций фильмов и игр.

**Стек:** React 18, React Router 6, Vite, Redux Toolkit, RTK Query; Python, FastAPI, Pydantic, SQLAlchemy, PostgreSQL 16, Alembic, JWT, bcrypt; Docker Compose для БД.

## Текущее состояние

- Регистрация, вход, выход, восстановление сессии, защита личных данных.
- REST API для CRUD коллекций и элементов, поиска, фильтрации и сортировки.
- Схема БД из трёх связанных сущностей: User → Collection → Item.
- Сервер хранит данные в PostgreSQL, пароли — в виде bcrypt-хешей.
- На клиенте реализованы формы входа и регистрации, Redux и API-слой. **Страница коллекций пока заглушка**; полноценный CRUD в UI, избранное и редактирование профиля ещё предстоит реализовать.

## Запуск локально (Linux / WSL)

Для работы нужны Python 3.11 или 3.12, Node.js 20 или 22 с npm, Git и Docker с Compose v2.
Все команды выполняются из корня репозитория, если не сказано иначе.

### 1. База данных и сервер

```bash
cd backend
docker compose up -d
docker compose ps

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Сгенерируйте секрет:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Откройте `backend/.env` и вставьте полученную строку после `JWT_SECRET=`.
Если у вас уже есть .env, не заменяйте параметры подключения к вашей БД.
Секрет необходим даже для запуска Alembic; значение никогда не коммитится.

Дождитесь, пока `docker compose ps` покажет healthy для db, затем:

```bash
alembic upgrade head
alembic current
uvicorn app.main:app --reload
```

Миграция 4755270de1de намеренно сохранена как пустое звено существующей истории.
Следующая, 35b3e73eac46, добавляет role. Не удаляйте уже применённые миграции.

### 2. Клиент

В новом терминале из корня:

```bash
cd frontend
npm ci
cp -n .env.example .env
npm run dev
```

Открывайте http://localhost:5173. API: http://localhost:8000.

Для чистой сборки и проверки утилит фронтенда:

```bash
npm test
npm run build
```

### 3. Проверка сервера и документация API

- http://localhost:8000/health — проверка работы HTTP-сервера (не проверка БД).
- http://localhost:8000/docs — Swagger UI.
- http://localhost:8000/redoc — документация ReDoc.
- http://localhost:8000/openapi.json — схема OpenAPI.

Для защищённых операций войдите через POST /auth/login, скопируйте access_token и нажмите Authorize в Swagger. В поле HTTPBearer вставьте **только токен**, без слова Bearer.

| Метод | Путь | Назначение |
|---|---|---|
| POST | /auth/register | Регистрация |
| POST | /auth/login | Выдача JWT |
| GET | /auth/me | Текущий пользователь |
| GET, POST | /collections | Список, создание |
| GET, PATCH, DELETE | /collections/{collection_id} | Чтение, изменение, удаление |
| GET, POST | /collections/{collection_id}/items | Список, создание элементов |
| GET, PATCH, DELETE | /items/{item_id} | Чтение, изменение, удаление элемента |

Параметры списка элементов: `search`, `genre`, `status` (owned, wishlist, played, watched), `sort` (new, title, rating).

При отсутствии JWT API возвращает 401, при обращении к существующей чужой коллекции — 403, при неверных входных данных — 422.

## Автоматические тесты бэкенда

Используется **отдельная** PostgreSQL БД `oden_test`. Не запускайте тесты на рабочей коллекции. Фикстуры проверяют имя БД и откатывают изменения каждого теста.

В каталоге backend с активированным виртуальным окружением (контейнер db должен быть запущен):

```bash
# Выполняется один раз, если базы oden_test ещё нет.
docker compose exec db createdb -U oden oden_test

# Применяем миграции только к тестовой БД.
DATABASE_URL=postgresql+psycopg://oden:oden@localhost:5432/oden_test alembic upgrade head

# TEST_DATABASE_URL действует только для данного запуска pytest.
TEST_DATABASE_URL=postgresql+psycopg://oden:oden@localhost:5432/oden_test python -m pytest -q
```

При изменении схемы БД повторите команду alembic для обеих баз. Для тестов используются адреса example.com и отдельные тестовые записи.

Проверки включают регистрацию, хеш паролей, JWT без токена/просроченный/без exp, CRUD, валидацию, фильтры, защиту чужих данных и роли.

## Артефакты и дальнейшие задачи

Репозиторий нужно вести с коммитами. Не добавляйте `.env`, `.venv`, `node_modules`, `dist` или реальные JWT. Для демонстрации создайте пользователя через форму регистрации; постоянные демо-учётные данные не предусмотрены.

Следующие этапы: интерфейс коллекций и их элементов, поиск и фильтрация в UI, избранное, профиль, пояснительная записка и демонстрация.
