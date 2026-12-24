# Протоколы проверок

## Практика 10 — Модуль уведомлений

Начало проверки — 2026-12-24T22:54:52.487935+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Запуск Uvicorn | 0 | succeeded |
| Прогноз Iris | 0 | succeeded |
| Список файлов и текст сообщения | 0 | succeeded |
| Тесты модуля уведомлений | 0 | succeeded |
| Полный набор тестов | 0 | succeeded |

[Журнал](evidence/practice10-20261224-225452/commands.log), [манифест](evidence/practice10-20261224-225452/manifest.json).

![запуск API и успешное предсказание](screenshots/practice10-predict.png)

![созданное уведомление](screenshots/practice10-message.png)

![проверка модуля и проекта](screenshots/practice10-tests.png)

## Практика 11 — HTTP-сервис уведомлений

Начало проверки — 2026-12-24T23:00:19.514978+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Два процесса Uvicorn | 0 | succeeded |
| Первое уведомление | 0 | succeeded |
| Повтор без нового файла | 0 | succeeded |
| Конфликт содержимого | 0 | succeeded |
| Прогноз и передача по http | 0 | succeeded |
| Сервис уведомлений остановлен | 0 | succeeded |
| Сервис уведомлений | 0 | succeeded |
| Сервис предсказаний | 0 | succeeded |

[Журнал](evidence/practice11-20261224-230019/commands.log), [манифест](evidence/practice11-20261224-230019/manifest.json).

![два HTTP-сервиса](screenshots/practice11-startup.png)

![первое уведомление](screenshots/practice11-create.png)

![повтор без нового файла](screenshots/practice11-repeat.png)

![конфликт содержимого](screenshots/practice11-conflict.png)

![прогноз и передача по HTTP](screenshots/practice11-predict.png)

![отказ зависимости](screenshots/practice11-offline.png)

![тесты двух сервисов](screenshots/practice11-tests.png)
