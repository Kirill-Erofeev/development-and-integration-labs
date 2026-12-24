# Практическая работа 16. Два сервиса в Kubernetes

[Основной проект](https://github.com/Kirill-Erofeev/development-and-integration-labs) · [Сервис уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications)

Цель работы — проверить, как приложение обращается к другому сервису внутри локального кластера. В [манифестах](../k8s/) этой редакции `namespace.yaml` создаёт `ri-p16`. Каждую пару `*-deployment.yaml` и `*-service.yaml` связывает метка `app`. Файл `kustomization.yaml` объединяет пять объектов и задаёт пространство имён.

Запрос из Windows проходит через `18080 → ri-predict:8000 → ri-notify:8001`. Для отдельной проверки уведомлений используется `18081 → ri-notify:8001`. Оба Service имеют тип `ClusterIP`. В этой версии сообщения и реестр находятся внутри Pod. При его замене данные могут исчезнуть. В работе 17 меняется тот же каталог, поэтому для воспроизведения исходного шага используйте редакцию проекта за работу 16.

## Подготовка в cmd.exe

Проверьте доступность Docker в режиме Linux-контейнеров и выберите учебный кластер. Если кластера `ri-lab` ещё нет, создайте его командой `kind create cluster --name ri-lab`. Для существующего кластера kind выберите его контекст в текущей конфигурации.

```bat
docker version
kind get clusters
kubectl config use-context kind-ri-lab
kubectl config current-context
kubectl cluster-info
kubectl get nodes
```

В корне основного проекта соберите образ API.

```bat
docker build -t ri-predict:p16 .
```

В корне отдельного проекта уведомлений соберите второй образ и передайте оба образа в kind. Теги `p16` должны соответствовать редакциям приложений с маршрутами `/health` и `/ready`.

```bat
docker build -t ri-notify:p16 .
kind load docker-image ri-predict:p16 ri-notify:p16 --name ri-lab
```

## Развёртывание и повторное применение

Выполните из корня основного проекта. Перед применением сверьте контекст и итоговые ресурсы. Благодаря `IfNotPresent` узел использует уже загруженные образы.

```bat
kubectl kustomize k8s
kubectl apply -k k8s
kubectl rollout status deployment/ri-notify -n ri-p16 --timeout=180s
kubectl rollout status deployment/ri-predict -n ri-p16 --timeout=180s
kubectl get deployments,pods,services -n ri-p16
kubectl apply -k k8s
kubectl get deployments,pods,services -n ri-p16
kubectl exec -n ri-p16 deployment/ri-predict -- printenv NOTIFICATION_URL
```

Ожидаются два Deployment с `1/1`, два Pod и два Service. Повторный `apply` без правок должен показать `unchanged`. Сравните имена Pod до и после. Переменная в контейнере должна содержать `http://ri-notify:8001`.

## HTTP и запись уведомлений

Проверьте, что порты `18080` и `18081` свободны. Если их всё ещё занимает стенд работы 14, остановите только его контейнеры командой `docker stop ri-predict-p14 ri-notify-p14`. Заново запустить их можно после завершения проброса портов. В первом окне оставьте запущенным следующий процесс.

```bat
kubectl port-forward -n ri-p16 service/ri-predict 18080:8000
```

Во втором окне запустите проброс к уведомлениям.

```bat
kubectl port-forward -n ri-p16 service/ri-notify 18081:8001
```

В третьем окне дождитесь HTTP 200 на обоих `/ready`. У версии 16 ещё нет проверок Kubernetes, поэтому приложение может стать доступно чуть позже запуска Pod. Сравните список файлов до и после прогноза и проверьте, что в журнале уведомлений появился `POST /notifications`.

```bat
curl.exe -i http://127.0.0.1:18080/ready
curl.exe -i http://127.0.0.1:18081/ready
kubectl exec -n ri-p16 deployment/ri-notify -- python -c "from pathlib import Path; files=sorted(p.name for p in Path('/app/var/messages').glob('*.txt')); print('files:',len(files),*files)"
curl.exe -i -H "Content-Type: application/json" -d "{\"sepal_length\":5.1,\"sepal_width\":3.5,\"petal_length\":1.4,\"petal_width\":0.2}" http://127.0.0.1:18080/predict
kubectl logs -n ri-p16 deployment/ri-notify --tail=15
kubectl exec -n ri-p16 deployment/ri-notify -- ls -1 /app/var/messages
```

Сгенерируйте отдельный UUID один раз перед парой запросов. Команда `for` рассчитана на интерактивное окно cmd. В файле `.bat` замените `%i` на `%%i`.

```bat
for /f %i in ('kubectl exec -n ri-p16 deployment/ri-notify -- python -c "import uuid;print(uuid.uuid4())"') do set "MID=%i"
echo %MID%
curl.exe -i -H "Content-Type: application/json" -d "{\"message_id\":\"%MID%\",\"text\":\"practice-16\"}" http://127.0.0.1:18081/notifications
kubectl exec -n ri-p16 deployment/ri-notify -- ls -1 /app/var/messages
curl.exe -i -H "Content-Type: application/json" -d "{\"message_id\":\"%MID%\",\"text\":\"practice-16\"}" http://127.0.0.1:18081/notifications
kubectl exec -n ri-p16 deployment/ri-notify -- ls -1 /app/var/messages
```

После первого запроса должен прибавиться файл `%MID%.txt`. После второго ожидается ответ о повторе и тот же список файлов. Уведомление от прогноза учитывается отдельно. Остановите оба проброса сочетанием Ctrl+C, оставьте кластер для работы 17.

## Вопросы для защиты

**Чем Deployment отличается от Pod?** Pod запускает один или несколько контейнеров. Deployment задаёт шаблон Pod и число реплик, управляет обновлениями и через ReplicaSet восстанавливает требуемое число Pod.

**Почему Service выбирает Pod по метке?** При замене Pod меняются имя и IP. Одинаковая метка из шаблона позволяет Kubernetes обновить список адресов сервиса без правки клиента.

**Почему имя `ri-notify` работает внутри кластера?** В пределах namespace DNS Kubernetes разрешает короткое имя Service. Windows обычно не использует этот DNS и маршруты к ClusterIP. Команда `port-forward` открывает локальный порт и передаёт соединение выбранному Pod через API Kubernetes.
