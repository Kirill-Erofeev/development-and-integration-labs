# Практическая работа 15. Роли Ansible и конфигурация Jinja2

Цель работы — параметризовать второе развёртывание и проверить сохранность уведомлений при изменении конфигурации. Стенд [работы 14](PRACTICE_14.md) остаётся запущенным. Его сценарий сохранён как [p14.yml](../deploy/ansible/p14.yml).

Команды выполняются в PowerShell из корня [основного проекта](https://github.com/Kirill-Erofeev/development-and-integration-labs). Рядом нужен [проект уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications). В каждом проекте отдельно запустите `py -3.11 -m pytest -q` в окружении с его зависимостями.

## Структура

[site.yml](../deploy/ansible/site.yml) запускает роли для группы `local` из [inventory.ini](../deploy/ansible/inventory.ini). Общие параметры находятся в [group_vars/local.yml](../deploy/ansible/group_vars/local.yml).

1. [runtime](../deploy/ansible/roles/runtime/tasks/main.yml) создаёт сеть `ri-p15` и том `ri-notify-data-p15`. Параметр `appends: true` сохраняет соединения контейнеров с сетью.
2. [notify](../deploy/ansible/roles/notify/tasks/main.yml) создаёт каталог `generated` и формирует `notify.env` из [шаблона](../deploy/ansible/roles/notify/templates/notify.env.j2). Модуль `docker_container` читает `env_file` и передаёт настройки сервису. Каталог исключён из Git. Настройка `NOTIFICATION_DATA_DIR=/app/var` задаёт общий корень для `messages/` и `processed_ids.json`.
3. [predict](../deploy/ansible/roles/predict/tasks/main.yml) передаёт `NOTIFICATION_URL=http://ri-notify-p15:8001`. Контейнеры общаются по внутреннему порту. Хост использует 28080 для предсказаний и 28081 для уведомлений.

## Сборка и запуск с INFO

Используйте проверенный управляющий образ `ansible-lab:7` из работы 14. Контейнер контроллера имеет доступ к Docker API. Подключён только каталог Ansible с правом записи для рендера шаблона. Убедитесь, что имена и порты p15 свободны или принадлежат этому учебному стенду.

```powershell
$notifyRepo = '..\Разработка и интеграция - сервис уведомлений'
$ansibleDir = (Resolve-Path -LiteralPath '.\deploy\ansible').Path
$p14Before = docker inspect --format '{{.Id}}' ri-predict-p14 ri-notify-p14
if ($LASTEXITCODE -ne 0) { throw 'Сначала запустите стенд p14' }
docker ps -a
docker build -t ri-predict:p15 .
docker build -t ri-notify:p15 $notifyRepo
function Invoke-Playbook15 {
    docker run --rm -v "${ansibleDir}:/work/deploy/ansible" -v /var/run/docker.sock:/var/run/docker.sock -w /work/deploy/ansible ansible-lab:7 ansible-playbook -i inventory.ini site.yml @args
    if ($LASTEXITCODE -ne 0) { throw 'Ошибка Ansible p15' }
}
function Test-Deployment15 {
    docker run --rm --network ri-p15 -v ri-notify-data-p15:/app/var:ro -v "${ansibleDir}:/work:ro" ansible-lab:7 python /work/verify.py p15 @args
    if ($LASTEXITCODE -ne 0) { throw 'Ошибка сквозной проверки p15' }
}
Invoke-Playbook15 --syntax-check
Invoke-Playbook15
Invoke-Playbook15
Get-Content -LiteralPath "$ansibleDir\generated\notify.env"
docker exec ri-notify-p15 printenv LOG_LEVEL NOTIFICATION_DATA_DIR NOTIFICATION_STORAGE_MODE
docker inspect ri-notify-p15 --format '{{range .Mounts}}{{println .Name .Destination}}{{end}}'
docker ps --filter name=ri-
```

Проверьте `changed=0` и `failed=0` при повторном запуске. Сверьте значения в файле и в контейнере. Ожидаются `INFO`, `/app/var` и `normal`. Контейнеры p14 остаются на портах 18080 и 18081.

## Проверка сохранности данных

Используйте один сеанс PowerShell. Во время проверки не отправляйте другие запросы на запись. [verify.py](../deploy/ansible/verify.py) ждёт готовности сервисов, проверяет доставку сообщения от `/predict`, затем создание и повторную отправку отдельного уведомления. Запомните UUID и число файлов после этого шага.

```powershell
$id = [guid]::NewGuid().ToString()
Test-Deployment15 --message-id $id
Invoke-RestMethod http://127.0.0.1:28080/ready
Invoke-RestMethod http://127.0.0.1:28081/ready
$count = docker exec ri-notify-p15 python -c "from pathlib import Path; print(len(list(Path('/app/var/messages').glob('*.txt'))))"
$before = docker inspect --format '{{.Id}}' ri-notify-p15
Write-Output "message_id=$id files=$count container=$before"
```

В `deploy/ansible/group_vars/local.yml` измените только `log_level: INFO` на `log_level: DEBUG` и сохраните файл. Сгенерированный файл вручную не меняйте. Выполните следующий блок.

```powershell
Invoke-Playbook15
Get-Content -LiteralPath "$ansibleDir\generated\notify.env"
docker exec ri-notify-p15 printenv LOG_LEVEL
docker inspect ri-notify-p15 --format '{{.Id}} {{range .Mounts}}{{println .Name .Destination}}{{end}}'
Test-Deployment15 --message-id $id --resume --expected-count $count
Invoke-RestMethod http://127.0.0.1:28080/ready
Invoke-RestMethod http://127.0.0.1:28081/ready
Invoke-Playbook15
$p14After = docker inspect --format '{{.Id}}' ri-predict-p14 ri-notify-p14
if (Compare-Object $p14Before $p14After) { throw 'Состав контейнеров p14 изменился' }
Invoke-RestMethod http://127.0.0.1:18080/ready
Invoke-RestMethod http://127.0.0.1:18081/ready
docker ps --filter name=ri-
```

После смены уровня ожидается `DEBUG` в файле и контейнере. Docker может пересоздать `ri-notify-p15`. Том должен остаться прежним. В режиме `--resume` проверка сначала ищет прежний файл и ключ UUID в `processed_ids.json`, затем повторяет тот же запрос. Ожидаются `duplicate`, прежнее число файлов и `changed=0` в последнем `PLAY RECAP`. Чтобы вернуться к исходному состоянию, установите `log_level: INFO` и снова вызовите `Invoke-Playbook15`.

## Вопросы для защиты

**Зачем разделять роли?** Сетью и томом можно управлять отдельно от приложений. Каждая роль описывает зависимости одной части стенда, а параметры среды собраны в одном месте.

**Где вычисляется шаблон и что делает env_file?** Jinja2 выполняется на контроллере Ansible. Модуль читает готовый файл и передаёт переменные в Docker при создании контейнера. Изменение файла применяется следующим запуском playbook.

**Почему нужен том?** После замены контейнера его собственный слой записи исчезает. Именованный том подключается к новому экземпляру с теми же файлами и историей обработанных UUID.

Для сдачи сохраните структуру ролей, значения параметров, шаблон и созданный файл, результаты тестов, `PLAY RECAP` для каждой стадии, оба уровня логирования, список четырёх контейнеров, ответы `/ready` и проверку UUID до и после изменения.
