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

## Практика 23 — Диагностика и возврат рабочей версии

Начало проверки — 2026-12-30T17:34:51.668729+03:00.

| Проверка | Код | Результат |
| --- | --- | --- |
| Исходные версии | 0 | succeeded |
| Запуск выпуска | 0 | succeeded |
| Состояние сервисов | 0 | succeeded |
| Готовность до замены | 0 | succeeded |
| Используемые образы | 0 | succeeded |
| Идентификаторы до замены | 0 | succeeded |
| Хранилище до замены | 0 | succeeded |
| Сохранение сообщения | 0 | succeeded |
| До замены — список | 0 | succeeded |
| До замены — текст | 0 | succeeded |
| До замены — реестр | 0 | succeeded |
| Сборка отдельной версии | 0 | succeeded |
| Рабочий и учебный образы | 0 | succeeded |
| Команда учебной версии | 0 | succeeded |
| Выбор учебного тега | 0 | succeeded |
| Замена без пересборки | 0 | succeeded |
| Образы после замены | 0 | succeeded |
| Статус контейнеров | 0 | succeeded |
| Состояние процесса | 0 | succeeded |
| Журнал учебной версии | 0 | succeeded |
| Прямой POST к уведомлениям | 0 | succeeded |
| Первая попытка доставки | 0 | succeeded |
| Вторая попытка доставки | 0 | succeeded |
| Журнал второй попытки | 0 | succeeded |
| Возврат исходного тега | 0 | succeeded |
| Восстановление только уведомлений | 0 | succeeded |
| Образы после возврата | 0 | succeeded |
| Рабочие сервисы | 0 | succeeded |
| Идентификаторы после возврата | 0 | succeeded |
| Хранилище после возврата | 0 | succeeded |
| Готовность после возврата | 0 | succeeded |
| Журнал рабочего сервиса | 0 | succeeded |
| После возврата — список | 0 | succeeded |
| После возврата — текст | 0 | succeeded |
| После возврата — реестр | 0 | succeeded |
| Сохранённый идентификатор | 0 | succeeded |
| Новый идентификатор | 0 | succeeded |
| Предсказание после восстановления | 0 | succeeded |
| Проверки практики 23 | 0 | succeeded |
| Проверки сервиса уведомлений | 0 | succeeded |

[Журнал](evidence/practice23-20261230-173451/commands.log), [манифест](evidence/practice23-20261230-173451/manifest.json).

![состояние выпуска до замены](screenshots/practice23-start.png)

![образы и том до замены](screenshots/practice23-baseline.png)

![контрольный прогноз до замены](screenshots/practice23-predict.png)

![файлы и реестр до замены](screenshots/practice23-before.png)

![сборка учебного образа](screenshots/practice23-build.png)

![два тега и команда учебного запуска](screenshots/practice23-versions.png)

![замена контейнера уведомлений](screenshots/practice23-replace.png)

![состояние процесса и журнал отказа](screenshots/practice23-diagnosis.png)

![обращение к недоступному HTTP-сервису](screenshots/practice23-direct.png)

![ошибка доставки через API](screenshots/practice23-offline.png)

![повторный запрос при отказе](screenshots/practice23-retry.png)

![события API при отказе уведомлений](screenshots/practice23-trace.png)

![возврат сохранённого образа](screenshots/practice23-rollback.png)

![контейнеры и том после возврата](screenshots/practice23-restored.png)

![запуск HTTP-сервера после возврата](screenshots/practice23-logs.png)

![файлы и реестр после возврата](screenshots/practice23-after.png)

![повтор исходного сообщения](screenshots/practice23-repeat.png)

![создание сообщения с новым идентификатором](screenshots/practice23-new.png)

![совместная работа сервисов после возврата](screenshots/practice23-final.png)

![проверки GitHub Actions основного проекта](screenshots/practice23-ci-api.png)

![проверки GitHub Actions сервиса уведомлений](screenshots/practice23-ci-notify.png)
