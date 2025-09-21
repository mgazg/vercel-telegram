
# ✅ Vercel Telegram Bot (Final) — FastAPI Webhook + KV / Postgres / Blob

Project này chạy **ngay** trên Vercel, có handler mặc định 100% không lỗi.
Bạn có thể ghép logic bot cũ của bạn bằng cách thêm 1 hàm `register_handlers(app)` ở `app_code/` (xem bên dưới).

## Cấu trúc
```
api/
  telegram.py     # Webhook entry (FastAPI)
  health.py       # /api/health
handlers/
  basic.py        # Các lệnh mẫu (/start, /ping, echo, nhận document→Blob)
utils/
  storage.py      # KV / Postgres / Blob helpers
app_code/
  bootstrap.py    # Hook để bạn dán logic cũ: register_handlers(app)
vercel.json
requirements.txt
```

## Biến môi trường (Vercel → Settings → Environment Variables)
BẮT BUỘC:
  - `BOT_TOKEN` — Token Telegram bot
  - `WEBHOOK_SECRET` — chuỗi bí mật cho URL webhook (ví dụ: `whk_xxx`)

Tuỳ chọn (khi cần):
  - **KV (Upstash / Vercel KV):**
    - `KV_REST_API_URL` hoặc `UPSTASH_REDIS_REST_URL`
    - `KV_REST_API_TOKEN` hoặc `UPSTASH_REDIS_REST_TOKEN`
  - **Postgres:**
    - `POSTGRES_URL`
  - **Blob:**
    - `BLOB_READ_WRITE_TOKEN`
    - `BLOB_BASE_URL` (mặc định `https://api.vercel.com`)

## Deploy lên Vercel (CLI)
```bash
vercel
vercel --prod
```

## Gắn webhook Telegram
```bash
curl -X POST "https://api.telegram.org/bot$BOT_TOKEN/setWebhook"       -d "url=https://<your-app>.vercel.app/api/telegram/$WEBHOOK_SECRET"
```

## Test
- Mở `https://<your-app>.vercel.app/api/health` → `{"ok": true}`
- Chat với bot: `/start`, `/ping`, hoặc gửi file (document) để nhận link Blob (nếu cấu hình Blob).

## Ghép BOT FULL của bạn
- Dán file code cũ vào `app_code/` (ví dụ `main.py` hoặc `bot.py`)
- Đảm bảo file chính có hàm:
  ```python
  # app_code/main.py (ví dụ)
  from telegram.ext import Application, CommandHandler

  async def start(update, context):
      await update.message.reply_text("✅ Bot đã ghép thành công!")

  def register_handlers(app: Application):
      app.add_handler(CommandHandler("start", start))
      # TODO: thêm tất cả handler cũ của bạn
  ```
- Không cần sửa `api/telegram.py` — hệ thống sẽ tự gọi `register_handlers(app)` nếu tìm thấy.

## Lưu ý
- Serverless phải phản hồi nhanh → job nặng nên đẩy vào queue (KV) và xử lý tại worker bên ngoài; khi xong dùng Bot API gửi file lại.
- File hệ thống là tạm thời → dùng Blob/remote storage cho file lớn.
