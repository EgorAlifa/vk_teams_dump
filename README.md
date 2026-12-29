# Экспорт чатов VK Teams

Сохраните историю чатов в JSON для обработки или в HTML для просмотра и поиска по сообщениям.

| Инструмент | Когда использовать |
| --- | --- |
| [Telegram-бот](telegram_bot/README.md) | Выбрать несколько чатов, скачать архив и вложения. Поддерживает настройку корпоративного сервера. |
| [Скрипт для браузера](vk_teams_exporter.js) | Выгрузить открытый чат из облачной веб-версии VK Teams без запуска бота. |

## Запуск бота через Docker

Понадобятся Docker Compose и токен от [@BotFather](https://t.me/BotFather).

```bash
git clone https://github.com/EgorAlifa/vk_teams_dump.git
cd vk_teams_dump/telegram_bot
cp .env.example .env
```

Укажите `TG_BOT_TOKEN` в `.env`. Для корпоративной установки задайте также
`VKTEAMS_API_BASE`, например `https://teams.example.org`. Проверьте
[настройки сервера и входа](telegram_bot/README.md#корпоративный-vk-teams).

```bash
docker compose up -d --build bot
```

В Telegram откройте бота, выполните `/auth`, затем `/chats`.
Для ссылок на вложения нужен также [сервис stats](telegram_bot/README.md#мониторинг).

## Экспорт из браузера

Откройте чат в облачной веб-версии VK Teams. Проверьте [исходный код скрипта](vk_teams_exporter.js)
и выполните его в консоли разработчика. Затем выберите одну команду.

```js
await exportChat()                     // JSON
await exportChat({ format: 'html' })   // HTML с поиском
await exportChat({ maxMessages: 500 }) // До 500 сообщений
```

Скрипт использует текущую сессию браузера и облачный API. Настройки `.env` действуют только для бота.

Экспортируйте только те чаты, которые вам разрешено сохранять. Перед использованием
Telegram убедитесь, что передача переписки разрешена в вашей организации.
Храните выгрузки, токены и файлы `.env` вне Git.
