
import os, sys, importlib, pkgutil
from fastapi import FastAPI, Request, Response
from http import HTTPStatus
from telegram import Update
from telegram.ext import Application

BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")

app = FastAPI()
application = Application.builder().token(BOT_TOKEN).build()

# luôn có handler mặc định
from handlers.basic import register_basic_handlers
register_basic_handlers(application)

# auto-wire từ app_code/*
APP_CODE_DIR = os.path.join(os.path.dirname(__file__), "..", "app_code")
sys.path.insert(0, os.path.abspath(APP_CODE_DIR))

def _try_register(module) -> bool:
    if hasattr(module, "register_handlers"):
        try:
            module.register_handlers(application)  # type: ignore
            return True
        except Exception:
            pass
    for attr in ("application", "app", "APP", "bot_app"):
        if hasattr(module, attr):
            obj = getattr(module, attr)
            try:
                for grp in obj.handlers:
                    for h in grp.handlers:
                        application.add_handler(h)
                return True
            except Exception:
                pass
    return False

def auto_wire_user_code():
    # ưu tiên tên phổ biến
    for name in ["main", "bot", "app", "server", "bootstrap"]:
        try:
            m = importlib.import_module(name)
            if _try_register(m):
                return True
        except Exception:
            continue
    # quét tất cả module trong app_code
    for mod in pkgutil.iter_modules([APP_CODE_DIR]):
        try:
            m = importlib.import_module(mod.name)
            if _try_register(m):
                return True
        except Exception:
            continue
    return False

_ = auto_wire_user_code()

@app.post("/api/telegram/{secret}")
async def telegram_webhook(secret: str, request: Request):
    if WEBHOOK_SECRET and secret != WEBHOOK_SECRET:
        return Response(status_code=HTTPStatus.FORBIDDEN)
    data = await request.json()
    update = Update.de_json(data, application.bot)
    await application.process_update(update)
    return Response(status_code=HTTPStatus.OK)
