# VK Teams Export Bot

Telegram бот для экспорта чатов из VK Teams. Создан для миграции с VK Teams на другие мессенджеры.

## Возможности

- Авторизация через корпоративную почту (код на email)
- Просмотр списка групповых и личных чатов
- Фильтрация чатов (поиск, скрытие ДР/свадеб)
- Выбор чатов для экспорта (по одному или все сразу)
- Экспорт в JSON и/или HTML формат
- HTML-экспорт в виде мини-мессенджера с поиском
- Мониторинг использования (дашборд)
- Docker-деплой

## Быстрый старт

### 1. Клонируйте репозиторий

```bash
git clone https://github.com/EgorAlifa/vk_teams_dump.git
cd vk_teams_dump/telegram_bot
```

### 2. Запустите установку

```bash
chmod +x install.sh
./install.sh
```

Скрипт автоматически:
- Проверит и установит Python 3
- Установит pip
- Создаст виртуальное окружение (venv)
- Установит все зависимости
- Запросит токен Telegram бота и сохранит в `.env`
- Создаст скрипт `run.sh` для запуска
- Предложит сразу запустить бота

### 3. Запуск бота

После установки:
```bash
./run.sh
```

Или вручную:
```bash
source venv/bin/activate
python bot.py
```

Остановка: `Ctrl+C`

## Получение токена Telegram

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot`
3. Введите имя и username бота
4. Скопируйте токен
5. Вставьте при запуске `install.sh` (или в файл `.env`)

## Корпоративный VK Teams

В `telegram_bot/.env` замените строку с адресом API, например:

```dotenv
VKTEAMS_API_BASE=https://teams.example.org
```

Для адреса без пути бот использует `/api/v139`. Если у сервера другой префикс
или версия, укажите полный адрес RAPI, например
`https://api.example.org/teams/api/v140/rapi`. От этого пути бот вычислит
адреса авторизации (`wim/auth`), запуска сессии (`wim/aim`) и файлов (`files`).
Без настройки используется облачный VK Teams.

Если сервисы разнесены по разным доменам, укажите нужные исключения:

```dotenv
VKTEAMS_WEB_ORIGIN=https://web.example.org
VKTEAMS_AUTH_BASE=https://login.example.org/api/v140/wim/auth
VKTEAMS_FILES_BASE=https://files.example.org/api/v140/files
```

`VKTEAMS_WEB_ORIGIN` задаёт Origin и Referer веб-клиента. Адрес авторизации
указывайте до `/wim/auth` включительно. Уточните адреса у администратора.
Нужны совместимый API и вход по коду из почты. Вход только через SSO не поддерживается.
Проверьте доступ к серверу и внутреннему DNS из сети бота.

После обновления кода выполните из `telegram_bot`:

```bash
docker compose up -d --build --force-recreate bot
```

При последующих изменениях `.env` достаточно `docker compose up -d --force-recreate bot`.
При запуске без Docker перезапустите процесс. Переменные окружения процесса
имеют приоритет над `.env`. После смены сервера выполните `/auth` заново.

## Использование бота

1. Откройте бота в Telegram
2. `/start` — приветствие
3. `/auth` — введите корпоративную почту
4. Получите код на email и введите его
5. `/chats` — список чатов
6. Выберите нужные чаты (☑️)
7. Нажмите «Экспорт» и выберите формат

## Docker (альтернативный способ)

Если предпочитаете Docker вместо `install.sh`:

```bash
# Создайте .env файл
cp .env.example .env
# Отредактируйте .env — вставьте TG_BOT_TOKEN

# Запуск
docker compose up -d

# Логи
docker logs -f vkteams_export_bot

# Остановка
docker compose down
```

### Docker команды

```bash
# Запуск только бота (без дашборда)
docker compose up -d bot

# Пересборка после изменений
docker compose up -d --build

# Логи дашборда
docker logs -f vkteams_stats
```

### Ресурсы Docker

Docker Compose настроен на минимальные ресурсы:
- Бот: 1 CPU / 512 MB RAM
- Дашборд: 0.25 CPU / 64 MB RAM

Подходит для серверов 2 CPU / 4 GB RAM.

## Мониторинг

При запуске через Docker Compose доступен дашборд статистики:

```
http://<IP-сервера>:8080
```

Показывает:
- Активные пользователи (за час / неделю)
- Количество экспортов
- Авторизации
- Таблица последних пользователей

**API:**
- `GET /` — HTML дашборд
- `GET /api/stats` — JSON статистика
- `GET /health` — healthcheck

Если дашборд не нужен:
```bash
docker compose up -d bot  # Только бот
```

## Структура проекта

```
telegram_bot/
├── install.sh          # Скрипт установки (запустить первым!)
├── run.sh              # Скрипт запуска (создаётся install.sh)
├── bot.py              # Основной файл бота
├── config.py           # Конфигурация
├── vkteams_client.py   # Клиент VK Teams API
├── export_formatter.py # Форматирование в JSON/HTML
├── stats.py            # Статистика (SQLite)
├── stats_server.py     # HTTP сервер дашборда
├── requirements.txt    # Зависимости Python
├── Dockerfile          # Docker образ
├── docker-compose.yml  # Docker Compose
├── .env.example        # Пример конфига
└── README.md           # Документация
```

## Systemd (для сервера без Docker)

После запуска `install.sh` можно настроить автозапуск через systemd:

```ini
[Unit]
Description=VK Teams Export Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/telegram_bot
ExecStart=/path/to/telegram_bot/venv/bin/python bot.py
Restart=always
RestartSec=10
EnvironmentFile=/path/to/telegram_bot/.env

[Install]
WantedBy=multi-user.target
```

```bash
sudo cp vkteams-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable vkteams-bot
sudo systemctl start vkteams-bot
```

## HTML экспорт

Экспорт в HTML создаёт интерактивный мини-мессенджер:

- Сайдбар со списком чатов
- Аватарки и превью сообщений
- Глобальный поиск (по названиям или по сообщениям)
- Поиск внутри чата с подсветкой
- Разделители по датам
- Закреплённые сообщения
- Тёмная тема (автоматически)
- Мобильная версия

## Особенности

### Скрытые чаты
Чаты с поздравлениями (ДР, свадьбы, рождение детей) автоматически скрываются, но доступны в отдельной вкладке.

### Заблокированные пользователи
Чаты с удалёнными/заблокированными пользователями показываются с иконкой 🚫 и email. Их можно экспортировать.

### Уведомления
При остановке бота активные пользователи получают уведомление о техработах.

## Поддержка

При проблемах: `e.nikonorov@goodt.me`

## Лицензия

MIT
