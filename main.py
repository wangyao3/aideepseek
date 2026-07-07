import os
import threading
import time
import webbrowser
import keyboard

import src.api_server
from src.config import get_retention_days
from src.database import init_database, clean_expired, get_all_image_paths
from src.image_store import clean_orphan_images
from src.api_server import run_api_server
from src.ui.tray import SystemTray
from src.clipboard_listener import ClipboardListener

API_HOST = "127.0.0.1"
API_PORT = 9876


class ClipboardHistoryApp:
    def __init__(self):
        self.running = True
        init_database()
        self.listener = ClipboardListener()
        src.api_server.listener = self.listener

        self.tray = SystemTray(
            on_show=self.show_window,
            on_quit=self.quit_app,
        )

        self.listener.start()
        self.tray.start()
        self._register_hotkey()
        self._start_cleanup_task()

    def show_window(self):
        webbrowser.open(f"http://{API_HOST}:{API_PORT}")

    def hide_window(self):
        pass

    def toggle_window(self):
        self.show_window()

    def _register_hotkey(self):
        try:
            keyboard.add_hotkey("ctrl+shift+v", self.toggle_window)
        except Exception:
            pass

    def _start_cleanup_task(self):
        def cleanup_loop():
            self._run_cleanup()
            while self.running:
                time.sleep(3600)
                self._run_cleanup()

        thread = threading.Thread(target=cleanup_loop, daemon=True)
        thread.start()

    def _run_cleanup(self):
        try:
            days = get_retention_days()
            clean_expired(days)
            valid_paths = get_all_image_paths()
            clean_orphan_images(valid_paths)
        except Exception:
            pass

    def quit_app(self):
        self.running = False
        try:
            keyboard.remove_hotkey("ctrl+shift+v")
        except Exception:
            pass
        self.listener.stop()
        os._exit(0)

    def run(self):
        def open_browser():
            time.sleep(1.5)
            try:
                webbrowser.open(f"http://{API_HOST}:{API_PORT}")
            except Exception:
                pass

        threading.Thread(target=open_browser, daemon=True).start()
        try:
            run_api_server(API_HOST, API_PORT)
        finally:
            self.listener.stop()


if __name__ == "__main__":
    app = ClipboardHistoryApp()
    app.run()
