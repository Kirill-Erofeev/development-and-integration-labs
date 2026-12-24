# Практическая работа 14. Два сервиса в отдельной сети Docker

Цель работы — развернуть независимый экземпляр проекта через Ansible и проверить, что повторный запуск сохраняет контейнеры и данные. Команды выполняются в PowerShell из корня [основного проекта](https://github.com/Kirill-Erofeev/development-and-integration-labs). [Репозиторий уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications) расположен рядом. Если его каталог называется иначе, измените только переменную `$notifyRepo`.

## Подготовка

Используйте Docker с Linux-контейнерами. Сначала проверьте, что имена `ri-p14`, `ri-predict-p14`, `ri-notify-p14` и `ri-notify-data-p14` свободны или относятся к этому учебному стенду. На хосте потребуются свободные порты 18080 и 18081. Не останавливайте предыдущие развёртывания. Контроллер получает управление Docker через сокет, поэтому запускайте только проверенный образ и playbook.

```powershell
$notifyRepo = '..\Разработка и интеграция - сервис уведомлений'
$ansibleDir = (Resolve-Path -LiteralPath '.\deploy\ansible').Path
docker version
docker ps -a
docker network ls --filter name=ri-p14
docker volume ls --filter name=ri-notify-data-p14
docker build -t ri-predict:p14 .
docker build -t ri-notify:p14 $notifyRepo
docker build -t ansible-lab:7 $ansibleDir
docker run --rm ansible-lab:7 ansible --version
docker run --rm ansible-lab:7 ansible-galaxy collection list community.docker
```

[Dockerfile контроллера](../deploy/ansible/Dockerfile) устанавливает Ansible и коллекцию `community.docker`. При недоступности реестра используйте предварительно подготовленный образ `ansible-lab:7`. Для тестов приложений в окружении каждого репозитория с установленными зависимостями из его `requirements.txt` выполните `py -3.11 -m pytest -q`.

## Запуск и повторная проверка

В [inventory.ini](../deploy/ansible/inventory.ini) один узел `localhost`. Это временный управляющий контейнер, из которого модули обращаются к Docker API. SSH-доступ к приложениям не нужен. В версии работы 14 сценарий называется `site.yml`. Если в каталоге уже есть роли работы 15, следующий блок выберет сохранённый сценарий `p14.yml`.

```powershell
$play = if (Test-Path -LiteralPath "$ansibleDir\p14.yml") { 'p14.yml' } else { 'site.yml' }
function Invoke-Playbook14 {
    docker run --rm -v "${ansibleDir}:/work/deploy/ansible:ro" -v /var/run/docker.sock:/var/run/docker.sock -w /work/deploy/ansible ansible-lab:7 ansible-playbook -i inventory.ini $play @args
    if ($LASTEXITCODE -ne 0) { throw 'Ошибка Ansible p14' }
}
Invoke-Playbook14 --syntax-check
Invoke-Playbook14
Invoke-Playbook14
docker ps
docker network inspect ri-p14 --format '{{range .Containers}}{{println .Name}}{{end}}'
docker inspect ri-notify-p14 --format '{{range .Mounts}}{{println .Name .Destination}}{{end}}'
docker exec ri-predict-p14 printenv NOTIFICATION_URL
```

Во втором `PLAY RECAP` ожидаются `changed=0`, `unreachable=0` и `failed=0`. Параметр `appends: true` сохраняет подключения при повторном описании сети. Образы уже собраны, а принудительный перезапуск не задан. Обе службы должны быть подключены к `ri-p14`. Значение `NOTIFICATION_URL` должно равняться `http://ri-notify-p14:8001`. Имя контейнера разрешает Docker DNS. Для обращения с хоста порты контейнеров 8000 и 8001 опубликованы на `127.0.0.1` как 18080 и 18081.

## Сквозная проверка

На время проверки исключите параллельные запросы к стенду. [verify.py](../deploy/ansible/verify.py) запускается в сети p14 с томом только для чтения. Запись выполняет сам сервис по HTTP. Проверка ждёт готовности обеих служб, отправляет `POST /predict` и проверяет, что в томе появился файл. Затем она отправляет два одинаковых `POST /notifications` с новым UUID, проверяет ответ и состав каталога после каждого запроса.

```powershell
$id = [guid]::NewGuid().ToString()
docker run --rm --network ri-p14 -v ri-notify-data-p14:/app/var:ro -v "${ansibleDir}:/work:ro" ansible-lab:7 python /work/verify.py p14 --message-id $id
if ($LASTEXITCODE -ne 0) { throw 'Ошибка сквозной проверки p14' }
Invoke-RestMethod http://127.0.0.1:18080/ready
Invoke-RestMethod http://127.0.0.1:18081/ready
```

Ожидаются `created`, затем `duplicate` и одинаковые `files_before` и `files_after` на повторе. Проверяется ровно один файл `messages/<uuid>.txt` для этого UUID. В томе могут быть файлы от предсказания и предыдущих проверок. Сервис использует `NOTIFICATION_DATA_DIR=/app/var`, поэтому и сообщения, и `processed_ids.json` попадают в `ri-notify-data-p14`.

## Вопросы для защиты

**Почему в inventory один хост?** Все задачи выполняются на контроллере. Сеть, том и контейнеры создаёт Docker Engine по запросам модулей Ansible.

**Для чего хранить обработанные ID рядом с файлами?** При повторной доставке после пересоздания контейнера сервис должен узнать уже обработанный UUID. Общий том сохраняет и текст, и историю обработки.

**Чем отличаются ресурсы Docker?** Образ содержит приложение с зависимостями. Контейнер запускает его экземпляр. Сеть даёт сервисам связь по именам. Том хранит файлы независимо от срока жизни контейнера.

Для сдачи сохраните вывод сборок, тестов обоих приложений, обоих запусков с `PLAY RECAP`, список контейнеров, ответы `/ready` и результат проверки тома с одним и тем же UUID.
