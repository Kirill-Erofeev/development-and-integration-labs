# Практическая работа 18. Сеть Docker в Terraform

[Основной проект](https://github.com/Kirill-Erofeev/development-and-integration-labs) · [Сервис уведомлений](https://github.com/Kirill-Erofeev/development-and-integration-notifications)

Цель — описать учебную сеть Docker, проверить план её создания и убедиться, что повторный план не предлагает изменений. Для этого шага используйте редакцию [terraform-lab](../terraform-lab/) за работу 18. В работе 19 в этот же каталог добавляются том и контейнер, им понадобится локальный ID образа.

- `versions.tf` фиксирует провайдер `kreuzwerker/docker` версии `4.2.0`. Он подключается к Docker Engine через именованный канал Windows.
- `variables.tf` задаёт переменной `network_name` значение по умолчанию `ri-terraform-lab`.
- `main.tf` описывает единственный ресурс `docker_network.project`.
- `outputs.tf` возвращает фактическое имя сети как `network_name`.

## Подготовка в cmd.exe

Нужны Docker Desktop в режиме Linux-контейнеров и Terraform CLI для Windows. В примере `terraform.exe` из [выпуска 1.11.4](https://releases.hashicorp.com/terraform/1.11.4/) находится в `%USERPROFILE%\terraform`. Начните в корне основного проекта.

```bat
set "PATH=%USERPROFILE%\terraform;%PATH%"
terraform version
docker version
docker info
docker network ls
cd terraform-lab
terraform init
```

Если имя уже занято посторонней сетью, задайте свободное имя в текущем окне командой `set "TF_VAR_network_name=ri-terraform-lab-alt"`. Сохраните выбранное значение для работы 19.

Если реестр недоступен, используйте локальное зеркало. Для Windows x64 сохраните подлинный ZIP провайдера из [выпуска 4.2.0](https://github.com/kreuzwerker/terraform-provider-docker/releases/tag/v4.2.0) в `Downloads` и сверьте контрольную сумму с опубликованной. Оставьте архив упакованным, для другой архитектуры возьмите соответствующий файл. Вместо обычной инициализации выполните следующие команды.

```bat
mkdir "%USERPROFILE%\tf-mirror\registry.terraform.io\kreuzwerker\docker"
copy "%USERPROFILE%\Downloads\terraform-provider-docker_4.2.0_windows_amd64.zip" "%USERPROFILE%\tf-mirror\registry.terraform.io\kreuzwerker\docker\"
terraform init -plugin-dir="%USERPROFILE%\tf-mirror"
```

## Проверка до и после создания

```bat
terraform fmt
terraform validate
terraform plan
```

Для первого запуска ожидается `1 to add, 0 to change, 0 to destroy`. Проверьте адрес `docker_network.project` и имя создаваемой сети. При неожиданном удалении или замене ресурсов остановитесь и проверьте каталог и локальное состояние.

```bat
terraform apply
terraform output network_name
docker network ls
terraform state list
terraform plan
```

Перед подтверждением `yes` ещё раз сверьте план, который выводит `apply`. Имя в `terraform output` должно совпасть с именем в Docker. В состоянии ожидается `docker_network.project`, в повторном плане — `No changes`. Для сравнения сохраните оба плана, результат проверки конфигурации, итог применения и список сетей.

## Что перенести в работу 19

Продолжайте на том же компьютере, с тем же Docker Engine и тем же каталогом. Сеть должна остаться созданной. Локальный `terraform.tfstate` связывает адрес ресурса с конкретной сетью в Docker. Сохраните его вместе с каталогом `.terraform/` на этом компьютере.

В репозитории нужны четыре файла `.tf` и созданный при инициализации `.terraform.lock.hcl` с версией провайдера и контрольными суммами. В [корневом .gitignore](../.gitignore) исключены `.terraform/`, `*.tfstate`, `*.tfstate.*` и `*.tfplan`. Файл фиксации зависимостей позволяет проверить полученный провайдер, но не восстанавливает состояние ресурсов.
