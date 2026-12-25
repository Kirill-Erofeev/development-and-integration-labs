# Практическая работа 20. Прослеживание запроса между сервисами

[Основной проект](https://github.com/Kirill-Erofeev/development-and-integration-labs) · [Сервис уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications)

`POST /predict` принимает один `X-Request-ID` с UUID длиной до 45 символов. Middleware приводит UUID к канонической записи до проверки JSON. Если заголовок отсутствует, повторяется, содержит управляющий символ или неверное значение, API выдаёт новый UUIDv4. Этот идентификатор попадает в ответ и запрос к `http://notify:8001/notifications`.

У каждого прогноза свой `message_id`. При успехе его видно в `X-Message-ID` и имени файла. Повтор одного уведомления сохраняет `message_id` и текст. Для новой попытки задают новый `X-Request-ID`.

## Запуск

В корне основного проекта задайте `NOTIFY_CONTEXT`, если соседний каталог уведомлений называется иначе, чем в [compose.yaml](../compose.yaml). Используйте версию сервиса для работы 20. По умолчанию запускаются `api` и `notify`. Разовый клиент доступен через профиль `client`. При занятых портах переопределите `PREDICT_PORT` и `NOTIFY_PORT` и исправьте адреса в командах.

```powershell
docker compose config --services
docker compose up -d --build --wait
docker compose ps
$api = 'http://127.0.0.1:8080'
Invoke-RestMethod "$api/ready"
Invoke-RestMethod 'http://127.0.0.1:8001/ready'
$body = '{"sepal_length":5.1,"sepal_width":3.5,"petal_length":1.4,"petal_width":0.2}'
$id = [guid]::NewGuid().ToString()
foreach ($trace in @($id, [guid]::NewGuid().ToString(), [guid]::NewGuid().ToString(), $null)) {
    $headers = @{}
    if ($trace) { $headers['X-Request-ID'] = $trace }
    $r = Invoke-WebRequest -UseBasicParsing "$api/predict" -Method Post -Headers $headers -ContentType 'application/json' -Body $body
    $r.StatusCode
    $r.Headers['X-Request-ID']
    $r.Headers['X-Message-ID']
    $r.Content
    if ($trace -eq $id) { $message = [string]$r.Headers['X-Message-ID'] }
}
docker compose logs --no-color api notify | Select-String -SimpleMatch $id
docker compose exec -T notify cat "/app/var/messages/$message.txt"
```

Цепочка в API включает `request_started`, `notify_call`, `notify_result` и `request_finished`. По тому же UUID в журнале уведомлений находятся `notification_received` и `notification_created` либо `notification_duplicate`. У событий доставки проверьте совпадение `message_id` с заголовком ответа.

## Ошибка проверки входных данных

```powershell
$bad = [guid]::NewGuid().ToString()
docker compose exec -T notify ls /app/var/messages
curl.exe -i -H "X-Request-ID: $bad" -H 'Content-Type: application/json' -d '{}' "$api/predict"
docker compose logs --no-color api notify | Select-String -SimpleMatch $bad
docker compose exec -T notify ls /app/var/messages
py -3.11 -m pytest -q tests/test_request_trace.py
```

В ответе 422 остаётся `X-Request-ID`. В API видна причина `invalid_input`. Вызов уведомлений отсутствует, список файлов не меняется. В журналы не попадают тело запроса и текст уведомления.

[Обработка заголовков](../app/observability.py) · [Проверка UUID](../src/request_id.py) · [Доставка](../app/prediction.py) · [Тесты](../tests/test_request_trace.py)
