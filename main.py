import threading
import time
import keyboard

from src.config import get_retention_days, load_config
from src.database import clean_expired, get_all_image_paths
from src.image_store import clean_orphan_images
from src.ui.main_window import MainWindow
from src.ui.float_window import FloatWindow
from src.ui.tray import SystemTray
from src.clipboard_listener import ClipboardListener


class ClipboardHistoryApp:
    """历史粘贴板 - 主程序"""

    MODE_HIDDEN = 0
    MODE_MAIN = 1
    MODE_FLOAT = 2

    def __init__(self):
        self.running = True

        self.listener = ClipboardListener()
        self.main_window = MainWindow()

        # 桌面悬停窗
        self.float_window = FloatWindow(
            parent_root=self.main_window.root,
            on_show_main=self.show_window,
        )

        # 根据配置决定是否启动时显示主窗口
        if not load_config().get("start_minimized", True):
            self.main_window.root.deiconify()

        # 系统托盘
        self.tray = SystemTray(
            on_show=self.show_window,
            on_show_float=self.show_float_window,
            on_quit=self.quit_app,
        )

        # 当前模式：隐藏/主窗/浮窗
        self._current_mode = self.MODE_HIDDEN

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
        self._current_mode = self.MODE_MAIN

    def hide_window(self):
        """隐藏主窗口到托盘"""
        self.main_window.root.withdraw()
        if self._current_mode == self.MODE_MAIN:
            self._current_mode = self.MODE_HIDDEN

    def show_float_window(self):
        """显示悬停窗"""
        self.float_window.show()
        self._current_mode = self.MODE_FLOAT

    def hide_float_window(self):
        """隐藏悬停窗"""
        self.float_window.hide()
        if self._current_mode == self.MODE_FLOAT:
            self._current_mode = self.MODE_HIDDEN

    def toggle_window(self):
        """三态切换：隐藏 → 主窗 → 浮窗 → 隐藏"""
        if self._current_mode == self.MODE_HIDDEN:
            self.show_window()
        elif self._current_mode == self.MODE_MAIN:
            self.hide_window()
            self.show_float_window()
        else:
            self.hide_float_window()

    def toggle_float_window(self):
        """切换悬停窗显示/隐藏"""
        if self._current_mode == self.MODE_FLOAT:
            self.hide_float_window()
        else:
            self.show_float_window()

    def _register_hotkey(self):
        """注册全局快捷键 Ctrl+Shift+C 切换悬停窗"""
        try:
            keyboard.add_hotkey("ctrl+shift+c", self.toggle_float_window)
        except Exception:
            pass  # 无管理员权限时可能注册失败

    def _start_auto_refresh(self):
        """后台定时刷新卡片列表"""
        def refresh_loop():
            while self.running:
                time.sleep(2)
                try:
                    self.main_window.root.after(0, self.main_window.refresh)
                    self.main_window.root.after(0, self.float_window.refresh)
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
            keyboard.remove_hotkey("ctrl+shift+c")
        except Exception:
            pass
        self.listener.stop()
        self.float_window.hide()
        self.main_window.root.quit()

    def run(self):
        try:
            self.main_window.run()
        finally:
            self.listener.stop()


if __name__ == "__main__":
    app = ClipboardHistoryApp()
    app.run()
