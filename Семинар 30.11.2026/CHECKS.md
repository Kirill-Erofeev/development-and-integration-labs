# Протоколы проверок

## Практика 14 — Развёртывание через Ansible

Начало проверки — 2026-12-25T00:55:27.857561+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Docker Engine | 0 | succeeded |
| Ansible | 0 | succeeded |
| Коллекция Docker | 0 | succeeded |
| Образ предсказаний | 0 | succeeded |
| Образ уведомлений | 0 | succeeded |
| Локальные образы | 0 | succeeded |
| Первое применение | 0 | succeeded |
| Повторное применение | 0 | succeeded |
| Контейнеры стенда | 0 | succeeded |
| Прогноз — готовность | 0 | succeeded |
| Уведомления — готовность | 0 | succeeded |
| Прогноз, создание, повтор и проверка тома | 0 | succeeded |
| Файлы в томе | 0 | succeeded |

[Журнал](evidence/practice14-20261225-005527/commands.log), [манифест](evidence/practice14-20261225-005527/manifest.json).

![контроллер и окружение](screenshots/practice14-tools.png)

![сборка образа предсказаний](screenshots/practice14-build-api.png)

![сборка образа уведомлений](screenshots/practice14-build-notify.png)

![первое применение playbook](screenshots/practice14-apply.png)

![повтор без изменений](screenshots/practice14-repeat.png)

![контейнеры и готовность](screenshots/practice14-status.png)

![идемпотентность и данные тома](screenshots/practice14-volume.png)

## Практика 15 — Роли Ansible и шаблоны Jinja2

Начало проверки — 2026-12-25T01:28:05.677324+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Роли и переменные | 0 | succeeded |
| Образ предсказаний | 0 | succeeded |
| Образ уведомлений | 0 | succeeded |
| Локальные образы | 0 | succeeded |
| Первое применение | 0 | succeeded |
| Повторное применение | 0 | succeeded |
| Контейнеры стенда | 0 | succeeded |
| Прогноз — готовность | 0 | succeeded |
| Уведомления — готовность | 0 | succeeded |
| Прогноз, создание, повтор и проверка тома | 0 | succeeded |
| Файлы в томе | 0 | succeeded |
| Шаблон и файл INFO | 0 | succeeded |
| Значение в контейнере INFO | 0 | succeeded |
| Идентификатор и хранилище INFO | 0 | succeeded |
| Изменение переменной в копии group_vars | 0 | succeeded |
| Применение DEBUG | 0 | succeeded |
| Шаблон и файл DEBUG | 0 | succeeded |
| Значение в контейнере DEBUG | 0 | succeeded |
| Идентификатор и хранилище DEBUG | 0 | succeeded |
| Повтор после изменения конфигурации | 0 | succeeded |
| Сохранённые сообщения | 0 | succeeded |
| Контрольный повтор DEBUG | 0 | succeeded |

[Журнал](evidence/practice15-20261225-012805/commands.log), [манифест](evidence/practice15-20261225-012805/manifest.json).

![структура ролей и переменные](screenshots/practice15-roles.png)

![сборка образа предсказаний](screenshots/practice15-build-api.png)

![сборка образа уведомлений](screenshots/practice15-build-notify.png)

![первое применение playbook](screenshots/practice15-apply.png)

![повтор без изменений](screenshots/practice15-repeat.png)

![контейнеры и готовность](screenshots/practice15-status.png)

![идемпотентность и данные тома](screenshots/practice15-volume.png)

![шаблон и конфигурация INFO](screenshots/practice15-info.png)

![изменение уровня журналирования](screenshots/practice15-change.png)

![шаблон и конфигурация DEBUG](screenshots/practice15-debug.png)

![сохранность данных после пересоздания](screenshots/practice15-persistence.png)

![контрольный запуск с DEBUG](screenshots/practice15-final.png)
