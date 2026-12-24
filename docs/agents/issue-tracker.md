# GitHub Issues

Задачи и спецификации ведём в `ArakcheyevAlex/ai-for-developers-project-387` через `gh`.
Перед первой публикацией в сессии сверяй `gh repo view --json nameWithOwner`
с этим репозиторием. При несовпадении уточни цель у пользователя.

В первом проекте остались [исходная спецификация](https://github.com/ArakcheyevAlex/ai-for-developers-project-386/issues/11)
и [карта решений](https://github.com/ArakcheyevAlex/ai-for-developers-project-386/issues/3).
При ссылках на них используй полные URL.

## Работа с задачами

- Для публикации используй `gh issue create`, для чтения — `gh issue view <n> --comments`,
  для списка — `gh issue list --state open`.
- Вместе с меткой из `triage-labels.md` ставь ровно один тип. Для спецификации
  используй `spec`, для самостоятельной или дочерней задачи — `ticket`.
- Связывай дочернюю задачу со спецификацией через `--parent <n>`.
  Если подзадачи недоступны, начинай описание с `Part of #N`.
- Задавай зависимости через `--blocked-by <n>`. Если они недоступны,
  укажи `Blocked by: #N, #M` в начале описания. Дождись закрытия всех блокирующих задач.
- Для комментариев используй `gh issue comment`, для меток — `gh issue edit`.
  Исполнитель оставляет результат в комментарии и сохраняет задачу открытой.

**PRs as a request surface: no.**

## Wayfinding operations

Для `/wayfinder` используй карту с меткой `wayfinder:map` и подзадачи
с метками `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling`
или `wayfinder:task`. Выбирай первую по порядку карты открытую подзадачу
без исполнителя и открытых блокировок. При принятии назначь её на себя
через `gh issue edit <n> --add-assignee @me`. Добавь ссылку на результат в карту.
