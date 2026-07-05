import threading
import time
import hashlib
import io
from PIL import ImageGrab, Image
import pyperclip

from src.database import add_item
from src.image_store import save_image_from_pil

POLL_INTERVAL = 0.5


class ClipboardListener:
    """后台监听剪贴板变化，自动保存文字和图片"""

    def __init__(self):
        self._running = False
        self._thread = None
        self._stop_event = threading.Event()

        # 上次保存的内容（用于去重）
        self._last_text = None
        self._last_image_hash = None

    def start(self):
        """启动监听线程"""
        if self._running:
            return
        self._running = True
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """停止监听"""
        self._running = False
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2)

    def _listen_loop(self):
        """监听主循环"""
        while not self._stop_event.is_set():
            try:
                self._check_text()
            except Exception:
                pass

            try:
                self._check_image()
            except Exception:
                pass

            time.sleep(POLL_INTERVAL)

    def _check_text(self):
        """检查剪贴板文字变化"""
        try:
            text = pyperclip.paste()
        except Exception:
            return

        if not text or not isinstance(text, str):
            return

        text = text.strip()
        if not text:
            return

        if text == self._last_text:
            return

        self._last_text = text
        add_item("text", content_text=text)

    def _check_image(self):
        """检查剪贴板图片变化"""
        try:
            img = ImageGrab.grabclipboard()
        except Exception:
            return

        if img is None:
            return

        if not isinstance(img, Image.Image):
            return

        # 计算图片哈希用于去重
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        image_data = buf.getvalue()
        image_hash = hashlib.md5(image_data).hexdigest()

        if image_hash == self._last_image_hash:
            return

        self._last_image_hash = image_hash

        # 保存图片到本地
        filepath = save_image_from_pil(img)
        add_item("image", image_path=filepath)

    def get_status(self):
        """获取监听器状态"""
        return {
            "running": self._running,
        }
