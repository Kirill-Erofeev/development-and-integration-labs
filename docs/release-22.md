# Выпуск 22. Контракт двух сервисов

[Сервис предсказаний](https://github.com/Kirill-Erofeev/development-and-integration-labs) · [Сервис уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications)

## Состав выпуска

Клиент обращается к `http://127.0.0.1:8080/predict`. Контейнер `api` с образом
`ri-predict:release22` определяет класс Iris и вызывает `http://notify:8001/notifications`
в сети `app_net`. В контейнере `notify` запущен `ri-notify:release22-good`.
Хост также обращается к уведомлениям по адресу `http://127.0.0.1:8001`.

Том `ri-release22_notify_data` подключён к `/app/var`. Файлы хранятся в
`messages/<message_id>.txt`. В `processed_ids.json` каждому UUID соответствует
SHA-256 текста в UTF-8. Прямой вызов уведомлений и доставка после прогноза
используют один реестр. Для запуска используется один экземпляр каждого сервиса.

## Запрос на предсказание

Метод `POST /predict` принимает JSON с четырьмя обязательными полями.
Все четыре величины должны быть положительными конечными числами. Лишние
поля запрещены. Необязательный заголовок `X-Request-ID` принимает UUID.
Если заголовок пропущен или некорректен, приложение создаёт новый UUID.

```http
POST /predict HTTP/1.1
Host: 127.0.0.1:8080
Content-Type: application/json
X-Request-ID: 63834f34-64f1-4264-aed9-5319fef62f92

{"sepal_length":5.1,"sepal_width":3.5,"petal_length":1.4,"petal_width":0.2}
```

Пример ответа после подтверждения доставки.

```http
HTTP/1.1 200 OK
X-Request-ID: 63834f34-64f1-4264-aed9-5319fef62f92
X-Message-ID: 71bf0a81-3e77-4462-81b7-77c64568057f

{"class_id":0,"class_name":"setosa","request_id":"63834f34-64f1-4264-aed9-5319fef62f92"}
```

Заголовок `X-Request-ID` связывает записи двух сервисов. Каждый вызов
`/predict` формирует новый `message_id`, даже при повторении идентификатора
запроса. Для повторной доставки используют `POST /notifications`.

## Запись уведомления

Для `POST /notifications` обязательны ровно два поля. `message_id` — UUID
в нижнем регистре с дефисами. `text` — строка хотя бы с одним непробельным
символом. Пробелы сохраняются. Заголовок `X-Request-ID` необязателен.
При первоначальном вызове API передаёт в нём идентификатор прогноза.

```json
{"message_id":"71bf0a81-3e77-4462-81b7-77c64568057f","text":"Прогноз Iris — setosa."}
```

Пример ответа HTTP 201.

```json
{"status":"created","filename":"71bf0a81-3e77-4462-81b7-77c64568057f.txt","message_id":"71bf0a81-3e77-4462-81b7-77c64568057f"}
```

При том же UUID и тексте сервис возвращает HTTP 200 и `status=duplicate`.
Имя файла и идентификатор сохраняются. Другой текст для этого UUID даёт
HTTP 409. В обоих случаях содержимое файла и реестра остаётся прежним.

## Проверки и ошибки

- `GET /health` показывает состояние процесса. `GET /ready` проверяет готовность
  сервиса. Для API необходимы модель и готовность уведомлений, для уведомлений
  нужен доступ к хранилищу. Потеря готовности даёт HTTP 503.
- Некорректные поля дают HTTP 422 до записи. API также возвращает 400 при
  ошибке чтения тела, 500 при ошибке предсказания и 503 при недоступности модели.
- Для ошибки связи API возвращает 503 с `notification_unreachable`. При ответе
  503 от зависимости код причины равен `notification_service_unavailable`.
  Превышение тайм-аута даёт 504, ошибочное подтверждение — 502, конфликт — 409.
- Если попытка доставки состоялась, ответ API при ошибке содержит `request_id`,
  `detail`, объект `notification` и заголовок `X-Message-ID`. Для повтора
  передают `notification` целиком. Время ожидания сетевой операции по умолчанию
  составляет три секунды. После тайм-аута сообщение уже могло сохраниться.

## Воспроизведение

В каждом репозитории выполните `py -3.11 -m pytest -q`. Контракт HTTP
проверяется в `tests/test_release22.py` обоих проектов. Внутри тестов используются
временные каталоги. GitHub Actions запускает тесты и сборку при PR и при
отправке изменений в `main`. Проверку общей сети выполняйте локально.

Соберите рабочие образы из соответствующих каталогов. Дальнейшие команды
запускайте в cmd из корня основного проекта на отдельном стенде.

```cmd
docker build -t ri-predict:release22 .
docker build -t ri-notify:release22-good "../Разработка и интеграция - сервис уведомлений"
docker image inspect ri-predict:release22 ri-notify:release22-good --format "{{.Id}}"
set NOTIFY_TAG=release22-good
docker compose config
docker compose up -d --wait --no-build
docker compose ps
py -3.11 -m scripts.labs.check_release predict
docker compose logs --tail 50
```

Подставьте UUID из заголовка `X-Message-ID` только что полученного ответа.
Команды чтения подключают том в режиме `:ro` и сверяют записи со всеми файлами.
Каждый запуск `predict` создаёт одно новое сообщение.

```cmd
set MESSAGE_ID=71bf0a81-3e77-4462-81b7-77c64568057f
py -3.11 -m scripts.labs.check_release repeat %MESSAGE_ID%
py -3.11 -m scripts.labs.check_release conflict %MESSAGE_ID%
py -3.11 -m scripts.labs.check_release invalid
docker compose stop notify
py -3.11 -m scripts.labs.check_release offline
docker compose up -d --wait --no-build --no-deps notify
py -3.11 -m scripts.labs.check_release state
```

В режимах `repeat`, `conflict`, `invalid` и `offline` скрипт сравнивает состав и
содержимое сообщений и контрольную сумму реестра до и после запроса. Для
работы 23 сохраните оба образа и том.

## Результаты контрольного запуска

- Запрос `3919d1a8-a3e8-4f28-8de5-214c333cc506` вернул HTTP 200 и класс `setosa`.
- В томе появился единственный файл `messages/37e0cf8e-f42f-44f1-ac57-23880bbfc25f.txt`
  с текстом «Прогноз Iris — setosa.». Для повтора использован `message_id`
  `37e0cf8e-f42f-44f1-ac57-23880bbfc25f`.
- Повтор подтвердил доставку кодом 200, другой текст вызвал конфликт 409.
  Нулевая ширина лепестка дала 422, остановка уведомлений — 503
  (`notification_unreachable`). Ни один из четырёх запросов не изменил
  сообщения и реестр. После восстановления `GET /ready` вернул 200.

[CI предсказаний](https://github.com/Kirill-Erofeev/development-and-integration-labs/actions/runs/52770315850) · [CI уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications/actions/runs/52770111247) · [Протоколы и снимки](<../Семинар 28.12.2026/CHECKS.md>)

В этом прогоне Docker Desktop остановился на этапе обновления WSL.
Использованы Docker Engine 27.1.1 и Compose 2.29.1 из комплекта Docker
в отдельном каталоге Ubuntu WSL. На карточках `docker-wsl.cmd` передаёт
аргументы CLI этого движка через WSL. Флаг `--network=host` применялся
при сборке для установки пакетов. Сами сервисы работают в сети Compose.
На машине с обычным Docker используйте приведённые выше команды.
Переменная `RELEASE_DOCKER` требуется только для нестандартного запуска CLI
и задаёт его аргументы в виде массива JSON. По умолчанию используется `["docker"]`.
