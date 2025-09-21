
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
    from utils.storage import kv, blob

    async def _reply(update: Update, text: str):
        if update.message:
            await update.message.reply_text(text)
        elif update.callback_query:
            await update.callback_query.message.reply_text(text)

    async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await _reply(update,
            "👋 Xin chào! Bot đang chạy bằng Webhook trên Vercel.
"
            "• /ping — kiểm tra KV
"
            "• Gửi file (document) — sẽ upload lên Blob (nếu cấu hình)."
        )

    async def cmd_ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if kv is None:
            await _reply(update, "🏓 Pong! (KV chưa cấu hình)")
            return
        try:
            await kv.set("vercel_bot:ping", "pong", ex=60)
            val = await kv.get("vercel_bot:ping")
            await _reply(update, f"🏓 Pong! KV={val}")
        except Exception as e:
            await _reply(update, f"⚠️ KV error: {e!r}")

    async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.message and update.message.text:
            await _reply(update, f"🗨️ Bạn nói: {update.message.text}")

    async def on_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if blob is None:
            await _reply(update, "⚠️ Blob chưa cấu hình (`BLOB_READ_WRITE_TOKEN`).")
            return
        doc = update.message.document
        if not doc:
            return
        f = await doc.get_file()
        data = await f.download_as_bytearray()
        url = await blob.upload_bytes(bytes(data), filename=doc.file_name or "upload.bin",
                                      content_type=doc.mime_type or "application/octet-stream")
        await _reply(update, f"✅ Đã upload lên Blob:\n{url}")

    def register_basic_handlers(app: Application):
        app.add_handler(CommandHandler("start", cmd_start))
        app.add_handler(CommandHandler("ping",  cmd_ping))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
        app.add_handler(MessageHandler(filters.Document.ALL, on_document))
