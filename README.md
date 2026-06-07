# Лабораторная работа 8: обработка ошибок, валидация и логирование

Проект: `brungardt-error-handling`.

## Описание

В проекте реализовано FastAPI-приложение с единым форматом ошибок,
пользовательскими исключениями, кастомными обработчиками, Problem Details для
ошибок валидации, централизованным логированием через Loguru, маскированием
чувствительных данных и middleware для `X-Request-ID`.

## Реализованные возможности

| Возможность | Реализация |
| --- | --- |
| Пользовательские исключения | `CustomExceptionA`, `CustomExceptionB`. |
| Единый формат ошибок | `ErrorResponse` для custom, HTTP и global errors. |
| Problem Details | `ProblemDetails` для 422 в формате `application/problem+json`. |
| Pydantic-валидация | `UserCreate` с email, age, username, password constraints. |
| Сложный пароль | `@field_validator`: цифра и специальный символ обязательны. |
| Loguru | Консоль + JSON file logs, daily rotation, retention, compression. |
| Ротация по размеру | Отдельный sink с `rotation="10 MB"`. |
| Маскирование | `authorization`, `cookie`, `password`, `token`, `secret` и другие поля. |
| Request ID | Middleware добавляет `X-Request-ID` в request state и response header. |
| Тесты | `pytest` + `httpx`, проверяются все типы ошибок и запись логов. |

## Скриншоты проверки

Пользовательские исключения:

![Custom exceptions](docs/screenshots/custom-errors.png)

Problem Details для ошибок валидации:

![Problem Details](docs/screenshots/problem-details.png)

`X-Request-ID` и обработчик `HTTPException`:

![Request ID and HTTPException](docs/screenshots/request-id-http.png)

Глобальный обработчик неожиданных ошибок:

![Global error](docs/screenshots/global-error.png)

Маскирование чувствительных данных в логах:

![Masked logs](docs/screenshots/masked-log.png)

Тесты:

![Pytest](docs/screenshots/pytest.png)

## Установка и запуск

1. Установить `uv`: <https://docs.astral.sh/uv/>.
2. Склонировать репозиторий:

   ```powershell
   git clone https://github.com/vacek225/LAB8_PYTHON.git
   cd LAB8_PYTHON
   ```

3. Создать окружение и установить зависимости:

   ```powershell
   uv venv
   uv sync --dev
   ```

4. Запустить приложение:

   ```powershell
   uv run uvicorn app.main:app --reload
   ```

5. Открыть Swagger UI:

   ```text
   http://127.0.0.1:8000/docs
   ```

## Примеры запросов

CustomExceptionA:

```powershell
curl http://127.0.0.1:8000/test/a/-5
```

CustomExceptionB:

```powershell
curl http://127.0.0.1:8000/test/b/200
```

Регистрация пользователя:

```powershell
curl -X POST http://127.0.0.1:8000/users/register `
  -H "Content-Type: application/json" `
  -d "{\"username\":\"alice\",\"age\":25,\"email\":\"alice@example.com\",\"password\":\"Secure1!\"}"
```

Ошибка валидации Problem Details:

```powershell
curl -X POST http://127.0.0.1:8000/users/register `
  -H "Content-Type: application/json" `
  -d "{\"username\":\"a\",\"age\":17,\"email\":\"not-email\",\"password\":\"short\"}"
```

HTTPException с request id:

```powershell
curl http://127.0.0.1:8000/test/http/418 -H "X-Request-ID: brungardt-demo"
```

## Тесты

```powershell
uv run pytest -q
```

Результат проверки:

```text
7 passed, 1 warning
```

## Логи

Ошибки пишутся в:

```text
app.log
app.size.log
```

В логах сохраняются request id, метод, URL, client, query/path params, headers,
cookies, body, status code, тип ошибки и сообщение. Чувствительные поля
маскируются.

## История выполнения

```text
d779a76 feat: добавлена ротация логов по размеру
1ecfed3 test: добавлены тесты обработки ошибок
e4b366d feat: добавлена валидация сложных паролей
c56a810 feat: добавлен обработчик HTTPException
00874a3 feat: добавлен middleware X-Request-ID
f4aa443 feat: реализован Problem Details для 422 и документация в OpenAPI
96a451e feat: валидация данных и кастомный обработчик RequestValidationError
be0e872 feat: добавлено логирование ошибок с контекстом и маскированием
3196a04 feat: добавлены пользовательские исключения и их обработчики
402f3b7 init: базовое FastAPI приложение
```
