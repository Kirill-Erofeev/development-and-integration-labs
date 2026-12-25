# Практическая работа 21. Диагностика сбоя и повторная отправка

[Основной проект](https://github.com/Kirill-Erofeev/development-and-integration-labs) · [Сервис уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications)

## Что возвращает API

Воспользуйтесь [настройкой двух сервисов из работы 20](PRACTICE_20.md) с исходниками обоих проектов для работы 21. Сетевой адрес сервиса внутри Compose — `http://notify:8001`. Именованный том `notify_data` подключён к `/app/var` и хранит каталог `messages` вместе с реестром `processed_ids.json`.

Прогноз успешен только после подтверждения доставки. В ответе 200 есть класс Iris, `X-Request-ID` и `X-Message-ID`. [Клиент HTTPX](../app/notification_client.py) ограничивает ожидание каждой сетевой операции тремя секундами по умолчанию (`NOTIFICATION_TIMEOUT`). Полное время запроса может быть больше.

- При ошибке соединения API возвращает 503 с `notification_unreachable`. Если сама зависимость ответила 503, причина — `notification_service_unavailable`.
- При превышении времени ожидания API возвращает 504 с `notification_timeout`. Сообщение уже могло быть записано.
- Некорректное подтверждение даёт 502, конфликт текста для занятого UUID — 409. При конфликте сначала проверьте сохранённое содержимое.

[Ответ при ошибке доставки](../app/api.py) содержит `detail`, `request_id` и `notification` с исходными `message_id` и `text`. Текст включает вычисленный класс Iris. Наличие этих данных не гарантирует запись файла. Сохраните объект `notification` на стороне клиента. Повторяйте его через `POST /notifications` с новым `X-Request-ID`. Новый вызов `/predict` создаст другой `message_id`.

## Проверка в PowerShell

Команды используют порты по умолчанию. Для каждого вызова сохраняется отдельный ответ во временном каталоге. В журнале `notify_error` видны оба идентификатора, адрес зависимости и код причины.

```powershell
docker compose up -d --build --wait
$demo = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
[IO.Directory]::CreateDirectory($demo) | Out-Null
$utf8 = [Text.UTF8Encoding]::new($false)
$sample = Join-Path $demo 'iris.json'
[IO.File]::WriteAllText($sample, '{"sepal_length":5.1,"sepal_width":3.5,"petal_length":1.4,"petal_width":0.2}', $utf8)
function Invoke-IrisProbe([string]$name) {
    $trace = [guid]::NewGuid().ToString()
    $reply = Join-Path $demo "$name.json"
    curl.exe -sS -D - -o $reply -w "HTTP %{http_code}  %{time_total} s\n" -H "X-Request-ID: $trace" -H 'Content-Type: application/json' --data-binary "@$sample" 'http://127.0.0.1:8080/predict'
    $body = [IO.File]::ReadAllText($reply, $utf8)
    $body
    $message = ($body | ConvertFrom-Json).notification
    if ($message) {
        [IO.File]::WriteAllText((Join-Path $demo "$name-retry.json"), ($message | ConvertTo-Json -Compress), $utf8)
    }
    docker compose logs --no-color api notify | Select-String -SimpleMatch $trace
}
function Send-IrisRetry([string]$name) {
    $trace = [guid]::NewGuid().ToString()
    $file = Join-Path $demo "$name-retry.json"
    curl.exe -i -H "X-Request-ID: $trace" -H 'Content-Type: application/json' --data-binary "@$file" 'http://127.0.0.1:8001/notifications'
    docker compose logs --no-color notify | Select-String -SimpleMatch $trace
}
function Show-IrisStorage {
    docker compose exec -T notify python -c "from pathlib import Path; p=Path('/app/var'); print(sorted(f.name for f in (p/'messages').glob('*.txt'))); r=p/'processed_ids.json'; print(r.read_text() if r.exists() else '{}')"
}
Show-IrisStorage
Invoke-IrisProbe normal
Show-IrisStorage
docker compose stop notify
docker compose ps -a
Invoke-IrisProbe offline
```

## Тайм-аут и восстановление

Задержка в пять секунд начинается после записи. Дождитесь окончания задержки, верните ноль и пересоздайте только `notify`. Том сохраняется. Для проверки прежнего UUID после перезапуска дождитесь готовности сервиса.

```powershell
docker compose start notify
docker compose up -d --wait notify
Show-IrisStorage
$env:NOTIFICATION_DELAY_SECONDS = '5'
docker compose up -d --force-recreate --wait notify
Show-IrisStorage
Invoke-IrisProbe delayed
Start-Sleep -Seconds 5
docker compose logs --no-color notify | Select-String -SimpleMatch notification_created
Show-IrisStorage
$env:NOTIFICATION_DELAY_SECONDS = '0'
docker compose up -d --force-recreate --wait notify
Show-IrisStorage
Send-IrisRetry offline
Show-IrisStorage
Send-IrisRetry offline
Show-IrisStorage
Send-IrisRetry delayed
Show-IrisStorage
docker compose restart notify
docker compose up -d --wait notify
Show-IrisStorage
Send-IrisRetry offline
Show-IrisStorage
py -3.11 -m pytest -q tests/test_delivery_recovery.py tests/test_request_trace.py
```

Для сообщения после остановки ожидаются 201 `created`, затем 200 `duplicate` до и после перезапуска. После задержки ожидается 200 `duplicate`. Сравните имя файла, единственную запись UUID и её контрольную сумму до и после каждого повтора. Не удаляйте том в ходе проверки.
