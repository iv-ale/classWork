# Django JWT Posts API

## Запуск

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Создайте пользователя через `POST http://127.0.0.1:8000/api/register/`:

```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "at-least-8-characters"
}
```

Пароль должен содержать не менее 8 символов и никогда не возвращается в API-ответе.

## Токены и Postman

Отправьте `POST http://127.0.0.1:8000/api/token/` с телом JSON:

```json
{
  "username": "alice",
  "password": "at-least-8-characters"
}
```

Ответ содержит `access` и `refresh`. В Postman для защищенного запроса откройте
**Authorization → Bearer Token** и вставьте значение `access`. Тот же заголовок
можно задать вручную: `Authorization: Bearer <access>`.
Access-токен действует 15 минут, refresh-токен — 7 дней.

Чтобы выполнить logout, отправьте `POST /api/logout/` с access-токеном в
заголовке Bearer и refresh-токеном в JSON-теле:

```json
{
  "refresh": "<refresh>"
}
```

Refresh-токен будет добавлен в blacklist и больше не сможет обновлять access-токен.
После включения blacklist-приложения примените миграции: `python manage.py migrate`.

## Документация API

- `GET /api/schema/` — OpenAPI-схема.
- `/api/docs/` — Swagger UI с возможностью выполнять запросы через **Try it out**.
- `/api/redoc/` — документация ReDoc.

Операции API сгруппированы по тегам: «Публикации», «Аутентификация» и «Профиль».

Чтобы создавать публикации в Swagger, сначала зарегистрируйте пользователя через
`POST /api/register/`, получите JWT через `POST /api/token/`, затем нажмите
**Authorize** и укажите `Bearer <access>`.

## Эндпоинты

- `POST /api/token/` — получить пару JWT-токенов.
- `POST /api/token/refresh/` — обновить access-токен.
- `POST /api/logout/` — отозвать refresh-токен; требуется access-токен.
- `POST /api/register/` — создать пользователя.
- `GET /api/me/` — получить профиль авторизованного пользователя.
- `GET /api/posts/` и `GET /api/posts/{id}/` — читать публикации без токена.
- `POST /api/posts/`, `PUT/PATCH/DELETE /api/posts/{id}/` — запись доступна
  только с токеном; существующую публикацию может менять только автор. Удалять
  публикации могут их авторы и пользователи из Django-группы `moderator`.
  Владелец новой публикации устанавливается сервером из текущего пользователя.

Чтобы выдать права модератора, добавьте пользователя в группу Django с точным
именем `moderator` через админ-панель или Django shell.

Проверки: `python manage.py test`.
