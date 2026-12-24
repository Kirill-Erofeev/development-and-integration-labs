# Протоколы проверок

## Практика 18 — Сеть Docker в Terraform

Начало проверки — 2026-12-25T01:44:47.997867+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Файлы конфигурации | 0 | succeeded |
| Версия Terraform | 0 | succeeded |
| Инициализация | 0 | succeeded |
| Форматирование | 0 | succeeded |
| Валидация | 0 | succeeded |
| План изменений | 0 | succeeded |
| Применение проверенного плана | 0 | succeeded |
| Выходные параметры | 0 | succeeded |
| Сеть проекта | 0 | succeeded |
| Повторный план | 0 | succeeded |

[Журнал](evidence/practice18-20261225-014447/commands.log), [манифест](evidence/practice18-20261225-014447/manifest.json).

![описание инфраструктуры](screenshots/practice18-code.png)

![версия и провайдер](screenshots/practice18-init.png)

![проверка конфигурации](screenshots/practice18-validate.png)

![план до применения](screenshots/practice18-plan.png)

![применение и ресурсы Docker](screenshots/practice18-apply.png)

![повторный план без изменений](screenshots/practice18-repeat.png)

## Практика 19 — Контейнер и том в Terraform

Начало проверки — 2026-12-25T01:53:06.223186+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Файлы конфигурации | 0 | succeeded |
| Образ уведомлений | 0 | succeeded |
| Локальные образы | 0 | succeeded |
| Форматирование | 0 | succeeded |
| Валидация | 0 | succeeded |
| План изменений | 0 | succeeded |
| Применение проверенного плана | 0 | succeeded |
| Выходные параметры | 0 | succeeded |
| Сеть проекта | 0 | succeeded |
| Контейнер уведомлений | 0 | succeeded |
| Повторный план | 0 | succeeded |
| Готовность HTTP | 0 | succeeded |
| До отправки | 0 | succeeded |
| Запрос 1 | 0 | succeeded |
| Файлы после запроса 1 | 0 | succeeded |
| Запрос 2 | 0 | succeeded |
| Файлы после запроса 2 | 0 | succeeded |

[Журнал](evidence/practice19-20261225-015305/commands.log), [манифест](evidence/practice19-20261225-015305/manifest.json).

![описание инфраструктуры](screenshots/practice19-code.png)

![сборка образа уведомлений](screenshots/practice19-build-notify.png)

![проверка конфигурации](screenshots/practice19-validate.png)

![план до применения](screenshots/practice19-plan.png)

![применение и ресурсы Docker](screenshots/practice19-apply.png)

![повторный план без изменений](screenshots/practice19-repeat.png)

![первое сообщение](screenshots/practice19-request1.png)

![повтор с прежним UUID](screenshots/practice19-request2.png)
