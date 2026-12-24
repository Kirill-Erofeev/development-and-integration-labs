# Практическая работа 10. Модуль уведомлений

После успешного прогноза [прикладной слой](../app/prediction.py) передаёт готовый текст и новый UUID в [модуль уведомлений](../app/notifications/service.py). Запись содержит идентификатор, время UTC, идентификатор запроса и название класса. Повторный запрос с тем же `X-Request-ID` создаёт отдельный файл. Ответ `POST /predict` сохраняет прежний формат.

По умолчанию файлы находятся в `var/notifications/`. Переменную `NOTIFICATIONS_DIR` можно задать до запуска сервера. Модуль принимает только канонические UUID и открывает файл в режиме исключительного создания. Ошибка записи прерывает операцию, детали файловой системы остаются внутри сервиса.

Из корня проекта запустите сервер.

```powershell
py -3.11 -m uvicorn app.api:app --host 127.0.0.1 --port 8000
```

Во втором терминале отправьте пример и проверьте результат.

```powershell
$body = '{"sepal_length":5.1,"sepal_width":3.5,"petal_length":1.4,"petal_width":0.2}'
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/predict -ContentType application/json -Body $body
Get-ChildItem var/notifications -File | Sort-Object LastWriteTime -Descending | Select-Object -First 1 | Get-Content -Encoding UTF8
py -3.11 -m pytest -q
```

[Тесты модуля](../tests/test_notifications.py) проверяют содержимое, запрет выхода из каталога, повторные запросы и отсутствие уведомлений при ошибках валидации.
