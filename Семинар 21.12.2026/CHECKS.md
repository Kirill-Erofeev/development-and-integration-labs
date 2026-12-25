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

## Практика 21 — Восстановление доставки уведомлений

Начало проверки — 2026-12-25T12:01:09.650718+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Тесты основного проекта | 0 | succeeded |
| Тесты уведомлений | 0 | succeeded |
| Обработчик HTTPX | 0 | succeeded |
| Ответ при сбое | 0 | succeeded |
| Том и параметры Compose | 0 | succeeded |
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
| Остановка только уведомлений | 0 | succeeded |
| Состояние при отказе | 0 | succeeded |
| Прогноз при недоступности | 0 | succeeded |
| Ошибка соединения · api | 0 | succeeded |
| Ошибка соединения · notify | 0 | succeeded |
| Запуск остановленной службы | 0 | succeeded |
| До проверки таймаута | 0 | succeeded |
| Задержка ответа | 0 | succeeded |
| Задержка в секундах | 0 | succeeded |
| Прогноз с задержкой | 0 | succeeded |
| Превышение таймаута · api | 0 | succeeded |
| Превышение таймаута · notify | 0 | succeeded |
| После таймаута | 0 | succeeded |
| Отключение задержки | 0 | succeeded |
| Проверка задержки | 0 | succeeded |
| Файлы до отправки 1 | 0 | succeeded |
| Отправка 1 | 0 | succeeded |
| Файлы после отправки 1 | 0 | succeeded |
| Результат отправки 1 · notify | 0 | succeeded |
| Файлы до отправки 2 | 0 | succeeded |
| Отправка 2 | 0 | succeeded |
| Файлы после отправки 2 | 0 | succeeded |
| Результат отправки 2 · notify | 0 | succeeded |
| Файлы до отправки 3 | 0 | succeeded |
| Отправка 3 | 0 | succeeded |
| Файлы после отправки 3 | 0 | succeeded |
| Результат отправки 3 · notify | 0 | succeeded |
| Перезапуск уведомлений | 0 | succeeded |
| Состояние после перезапуска | 0 | succeeded |
| Готовность — Состояние после перезапуска | 0 | succeeded |
| Файлы до отправки 4 | 0 | succeeded |
| Отправка 4 | 0 | succeeded |
| Файлы после отправки 4 | 0 | succeeded |
| Результат отправки 4 · notify | 0 | succeeded |

[Журнал](evidence/practice21-20261225-120109/commands.log), [манифест](evidence/practice21-20261225-120109/manifest.json).

### Наблюдения за доставкой

Для каждого обращения указано фактическое время curl. Количество файлов относится только к выбранному message_id. Проверки после отказа выполнены при возвращении доступа к тому. Полные тела ответов и журналы приведены на снимках ниже.

| Проверка | request_id | message_id | HTTP | Время, с | Результат | Событие в журнале | Файлы до → после |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| Обычный прогноз | `0a94c497-6942-4ad7-9f41-f136f7cce63a` | `a2fb725d-7884-445f-ac55-2330f4cdbd2e` | 200 | 0.082710 | setosa | `notification_created` | 0 → 1 |
| Сервис остановлен | `a7e3fda6-e8a5-4be1-bd97-fecaeac9ee51` | `be8d54f1-6b10-4a73-900d-57760049ca6b` | 503 | 1.247266 | notification_unreachable | `notify_error` | 0 → 0 |
| Задержка ответа на 5 с | `44fc8cbd-9621-4f5b-b062-2c38771451c5` | `b9ed2e62-b8e2-484f-bf68-bae52c74bb45` | 504 | 3.050991 | notification_timeout | `notification_created` | 0 → 1 |
| Доставка после восстановления | `0f5d3b36-934b-4f68-b96d-0e41133769e8` | `be8d54f1-6b10-4a73-900d-57760049ca6b` | 201 | 0.067316 | created | `notification_created` | 0 → 1 |
| Повтор после восстановления | `d65adbb2-0f77-4cb1-85c3-6ac5e635000c` | `be8d54f1-6b10-4a73-900d-57760049ca6b` | 200 | 0.028634 | duplicate | `notification_duplicate` | 1 → 1 |
| Повтор после таймаута | `11574b80-9825-41d6-a5b2-0599477476f1` | `b9ed2e62-b8e2-484f-bf68-bae52c74bb45` | 200 | 0.027704 | duplicate | `notification_duplicate` | 1 → 1 |
| Повтор после перезапуска | `70a2e68c-c98d-426f-825d-3515086c05f0` | `be8d54f1-6b10-4a73-900d-57760049ca6b` | 200 | 0.017766 | duplicate | `notification_duplicate` | 1 → 1 |

После таймаута сервис уже сохранил файл. Повтор с тем же `message_id` подтвердил доставку и не создал вторую копию. При остановленном сервисе первый запрос ничего не записал, поэтому после восстановления понадобилась одна успешная отправка. Каждый повтор получил новый `request_id`.

![проверка двух проектов](screenshots/practice21-tests.png)

![таймаут и ошибки соединения](screenshots/practice21-source-timeout.png)

![данные для повтора и именованный том](screenshots/practice21-source-retry.png)

![запуск сервисов в Compose](screenshots/practice21-launch.png)

![состояние, адрес и таймаут](screenshots/practice21-compose.png)

![прогноз и созданный файл](screenshots/practice21-success.png)

![события обоих сервисов по одному ID](screenshots/practice21-trace.png)

![запрос при остановленной зависимости](screenshots/practice21-failure.png)

![события отказа соединения](screenshots/practice21-unavailable.png)

![ответ при превышении таймаута](screenshots/practice21-timeout.png)

![сопоставление журналов после задержки](screenshots/practice21-delayed.png)

![возврат к штатным настройкам](screenshots/practice21-normal.png)

![доставка после восстановления](screenshots/practice21-recover.png)

![журнал уведомлений · попытка 1](screenshots/practice21-recover-log.png)

![повтор после восстановления](screenshots/practice21-duplicate.png)

![журнал уведомлений · попытка 2](screenshots/practice21-duplicate-log.png)

![повтор после таймаута](screenshots/practice21-retry.png)

![журнал уведомлений · попытка 3](screenshots/practice21-retry-log.png)

![перезапуск контейнера уведомлений](screenshots/practice21-restart.png)

![повтор после перезапуска](screenshots/practice21-persistent.png)

![журнал уведомлений · попытка 4](screenshots/practice21-persistent-log.png)
