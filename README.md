# Контрольная работа 5: FastAPI Tasks and Rooms

Проект реализует все задания контрольной работы в одном FastAPI-приложении:

- REST API для задач пользователя с проверкой заголовков `X-User-Id` и `X-User-Role`.
- Модульную структуру с `APIRouter`, зависимостями, Pydantic-схемами и in-memory хранилищем.
- Административные маршруты для статистики и удаления любых задач.
- WebSocket-комнаты для обмена сообщениями.
- Dockerfile, docker-compose.yml и интеграционные тесты на pytest.

## Структура

```text
app/
  main.py
  dependencies.py
  schemas.py
  storage.py
  routers/
    tasks.py
    users.py
    admin.py
tests/
  test_tasks.py
  test_websocket.py
  test_dependencies_and_routing.py
```

## Локальный запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

После запуска приложение доступно по адресу:

```text
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Запуск тестов

```bash
pytest
```

## Запуск в Docker

```bash
docker compose up --build
```

Проверка health-check:

```bash
curl http://localhost:8000/health
```

Ожидаемый ответ в Docker:

```json
{
  "status": "ok",
  "env": "docker"
}
```

Проверка пустого списка задач:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Ожидаемый ответ:

```json
[]
```

## Основные маршруты

### Tasks

- `POST /tasks`
- `GET /tasks`
- `GET /tasks/{task_id}`
- `PATCH /tasks/{task_id}/status`
- `DELETE /tasks/{task_id}`

Пример создания задачи:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d "{\"title\":\"Подготовить тесты\",\"description\":\"Написать интеграционные тесты\",\"status\":\"todo\",\"priority\":4}"
```

### Users

- `GET /users/me`
- `GET /users/{user_id}`

### Admin

Для административных маршрутов нужен заголовок `X-User-Role: admin`.

- `GET /admin/stats`
- `DELETE /admin/tasks/{task_id}`

### WebSocket

Подключение к комнате:

```text
ws://localhost:8000/ws/rooms/python?username=alice
```

Сообщение:

```json
{
  "type": "message",
  "text": "Всем привет"
}
```

Список пользователей комнаты:

```bash
curl http://localhost:8000/rooms/python/users
```
