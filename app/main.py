import sys
import platform
from datetime import datetime
from fastapi import FastAPI
from .routers import api_v1_router
from .exception_handlers import all_exception_handlers

app = FastAPI(title="CRM Test")

start_time = datetime.utcnow()

app.include_router(api_v1_router)

# можно оставить этот эндпоинт прямо в таком виде для целей контроля того, что сервер доступен
# версия API не важна - сервис контроля доступности регулярно пингует и принимает меры если таймаут
@app.get("/", description="""
**PING->PONG test endpoint**

Простая информация о состоянии сервиса:

- Аптайм
- Метка времени старта
- Информация о Python и ОС
""")
async def read_root():
    now = datetime.utcnow()
    uptime_seconds = (now - start_time).total_seconds()
    uptime_str = f"{int(uptime_seconds // 3600)}h {int((uptime_seconds % 3600) // 60)}m {int(uptime_seconds % 60)}s"

    return {
        "message": "Hi, FastAPI Server work!",
        "uptime": uptime_str,
        "started_at": start_time.isoformat() + "Z",
        "python_version": sys.version.split()[0],
        "os": platform.system() + " " + platform.release()
    }    

for ex_desc in all_exception_handlers:
    app.add_exception_handler(ex_desc.exceptionType, ex_desc.exceptionHandler)

