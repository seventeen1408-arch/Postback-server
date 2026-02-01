# 🚀 Развертывание FastAPI Сервера на Railway.app

**Версия:** 1.0.0  
**Дата:** 2026-02-01  
**Статус:** Production Ready ✅

---

## 📋 Содержание

1. [Требования](#требования)
2. [Подготовка](#подготовка)
3. [Развертывание на Railway](#развертывание-на-railway)
4. [Конфигурация](#конфигурация)
5. [Тестирование](#тестирование)
6. [Troubleshooting](#troubleshooting)

---

## ✅ Требования

- ✅ GitHub аккаунт (для подключения репозитория)
- ✅ Railway.app аккаунт (бесплатно)
- ✅ Telegram бот (создать у @BotFather)
- ✅ Твой Telegram ID (получить у @userinfobot)
- ✅ Токен от 1Win (для постбеков)

---

## 🔧 Подготовка

### Шаг 1: Создать Telegram бота

1. Найди @BotFather в Telegram
2. Напиши `/newbot`
3. Придумай имя: "1Win Postback Bot"
4. Придумай username: "postback_bot_XXXXX" (заканчивается на _bot)
5. **Сохрани токен!** Он выглядит так:
   ```
   123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefgh
   ```

### Шаг 2: Получить свой Telegram ID

1. Найди @userinfobot в Telegram
2. Напиши `/start`
3. Бот отправит твой ID (например: 123456789)
4. **Сохрани ID!**

### Шаг 3: Создать GitHub репозиторий

1. Перейди на https://github.com/new
2. Назови репозиторий: `postback-server`
3. Выбери "Public"
4. Создай репозиторий

### Шаг 4: Загрузить код на GitHub

```bash
# Клонировать репозиторий
git clone https://github.com/ТВОй_ЮЗЕР/postback-server.git
cd postback-server

# Скопировать файлы сервера
cp /path/to/postback_server/* .

# Загрузить на GitHub
git add .
git commit -m "Initial commit: FastAPI postback server"
git push origin main
```

---

## 🚀 Развертывание на Railway

### Шаг 1: Подключить GitHub репозиторий

1. Перейди на https://railway.app
2. Войди с GitHub аккаунтом
3. Нажми "New Project"
4. Выбери "Deploy from GitHub repo"
5. Авторизуй Railway на GitHub
6. Выбери репозиторий `postback-server`

### Шаг 2: Настроить переменные окружения

1. В Railway Dashboard перейди в "Variables"
2. Добавь переменные:

```
BOT_TOKEN = 123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefgh
TELEGRAM_CHAT_ID = 123456789
POSTBACK_SECRET = your-secret-key
LOG_LEVEL = INFO
```

3. Нажми "Deploy"

### Шаг 3: Получить публичный URL

1. После развертывания перейди в "Settings"
2. Найди "Domains"
3. Скопируй URL (выглядит так):
   ```
   https://postback-server-production.up.railway.app
   ```

**Сохрани этот URL! Он нужен для 1Win.**

---

## ⚙️ Конфигурация

### Переменные окружения

| Переменная | Описание | Пример |
|-----------|---------|--------|
| `BOT_TOKEN` | Токен Telegram бота | `123456789:ABC...` |
| `TELEGRAM_CHAT_ID` | Твой Telegram ID | `123456789` |
| `POSTBACK_SECRET` | Секретный ключ | `my-secret-key` |
| `LOG_LEVEL` | Уровень логирования | `INFO` |
| `PORT` | Порт (автоматический) | `8000` |
| `HOST` | Хост (автоматический) | `0.0.0.0` |

### Настройка в 1Win

1. Перейди в 1Win личный кабинет
2. Раздел "PR-инструменты" → "Ссылки"
3. Нажми на значок ссылки
4. Откроется окно настройки постбеков
5. Установи webhook URL:

**Для регистрации:**
```
https://postback-server-production.up.railway.app/api/postback/1win
```

**Параметры:**
```
event=register&user_id={user_id}&timestamp={timestamp}
```

**Для первого депозита:**
```
https://postback-server-production.up.railway.app/api/postback/1win
```

**Параметры:**
```
event=first_deposit&user_id={user_id}&amount={amount}&currency=USD&timestamp={timestamp}
```

---

## 🧪 Тестирование

### Тест 1: Проверить здоровье сервера

```bash
curl https://postback-server-production.up.railway.app/health
```

**Ответ:**
```json
{
  "status": "healthy",
  "timestamp": "2026-02-01T12:00:00",
  "service": "1win-postback-server"
}
```

### Тест 2: Отправить тестовый постбек

```bash
curl -X POST https://postback-server-production.up.railway.app/api/postback/1win \
  -H "Content-Type: application/json" \
  -d '{
    "event": "register",
    "user_id": "test_user_123",
    "timestamp": 1704067200
  }'
```

**Ответ:**
```json
{
  "status": "success",
  "message": "Event processed",
  "event_id": "register_test_user_123_1704067200"
}
```

### Тест 3: Проверить логи

1. В Railway Dashboard перейди в "Logs"
2. Должны быть сообщения типа:
   ```
   ✅ Событие обработано: register для test_user_123
   ```

### Тест 4: Проверить сообщения в Telegram

1. Если все правильно, бот отправит сообщение в чат:
   ```
   🎮 Новая регистрация!
   ID игрока: test_user_123
   ```

---

## 🆘 Troubleshooting

### Проблема: "BOT_TOKEN не установлен"

**Решение:**
1. Проверь что переменная `BOT_TOKEN` установлена в Railway
2. Перезагрузи приложение (нажми "Redeploy")
3. Проверь логи

### Проблема: "TELEGRAM_CHAT_ID не установлен"

**Решение:**
1. Проверь что переменная `TELEGRAM_CHAT_ID` установлена
2. Убедись что это твой Telegram ID (не username)
3. Перезагрузи приложение

### Проблема: Сообщения не приходят в Telegram

**Решение:**
1. Проверь что бот добавлен в чат (напиши `/start`)
2. Проверь что бот не заблокирован
3. Проверь логи в Railway Dashboard
4. Проверь что BOT_TOKEN правильный

### Проблема: "Connection refused"

**Решение:**
1. Проверь что приложение развернулось (статус "Running")
2. Подожди 1-2 минуты после развертывания
3. Перезагрузи приложение

### Проблема: "502 Bad Gateway"

**Решение:**
1. Проверь логи в Railway Dashboard
2. Проверь что main.py не имеет ошибок
3. Перезагрузи приложение

---

## 📊 Мониторинг

### Проверить статус

```bash
curl https://postback-server-production.up.railway.app/
```

### Получить статистику

```bash
curl https://postback-server-production.up.railway.app/api/postback/stats
```

### Просмотреть документацию API

Перейди на:
```
https://postback-server-production.up.railway.app/docs
```

Там будет интерактивная документация Swagger UI.

---

## 🔐 Безопасность

### Рекомендации

1. ✅ Используй HTTPS (Railway автоматически)
2. ✅ Установи сильный POSTBACK_SECRET
3. ✅ Не делись BOT_TOKEN и TELEGRAM_CHAT_ID
4. ✅ Регулярно проверяй логи
5. ✅ Используй IP whitelist в 1Win (если доступно)

---

## 📈 Масштабирование

### Если трафик растет

1. Обнови Railway план (платный)
2. Добавь Redis для кэширования
3. Добавь PostgreSQL для БД
4. Используй load balancer

---

## 📞 Поддержка

### Если что-то не работает

1. Проверь логи в Railway Dashboard
2. Проверь переменные окружения
3. Перезагрузи приложение
4. Проверь документацию API (`/docs`)

---

## ✅ Чеклист

- [ ] Создан Telegram бот
- [ ] Получен BOT_TOKEN
- [ ] Получен TELEGRAM_CHAT_ID
- [ ] Создан GitHub репозиторий
- [ ] Код загружен на GitHub
- [ ] Создан Railway проект
- [ ] Установлены переменные окружения
- [ ] Приложение развернулось
- [ ] Получен публичный URL
- [ ] Тестирование прошло успешно
- [ ] Настроены постбеки в 1Win
- [ ] Первый постбек получен

---

**Готово к production! 🚀**
