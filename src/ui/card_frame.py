import tkinter as tk
from tkinter import ttk
from datetime import datetime
import os

from PIL import Image, ImageTk
from src.database import toggle_pin, delete_item
from src.image_store import get_thumbnail_path, delete_image


# 颜色常量
COLOR_BG = "#FFFFFF"
COLOR_BORDER = "#E0E0E0"
COLOR_TEXT = "#2C3E50"
COLOR_TIME = "#7F8C8D"
COLOR_PIN = "#F1C40F"
COLOR_DELETE = "#E74C3C"
COLOR_HOVER = "#F5F9FF"


class CardFrame(ttk.Frame):
    """单个历史记录卡片"""

    def __init__(self, parent, item_data, on_refresh):
        super().__init__(parent)
        self.item_data = item_data
        self.on_refresh = on_refresh
        self._setup_ui()

    def _setup_ui(self):
        self.configure(padding=10)
        self.columnconfigure(1, weight=1)

        # 内容区域
        if self.item_data["content_type"] == "text":
            self._build_text_content()
        else:
            self._build_image_content()

        # 时间戳
        time_label = ttk.Label(
            self,
            text=_format_time(self.item_data["created_at"]),
            font=("Microsoft YaHei", 9),
            foreground=COLOR_TIME,
        )
        time_label.grid(row=2, column=1, sticky="w", pady=(4, 0))

        # 操作按钮区域
        self._build_action_buttons()

        # 置顶标记
        if self.item_data["is_pinned"]:
            pin_badge = ttk.Label(
                self,
                text="\u2728",
                font=("Segoe UI Emoji", 12),
                background=COLOR_BORDER,
            )
            pin_badge.place(x=4, y=4)

        # 分割线
        separator = ttk.Separator(self, orient="horizontal")
        separator.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(8, 0))

    def _build_text_content(self):
        text = self.item_data["content_text"] or ""
        if len(text) > 200:
            text = text[:200] + "..."

        content_label = ttk.Label(
            self,
            text=text,
            font=("Microsoft YaHei", 10),
            foreground=COLOR_TEXT,
            wraplength=450,
            justify="left",
        )
        content_label.grid(row=1, column=1, sticky="w")
        content_label.bind("<Button-1>", lambda e: self._on_click())

    def _build_image_content(self):
        thumb_path = get_thumbnail_path(self.item_data["image_path"])
        if thumb_path and os.path.exists(thumb_path):
            try:
                img = Image.open(thumb_path)
                photo = ImageTk.PhotoImage(img)
                img_label = ttk.Label(self, image=photo)
                img_label.image = photo
                img_label.grid(row=1, column=1, sticky="w")
                img_label.bind("<Button-1>", lambda e: self._on_click())
            except Exception:
                self._build_text_content()

    def _build_action_buttons(self):
        action_frame = ttk.Frame(self)
        action_frame.grid(row=1, column=2, rowspan=2, sticky="ne", padx=(8, 0))

        pin_text = "\u2B50" if self.item_data["is_pinned"] else "\u2B06"
        btn_pin = ttk.Button(
            action_frame,
            text=pin_text,
            width=2,
            command=self._on_toggle_pin,
        )
        btn_pin.pack(anchor="e", pady=(0, 2))

        btn_delete = ttk.Button(
            action_frame,
            text="\u274C",
            width=2,
            command=self._on_delete,
        )
        btn_delete.pack(anchor="e")

    def _on_click(self):
        """点击卡片：重新复制到剪贴板"""
        import pyperclip

        item = self.item_data
        if item["content_type"] == "text":
            pyperclip.copy(item["content_text"] or "")
        else:
            try:
                img = Image.open(item["image_path"])
                img.save("__temp_clipboard.png")
                import subprocess
                subprocess.run(
                    ["powershell", "-command",
                     "Add-Type -AssemblyName System.Windows.Forms; "
                     "Set-Clipboard -Path '__temp_clipboard.png'"],
                    capture_output=True,
                )
            except Exception:
                pass

    def _on_toggle_pin(self):
        toggle_pin(self.item_data["id"])
        self.on_refresh()

    def _on_delete(self):
        item = self.item_data
        if item["content_type"] == "image" and item["image_path"]:
            delete_image(item["image_path"])
        delete_item(item["id"])
        self.on_refresh()


def _format_time(time_str):
    """格式化时间为相对时间"""
    try:
        dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
    except Exception:
        return time_str

    now = datetime.now()
    diff = now - dt

    if diff.days == 0:
        if diff.seconds < 60:
            return "刚刚"
        if diff.seconds < 3600:
            return f"{diff.seconds // 60}分钟前"
        return f"{diff.seconds // 3600}小时前"
    elif diff.days == 1:
        return "昨天"
    elif diff.days < 7:
        return f"{diff.days}天前"
    else:
        return dt.strftime("%m-%d %H:%M")
