# Протоколы проверок

## Практика 12 — Метрики и мониторинг

Начало проверки — 2026-12-25T00:43:49.651487+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Два процесса Uvicorn | 0 | succeeded |
| Исходные счётчики | 0 | succeeded |
| Прогноз с X-Request-ID | 0 | succeeded |
| Связанные события JSON Lines | 0 | succeeded |
| Повтор и конфликт | 0 | succeeded |
| Счётчики и гистограммы | 0 | succeeded |
| Сервис уведомлений | 0 | succeeded |
| Сервис предсказаний | 0 | succeeded |

[Журнал](evidence/practice12-20261225-004348/commands.log), [манифест](evidence/practice12-20261225-004348/manifest.json).

![старт двух сервисов](screenshots/practice12-startup.png)

![метрики до проверки](screenshots/practice12-before.png)

![один запрос в двух журналах](screenshots/practice12-trace.png)

![дубликат и конфликт](screenshots/practice12-repeat.png)

![метрики после запросов](screenshots/practice12-after.png)

![тесты двух сервисов](screenshots/practice12-tests.png)

## Практика 13 — Готовность и диагностика отказов

Начало проверки — 2026-12-25T00:48:22.699524+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Штатный режим | 0 | succeeded |
| Прогноз с X-Request-ID | 0 | succeeded |
| Идемпотентность | 0 | succeeded |
| NOTIFICATION_STORAGE_MODE=unavailable | 0 | succeeded |
| Ошибка зависимости | 0 | succeeded |
| Связанные ошибки в журналах | 0 | succeeded |
| Счётчики ошибок и созданных файлов | 0 | succeeded |
| Сервис уведомлений | 0 | succeeded |
| Сервис предсказаний | 0 | succeeded |

[Журнал](evidence/practice13-20261225-004822/commands.log), [манифест](evidence/practice13-20261225-004822/manifest.json).

![штатная готовность и прогноз](screenshots/practice13-ready.png)

![сохранность сообщения](screenshots/practice13-repeat.png)

![отключение хранилища](screenshots/practice13-down.png)

![причина отказа по request_id](screenshots/practice13-logs.png)

![метрики при отказе](screenshots/practice13-failure.png)

![тесты двух сервисов](screenshots/practice13-tests.png)
