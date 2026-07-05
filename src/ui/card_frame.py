import tkinter as tk
from tkinter import ttk
from datetime import datetime
import os
import io
import ctypes

from PIL import Image, ImageTk
from src.database import toggle_pin, delete_item
from src.image_store import get_thumbnail_path, delete_image
from src.ui.theme import *


class CardFrame(ttk.Frame):
    """单个历史记录卡片"""

    def __init__(self, parent, item_data, on_refresh):
        super().__init__(parent)
        self.item_data = item_data
        self.on_refresh = on_refresh
        self._setup_ui()

    def _setup_ui(self):
        self.configure(padding=0)

        # 外边框容器（模拟圆角卡片效果）
        outer = tk.Frame(self, bg=COLOR_CARD_BORDER, highlightthickness=0)
        outer.pack(fill=tk.X, padx=0, pady=0)
        outer.columnconfigure(1, weight=1)

        # 内层白色卡片
        inner = tk.Frame(outer, bg=COLOR_CARD_BG, highlightthickness=0)
        inner.grid(row=0, column=0, columnspan=3, sticky="nsew", padx=1, pady=1)
        inner.columnconfigure(1, weight=1)
        self._inner = inner

        # 内容区域
        if self.item_data["content_type"] == "text":
            self._build_text_content(inner)
        else:
            self._build_image_content(inner)

        # 时间戳
        time_label = tk.Label(
            inner,
            text=_format_time(self.item_data["created_at"]),
            font=FONT_TIME,
            fg=COLOR_TEXT_SECONDARY,
            bg=COLOR_CARD_BG,
        )
        time_label.grid(row=2, column=1, sticky="w", pady=(2, 0))

        # 操作按钮
        self._build_action_buttons(inner)

        # 置顶标记
        if self.item_data["is_pinned"]:
            pin_tag = tk.Label(
                inner,
                text="\u2728",
                font=("Segoe UI Emoji", 11),
                bg=COLOR_CARD_BG,
            )
            pin_tag.place(x=6, y=6)

        # hover 效果
        inner.bind("<Enter>", lambda e: self._on_hover(True))
        inner.bind("<Leave>", lambda e: self._on_hover(False))

    def _on_hover(self, enter):
        bg = COLOR_CARD_HOVER if enter else COLOR_CARD_BG
        for child in self._inner.winfo_children():
            try:
                if isinstance(child, (tk.Label, tk.Frame)):
                    child.configure(bg=bg)
            except Exception:
                pass
        self._inner.configure(bg=bg)

    def _build_text_content(self, parent):
        text = self.item_data["content_text"] or ""
        if len(text) > 200:
            text = text[:200] + "..."

        content_label = tk.Label(
            parent,
            text=text,
            font=FONT_CARD_TEXT,
            fg=COLOR_TEXT_PRIMARY,
            bg=COLOR_CARD_BG,
            wraplength=420,
            justify="left",
            anchor="w",
        )
        content_label.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=(8, 0))
        content_label.bind("<Button-1>", lambda e: self._on_click())

        # 点击区域扩展到整个卡片
        for widget in [parent, self]:
            widget.bind("<Button-1>", lambda e: self._on_click())

    def _build_image_content(self, parent):
        thumb_path = get_thumbnail_path(self.item_data["image_path"])
        if thumb_path and os.path.exists(thumb_path):
            try:
                img = Image.open(thumb_path)
                photo = ImageTk.PhotoImage(img)
                img_label = tk.Label(parent, image=photo, bg=COLOR_CARD_BG)
                img_label.image = photo
                img_label.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=(8, 0))
                img_label.bind("<Button-1>", lambda e: self._on_click())
            except Exception:
                pass
        else:
            tk.Label(
                parent,
                text="[图片]",
                font=FONT_CARD_TEXT,
                fg=COLOR_TEXT_SECONDARY,
                bg=COLOR_CARD_BG,
            ).grid(row=1, column=1, sticky="w", padx=(10, 0), pady=(8, 0))

    def _build_action_buttons(self, parent):
        action_frame = tk.Frame(parent, bg=COLOR_CARD_BG)
        action_frame.grid(row=1, column=2, rowspan=2, sticky="ne", padx=(4, 6), pady=(6, 0))

        pin_char = "\u2B50" if self.item_data["is_pinned"] else "\u2B06"
        btn_pin = tk.Label(
            action_frame,
            text=pin_char,
            font=("Segoe UI Emoji", 11),
            bg=COLOR_CARD_BG,
            cursor="hand2",
        )
        btn_pin.pack(side=tk.LEFT, padx=(0, 4))
        btn_pin.bind("<Button-1>", lambda e: self._on_toggle_pin())

        btn_delete = tk.Label(
            action_frame,
            text="\u274C",
            font=("Segoe UI Emoji", 10),
            bg=COLOR_CARD_BG,
            cursor="hand2",
        )
        btn_delete.pack(side=tk.LEFT)
        btn_delete.bind("<Button-1>", lambda e: self._on_delete())

    def _on_click(self):
        from src.clipboard_listener import ClipboardListener
        ClipboardListener.skip_next = True
        item = self.item_data
        if item["content_type"] == "text":
            self._copy_text_to_clipboard(item["content_text"] or "")
        else:
            self._copy_image_to_clipboard(item["image_path"])

    def _copy_text_to_clipboard(self, text):
        import pyperclip
        pyperclip.copy(text)

    def _copy_image_to_clipboard(self, image_path):
        if not image_path or not os.path.exists(image_path):
            return
        try:
            _set_clipboard_image(image_path)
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


def _set_clipboard_image(image_path):
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    with open(image_path, "rb") as f:
        data = f.read()

    img = Image.open(io.BytesIO(data))
    img = img.convert("RGB")

    bmp_io = io.BytesIO()
    img.save(bmp_io, format="BMP")
    bmp_data = bmp_io.getvalue()
    dib_data = bmp_data[14:]

    user32.OpenClipboard(None)
    user32.EmptyClipboard()

    try:
        GMEM_MOVEABLE = 0x0002
        h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(dib_data))
        if h_mem:
            p_mem = kernel32.GlobalLock(h_mem)
            if p_mem:
                ctypes.memmove(p_mem, dib_data, len(dib_data))
                kernel32.GlobalUnlock(h_mem)
                user32.SetClipboardData(8, h_mem)
    finally:
        user32.CloseClipboard()


def _format_time(time_str):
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
