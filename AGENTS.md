# Календарь звонков

FastAPI запускается из `app/main.py`. Шаблоны Jinja2 с HTMX лежат в
`app/templates/`, тесты pytest — в `tests/`.

- `task install` устанавливает зависимости из `uv.lock` и `package-lock.json`.
- `task dev` запускает приложение на http://127.0.0.1:8000/.
- `task check` локально и в CI последовательно выполняет `task check-generated`,
  `task lint` (Ruff), `task typecheck` (mypy) и `task test` (pytest). В pytest входят
  тесты API и браузерные сценарии Playwright с запущенным Uvicorn без подмены ответов API.
  Перед первым запуском установите Chromium командой
  `uv run --locked python -m playwright install chromium`.
- `task check-all` дополнительно запускает `task test-docker`, как в CI.
  Для этого нужен запущенный Docker с Compose.
- `task fix` применяет автоисправления и форматирование Ruff.

## Контракт API

При изменении API сначала обновите `main.tsp`, затем выполните `task generate`
и только после этого меняйте сервер и клиент. Команда генерирует спецификацию
OpenAPI в `generated/openapi.json` и Python SDK в `generated/sdk/`. Не правьте
эти файлы вручную. Сохраняйте их в Git вместе с изменениями контракта.
Страницы обращаются к API через сгенерированный SDK.

## Коммиты

Следуйте Conventional Commits. В конце заголовка каждого коммита реализации
указывайте ссылку на соответствующий тикет GitHub, например
`feat: добавить каталог типов встреч (#12)`.

## Agent skills

### Issue tracker

Задачи и спецификации ведём в GitHub Issues. См. `docs/agents/issue-tracker.md`.

### Triage labels

Используем пять стандартных меток triage. См. `docs/agents/triage-labels.md`.

### Domain docs

У проекта один контекст, общий `GLOSSARY.md` и каталог `docs/adr/`. См. `docs/agents/domain.md`.
