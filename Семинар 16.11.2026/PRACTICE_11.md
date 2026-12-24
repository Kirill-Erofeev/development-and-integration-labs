# Практическая работа 11. HTTP-сервис уведомлений

В [основном проекте](https://github.com/Kirill-Erofeev/development-and-integration-labs) модель обрабатывает запрос, затем [HTTP-клиент](../app/notification_client.py) передаёт новый `message_id` и текст в [сервис уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications). Для вызова используются `NOTIFICATION_URL` и `NOTIFICATION_TIMEOUT` в секундах. Значения по умолчанию — `http://127.0.0.1:8001` и 3 секунды.

В первом терминале в папке уведомлений выполните `py -3.11 -m uvicorn app.main:app --port 8001`. Во втором из корня основного проекта запустите `py -3.11 -m uvicorn app.api:app --port 8000`. Для обоих проектов установите зависимости из соответствующего `requirements.txt`. В каждом каталоге команда `py -3.11 -m pytest -q` запускает тесты.

```powershell
$id = [guid]::NewGuid().ToString()
$body = @{ message_id=$id; text="Прогноз готов" } | ConvertTo-Json
$uri = "http://127.0.0.1:8001/notifications"
1..2 | ForEach-Object { Invoke-WebRequest -UseBasicParsing -Uri $uri -Method Post -ContentType "application/json; charset=utf-8" -Body $body }
```

Сервис создаёт один файл `var/messages/<uuid>.txt` и запись в `var/processed_ids.json`. При первой обработке ответ равен 201 с `created`, при повторе — 200 с `duplicate`. Измените текст при том же ID для проверки 409. Файл остаётся прежним. Необработанный UUID в имени файла не используется.

Запрос `POST /predict` с примером из практики 10 создаёт уведомление через HTTP. Недоступность зависимости приводит к 503, таймаут — к 504. Некорректный успешный ответ зависимости приводит к 502. Для некорректных признаков модель и уведомления не вызываются, ответ имеет код 422.
