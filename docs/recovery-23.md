# Практика 23. Диагностика и возврат рабочей версии

## Исходное состояние

Используйте [выпуск 22](release-22.md) на том же движке Docker.
Контейнер `api` отправляет уведомления по адресу `http://notify:8001`.
Уведомления и реестр ID хранятся в томе `ri-release22_notify_data`.
Выполняйте команды в cmd из корня основного проекта, кроме сборки учебного образа.

```cmd
set NOTIFY_TAG=release22-good
docker compose config --images
docker compose up -d --wait --no-build
docker compose ps
docker compose images
docker image inspect ri-notify:release22-good --format "{{.Id}}"
docker inspect ri-release22-api-1 --format "{{.Id}}"
py -3.11 -m scripts.labs.check_release predict
docker compose exec -T notify ls -l /app/var/messages
docker compose exec -T notify cat /app/var/processed_ids.json
```

Сохраните значение `X-Message-ID`, имя и содержимое файла, ID рабочего образа
и контейнера API. Для команды `repeat` понадобится именно ID сообщения.
Заголовок `X-Request-ID` служит для поиска событий в журнале.

## Учебный отказ

В [репозитории уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications)
используйте отдельный `Dockerfile.training-fail` и новый тег.

```cmd
docker build -f Dockerfile.training-fail -t ri-notify:release23-bad .
docker image inspect ri-notify:release23-bad --format "{{.Config.Cmd}}"
```

Вернитесь в каталог с `compose.yaml`. Проверьте выбор тега перед заменой
контейнера. Выполните диагностику в течение 600 секунд.

```cmd
set NOTIFY_TAG=release23-bad
docker compose config --images
docker compose up -d --no-build --no-deps --force-recreate notify
docker compose ps
docker compose images
docker compose logs --tail 30 notify
py -3.11 -m scripts.labs.check_release broken
py -3.11 -m scripts.labs.check_release offline
py -3.11 -m scripts.labs.check_release offline
docker compose logs --tail 30 api
```

Статус `running` означает, что главный процесс контейнера жив. В учебной
версии Python печатает `TRAINING FAILURE` и ждёт 600 секунд. На порту 8001
нет HTTP-сервера. Обычный POST к уведомлениям завершается транспортной
ошибкой. API сообщает об отказе соединения кодом 503
(`notification_unreachable`), об истечении времени ожидания — кодом 504
(`notification_timeout`). В этой конфигурации тайм-аут равен трём секундам.
Проверка `offline` сравнивает содержимое тома до и после каждой попытки.

## Возврат и проверка данных

Сохраните том. Команда `down -v` удалит его вместе с реестром ID.
Верните тег рабочего образа в том же окне cmd. Параметр `--no-build`
исключает пересборку, а `--no-deps` ограничивает запуск сервисом `notify`.

```cmd
set NOTIFY_TAG=release22-good
docker compose config --images
docker compose up -d --no-build --no-deps --force-recreate --wait notify
docker compose ps
docker compose images
docker compose logs --tail 30 notify
docker inspect ri-release22-notify-1 --format "{{.Image}}"
docker inspect ri-release22-api-1 --format "{{.Id}}"
docker compose exec -T notify ls -l /app/var/messages
docker compose exec -T notify cat /app/var/processed_ids.json
set /p MESSAGE_ID=Введите сохранённый X-Message-ID:
py -3.11 -m scripts.labs.check_release repeat %MESSAGE_ID%
py -3.11 -m scripts.labs.check_release new
py -3.11 -m scripts.labs.check_release predict
```

Сравните ID образа уведомлений и контейнера API с исходными.
[Проверочный сценарий](../scripts/labs/check_release.py) сверяет каждый
файл с реестром и повторяет прежнее сообщение с исходным текстом.
Ожидаются 200 и `duplicate` без изменений, затем 201 и `created` для нового
UUID. Последний запрос проверяет доставку результата предсказания.

## Результаты контрольного запуска

1. После предсказания с `message_id=69724f94-9d6e-43ee-8e00-4418419c966e` в томе было
   два сообщения, включая запись практики 22. Сохранены текст файла,
   список имён и реестр. SHA-256 реестра до замены и после возврата
   совпал — `582e4d64030eeccf51f13a1d4b7557e6020d1413a04206c63f9752a3198c87bc`.
2. В контейнере с образом `release23-bad` процесс работал, в журнале
   появилась строка `TRAINING FAILURE`. Прямой POST к уведомлениям завершился
   ошибкой чтения ответа (`ReadError`). Обе попытки через API дали HTTP 503
   с причиной `notification_unreachable`. Содержимое тома не изменилось.
3. После возврата `release22-good` идентификатор образа снова равнялся
   `sha256:95a19fcc0553f9e883e34a920b2671e9188d29097c4585bddccdc2ee380cec22`.
   Контейнер API `f3c983bf16ad` сохранился. Проверка готовности вернула
   HTTP 200. Имена и содержимое файлов, включая реестр, совпали с исходными.
4. Повтор исходного сообщения вернул 200 и `duplicate` без изменения данных.
   Новый UUID `abdd2447-19c0-4450-98ae-b4cbb9825a82` дал 201 и `created`.
   Файлов стало три. Прогноз после восстановления вернул 200 и создал
   четвёртое сообщение `28bdb6ee-aea4-4091-8060-b06256c80461`.

[CI предсказаний](https://github.com/Kirill-Erofeev/development-and-integration-labs/actions/runs/52771952077) · [CI уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications/actions/runs/52771736545) · [Протоколы и снимки](<../Семинар 28.12.2026/CHECKS.md>)

Использован [тот же движок Docker в WSL](release-22.md), что и для выпуска.
Команда `docker-wsl.cmd` на снимках вызывает его CLI. Для учебной сборки
из основного проекта явно указан путь к Dockerfile в соседнем репозитории.
