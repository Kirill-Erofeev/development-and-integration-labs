# Практическая работа 17. Конфигурация, проверки и хранение в Kubernetes

[Основной проект](https://github.com/Kirill-Erofeev/development-and-integration-labs) · [Сервис уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications)

Цель — проверить, что замена Pod уведомлений сохраняет и файл сообщения, и сведения о его обработке. Используются образы `p16` и пространство имён `ri-p16` из [работы 16](PRACTICE_16.md).

В [каталоге k8s](../k8s/) обновлённый `kustomization.yaml` включает два новых ресурса.

- `configmap.yaml` задаёт `NOTIFICATION_URL=http://ri-notify:8001` и `LOG_LEVEL=INFO`. В `predict-deployment.yaml` контейнер получает обе переменные через `envFrom`.
- `pvc.yaml` запрашивает `1Gi` с доступом `ReadWriteOnce`. В `notify-deployment.yaml` том `ri-notify-data` подключён к `/app/var`. Режим `normal` использует `messages/<uuid>.txt` и `processed_ids.json` в этом каталоге. Уведомления обслуживает одна реплика. При обновлении `Recreate` останавливает прежний Pod до запуска нового, чтобы два процесса не изменяли файловый реестр одновременно. Во время замены сервис кратковременно недоступен.

Оба Deployment проверяют `/ready` каждые 5 секунд и `/health` каждые 10 секунд на портах 8000 и 8001 соответственно для прогноза и уведомлений. Время на загрузку модели ограничивает `startupProbe` с 24 попытками через 5 секунд. До успешного запуска модели остальные пробы API не выполняются.

## Применение в cmd.exe

В корне основного проекта проверьте, что выбрано учебное окружение и есть класс хранения по умолчанию либо совместимый свободный том. После применения дождитесь привязки PVC и готовности обоих Deployment.

```bat
kubectl config current-context
kubectl get storageclass
kubectl kustomize k8s
kubectl apply -k k8s
kubectl wait -n ri-p16 --for=jsonpath="{.status.phase}"=Bound pvc/ri-notify-data --timeout=180s
kubectl rollout status deployment/ri-notify -n ri-p16 --timeout=180s
kubectl rollout status deployment/ri-predict -n ri-p16 --timeout=180s
kubectl get pvc,pods,deployments -n ri-p16
kubectl exec -n ri-p16 deployment/ri-predict -- printenv NOTIFICATION_URL LOG_LEVEL
kubectl get pods -n ri-p16 -l app=ri-notify
```

Проверьте `Bound`, `1/1` у каждого Pod, адрес Service и уровень `INFO`. Если PVC остаётся `Pending`, изучите события командой `kubectl describe pvc ri-notify-data -n ri-p16`. Зафиксируйте имя Pod уведомлений перед перезапуском. Том при первом подключении пуст, прежние файлы из работы 16 в него не копируются.

## Проверка с одним UUID

В первом окне выполните проброс и оставьте процесс работающим.

```bat
kubectl port-forward -n ri-p16 service/ri-notify 18081:8001
```

Во втором окне cmd сгенерируйте новый UUID и отправьте сообщение. Сохраните это окно открытым, чтобы переменная `MID` осталась доступной.

```bat
curl.exe -i http://127.0.0.1:18081/ready
for /f %i in ('kubectl exec -n ri-p16 deployment/ri-notify -- python -c "import uuid;print(uuid.uuid4())"') do set "MID=%i"
echo %MID%
curl.exe -i -H "Content-Type: application/json" -d "{\"message_id\":\"%MID%\",\"text\":\"practice-17\"}" http://127.0.0.1:18081/notifications
kubectl exec -n ri-p16 deployment/ri-notify -- ls -1 /app/var/messages
kubectl exec -n ri-p16 deployment/ri-notify -- ls -l /app/var/messages/%MID%.txt /app/var/processed_ids.json
```

Перезапустите только уведомления. Сравните имена Pod и проверьте наличие файла и реестра **до** повторного запроса.

```bat
kubectl rollout restart deployment/ri-notify -n ri-p16
kubectl rollout status deployment/ri-notify -n ri-p16 --timeout=180s
kubectl get pods -n ri-p16 -l app=ri-notify
kubectl exec -n ri-p16 deployment/ri-notify -- ls -l /app/var/messages/%MID%.txt /app/var/processed_ids.json
```

В первом окне заново запустите `port-forward` после завершения прежнего процесса. Во втором окне используйте прежний `MID`.

```bat
curl.exe -i http://127.0.0.1:18081/ready
curl.exe -i -H "Content-Type: application/json" -d "{\"message_id\":\"%MID%\",\"text\":\"practice-17\"}" http://127.0.0.1:18081/notifications
kubectl exec -n ri-p16 deployment/ri-notify -- ls -1 /app/var/messages
```

Ожидается ответ о повторе. В списке должен остаться один файл с выбранным UUID, остальные имена не должны измениться. Сопоставьте оба ответа, списки файлов и имена двух Pod.

## Вопросы для защиты

**Зачем ConfigMap, если значение можно записать прямо в Deployment?** Один объект позволяет хранить общие параметры отдельно от шаблона Pod и подключать их к нескольким контейнерам. При использовании `envFrom` существующие процессы получают новые значения после замены Pod.

**Как различаются пробы?** При неуспешной проверке готовности Pod перестаёт принимать обычный трафик через Service. При серии неудачных проверок работоспособности kubelet перезапускает контейнер.

**Почему одного PVC недостаточно для защиты от повторов?** Том сохраняет байты после замены Pod. Смысл `message_id` определяет приложение. Оно сверяет UUID с сохранённым реестром и решает, нужно ли создавать файл. Режим `ReadWriteOnce` ограничивает подключение на запись одним узлом и сам по себе допускает несколько Pod на этом узле.
