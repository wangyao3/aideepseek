import threading
import time
import keyboard

from src.config import get_retention_days
from src.database import clean_expired, get_all_image_paths
from src.image_store import clean_orphan_images
from src.ui.main_window import MainWindow
from src.ui.tray import SystemTray
from src.clipboard_listener import ClipboardListener


class ClipboardHistoryApp:
    """历史粘贴板 - 主程序"""

    def __init__(self):
        self.running = True

        self.listener = ClipboardListener()
        self.main_window = MainWindow()

        # 系统托盘
        self.tray = SystemTray(
            on_show=self.show_window,
            on_quit=self.quit_app,
        )

        # 窗口关闭时隐藏到托盘
        self.main_window.root.protocol("WM_DELETE_WINDOW", self.hide_window)

        # 启动各组件
        self.listener.start()
        self.tray.start()
        self._register_hotkey()
        self._start_auto_refresh()
        self._start_cleanup_task()

    def show_window(self):
        """显示主窗口"""
        self.main_window.root.deiconify()
        self.main_window.root.lift()
        self.main_window.refresh()

    def hide_window(self):
        """隐藏窗口到托盘"""
        self.main_window.root.withdraw()

    def toggle_window(self):
        """切换窗口显示/隐藏"""
        if self.main_window.root.state() == "withdrawn":
            self.show_window()
        else:
            self.hide_window()

    def _register_hotkey(self):
        """注册全局快捷键 Ctrl+Shift+V"""
        try:
            keyboard.add_hotkey("ctrl+shift+v", self.toggle_window)
        except Exception:
            pass  # 无管理员权限时可能注册失败

    def _start_auto_refresh(self):
        """后台定时刷新卡片列表"""
        def refresh_loop():
            while self.running:
                time.sleep(2)
                try:
                    self.main_window.root.after(0, self.main_window.refresh)
                except Exception:
                    break

        thread = threading.Thread(target=refresh_loop, daemon=True)
        thread.start()

    def _start_cleanup_task(self):
        """定时清理过期数据"""
        def cleanup_loop():
            # 启动时执行一次清理
            self._run_cleanup()
            while self.running:
                time.sleep(3600)  # 每小时检查一次
                self._run_cleanup()

        thread = threading.Thread(target=cleanup_loop, daemon=True)
        thread.start()

    def _run_cleanup(self):
        """执行清理"""
        try:
            days = get_retention_days()
            clean_expired(days)
            valid_paths = get_all_image_paths()
            clean_orphan_images(valid_paths)
        except Exception:
            pass

    def quit_app(self):
        """退出程序"""
        self.running = False
        try:
            keyboard.remove_hotkey("ctrl+shift+v")
        except Exception:
            pass
        self.listener.stop()
        self.main_window.root.quit()

    def run(self):
        try:
            self.main_window.run()
        finally:
            self.listener.stop()


if __name__ == "__main__":
    app = ClipboardHistoryApp()
    app.run()
