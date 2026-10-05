# Протоколы проверок

Ниже сохранены протоколы фактических проверок. Незавершённые этапы обозначены отдельно. Каждый протокол связан с журналом своей практики.
Идентификаторы Git в манифестах и запусках GitHub относятся к моменту проверки.

## Практика 4: Модульные и интеграционные тесты

Статус: **ожидает фактической проверки этапа**.

- Проверенный новый commit: не заполнен.
- Дата, ОС, Python и версии инструментов: не заполнены.
- Команды, коды завершения и итог тестов: не заполнены.
- Новый PR и workflow runs, если применимо: не заполнены.
- Саморазбор и внешнее ревью: фактические результаты не внесены.

- [ ] полный pytest.
- [ ] однократная загрузка модели.
- [ ] ошибки API.

Планируемые снимки:

- [practice4-pytest.png](screenshots/practice4-pytest.png).

## Git и коллективная разработка — фактическая проверка

Дата проверки — 2026-10-05T12:14:42.492506+03:00.

| Проверка | Фактический код | Результат |
| --- | --- | --- |
| Формат JSON | 0 | succeeded |
| Формат text | 0 | succeeded |
| Граф Git | 0 | succeeded |
| pytest | 0 | succeeded |

[Полный журнал](evidence/practice2-20261005-121442/commands.log), [манифест](evidence/practice2-20261005-121442/manifest.json).

[Pull request этапа](https://github.com/Kirill-Erofeev/development-and-integration-labs/pull/23).

Команда merge вернула код 1. Конфликт в README разрешён в отдельном коммите слияния. [Журнал конфликта](evidence/practice2-conflict-20261005-121436/commands.log).

Саморазбор в PR выявил отсутствие теста неизменности входного списка; добавлены проверки обоих форматов.

![Учебный конфликт](screenshots/practice2-conflict.png)

![practice2-cli](screenshots/practice2-cli.png)

![practice2-git](screenshots/practice2-git.png)

## HTTP API модели — фактическая проверка

Дата проверки — 2026-10-05T12:16:10.859600+03:00.

| Проверка | Фактический код | Результат |
| --- | --- | --- |
| Готовность модели | 0 | succeeded |
| Контрольный прогноз | 0 | succeeded |
| Ошибка валидации | 0 | succeeded |
| Журнал Uvicorn | 0 | succeeded |

[Полный журнал](evidence/practice3-20261005-121610/commands.log), [манифест](evidence/practice3-20261005-121610/manifest.json).

![practice3-docs](screenshots/practice3-docs.png)

![practice3-startup](screenshots/practice3-startup.png)

![practice3-health](screenshots/practice3-health.png)

![practice3-predict](screenshots/practice3-predict.png)
