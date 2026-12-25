# Протоколы проверок

## Практика 20 — Прослеживание запроса между сервисами

Начало проверки — 2026-12-25T11:53:59.030692+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Тесты основного проекта | 0 | succeeded |
| Тесты уведомлений | 0 | succeeded |
| События прогноза | 0 | succeeded |
| Передача X-Request-ID | 0 | succeeded |
| Обработчик уведомлений | 0 | succeeded |
| Службы проекта | 0 | succeeded |
| Сборка и запуск | 0 | succeeded |
| Контейнеры стенда | 0 | succeeded |
| Готовность — Контейнеры стенда | 0 | succeeded |
| Готовность модели | 0 | succeeded |
| Параметры вызова | 0 | succeeded |
| До первого запроса | 0 | succeeded |
| Успешный прогноз | 0 | succeeded |
| После первого запроса | 0 | succeeded |
| Обработка прогноза · api | 0 | succeeded |
| Обработка прогноза · notify | 0 | succeeded |
| Успешный прогноз 2 | 0 | succeeded |
| Успешный прогноз 3 | 0 | succeeded |
| Без входного X-Request-ID | 0 | succeeded |
| Автоматический ID · notify | 0 | succeeded |
| До неверного запроса | 0 | succeeded |
| Запрос без petal_width | 0 | succeeded |
| После неверного запроса | 0 | succeeded |
| Отклонённый запрос · api | 0 | succeeded |
| Отклонённый запрос · notify | 0 | succeeded |

[Журнал](evidence/practice20-20261225-115358/commands.log), [манифест](evidence/practice20-20261225-115358/manifest.json).

![проверка двух проектов](screenshots/practice20-tests.png)

![передача контекста в HTTP-запросе](screenshots/practice20-source-api.png)

![регистрация сообщения и проверка повтора](screenshots/practice20-source-notify.png)

![запуск сервисов в Compose](screenshots/practice20-launch.png)

![состояние, адрес и таймаут](screenshots/practice20-compose.png)

![прогноз и созданный файл](screenshots/practice20-success.png)

![события обоих сервисов по одному ID](screenshots/practice20-trace.png)

![разные идентификаторы запросов](screenshots/practice20-different.png)

![идентификатор, созданный приложением](screenshots/practice20-automatic.png)

![ошибка ввода без нового файла](screenshots/practice20-invalid.png)

![проверка отсутствия вызова уведомлений](screenshots/practice20-rejected.png)
