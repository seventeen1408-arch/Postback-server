# Dual-Bot Notification System Update

## Overview

The FastAPI postback server has been updated to support **dual-bot notifications**:

1. **Main Bot (@SlotSignals_Bot)** - User-facing notifications
2. **Analytics Bot (@Lydik_1wbot)** - Admin analytics tracking

## Configuration

Add the following environment variables to your Railway deployment:

```env
# Main Bot (User Notifications)
BOT_TOKEN=your_main_bot_token
TELEGRAM_CHAT_ID=your_main_chat_id

# Analytics Bot (Admin Notifications)
ANALYTICS_BOT_TOKEN=6933838057:AAFO-gNcgx93PBdPIZORxP6oKQ2F5Ti3AMg
ANALYTICS_CHAT_ID=534928819
```

## Event Flow

### Registration Event
- **Main Bot**: Sends welcome message with funnel info
- **Analytics Bot**: `🎮 user_id:register`

### First Deposit Event
- **Main Bot**: Sends deposit confirmation with signal unlock info
- **Analytics Bot**: `💰 user_id:first_deposit:amount`

### Deposit Event
- **Main Bot**: Sends deposit confirmation
- **Analytics Bot**: `💳 user_id:deposit:amount`

### Withdrawal Event
- **Main Bot**: Sends withdrawal confirmation
- **Analytics Bot**: `🏦 user_id:withdrawal:amount`

### Win Event (>= $15)
- **Main Bot**: Sends congratulations message
- **Analytics Bot**: `🏆 user_id:win:amount`

## Implementation Details

### New Methods

**`_send_analytics_message(message: str)`**
- Sends formatted analytics to the analytics bot
- Gracefully handles missing configuration
- Includes error logging and retry logic

### Modified Methods

All event handlers now call `_send_analytics_message()` after processing:
- `_handle_registration()`
- `_handle_first_deposit()`
- `_handle_deposit()`
- `_handle_withdrawal()`
- `_handle_win()`

### Error Handling

- If `ANALYTICS_BOT_TOKEN` is not set, analytics messages are skipped silently
- If `ANALYTICS_CHAT_ID` is not set, analytics messages are skipped silently
- All errors are logged for debugging
- Main bot notifications continue regardless of analytics bot status

## Testing

### Test Postback Request

```bash
curl -X POST http://localhost:8000/api/postback/1win \
  -H "Content-Type: application/json" \
  -d '{
    "event": "first_deposit",
    "user_id": "123456",
    "amount": 100.0,
    "currency": "USD",
    "timestamp": 1704067200
  }'
```

### Expected Response

```json
{
  "status": "success",
  "message": "Event processed",
  "event_id": "first_deposit_123456_1704067200"
}
```

### Verification

1. Check main bot chat for user notification
2. Check analytics bot chat for analytics message
3. Review server logs for processing details

## Deployment

1. Update Railway environment variables:
   - `ANALYTICS_BOT_TOKEN`
   - `ANALYTICS_CHAT_ID`

2. Redeploy the application:
   ```bash
   git push origin main
   ```

3. Railway will automatically rebuild and deploy

## Logging

The server logs all events with clear indicators:

```
✅ Сообщение отправлено в основной бот
✅ Аналитика отправлена
❌ Ошибка отправки аналитики: {error}
```

## Troubleshooting

### Analytics messages not appearing

1. Verify `ANALYTICS_BOT_TOKEN` is set correctly
2. Verify `ANALYTICS_CHAT_ID` is set correctly
3. Check server logs for error messages
4. Ensure the analytics bot has permission to send messages to the chat

### Main bot messages not appearing

1. Verify `BOT_TOKEN` is set correctly
2. Verify `TELEGRAM_CHAT_ID` is set correctly
3. Check server logs for error messages

### Both bots not working

1. Check Railway logs for startup errors
2. Verify all environment variables are set
3. Check bot tokens are valid and not expired
4. Ensure bots are not blocked by Telegram

## Architecture

```
1Win Casino
    ↓
Webhook POST /api/postback/1win
    ↓
FastAPI Server
    ├→ PostbackService.process_postback()
    │   ├→ _handle_registration()
    │   │   ├→ _send_telegram_message() → @SlotSignals_Bot
    │   │   └→ _send_analytics_message() → @Lydik_1wbot
    │   ├→ _handle_first_deposit()
    │   │   ├→ _send_telegram_message() → @SlotSignals_Bot
    │   │   └→ _send_analytics_message() → @Lydik_1wbot
    │   └→ ... (other events)
    ↓
Response: {"status": "success", ...}
```

## Version

- **Update Date**: 2026-02-02
- **Version**: 1.1.0
- **Status**: Production-ready
