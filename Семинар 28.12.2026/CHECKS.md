# Протоколы проверок

## Практика 22 — Подготовка выпуска двух сервисов

Начало проверки — 2026-12-30T17:25:54.276850+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Репозитории, образы и адреса | 0 | succeeded |
| Сервис предсказаний | 0 | succeeded |
| Уведомления | 0 | succeeded |
| Задания и шаги CI | 0 | succeeded |
| Задания и шаги CI уведомлений | 0 | succeeded |
| Сборка API | 0 | succeeded |
| Сборка уведомлений | 0 | succeeded |
| Два локальных образа | 0 | succeeded |
| Выбор версий | 0 | succeeded |
| Запуск без пересборки | 0 | succeeded |
| Контейнеры и порты | 0 | succeeded |
| Готовность API | 0 | succeeded |
| Адрес сервиса и тайм-аут | 0 | succeeded |
| Именованный том | 0 | succeeded |
| Первый запрос | 0 | succeeded |
| События с общим идентификатором | 0 | succeeded |
| Тот же UUID и тот же текст | 0 | succeeded |
| Тот же UUID и другой текст | 0 | succeeded |
| Нулевая ширина лепестка | 0 | succeeded |
| Остановка уведомлений | 0 | succeeded |
| Ответ API и сравнение файлов | 0 | succeeded |
| Запуск уведомлений | 0 | succeeded |
| Проверка готовности | 0 | succeeded |
| Состояние тома | 0 | succeeded |

[Журнал](evidence/practice22-20261230-172554/commands.log), [манифест](evidence/practice22-20261230-172554/manifest.json).

![контракт двух сервисов](screenshots/practice22-contract.png)

![тесты обоих проектов](screenshots/practice22-tests.png)

![проверки GitHub Actions в основном проекте](screenshots/practice22-ci-api.png)

![проверки GitHub Actions сервиса уведомлений](screenshots/practice22-ci-notify.png)

![сборка образа предсказаний](screenshots/practice22-build-api.png)

![сборка образа уведомлений](screenshots/practice22-build-notify.png)

![версии образов и конфигурация Compose](screenshots/practice22-images.png)

![запуск проверенных образов](screenshots/practice22-start.png)

![внутренний адрес и хранилище](screenshots/practice22-volume.png)

![предсказание и запись уведомления](screenshots/practice22-predict.png)

![обработка одного запроса в двух сервисах](screenshots/practice22-trace.png)

![повторная доставка без дубликата](screenshots/practice22-repeat.png)

![конфликт содержимого](screenshots/practice22-conflict.png)

![проверка входных данных](screenshots/practice22-invalid.png)

![отказ сервиса уведомлений](screenshots/practice22-offline.png)

![восстановление сервиса уведомлений](screenshots/practice22-restore.png)
