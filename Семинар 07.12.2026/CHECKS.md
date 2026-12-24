# Протоколы проверок

## Практика 16 — Сервисы в Kubernetes

Начало проверки — 2026-12-25T01:31:42.981301+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Репозитории и манифесты | 0 | succeeded |
| Кластеры | 0 | succeeded |
| Контекст | 0 | succeeded |
| Узлы | 0 | succeeded |
| Образ предсказаний | 0 | succeeded |
| Образ уведомлений | 0 | succeeded |
| Локальные образы | 0 | succeeded |
| Загрузка локальных образов | 0 | succeeded |
| Сборка манифестов | 0 | succeeded |
| Применение ресурсов | 0 | succeeded |
| Готовность notify | 0 | succeeded |
| Готовность predict | 0 | succeeded |
| Объекты пространства имён | 0 | succeeded |
| Адрес сервиса уведомлений | 0 | succeeded |
| Применение без изменений | 0 | succeeded |
| Состояние после повторного применения | 0 | succeeded |
| Готовность HTTP ri-predict | 0 | succeeded |
| Готовность HTTP ri-notify | 0 | succeeded |
| До прогноза | 0 | succeeded |
| Прогноз | 0 | succeeded |
| После прогноза | 0 | succeeded |
| Уведомление 1 | 0 | succeeded |
| После запроса 1 | 0 | succeeded |
| Уведомление 2 | 0 | succeeded |
| После запроса 2 | 0 | succeeded |

[Журнал](evidence/practice16-20261225-013142/commands.log), [манифест](evidence/practice16-20261225-013142/manifest.json).

![исходные проекты и учебный кластер](screenshots/practice16-cluster.png)

![сборка образа предсказаний](screenshots/practice16-build-api.png)

![сборка образа уведомлений](screenshots/practice16-build-notify.png)

![образы внутри kind](screenshots/practice16-images.png)

![применение манифестов и готовность](screenshots/practice16-apply.png)

![сервисы, Pod и адрес уведомлений](screenshots/practice16-resources.png)

![повторное применение без замены Pod](screenshots/practice16-repeat.png)

![ответы двух сервисов через port-forward](screenshots/practice16-ready.png)

![прогноз и новое уведомление](screenshots/practice16-predict.png)

![создание сообщения](screenshots/practice16-request1.png)

![повтор без нового файла](screenshots/practice16-request2.png)

## Практика 17 — Конфигурация, пробы и хранилище

Начало проверки — 2026-12-25T01:40:55.900489+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Доступные классы хранения | 0 | succeeded |
| Состояние до обновления | 0 | succeeded |
| Сборка манифестов | 0 | succeeded |
| Применение ресурсов | 0 | succeeded |
| Готовность notify | 0 | succeeded |
| Готовность predict | 0 | succeeded |
| Объекты пространства имён | 0 | succeeded |
| Адрес сервиса уведомлений | 0 | succeeded |
| Том и готовность Pod | 0 | succeeded |
| Настройки | 0 | succeeded |
| Пробы | 0 | succeeded |
| Готовность HTTP ri-notify 1 | 0 | succeeded |
| Pod уведомлений 1 | 0 | succeeded |
| Уведомление 1 | 0 | succeeded |
| После запроса 1 | 0 | succeeded |
| Проверка реестра 1 | 0 | succeeded |
| До перезапуска | 0 | succeeded |
| Замена Pod | 0 | succeeded |
| Готовность notify после перезапуска | 0 | succeeded |
| После перезапуска | 0 | succeeded |
| Файлы до повтора | 0 | succeeded |
| Готовность HTTP ri-notify 2 | 0 | succeeded |
| Pod уведомлений 2 | 0 | succeeded |
| Уведомление 2 | 0 | succeeded |
| После запроса 2 | 0 | succeeded |
| Проверка реестра 2 | 0 | succeeded |

[Журнал](evidence/practice17-20261225-014055/commands.log), [манифест](evidence/practice17-20261225-014055/manifest.json).

![хранилище и исходное состояние](screenshots/practice17-storage.png)

![применение манифестов и готовность](screenshots/practice17-apply.png)

![сервисы, Pod и адрес уведомлений](screenshots/practice17-resources.png)

![привязанный том, ConfigMap и пробы](screenshots/practice17-bound.png)

![создание сообщения](screenshots/practice17-request1.png)

![замена Pod с сохранением файла](screenshots/practice17-restart.png)

![повтор без нового файла](screenshots/practice17-request2.png)
