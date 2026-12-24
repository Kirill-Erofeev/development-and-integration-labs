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
