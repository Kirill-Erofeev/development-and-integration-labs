# Практическая работа 19. Контейнер уведомлений в сети Terraform

[Основной проект](https://github.com/Kirill-Erofeev/development-and-integration-labs) · [Сервис уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications)

Цель — запустить уведомления в сети из [работы 18](PRACTICE_18.md) и проверить повторный запрос. В [terraform-lab](../terraform-lab/) ресурс `docker_network.project` сохраняет прежний адрес и имя. В `main.tf` добавлены том `docker_volume.notify_data` и контейнер `docker_container.notify`. Ссылки на имя сети и тома задают зависимости контейнера. В `variables.tf` переменная `notify_image` принимает полный ID локального образа.

Windows обращается к `127.0.0.1:18091`. Docker передаёт запрос на порт `8001` контейнера `ri-tf-notify`. Порт опубликован только на локальном интерфейсе. В режиме `NOTIFICATION_STORAGE_MODE=normal` приложение пишет сообщения и реестр ID в `NOTIFICATION_DATA_DIR=/app/var` на томе `ri-tf-notify-data`.

## Образ и состояние

В первом окне cmd.exe откройте корень отдельного репозитория уведомлений. Соберите образ и скопируйте полный идентификатор с префиксом `sha256:`.

```bat
docker build -t ri-notify:tf19 .
docker image inspect ri-notify:tf19 --format "{{.Id}}"
```

Во втором окне начните в корне основного проекта на том же компьютере. Если в работе 18 меняли `TF_VAR_network_name`, повторите тот же `set`. Введите скопированный ID по приглашению `set /p`.

```bat
set "PATH=%USERPROFILE%\terraform;%PATH%"
cd terraform-lab
terraform version
docker version
terraform state list
terraform output network_name
docker network ls
set "NOTIFY_IMAGE="
set /p "NOTIFY_IMAGE=Image ID (sha256:...): "
```

Убедитесь, что в локальном состоянии есть `docker_network.project` и соответствующая сеть видна в Docker. Если состояние отсутствует, вернитесь к рабочему каталогу и состоянию работы 18 до применения изменений. Если отсутствует только установленный провайдер, повторите `terraform init` или инициализацию из зеркала по инструкции к работе 18. Значение `NOTIFY_IMAGE` действует в текущем окне cmd.

## План и применение

```bat
terraform fmt
terraform validate
terraform plan -var="notify_image=%NOTIFY_IMAGE%"
```

Перед первым применением ожидаются `2 to add, 0 to change, 0 to destroy`. Проверьте, что добавляются только `docker_volume.notify_data` и `docker_container.notify`. Если порт 18091 занят, выберите свободное значение `external` в `main.tf`, повторите проверку плана и подставьте новый порт в HTTP-команды. Настройки Kubernetes не меняются.

```bat
terraform apply -var="notify_image=%NOTIFY_IMAGE%"
docker ps --filter "name=ri-tf-notify"
docker inspect ri-tf-notify --format "{{range .NetworkSettings.Networks}}{{.NetworkID}}{{end}}"
docker network ls --no-trunc
terraform plan -var="notify_image=%NOTIFY_IMAGE%"
```

Подтвердите `yes` после повторной сверки плана. Сравните ID сети контейнера с ID учебной сети в списке Docker. Повторный план должен показать `No changes`.

## Два запроса с одним UUID

Дождитесь успешного ответа `/ready`. При необходимости проверьте `docker logs --tail 20 ri-tf-notify`. Описание API доступно по адресу [локальной документации](http://127.0.0.1:18091/docs). Выполняйте команды в одном интерактивном окне cmd. Сгенерируйте `MID` один раз на пару запросов.

```bat
curl.exe -i http://127.0.0.1:18091/health
curl.exe -i http://127.0.0.1:18091/ready
for /f %i in ('docker exec ri-tf-notify python -c "import uuid;print(uuid.uuid4())"') do set "MID=%i"
echo %MID%
docker exec ri-tf-notify python -c "from pathlib import Path; files=sorted(p.name for p in Path('/app/var/messages').glob('*.txt')); print('files:',len(files),*files)"
curl.exe -i -H "Content-Type: application/json" -d "{\"message_id\":\"%MID%\",\"text\":\"practice-19\"}" http://127.0.0.1:18091/notifications
docker exec ri-tf-notify ls -la /app/var/messages
curl.exe -i -H "Content-Type: application/json" -d "{\"message_id\":\"%MID%\",\"text\":\"practice-19\"}" http://127.0.0.1:18091/notifications
docker exec ri-tf-notify ls -la /app/var/messages
docker exec ri-tf-notify ls -l /app/var/messages/%MID%.txt /app/var/processed_ids.json
```

Сопоставьте UUID, оба HTTP-ответа и три списка файлов. После первого запроса ожидается один новый `%MID%.txt`. После второго список должен совпасть с предыдущим, а ответ должен сообщить о повторе. Другие файлы могут остаться от прошлых запусков. Том сохраняет их при замене контейнера, а повторную обработку исключает проверка реестра в приложении.

Код уведомлений остаётся в отдельном репозитории. В основном проекте храните конфигурацию и `.terraform.lock.hcl`. Командная строка подставляет ID образа в параметр `-var`. Это сохраняет регистр имени переменной Terraform при запуске через Windows. Рабочее состояние Terraform, каталог провайдера и сохранённые планы исключены из Git.
