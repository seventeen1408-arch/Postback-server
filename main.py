"""
FastAPI сервер для обработки S2S постбеков от 1Win казино.
Production-ready версия для Railway.app
"""

import os
import logging
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import aiohttp
import uvicorn

# Конфигурация логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# КОНФИГУРАЦИЯ
# ============================================================================

class Config:
    """Конфигурация приложения из переменных окружения."""
    
    # Railway переменные
    PORT = int(os.getenv("PORT", "8000"))
    HOST = os.getenv("HOST", "0.0.0.0")
    
    # Telegram - основной бот для пользователей
    BOT_TOKEN = os.getenv("BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
    
    # Telegram - аналитический бот для администратора
    ANALYTICS_BOT_TOKEN = os.getenv("ANALYTICS_BOT_TOKEN", "")
    ANALYTICS_CHAT_ID = os.getenv("ANALYTICS_CHAT_ID", "")
    
    TELEGRAM_API_URL = "https://api.telegram.org"
    
    # 1Win
    POSTBACK_SECRET = os.getenv("POSTBACK_SECRET", "your-secret-key")
    
    # База данных (SQLite для простоты)
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./postback.db")
    
    # Логирование
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls):
        """Валидировать конфигурацию."""
        if not cls.BOT_TOKEN:
            logger.warning("⚠️ BOT_TOKEN не установлен!")
        if not cls.POSTBACK_SECRET:
            logger.warning("⚠️ POSTBACK_SECRET не установлен!")
        logger.info(f"✅ Конфигурация загружена: PORT={cls.PORT}, HOST={cls.HOST}")


# ============================================================================
# МОДЕЛИ ДАННЫХ
# ============================================================================

class PostbackEvent(BaseModel):
    """Модель события постбека от 1Win."""
    
    event: str = Field(..., description="Тип события: register, first_deposit, deposit, withdrawal, win")
    user_id: str = Field(..., description="ID пользователя в казино")
    amount: Optional[float] = Field(None, description="Сумма (для депозитов/выводов/выигрышей)")
    currency: Optional[str] = Field("USD", description="Валюта")
    timestamp: Optional[int] = Field(None, description="Unix timestamp события")
    signature: Optional[str] = Field(None, description="HMAC подпись для верификации")
    
    class Config:
        schema_extra = {
            "example": {
                "event": "first_deposit",
                "user_id": "123456",
                "amount": 100.0,
                "currency": "USD",
                "timestamp": 1704067200,
                "signature": "abc123..."
            }
        }


class PostbackResponse(BaseModel):
    """Ответ на постбек."""
    
    status: str = Field(..., description="Статус обработки: success, error")
    message: str = Field(..., description="Описание")
    event_id: Optional[str] = Field(None, description="ID события в системе")


# ============================================================================
# СЕРВИС ОБРАБОТКИ ПОСТБЕКОВ
# ============================================================================

class PostbackService:
    """Сервис обработки постбеков от казино."""
    
    def __init__(self, bot_token: str, postback_secret: str, analytics_bot_token: str = None):
        self.bot_token = bot_token
        self.postback_secret = postback_secret
        self.analytics_bot_token = analytics_bot_token
        self.telegram_api_url = "https://api.telegram.org"
        self.processed_events = set()  # Для защиты от дублей
    
    async def process_postback(self, event: PostbackEvent) -> Dict[str, Any]:
        """Обработать постбек от казино."""
        
        try:
            # 1. Валидировать событие
            if not self._validate_event(event):
                logger.warning(f"❌ Невалидное событие: {event.event}")
                return {
                    "status": "error",
                    "message": "Invalid event",
                    "event_id": None
                }
            
            # 2. Проверить дубли (Replay Attack Protection)
            event_key = f"{event.event}_{event.user_id}_{event.timestamp}"
            if event_key in self.processed_events:
                logger.warning(f"⚠️ Дубль события: {event_key}")
                return {
                    "status": "success",
                    "message": "Event already processed",
                    "event_id": event_key
                }
            
            self.processed_events.add(event_key)
            
            # 3. Обработать в зависимости от типа события
            if event.event == "register":
                await self._handle_registration(event)
            elif event.event == "first_deposit":
                await self._handle_first_deposit(event)
            elif event.event == "deposit":
                await self._handle_deposit(event)
            elif event.event == "withdrawal":
                await self._handle_withdrawal(event)
            elif event.event == "win":
                await self._handle_win(event)
            else:
                logger.warning(f"❌ Неизвестный тип события: {event.event}")
                return {
                    "status": "error",
                    "message": f"Unknown event type: {event.event}",
                    "event_id": None
                }
            
            logger.info(f"✅ Событие обработано: {event.event} для {event.user_id}")
            
            return {
                "status": "success",
                "message": "Event processed",
                "event_id": event_key
            }
        
        except Exception as e:
            logger.error(f"❌ Ошибка при обработке постбека: {e}", exc_info=True)
            return {
                "status": "error",
                "message": str(e),
                "event_id": None
            }
    
    def _validate_event(self, event: PostbackEvent) -> bool:
        """Валидировать событие."""
        
        # Проверить обязательные поля
        if not event.event or not event.user_id:
            return False
        
        # Проверить тип события
        valid_events = ["register", "first_deposit", "deposit", "withdrawal", "win"]
        if event.event not in valid_events:
            return False
        
        # Проверить сумму для событий с деньгами
        if event.event in ["first_deposit", "deposit", "withdrawal", "win"]:
            if event.amount is None or event.amount <= 0:
                return False
        
        return True
    
    async def _handle_registration(self, event: PostbackEvent) -> None:
        """Обработать регистрацию."""
        
        message = f"""
🎮 Новая регистрация!

ID игрока: {event.user_id}
Время: {datetime.fromtimestamp(event.timestamp or 0).strftime('%Y-%m-%d %H:%M:%S')}

Игрок готов к funnel! 🚀
"""
        
        await self._send_telegram_message(message)
        
        # Отправить аналитику
        analytics_message = f"🎮 {event.user_id}:register"
        await self._send_analytics_message(analytics_message)
        
        logger.info(f"📝 Регистрация: {event.user_id}")
    
    async def _handle_first_deposit(self, event: PostbackEvent) -> None:
        """Обработать первый депозит."""
        
        message = f"""
🔥 ПЕРВЫЙ ДЕПОЗИТ!

ID игрока: {event.user_id}
Сумма: {event.amount} {event.currency}
Время: {datetime.fromtimestamp(event.timestamp or 0).strftime('%Y-%m-%d %H:%M:%S')}

✅ Сигналы открыты на 24 часа!
🎯 Funnel запущена!
"""
        
        await self._send_telegram_message(message)
        
        # Отправить аналитику
        analytics_message = f"💰 {event.user_id}:first_deposit:{event.amount}"
        await self._send_analytics_message(analytics_message)
        
        logger.info(f"💰 Первый депозит: {event.user_id} - {event.amount} {event.currency}")
    
    async def _handle_deposit(self, event: PostbackEvent) -> None:
        """Обработать депозит."""
        
        message = f"""
💳 Депозит получен!

ID игрока: {event.user_id}
Сумма: {event.amount} {event.currency}
Время: {datetime.fromtimestamp(event.timestamp or 0).strftime('%Y-%m-%d %H:%M:%S')}

✅ Сигналы открыты на 24 часа!
"""
        
        await self._send_telegram_message(message)
        
        # Отправить аналитику
        analytics_message = f"💳 {event.user_id}:deposit:{event.amount}"
        await self._send_analytics_message(analytics_message)
        
        logger.info(f"💰 Депозит: {event.user_id} - {event.amount} {event.currency}")
    
    async def _handle_withdrawal(self, event: PostbackEvent) -> None:
        """Обработать вывод средств."""
        
        message = f"""
🏦 Вывод средств

ID игрока: {event.user_id}
Сумма: {event.amount} {event.currency}
Время: {datetime.fromtimestamp(event.timestamp or 0).strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        await self._send_telegram_message(message)
        
        # Отправить аналитику
        analytics_message = f"🏦 {event.user_id}:withdrawal:{event.amount}"
        await self._send_analytics_message(analytics_message)
        
        logger.info(f"🏦 Вывод: {event.user_id} - {event.amount} {event.currency}")
    
    async def _handle_win(self, event: PostbackEvent) -> None:
        """Обработать выигрыш."""
        
        # Фильтр по минимальной сумме
        MIN_WIN_AMOUNT = 15.0
        if event.amount and event.amount < MIN_WIN_AMOUNT:
            logger.info(f"⏭️ Выигрыш пропущен (< {MIN_WIN_AMOUNT}): {event.user_id} - {event.amount}")
            return
        
        message = f"""
🏆 ВЫИГРЫШ!

ID игрока: {event.user_id}
Сумма: {event.amount} {event.currency}
Время: {datetime.fromtimestamp(event.timestamp or 0).strftime('%Y-%m-%d %H:%M:%S')}

🎊 Поздравляем! Продолжай в том же духе! 💪
"""
        
        await self._send_telegram_message(message)
        
        # Отправить аналитику
        analytics_message = f"🏆 {event.user_id}:win:{event.amount}"
        await self._send_analytics_message(analytics_message)
        
        logger.info(f"🏆 Выигрыш: {event.user_id} - {event.amount} {event.currency}")
    
    async def _send_telegram_message(self, message: str) -> None:
        """Отправить сообщение в Telegram основному боту."""
        
        if not self.bot_token:
            logger.warning("⚠️ BOT_TOKEN не установлен, сообщение не отправлено")
            return
        
        try:
            # Получить chat_id из конфигурации
            chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
            if not chat_id:
                logger.warning("⚠️ TELEGRAM_CHAT_ID не установлен")
                return
            
            url = f"{self.telegram_api_url}/bot{self.bot_token}/sendMessage"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    json={
                        "chat_id": chat_id,
                        "text": message,
                        "parse_mode": "HTML"
                    }
                ) as response:
                    if response.status == 200:
                        logger.info(f"✅ Сообщение отправлено в основной бот")
                    else:
                        logger.error(f"❌ Ошибка отправки в основной бот: {response.status}")
        
        except Exception as e:
            logger.error(f"❌ Ошибка при отправке в основной бот: {e}", exc_info=True)
    
    async def _send_analytics_message(self, message: str) -> None:
        """Отправить аналитику в аналитический бот."""
        
        if not self.analytics_bot_token:
            logger.debug("⚠️ ANALYTICS_BOT_TOKEN не установлен")
            return
        
        try:
            # Получить chat_id из конфигурации
            chat_id = os.getenv("ANALYTICS_CHAT_ID", "")
            if not chat_id:
                logger.debug("⚠️ ANALYTICS_CHAT_ID не установлен")
                return
            
            url = f"{self.telegram_api_url}/bot{self.analytics_bot_token}/sendMessage"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    json={
                        "chat_id": chat_id,
                        "text": message,
                        "parse_mode": "HTML"
                    }
                ) as response:
                    if response.status == 200:
                        logger.debug(f"✅ Аналитика отправлена")
                    else:
                        logger.error(f"❌ Ошибка отправки аналитики: {response.status}")
        
        except Exception as e:
            logger.error(f"❌ Ошибка при отправке аналитики: {e}", exc_info=True)


# ============================================================================
# FASTAPI ПРИЛОЖЕНИЕ
# ============================================================================

# Глобальный сервис
postback_service: Optional[PostbackService] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения."""
    
    global postback_service
    
    # Startup
    logger.info("🚀 Запуск FastAPI сервера...")
    Config.validate()
    postback_service = PostbackService(
        bot_token=Config.BOT_TOKEN,
        postback_secret=Config.POSTBACK_SECRET,
        analytics_bot_token=Config.ANALYTICS_BOT_TOKEN
    )
    logger.info("✅ Сервис постбеков инициализирован")
    if Config.ANALYTICS_BOT_TOKEN:
        logger.info("✅ Аналитический бот подключен")
    else:
        logger.warning("⚠️ Аналитический бот не подключен (ANALYTICS_BOT_TOKEN не установлен)")
    
    yield
    
    # Shutdown
    logger.info("🛑 Остановка сервера...")


# Создать FastAPI приложение
app = FastAPI(
    title="1Win Postback Server",
    description="FastAPI сервер для обработки S2S постбеков от 1Win казино",
    version="1.0.0",
    lifespan=lifespan
)


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    """Проверка здоровья сервера."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "1win-postback-server"
    }


@app.post("/api/postback/1win", response_model=PostbackResponse)
async def receive_postback(
    event: PostbackEvent,
    background_tasks: BackgroundTasks,
    request: Request
) -> PostbackResponse:
    """
    Webhook endpoint для получения постбеков от 1Win.
    
    Поддерживаемые события:
    - register: Регистрация пользователя
    - first_deposit: Первый депозит
    - deposit: Повторный депозит
    - withdrawal: Вывод средств
    - win: Выигрыш
    """
    
    try:
        # Логировать входящий запрос
        client_ip = request.client.host if request.client else "unknown"
        logger.info(f"📨 Входящий постбек от {client_ip}: {event.event} для {event.user_id}")
        
        # Обработать постбек в фоне
        if postback_service:
            result = await postback_service.process_postback(event)
            return PostbackResponse(**result)
        else:
            logger.error("❌ Сервис постбеков не инициализирован")
            raise HTTPException(status_code=500, detail="Service not initialized")
    
    except Exception as e:
        logger.error(f"❌ Ошибка при обработке постбека: {e}", exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/postback/stats")
async def get_stats():
    """Получить статистику постбеков."""
    
    if not postback_service:
        raise HTTPException(status_code=500, detail="Service not initialized")
    
    return {
        "status": "ok",
        "processed_events": len(postback_service.processed_events),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/")
async def root():
    """Главная страница."""
    return {
        "name": "1Win Postback Server",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "postback": "/api/postback/1win",
            "stats": "/api/postback/stats",
            "docs": "/docs"
        }
    }


# ============================================================================
# ЗАПУСК
# ============================================================================

if __name__ == "__main__":
    uvicorn.run(
        app,
        host=Config.HOST,
        port=Config.PORT,
        log_level=Config.LOG_LEVEL.lower()
    )
