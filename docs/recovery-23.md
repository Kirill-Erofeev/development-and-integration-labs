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
