from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, FileResponse
import uvicorn
import asyncio
from functools import partial
from nesco import NescoPrepaid
from web_app.desco_client import DescoPrepaid
from pathlib import Path

app = FastAPI(title="NESCO / DESCO Prepaid Web")
BASE_DIR = Path(__file__).parent


def _fetch_sync(provider: str, command: str, customer: str):
    if provider == "desco":
        c = DescoPrepaid(customer)
    else:
        c = NescoPrepaid(customer)

    if command == "balance":
        if provider == "desco":
            data = c.get_balance()
            for row in data:
                if row[0] == "balance":
                    return row[1]
            return data
        return c.get_balance()
    elif command == "customer":
        if provider == "desco":
            data = c.get_customer_info()
            return {"headers": ["Field", "Value"], "rows": data}
        data, headers = c.get_customer_info()
        return {"headers": headers, "rows": data}
    elif command == "recharge":
        if provider == "desco":
            data, headers = c.get_recharge_history()
            return {"headers": headers, "rows": data[:50]}
        data, headers = c.get_recharge_history()
        return {"headers": headers, "rows": data[:50]}
    elif command == "consumption":
        if provider == "desco":
            data, headers = c.get_monthly_consumption()
            return {"headers": headers, "rows": data[:24]}
        data, headers = c.get_monthly_consumption()
        return {"headers": headers, "rows": data[:24]}
    return {"error": "Unknown command"}


@app.get("/api/{provider}/{command}")
async def api_get(provider: str, command: str, customer: str = Query(...)):
    if provider not in ("nesco", "desco"):
        return {"ok": False, "error": "Invalid provider"}
    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, partial(_fetch_sync, provider, command, customer)
        )
        return {"ok": True, "data": result}
    except Exception as e:
        return {"ok": False, "error": str(e)}


with open(BASE_DIR / "templates" / "index.html", encoding="utf-8") as f:
    html_content = f.read()


@app.get("/", response_class=HTMLResponse)
def index():
    return html_content


@app.get("/static/{path:path}")
async def serve_static(path: str):
    file = BASE_DIR / "static" / path
    if file.is_file():
        media = "application/javascript" if path.endswith(".js") else "application/json"
        return FileResponse(file, media_type=media)
    return {"error": "Not found"}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
