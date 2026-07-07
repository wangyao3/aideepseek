import threading
from PIL import Image, ImageDraw
import pystray


def _create_icon():
    """生成一个简单的剪贴板托盘图标（16x16）"""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 画一个简单的剪贴板形状
    # 上半部分（夹子）
    draw.rectangle([5, 0, 10, 3], fill="#6CB4EE")
    # 下半部分（纸张）
    draw.rectangle([2, 3, 13, 14], fill="#6CB4EE")
    # 白色文字区域
    draw.rectangle([4, 5, 11, 8], fill="#FFFFFF")
    draw.rectangle([4, 9, 11, 12], fill="#FFFFFF")

    return img


class SystemTray:
    """系统托盘图标"""

    def __init__(self, on_show=None, on_show_float=None, on_quit=None):
        self.on_show = on_show
        self.on_show_float = on_show_float
        self.on_quit = on_quit
        self._icon = None

    def start(self):
        """启动托盘（在后台线程运行）"""
        icon_image = _create_icon()

        menu = pystray.Menu(
            pystray.MenuItem("打开窗口", self._on_show, default=True),
            pystray.MenuItem("显示悬停窗", self._on_show_float),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("退出", self._on_quit),
        )

        self._icon = pystray.Icon(
            "clipboard_history",
            icon_image,
            "历史粘贴板",
            menu,
        )

        thread = threading.Thread(target=self._icon.run, daemon=True)
        thread.start()

    def stop(self):
        """停止托盘"""
        if self._icon:
            self._icon.stop()
            self._icon = None

    def _on_show(self):
        if self.on_show:
            self.on_show()

    def _on_show_float(self):
        if self.on_show_float:
            self.on_show_float()

    def _on_quit(self):
        if self.on_quit:
            self.on_quit()
        self.stop()
