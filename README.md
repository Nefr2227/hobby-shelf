# ОДэн (Hobby Shelf)

ОДэн — веб-приложение для ведения личных коллекций фильмов и игр, которое я разрабатываю в рамках курсовой работы.

Цель проекта — создать удобный сервис, в котором можно хранить коллекции, добавлять фильмы и игры, выставлять оценки, оставлять отзывы и отслеживать статус просмотра или прохождения.

## Используемые технологии

| Frontend | Backend | База данных и инструменты |
| --- | --- | --- |
| React 18 | Python | PostgreSQL 16 |
| React Router 6 | FastAPI | Alembic |
| Redux Toolkit | SQLAlchemy | Docker Compose |
| RTK Query | Pydantic | Git |
| Vite | JWT, bcrypt | |

## Функциональность

На текущем этапе в проекте реализованы:

- Регистрация и авторизация пользователей.
- Восстановление сессии и защита закрытых маршрутов.
- Создание, просмотр, редактирование и удаление коллекций через API.
- Создание, просмотр, редактирование и удаление фильмов и игр через API.
- Оценки, заметки, жанры и статусы элементов коллекций.
- Поиск, фильтрация и сортировка на стороне сервера.
- Разграничение доступа к данным пользователей и управление ролями.
- Документация API и автоматические тесты.

На клиентской стороне реализованы регистрация, вход, выход из аккаунта и восстановление сессии. Интерфейс управления коллекциями находится в разработке.

## Структура проекта

```text
hobby-shelf/
├── backend/
│   ├── app/           # Серверная логика, модели, схемы и маршруты
│   ├── alembic/       # Миграции базы данных
│   ├── tests/         # Тесты API
│   ├── docker-compose.yml
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/           # Страницы, компоненты, Redux и API-слой
│   ├── tests/         # Тесты клиентской части
│   ├── package.json
│   └── .env.example
└── README.md
```

В базе данных используются три связанные сущности:

- `User` — пользователь.
- `Collection` — личная коллекция пользователя.
- `Item` — фильм или игра в коллекции.

Связи между сущностями: `User (1:N) Collection (1:N) Item`.
Пароли хранятся в виде bcrypt-хешей, для авторизации используется JWT.

## Локальный запуск

Для запуска проекта необходимы Python (рекомендуется 3.11 или 3.12), Node.js (20 или 22), npm, Docker с Compose v2 и Git. Команды приведены для Linux / WSL.

### Backend

Из корневой директории проекта:

```bash
cd backend
docker compose up -d
docker compose ps

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
test -f .env || cp .env.example .env
```

PostgreSQL запускается в Docker и доступен локально на порту `5433`. Пример строки подключения в `.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://oden:oden@127.0.0.1:5433/oden
```

Для JWT необходимо сгенерировать секретный ключ:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Полученное значение указывается в переменной `JWT_SECRET` в файле `backend/.env`. Остальные параметры конфигурации приведены в `.env.example`.

После перехода контейнера базы данных в состояние `healthy` выполняются миграции и запускается сервер:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Сервер доступен по адресу http://localhost:8000.

### Frontend

В отдельном терминале из корневой директории проекта:

```bash
cd frontend
npm ci
test -f .env || cp .env.example .env
npm run dev
```

Адрес API задаётся в `frontend/.env`:

```dotenv
VITE_API_URL=http://localhost:8000
```

Клиентская часть доступна по адресу http://localhost:5173.

## REST API

| Метод | Маршрут | Назначение |
| --- | --- | --- |
| POST | `/auth/register` | Регистрация |
| POST | `/auth/login` | Авторизация и получение JWT |
| GET | `/auth/me` | Данные текущего пользователя |
| GET | `/auth/users` | Список пользователей (с ограничением доступа) |
| PATCH | `/auth/users/{user_id}/role` | Изменение роли (с ограничением доступа) |
| GET | `/collections` | Список личных коллекций |
| POST | `/collections` | Создание коллекции |
| GET | `/collections/{collection_id}` | Получение коллекции |
| PATCH | `/collections/{collection_id}` | Редактирование коллекции |
| DELETE | `/collections/{collection_id}` | Удаление коллекции |
| GET | `/collections/{collection_id}/items` | Список элементов коллекции |
| POST | `/collections/{collection_id}/items` | Добавление элемента |
| GET | `/items/{item_id}` | Получение элемента |
| PATCH | `/items/{item_id}` | Редактирование элемента |
| DELETE | `/items/{item_id}` | Удаление элемента |
| GET | `/health` | Проверка доступности HTTP-сервера |

Для списка элементов предусмотрены параметры `search`, `genre`, `status` и `sort`.

Документация API:

- [Swagger UI](http://localhost:8000/docs)
- [ReDoc](http://localhost:8000/redoc)
- [OpenAPI](http://localhost:8000/openapi.json)

Защищённые маршруты используют заголовок `Authorization: Bearer <token>`. Для проверки через Swagger токен можно получить в `/auth/login` и указать через кнопку Authorize без префикса Bearer.

## Тестирование

### Backend

Для тестирования используется отдельная база данных `oden_test`, чтобы не затрагивать пользовательские данные. Команды выполняются в директории `backend` с активированным виртуальным окружением и запущенным контейнером PostgreSQL.

Создание тестовой базы (однократно):

```bash
docker compose exec db createdb -U oden oden_test
```

Применение миграций и запуск тестов:

```bash
DATABASE_URL=postgresql+psycopg://oden:oden@127.0.0.1:5433/oden_test alembic upgrade head
TEST_DATABASE_URL=postgresql+psycopg://oden:oden@127.0.0.1:5433/oden_test python -m pytest -v
```

Тесты охватывают регистрацию, авторизацию, CRUD, валидацию данных, фильтрацию и разграничение прав доступа.

### Frontend

В директории `frontend`:

```bash
npm test
npm run build
```

## Дальнейшее развитие

- [ ] Добавление избранного.
- [ ] Редактирование профиля пользователя.
- [ ] Реализация интерфейса управления коллекциями.
- [ ] Реализация страницы фильмов и игр внутри коллекции.
- [ ] Подключение поиска, фильтрации и сортировки к интерфейсу.
- [ ] Доработка главной страницы и адаптивного дизайна.
- [ ] Итоговое тестирование приложения.