import os
import sys
import threading
import json
import io
import ctypes
import pyperclip
from PIL import Image
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

from src.database import (
    get_all_items, search_items, toggle_pin,
    delete_item, get_item_by_id, get_all_image_paths,
)
from src.image_store import IMAGES_DIR, get_thumbnail_path
from src.config import load_config, save_config, set_auto_start
from src.clipboard_listener import ClipboardListener

app = FastAPI(title="Clipboard History API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

listener: ClipboardListener = None


class SettingsBody(BaseModel):
    retention_days: int = 3
    auto_start: bool = False


@app.get("/api/clips")
def list_clips(keyword: str = Query(default=None)):
    if keyword and keyword.strip():
        items = search_items(keyword.strip())
    else:
        items = get_all_items(500)
    for item in items:
        if item["content_type"] == "image" and item["image_path"]:
            thumb = get_thumbnail_path(item["image_path"])
            if thumb:
                item["thumbnail_url"] = f"/api/images/{os.path.basename(thumb)}"
            item["image_url"] = f"/api/images/{os.path.basename(item['image_path'])}"
    return items


@app.post("/api/clips/{item_id}/copy")
def copy_clip(item_id: int):
    item = get_item_by_id(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item["content_type"] == "text":
        pyperclip.copy(item["content_text"])
    elif item["content_type"] == "image" and item["image_path"]:
        _copy_image_to_clipboard(item["image_path"])
    if listener:
        listener.skip_next = True
    return {"ok": True}


def _copy_image_to_clipboard(image_path):
    img = Image.open(image_path)
    output = io.BytesIO()
    img.convert("RGB").save(output, format="BMP")
    data = output.getvalue()[14:]
    hwnd = None
    try:
        hwnd = ctypes.windll.user32.GetClipboardOwner()
    except Exception:
        pass
    try:
        ctypes.windll.user32.OpenClipboard(hwnd)
        ctypes.windll.user32.EmptyClipboard()
        hGlobal = ctypes.windll.kernel32.GlobalAlloc(0x2000, len(data))
        if hGlobal:
            pGlobal = ctypes.windll.kernel32.GlobalLock(hGlobal)
            ctypes.memmove(pGlobal, data, len(data))
            ctypes.windll.kernel32.GlobalUnlock(hGlobal)
            ctypes.windll.user32.SetClipboardData(8, hGlobal)
        ctypes.windll.user32.CloseClipboard()
    except Exception:
        pass


@app.post("/api/clips/{item_id}/toggle-pin")
def toggle_pin_endpoint(item_id: int):
    toggle_pin(item_id)
    return {"ok": True}


@app.delete("/api/clips/{item_id}")
def delete_clip(item_id: int):
    delete_item(item_id)
    return {"ok": True}


@app.get("/api/images/{filename}")
def serve_image(filename: str):
    filepath = os.path.join(IMAGES_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(filepath)


@app.get("/api/settings")
def get_settings():
    return load_config()


@app.post("/api/settings")
def update_settings(body: SettingsBody):
    config = load_config()
    config["retention_days"] = body.retention_days
    config["auto_start"] = body.auto_start
    save_config(config)
    set_auto_start(body.auto_start)
    return {"ok": True}


@app.get("/api/status")
def get_status():
    if listener:
        return listener.get_status()
    return {"running": False}


def _find_frontend_dir():
    """查找前端构建目录（支持 PyInstaller 打包后的路径）"""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.dirname(__file__))
    candidate = os.path.join(base, "frontend", "dist")
    if os.path.isdir(candidate):
        return candidate
    return None

FRONTEND_DIR = _find_frontend_dir()

if FRONTEND_DIR:
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")


def run_api_server(host="127.0.0.1", port=9876):
    log_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "()": "uvicorn.logging.DefaultFormatter",
                "fmt": "%(levelprefix)s %(message)s",
                "use_colors": False,
            },
            "access": {
                "()": "uvicorn.logging.AccessFormatter",
                "fmt": '%(levelprefix)s %(client_addr)s - "%(request_line)s" %(status_code)s',
                "use_colors": False,
            },
        },
        "handlers": {
            "default": {
                "formatter": "default",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stderr",
            },
            "access": {
                "formatter": "access",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stderr",
            },
        },
        "loggers": {
            "uvicorn": {"handlers": ["default"], "level": "WARNING", "propagate": False},
            "uvicorn.error": {"level": "WARNING"},
            "uvicorn.access": {"handlers": ["access"], "level": "WARNING", "propagate": False},
        },
    }
    config = uvicorn.Config(
        app, host=host, port=port,
        log_config=log_config, log_level="WARNING", access_log=False,
    )
    server = uvicorn.Server(config)
    server.run()
