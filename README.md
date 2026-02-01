# 🎰 FastAPI Сервер для 1Win Постбеков

**Production-ready FastAPI сервер для обработки S2S постбеков от казино 1Win.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/fastapi-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Railway Ready](https://img.shields.io/badge/railway-ready-brightgreen.svg)](https://railway.app)

---

## 🚀 Быстрый старт

### Локально (для тестирования)

```bash
# 1. Клонировать репозиторий
git clone https://github.com/твой-юзер/postback-server.git
cd postback-server

# 2. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Создать .env файл
cp .env.example .env
# Отредактировать .env с твоими значениями

# 5. Запустить сервер
python main.py

# 6. Проверить
curl http://localhost:8000/health
```

### На Railway.app (production)

Смотри [DEPLOYMENT.md](./DEPLOYMENT.md) для подробных инструкций.

**Быстро:**
1. Загрузи код на GitHub
2. Подключи репозиторий к Railway
3. Установи переменные окружения
4. Нажми Deploy

---

## 📋 Что это?

Это FastAPI сервер, который:

✅ **Получает постбеки от 1Win** - регистрации, депозиты, выводы, выигрыши  
✅ **Обрабатывает события** - валидирует, логирует, защищает от дублей  
✅ **Отправляет в Telegram** - уведомления о событиях в реальном времени  
✅ **Production-ready** - логирование, обработка ошибок, health checks  
✅ **Легко развернуть** - Docker, Railway.app, любой хостинг  

---

## 🎯 Функциональность

### Поддерживаемые события

| Событие | Описание | Параметры |
|---------|---------|-----------|
| `register` | Регистрация пользователя | user_id, timestamp |
| `first_deposit` | Первый депозит | user_id, amount, currency, timestamp |
| `deposit` | Повторный депозит | user_id, amount, currency, timestamp |
| `withdrawal` | Вывод средств | user_id, amount, currency, timestamp |
| `win` | Выигрыш (>= 15$) | user_id, amount, currency, timestamp |

### Endpoints

```
GET  /                           - Информация о сервере
GET  /health                     - Проверка здоровья
POST /api/postback/1win          - Webhook для постбеков
GET  /api/postback/stats         - Статистика
GET  /docs                       - Swagger UI документация
GET  /redoc                      - ReDoc документация
```

---

## 🔧 Конфигурация

### Переменные окружения

```bash
# Telegram
BOT_TOKEN=123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefgh
TELEGRAM_CHAT_ID=123456789

# 1Win
POSTBACK_SECRET=your-secret-key

# Сервер
PORT=8000
HOST=0.0.0.0
LOG_LEVEL=INFO
```

Смотри `.env.example` для всех доступных параметров.

---

## 📝 Примеры использования

### Тест регистрации

```bash
curl -X POST http://localhost:8000/api/postback/1win \
  -H "Content-Type: application/json" \
  -d '{
    "event": "register",
    "user_id": "user_123",
    "timestamp": 1704067200
  }'
```

### Тест первого депозита

```bash
curl -X POST http://localhost:8000/api/postback/1win \
  -H "Content-Type: application/json" \
  -d '{
    "event": "first_deposit",
    "user_id": "user_123",
    "amount": 100.0,
    "currency": "USD",
    "timestamp": 1704067200
  }'
```

### Получить статистику

```bash
curl http://localhost:8000/api/postback/stats
```

---

## 🐳 Docker

### Локально

```bash
# Собрать образ
docker build -t postback-server .

# Запустить контейнер
docker run -p 8000:8000 \
  -e BOT_TOKEN=your-token \
  -e TELEGRAM_CHAT_ID=your-id \
  postback-server
```

### На Railway.app

Railway автоматически использует `Dockerfile` для развертывания.

---

## 📊 Мониторинг

### Логи

```bash
# Локально
tail -f logs/app.log

# На Railway.app
# Перейди в Dashboard → Logs
```

### Здоровье

```bash
curl http://localhost:8000/health
```

### Статистика

```bash
curl http://localhost:8000/api/postback/stats
```

---

## 🧪 Тестирование

### Unit тесты

```bash
pytest tests/
```

### Интеграционные тесты

```bash
# Запустить сервер
python main.py

# В другом терминале
python tests/integration_tests.py
```

---

## 🔐 Безопасность

✅ **HTTPS** - Railway автоматически  
✅ **Валидация данных** - Pydantic  
✅ **Защита от дублей** - Replay Attack Prevention  
✅ **Логирование** - Все события логируются  
✅ **Health checks** - Автоматические проверки  

---

## 📈 Production Checklist

- [ ] Установлены все переменные окружения
- [ ] Telegram бот создан и работает
- [ ] Сервер развернут на Railway
- [ ] Постбеки настроены в 1Win
- [ ] Первый постбек получен и обработан
- [ ] Логи проверены
- [ ] Мониторинг настроен
- [ ] Резервная копия конфигурации сделана

---

## 🆘 Troubleshooting

### Сервер не запускается

```bash
# Проверить ошибки
python main.py

# Проверить порт
lsof -i :8000
```

### Постбеки не приходят

1. Проверить логи: `tail -f logs/app.log`
2. Проверить переменные окружения
3. Проверить что 1Win настроен правильно
4. Проверить health: `curl http://localhost:8000/health`

### Сообщения не приходят в Telegram

1. Проверить BOT_TOKEN
2. Проверить TELEGRAM_CHAT_ID
3. Проверить что бот добавлен в чат
4. Проверить логи

---

## 📚 Документация

- [DEPLOYMENT.md](./DEPLOYMENT.md) - Подробное руководство по развертыванию
- [API документация](http://localhost:8000/docs) - Swagger UI
- [1Win документация](https://1wind.run/ru/blog/posts/how-to-set-up-postbacks-via-telegram/) - Как настроить постбеки

---

## 📞 Поддержка

Если что-то не работает:

1. Проверь [DEPLOYMENT.md](./DEPLOYMENT.md)
2. Проверь логи
3. Проверь переменные окружения
4. Перезагрузи приложение

---

## 📄 Лицензия

MIT License - смотри LICENSE файл

---

## 🎉 Готово!

Сервер готов к production использованию! 🚀

**Следующие шаги:**
1. Развернуть на Railway.app
2. Настроить постбеки в 1Win
3. Тестировать
4. Мониторить логи

---

**Создано с ❤️ для арбитража трафика**
