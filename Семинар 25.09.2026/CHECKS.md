# Протоколы проверок

Ниже сохранены протоколы фактических проверок. Незавершённые этапы обозначены отдельно. Каждый протокол связан с журналом своей практики.
Идентификаторы Git в манифестах и запусках GitHub относятся к моменту проверки.

## GitHub Actions CI — фактическая проверка

Дата проверки — 2026-10-05T12:29:36.554352+03:00.

| Проверка | Фактический код | Результат |
| --- | --- | --- |
| CI: jobs и steps | 0 | succeeded |
| Журнал CI | 0 | succeeded |

[Полный журнал](evidence/practice7-20261005-122936/commands.log), [манифест](evidence/practice7-20261005-122936/manifest.json).

[Pull request этапа](https://github.com/Kirill-Erofeev/development-and-integration-labs/pull/29).

![practice7-ci](screenshots/practice7-ci.png)

![practice7-build](screenshots/practice7-build.png)

Дополнительно проверен [CI после merge в main](https://github.com/Kirill-Erofeev/development-and-integration-labs/actions/runs/37291266459). Все задания завершились успешно. Метаданные — [github-run.json](evidence/practice7-main/github-run.json).

## Учебная доставка — фактическая проверка

Дата проверки — 2026-10-05T12:35:24.069437+03:00.

| Проверка | Фактический код | Результат |
| --- | --- | --- |
| Workflow main | 0 | succeeded |
| Доставка, smoke и rollback | 0 | succeeded |
| Workflow feature | 0 | succeeded |

[Полный журнал](evidence/practice8-20261005-123523/commands.log), [манифест](evidence/practice8-20261005-123523/manifest.json).

[Pull request этапа](https://github.com/Kirill-Erofeev/development-and-integration-labs/pull/30).

![practice8-delivery](screenshots/practice8-delivery.png)

![practice8-branch](screenshots/practice8-branch.png)
