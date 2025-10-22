# Deployment guide — Ubuntu 22.04 VPS

В этом документе пошаговая инструкция по подготовке Ubuntu VM, установке Docker, запуску stacks с `nginx-proxy` + `acme-companion`, и настройке systemd для автозапуска.

Предположения:
- Сервер с Ubuntu 22.04
- Доступ по SSH с правами sudo
- Вы контролируете DNS для домена (A-запись будет указывать на IP сервера)

1) Подготовка пользователя и базовая конфигурация

```bash
# Войдите как root или пользователь с sudo
adduser deployuser
usermod -aG sudo deployuser
su - deployuser
cd ~
mkdir backend_bal && cd backend_bal
# Клонируйте репо сюда
git clone <your-repo-url> .
```

2) Открыть firewall

```bash
sudo apt update
sudo apt install -y ufw
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

3) Установка Docker и Docker Compose

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
# Выйдите и войдите снова или выполните
newgrp docker
sudo apt install -y docker-compose
```

4) Подготовка переменных окружения

Скопируйте `.env.example` в `.env` и заполните значения (особенно `VIRTUAL_HOST` и `LETSENCRYPT_EMAIL`):

```bash
cp .env.example .env
nano .env
```

5) Запуск стека

```bash
docker compose pull
docker compose up -d
docker compose ps
```

6) Проверка логов и статуса сертификатов

```bash
docker logs -f nginx-proxy-letsencrypt
```

Проверьте, что companion запросил и сохранил сертификат (в `./data/certs` или логах).

7) Настройка systemd для автозапуска

Скопируйте `deploy/compose.service` на сервер в `/etc/systemd/system/compose.service` и отредактируйте пути внутри, если нужно (WorkingDirectory и EnvironmentFile должны указывать на правильные пути).

```bash
sudo cp deploy/compose.service /etc/systemd/system/compose.service
sudo systemctl daemon-reload
sudo systemctl enable --now compose.service
sudo systemctl status compose.service
```

8) Миграции Alembic

Чтобы применить миграции, выполните внутри контейнера backend:

```bash
docker compose exec backend-app alembic upgrade head
```

9) Проверка ready/health

```bash
curl -I https://$VIRTUAL_HOST/health
curl -I https://$VIRTUAL_HOST/ready
```

10) Советы по безопасности
- Настройте Fail2ban если нужно
- Регулярно обновляйте систему и контейнеры
- Ограничьте доступ к pgadmin (не выставляйте публично без гейтвея)
